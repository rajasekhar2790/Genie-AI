"""One GENIE API. Personal and DevOps are permission domains, not deployments."""
from contextlib import asynccontextmanager
from typing import Literal
import json
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from . import __version__
from .db import initialize, connect
from .security import authenticate
from .config import setting
from . import conversation, skills, google, upstreams, worker, knowledge, capabilities, telemetry, collision

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title='Genie — Unified AI Assistant', version=__version__, lifespan=lifespan)
app.add_middleware(CORSMiddleware,
    allow_origins=['http://127.0.0.1:8787','http://localhost:8787'],
    allow_credentials=False, allow_headers=['X-Genie-Key','Content-Type'],
    allow_methods=['GET','POST','DELETE'])

class ChatInput(BaseModel):
    message: str = Field(min_length=1,max_length=12000)
    domain: Literal['auto','personal','devops'] = 'auto'
    conversation_id: str | None = None

@app.get('/health')
def health():
    return {'ok':True,'service':'genie','version':__version__}

@app.get('/api/status',dependencies=[Depends(authenticate)])
def get_status():
    return {'name':'Genie','deployments':1,'domains':['personal','devops'],
            'model_provider':setting('GENIE_LLM_PROVIDER','ollama'),
            'model_name':setting('GENIE_MODEL','llama3.2:3b'),
            'google':google.status(),
            'upstream_policy':'review_before_merge'}

@app.get('/api/skills',dependencies=[Depends(authenticate)])
def get_skills(): return skills.catalog()

@app.get('/api/capabilities',dependencies=[Depends(authenticate)])
def capability_catalog(owner: str | None = None, category: str | None = None,
                       q: str = Query(default='',max_length=120), risk: str | None = None):
    items = capabilities.list_capabilities(owner,category,q,risk)
    return {'total':len(items),'items':items,'note':'All sources cataloged; third-party code is not installed.'}

@app.get('/api/capabilities/{capability_id}',dependencies=[Depends(authenticate)])
def capability_detail(capability_id: str):
    return capabilities.get_capability(capability_id)

class CapabilityPlanInput(BaseModel):
    objective: str = Field(min_length=1,max_length=1000)

@app.post('/api/capabilities/{capability_id}/plan',dependencies=[Depends(authenticate)])
def capability_plan(capability_id: str, req: CapabilityPlanInput):
    return capabilities.build_plan(capability_id,req.objective)

@app.get('/api/telemetry/summary',dependencies=[Depends(authenticate)])
def telemetry_summary(domain: Literal['personal','devops']='personal'):
    return telemetry.summary(domain)

class ResourceLeaseInput(BaseModel):
    domain: Literal['personal','devops']
    resource: str = Field(min_length=1,max_length=160)
    holder: str = Field(min_length=1,max_length=80)
    ttl_seconds: int = Field(default=300, ge=30, le=1800)

class ResourceReleaseInput(BaseModel):
    domain: Literal['personal','devops']
    resource: str
    lease_key: str

@app.post('/api/leases',status_code=201,dependencies=[Depends(authenticate)])
def acquire_resource_lease(req: ResourceLeaseInput):
    return collision.acquire(req.domain,req.resource,req.holder,req.ttl_seconds)

@app.delete('/api/leases',dependencies=[Depends(authenticate)])
def release_resource_lease(req: ResourceReleaseInput):
    return collision.release(req.domain,req.resource,req.lease_key)

@app.get('/api/leases',dependencies=[Depends(authenticate)])
def active_leases(domain: Literal['personal','devops']='devops'):
    return collision.list_active(domain)

@app.post('/api/chat',dependencies=[Depends(authenticate)])
def chat(req: ChatInput):
    return conversation.chat(req.message,req.domain,req.conversation_id)

@app.get('/api/conversations',dependencies=[Depends(authenticate)])
def conversations(domain: Literal['personal','devops']='personal'):
    return conversation.list_conversations(domain)

@app.get('/api/conversations/{conversation_id}/messages',dependencies=[Depends(authenticate)])
def messages(conversation_id:str, domain:Literal['personal','devops']='personal'):
    return conversation.list_messages(domain,conversation_id)

class KnowledgeInput(BaseModel):
    domain: Literal['personal','devops']
    title: str = Field(min_length=1,max_length=150)
    body: str = Field(min_length=1,max_length=12000)
    kind: Literal['note','decision','project','source'] = 'note'
    source_url: str | None = None

class KnowledgeLinkInput(BaseModel):
    domain: Literal['personal','devops']
    from_id: str
    to_id: str
    relation: str = Field(min_length=1,max_length=80)

@app.post('/api/knowledge/notes',status_code=201,dependencies=[Depends(authenticate)])
def add_knowledge_note(req: KnowledgeInput):
    return knowledge.create_note(req.domain,req.title,req.body,req.kind,req.source_url)

@app.get('/api/knowledge/notes',dependencies=[Depends(authenticate)])
def get_knowledge_notes(domain: Literal['personal','devops'] = 'personal'):
    return knowledge.list_notes(domain)

@app.post('/api/knowledge/links',status_code=201,dependencies=[Depends(authenticate)])
def add_knowledge_link(req: KnowledgeLinkInput):
    return knowledge.add_link(req.domain,req.from_id,req.to_id,req.relation)

@app.get('/api/knowledge/graph',dependencies=[Depends(authenticate)])
def get_knowledge_graph(domain: Literal['personal','devops'] = 'personal'):
    return knowledge.graph(domain)

@app.get('/api/assessment',dependencies=[Depends(authenticate)])
def get_assessment(domain: Literal['personal','devops'] = 'personal'):
    available=sum(x['domain'] in ('both',domain) for x in skills.catalog())
    return knowledge.assessment(domain,available,google.status() if domain=='personal' else {})

@app.get('/api/upstreams',dependencies=[Depends(authenticate)])
def get_upstreams(): return upstreams.list_upstreams()

@app.post('/api/upstreams/check',status_code=202,dependencies=[Depends(authenticate)])
def check_upstreams():
    return {'job_id':worker.queue_check(),'status':'queued',
            'note':'Read-only commit checks; no upstream code is installed or merged'}

@app.post('/api/upstreams/discover',status_code=202,dependencies=[Depends(authenticate)])
def discover_upstreams():
    return {'job_id':worker.queue_discovery(),'status':'queued',
            'note':'Checks for new public repositories owned by nateherkai, no installations'}

@app.get('/api/jobs',dependencies=[Depends(authenticate)])
def jobs():
    with connect() as db:
        return [dict(r) for r in db.execute('SELECT * FROM jobs ORDER BY created_at DESC LIMIT 100')]

@app.get('/api/google/status',dependencies=[Depends(authenticate)])
def google_status(): return google.status()

@app.get('/api/google/start',dependencies=[Depends(authenticate)])
def google_start(service:Literal['gmail','calendar']): return google.start(service)

@app.get('/api/google/callback')
def google_callback(state:str, code:str):
    service=google.finish(state,code)
    return RedirectResponse(f'http://127.0.0.1:8787/?google_connected={service}',status_code=303)

@app.delete('/api/google/{service}',dependencies=[Depends(authenticate)])
def google_disconnect(service:Literal['gmail','calendar']):
    return google.disconnect(service)

@app.get('/api/google/gmail/recent',dependencies=[Depends(authenticate)])
def google_gmail_recent(): return google.gmail_recent()

@app.get('/api/google/calendar/upcoming',dependencies=[Depends(authenticate)])
def google_calendar_upcoming(): return google.calendar_upcoming()

@app.get('/api/patterns',dependencies=[Depends(authenticate)])
def patterns(domain:Literal['personal','devops']='personal'):
    from pathlib import Path
    f=Path(__file__).resolve().parents[2] / 'manifest' / 'llm-patterns.json'
    data=json.loads(f.read_text(encoding='utf-8'))
    return {'items':[x for x in data['items'] if domain in x['targets']],
            'note':'Reference-only patterns; not executed'}
