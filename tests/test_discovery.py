import json
from genie import worker,upstreams
from genie.db import initialize
from unittest.mock import patch

def test_owner_discovery_only_reports_candidates(api,monkeypatch):
    sample=[{'name':'AIS-OS','html_url':'https://github.com/nateherkai/AIS-OS','fork':False},
            {'name':'new-tool','html_url':'https://github.com/nateherkai/new-tool','fork':False},
            {'name':'bad','html_url':'https://malware.example/new-tool','fork':False}]
    class Reply:
        def __enter__(self): return self
        def __exit__(self,*args):return None
        def read(self,n):return json.dumps(sample).encode()
    monkeypatch.setattr(upstreams,'urlopen',lambda *args,**kwargs:Reply())
    report=upstreams.discover_owner()
    assert report['observed_count']==2
    assert report['new_candidates']==[{'repo':'https://github.com/nateherkai/new-tool','name':'new-tool','fork':False,'status':'review_candidate'}]
    import pytest
    with pytest.raises(ValueError): upstreams.discover_owner('other-owner')

def test_owner_discovery_is_a_queued_read_only_job(api,monkeypatch):
    monkeypatch.setattr(worker,'discover_owner',lambda owner:{'owner':owner,'new_candidates':[]})
    r=api.post('/api/upstreams/discover',headers={'X-Genie-Key':'test-only-token'})
    assert r.status_code==202
    result=worker.process_one()
    assert result['status']=='completed'
    assert result['result']['owner']=='nateherkai'
