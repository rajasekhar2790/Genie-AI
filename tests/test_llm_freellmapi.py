import json
from genie import llm

class FakeResponse:
    status=200
    def __init__(self,payload): self.payload=payload
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self,*args): return json.dumps(self.payload).encode()

def test_freellmapi_status_never_returns_secret(monkeypatch):
    monkeypatch.setenv('GENIE_LLM_PROVIDER','freellmapi')
    monkeypatch.setenv('GENIE_FREELLMAPI_API_KEY','super-secret-key')
    state=llm.status()
    assert state['selected_provider']=='freellmapi'
    assert state['freellmapi']['api_key_configured'] is True
    assert 'super-secret-key' not in json.dumps(state)
    assert state['freellmapi']['release']=='v0.16.57'

def test_freellmapi_openai_adapter(monkeypatch):
    captured={}
    def fake_urlopen(req,timeout=0):
        captured['url']=req.full_url
        captured['auth']=req.get_header('Authorization')
        captured['payload']=json.loads(req.data)
        return FakeResponse({'model':'served/model','choices':[{'message':{'content':'gateway answer'}}],
                             'usage':{'prompt_tokens':12,'completion_tokens':5}})
    monkeypatch.setenv('GENIE_LLM_PROVIDER','freellmapi')
    monkeypatch.setenv('GENIE_FREELLMAPI_BASE_URL','http://freellmapi:3001/v1')
    monkeypatch.setenv('GENIE_FREELLMAPI_API_KEY','test-unified-key')
    monkeypatch.setenv('GENIE_FREELLMAPI_MODEL','auto')
    monkeypatch.setattr(llm,'urlopen',fake_urlopen)
    reply=llm.generate([{'role':'user','content':'hello'}])
    assert str(reply)=='gateway answer'
    assert reply.provider=='freellmapi'
    assert reply.model=='served/model'
    assert reply.usage['prompt_tokens']==12
    assert captured['url']=='http://freellmapi:3001/v1/chat/completions'
    assert captured['auth']=='Bearer test-unified-key'
    assert captured['payload']['model']=='auto'

def test_freellmapi_requires_unified_key(monkeypatch):
    monkeypatch.setenv('GENIE_LLM_PROVIDER','freellmapi')
    monkeypatch.delenv('GENIE_FREELLMAPI_API_KEY',raising=False)
    try:
        llm.generate([{'role':'user','content':'hello'}])
    except Exception as exc:
        assert getattr(exc,'status_code',None)==503
        assert 'not authorized' in str(getattr(exc,'detail','')).lower()
    else:
        raise AssertionError('expected provider configuration failure')
