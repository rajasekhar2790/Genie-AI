from fastapi import HTTPException
from genie import collision,telemetry
from genie.db import connect
from genie.llm import ModelReply

AUTH={'X-Genie-Key':'test-only-token'}


def test_verified_usage_and_privacy(api):
    assert api.get('/api/telemetry/summary').status_code==401
    telemetry.record('devops','mock-chat','ollama','test-model',{'prompt_tokens':120,'completion_tokens':35,'latency_ms':210})
    telemetry.record('personal','mock-chat','ollama','test-model',{'prompt_tokens':4,'completion_tokens':3})
    telemetry.record('devops','mock-chat','ollama','test-model',{'prompt_tokens':'guessed','completion_tokens':5})
    result=api.get('/api/telemetry/summary?domain=devops',headers=AUTH).json()
    assert result['verified_events']==1
    assert result['providers'][0]['input_tokens']==120
    assert result['providers'][0]['output_tokens']==35
    assert api.get('/api/telemetry/summary?domain=personal',headers=AUTH).json()['verified_events']==1
    with connect() as db:
        columns=[r['name'] for r in db.execute('PRAGMA table_info(model_usage)')]
    assert not {'prompt','messages','email','content','api_key'} & set(columns)


def test_resource_lease_conflicts_and_separation(api):
    body={'domain':'devops','resource':'services/pipeline.yml','holder':'genie-agent-a','ttl_seconds':300}
    resp=api.post('/api/leases',headers=AUTH,json=body)
    assert resp.status_code==201
    token=resp.json()['lease_key']
    assert api.post('/api/leases',headers=AUTH,json={**body,'holder':'agent-b'}).status_code==409
    personal=api.post('/api/leases',headers=AUTH,json={**body,'domain':'personal'})
    assert personal.status_code==201
    lease_list=api.get('/api/leases?domain=devops',headers=AUTH).json()
    assert 'lease_key' not in lease_list[0]
    assert api.request('DELETE','/api/leases',headers=AUTH,json={**body,'lease_key':'wrong'}).status_code==404
    assert api.request('DELETE','/api/leases',headers=AUTH,json={**body,'lease_key':token}).status_code==200
    assert api.post('/api/leases',headers=AUTH,json=body).status_code==201
    assert api.post('/api/leases',headers=AUTH,json={**body,'resource':'../../etc/secret'}).status_code==422
    assert api.post('/api/leases',headers=AUTH,json={**body,'resource':'unsafe key with spaces'}).status_code==422


def test_model_reply_is_backward_compatible():
    value=ModelReply('hello',{'prompt_tokens':1},'ollama','test')
    assert isinstance(value,str) and value=='hello' and value.usage['prompt_tokens']==1


def test_ollama_reports_usage_and_conversation_stores_metadata(api,monkeypatch):
    import json
    from genie import llm
    class Response:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def read(self,n):
            return json.dumps({'message':{'content':'Mock response'},'prompt_eval_count':42,'eval_count':10}).encode()
    monkeypatch.setenv('GENIE_LLM_PROVIDER','ollama')
    monkeypatch.setenv('GENIE_MODEL','llama3.2:3b')
    monkeypatch.setattr(llm,'urlopen',lambda req,timeout:Response())
    from genie import conversation
    monkeypatch.setattr(conversation,'generate',llm.generate)
    result=api.post('/api/chat',headers=AUTH,json={'message':'Check my Spark pod', 'domain':'devops'})
    assert result.status_code==200 and result.json()['answer']=='Mock response'
    summary=api.get('/api/telemetry/summary?domain=devops',headers=AUTH).json()
    assert summary['verified_events']==1
    assert summary['providers'][0]['input_tokens']==42
    assert summary['providers'][0]['output_tokens']==10


def test_openai_compatible_reports_usage(monkeypatch):
    import json
    from genie import llm
    class Response:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def read(self,n):
            return json.dumps({'choices':[{'message':{'content':'hi'}}],
                'usage':{'prompt_tokens':52,'completion_tokens':19}}).encode()
    monkeypatch.setenv('GENIE_LLM_PROVIDER','openai_compatible')
    monkeypatch.setenv('GENIE_LLM_BASE_URL','http://example.test/v1')
    monkeypatch.setattr(llm,'urlopen',lambda req,timeout:Response())
    reply=llm.generate([{'role':'user','content':'Hello'}])
    assert reply=='hi' and reply.usage['prompt_tokens']==52 and reply.usage['completion_tokens']==19
