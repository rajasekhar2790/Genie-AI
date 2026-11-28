"""First-party Genie knowledge service. Notes never leave their explicit domain.

AIS-OS motivated the workflow, but no upstream implementation or instructions are copied.
"""
from __future__ import annotations
import re
import time
import uuid
from urllib.parse import urlsplit
from fastapi import HTTPException
from .db import connect, audit

DOMAINS = frozenset({'personal','devops'})
KINDS = frozenset({'note','decision','project','source'})
STOPWORDS = frozenset({'what','where','when','this','that','with','from','have','about','could','would','your','please','know','which','some','there','make','help','genie'})


def ensure_domain(domain: str):
    if domain not in DOMAINS:
        raise HTTPException(422, 'Invalid knowledge domain')


def _source_url(url: str | None):
    if not url: return None
    parsed = urlsplit(url)
    if parsed.scheme not in ('https','http') or not parsed.hostname or parsed.username or parsed.password or len(url)>2048:
        raise HTTPException(422,'Source must be an ordinary HTTP(S) URL without credentials')
    return url


def create_note(domain: str, title: str, body: str, kind: str = 'note', source_url: str | None = None):
    ensure_domain(domain)
    if kind not in KINDS: raise HTTPException(422,'Invalid note type')
    title, body = title.strip(), body.strip()
    if not title or len(title)>150 or not body or len(body)>12000:
        raise HTTPException(422,'Invalid knowledge content length')
    source_url = _source_url(source_url)
    note_id=str(uuid.uuid4()); now=time.time()
    with connect() as db:
        db.execute('INSERT INTO knowledge_notes (id,domain,title,body,kind,source_url,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?)',
                   (note_id,domain,title,body,kind,source_url,now,now))
    audit('knowledge_created',domain,f'id={note_id};kind={kind}')
    return {'id':note_id,'domain':domain,'title':title,'body':body,'kind':kind,'source_url':source_url,'created_at':now,'updated_at':now}


def list_notes(domain: str):
    ensure_domain(domain)
    with connect() as db:
        return [dict(x) for x in db.execute('SELECT * FROM knowledge_notes WHERE domain=? ORDER BY updated_at DESC LIMIT 250',(domain,))]


def add_link(domain: str, from_id: str, to_id: str, relation: str):
    ensure_domain(domain)
    relation=relation.strip()
    if from_id==to_id or not relation or len(relation)>80: raise HTTPException(422,'Invalid relationship')
    with connect() as db:
        found=db.execute('SELECT id FROM knowledge_notes WHERE domain=? AND id IN (?,?)',(domain,from_id,to_id)).fetchall()
        if len(found)!=2: raise HTTPException(404,'Both notes must belong to the selected domain')
        link_id=str(uuid.uuid4())
        db.execute('INSERT INTO knowledge_links (id,domain,from_id,to_id,relation,created_at) VALUES (?,?,?,?,?,?)',
                   (link_id,domain,from_id,to_id,relation,time.time()))
    audit('knowledge_linked',domain,f'link_id={link_id}')
    return {'id':link_id,'domain':domain,'from_id':from_id,'to_id':to_id,'relation':relation}


def graph(domain: str):
    ensure_domain(domain)
    with connect() as db:
        nodes=[dict(x) for x in db.execute('SELECT id,domain,title,kind,source_url,created_at FROM knowledge_notes WHERE domain=? ORDER BY created_at DESC LIMIT 250',(domain,))]
        ids={x['id'] for x in nodes}
        links=[dict(x) for x in db.execute('SELECT id,from_id,to_id,relation FROM knowledge_links WHERE domain=?',(domain,))]
    return {'domain':domain,'nodes':nodes,'links':[x for x in links if x['from_id'] in ids and x['to_id'] in ids],
            'mode':'2d','note':'Original two-dimensional explorer; AIS-OS 3D Brain is referenced, not installed.'}


def search_relevant(domain: str, question: str, limit: int=3):
    """Local lexical relevance retrieval; no cross-domain reads or vector-index dependencies."""
    ensure_domain(domain)
    tokens={s for s in re.findall(r'[a-zA-Z0-9]{4,}',question.lower()) if s not in STOPWORDS}
    if not tokens: return []
    with connect() as db:
        rows=[dict(x) for x in db.execute('SELECT id,title,body,source_url FROM knowledge_notes WHERE domain=? ORDER BY updated_at DESC LIMIT 250',(domain,))]
    scored=[]
    for x in rows:
        title=x['title'].lower(); body=x['body'].lower()
        score=sum(4 for t in tokens if t in title)+sum(1 for t in tokens if t in body)
        if score: scored.append((score,x))
    scored.sort(key=lambda pair:pair[0],reverse=True)
    return [x for _,x in scored[:max(0,min(limit,5))]]


def assessment(domain: str, skill_count: int, google_connected: dict | None = None):
    """Evidence, NOT a fictional readiness score. No actual connector call is made here."""
    ensure_domain(domain)
    with connect() as db:
        note_count=db.execute('SELECT COUNT(*) n FROM knowledge_notes WHERE domain=?',(domain,)).fetchone()['n']
        link_count=db.execute('SELECT COUNT(*) n FROM knowledge_links WHERE domain=?',(domain,)).fetchone()['n']
        successful=db.execute("SELECT COUNT(*) n FROM jobs WHERE status='completed'",()).fetchone()['n']
        failed=db.execute("SELECT COUNT(*) n FROM jobs WHERE status='failed'",()).fetchone()['n']
    google_connected=google_connected or {}
    connected=[k for k,v in google_connected.items() if isinstance(v,str) and v.startswith('connected')]
    improvement_candidates = [
        'Record verified projects and decisions to establish useful context' if not note_count else '',
        'Link related sources or decisions for provenance' if note_count and not link_count else '',
        'Connect and test one real external service with least-privilege OAuth' if not connected and domain=='personal' else '',
        'Run a read-only end-to-end workflow and record evidence' if not successful else '',
    ]
    return {
        'domain':domain, 'method':'evidence-only, no calculated maturity score',
        'knowledge':{'note_count':note_count,'link_count':link_count,'evidence':'stored' if note_count else 'missing'},
        'connections':{'connected_services':connected,'evidence':'configured_only' if connected else 'missing',
                       'note':'OAuth status is not proof that live service requests succeed'},
        'capabilities':{'guidance_skill_count':skill_count,'evidence':'registered_not_live_verified'},
        'cadence':{'completed_jobs':successful,'failed_jobs':failed,'evidence':'job_records_only',
                   'note':'Worker uptime and scheduled delivery have not been verified'},
        'improvements':[x for x in improvement_candidates if x]}
