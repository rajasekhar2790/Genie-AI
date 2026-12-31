from fastapi.testclient import TestClient
from genie.main import app
import pytest

@pytest.fixture
def api(tmp_path, monkeypatch):
    monkeypatch.setenv('GENIE_DB',str(tmp_path/'genie.sqlite3'))
    monkeypatch.setenv('GENIE_API_TOKEN','test-only-token')
    monkeypatch.delenv('GOOGLE_CLIENT_ID',raising=False)
    monkeypatch.delenv('GOOGLE_CLIENT_SECRET',raising=False)
    with TestClient(app) as client:
        yield client

def auth():return {'X-Genie-Key':'test-only-token'}

def test_health_is_public_and_api_is_private(api):
    assert api.get('/health').status_code==200
    assert api.get('/health').json()['service']=='genie'
    assert api.get('/api/status').status_code==401
    assert api.get('/api/skills',headers={'X-Genie-Key':'wrong'}).status_code==401
    result=api.get('/api/status',headers=auth())
    assert result.status_code==200
    assert result.json()['deployments']==1
    assert result.json()['name']=='Genie'
    assert set(result.json()['domains'])=={'personal','devops'}

def test_registry_and_first_party_skills(api):
    r=api.get('/api/upstreams',headers=auth())
    assert r.status_code==200
    assert len(r.json())==27
    assert {"openjarvis", "openultron"} <= {s['id'] for s in r.json()}
    items=api.get('/api/skills',headers=auth()).json()
    names={s['id'] for s in items}
    assert len(items)==91
    assert {'incident-triage','prompt-crafter','personal-organizer','remotion-create','replica-recon','founder-board','napkin','ponytail','claude-mem','freellmapi-router','ultron-local-voice','ultron-voice-privacy'}<=names
    assert all(s['runtime_installed'] for s in items)

def test_conversation_and_domain_isolation(api,monkeypatch):
    monkeypatch.setattr('genie.conversation.generate', lambda messages: 'Mock model answer')
    r=api.post('/api/chat',headers=auth(),json={'message':'Why did my Spark pod fail?','domain':'auto'})
    assert r.status_code==200
    conv=r.json()['conversation_id']
    assert r.json()['domain']=='devops'
    assert 'incident-triage' in r.json()['skills_used']
    assert api.get('/api/conversations/'+conv+'/messages?domain=devops',headers=auth()).status_code==200
    assert len(api.get('/api/conversations/'+conv+'/messages?domain=devops',headers=auth()).json())==2
    assert api.get('/api/conversations/'+conv+'/messages?domain=personal',headers=auth()).status_code==404
    swapped=api.post('/api/chat',headers=auth(),json={'message':'See personal notes','domain':'personal','conversation_id':conv})
    assert swapped.status_code==404
    personal=api.post('/api/chat',headers=auth(),json={'message':'Plan my errands','domain':'personal'})
    assert personal.status_code==200
    assert personal.json()['domain']=='personal'

def test_bad_messages_fail(api):
    r=api.post('/api/chat',headers=auth(),json={'message':''})
    assert r.status_code==422
    r=api.post('/api/chat',headers=auth(),json={'message':'hello','domain':'system'})
    assert r.status_code==422

def test_google_off_by_default(api):
    result=api.get('/api/google/status',headers=auth()).json()
    assert not result['configured']
    assert result['gmail']=='disconnected'
    r=api.get('/api/google/start?service=gmail',headers=auth())
    assert r.status_code==503

def test_jobs_are_authenticated_and_queued(api):
    assert api.post('/api/upstreams/check').status_code==401
    result=api.post('/api/upstreams/check',headers=auth())
    assert result.status_code==202
    jobs=api.get('/api/jobs',headers=auth()).json()
    assert len(jobs)==1
    assert jobs[0]['status']=='queued'
