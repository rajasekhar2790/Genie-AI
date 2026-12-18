"""First-party knowledge/adapted AIS-OS tests: persistence, scope and evidence."""
def auth(): return {'X-Genie-Key':'test-only-token'}


def test_notes_persist_per_domain_and_graph_is_isolated(api):
    headers=auth()
    a=api.post('/api/knowledge/notes',headers=headers,json={
        'domain':'personal','title':'Travel plans','body':'I prefer morning departures and direct flights',
        'kind':'decision'}).json()
    b=api.post('/api/knowledge/notes',headers=headers,json={
        'domain':'devops','title':'Spark runbook','body':'Check Datadog trace ids and driver logs',
        'kind':'project'}).json()
    assert a['domain']=='personal'
    assert b['domain']=='devops'
    personal=api.get('/api/knowledge/notes?domain=personal',headers=headers).json()
    devops=api.get('/api/knowledge/notes?domain=devops',headers=headers).json()
    assert [x['id'] for x in personal]==[a['id']]
    assert [x['id'] for x in devops]==[b['id']]
    assert {x['id'] for x in api.get('/api/knowledge/graph?domain=personal',headers=headers).json()['nodes']}=={a['id']}
    assert api.post('/api/knowledge/links',headers=headers,json={'domain':'personal','from_id':a['id'],'to_id':b['id'],'relation':'related to'}).status_code==404


def test_knowledge_links_and_assessment_use_actual_evidence(api):
    headers=auth()
    before=api.get('/api/assessment?domain=personal',headers=headers).json()
    assert before['knowledge']['evidence']=='missing'
    assert before['capabilities']['evidence']=='registered_not_live_verified'
    n=[]
    for title in ('Inbox process','Daily agenda'):
        r=api.post('/api/knowledge/notes',headers=headers,json={'domain':'personal','title':title,'body':'An example record'})
        assert r.status_code==201
        n.append(r.json()['id'])
    link=api.post('/api/knowledge/links',headers=headers,json={'domain':'personal','from_id':n[0],'to_id':n[1],'relation':'informs'})
    assert link.status_code==201
    result=api.get('/api/assessment?domain=personal',headers=headers).json()
    assert result['knowledge']=={'note_count':2,'link_count':1,'evidence':'stored'}
    assert api.get('/api/knowledge/graph?domain=personal',headers=headers).json()['mode']=='2d'
    assert len(api.get('/api/knowledge/graph?domain=personal',headers=headers).json()['links'])==1


def test_knowledge_requires_auth_and_rejects_bad_links_and_urls(api):
    note={'domain':'personal','title':'Sample','body':'A record'}
    assert api.post('/api/knowledge/notes',json=note).status_code==401
    assert api.post('/api/knowledge/notes',headers=auth(),json={**note,'source_url':'file:///etc/passwd'}).status_code==422
    assert api.post('/api/knowledge/notes',headers=auth(),json={**note,'source_url':'https://u:secret@example.com'}).status_code==422
    assert api.post('/api/knowledge/notes',headers=auth(),json={**note,'domain':'system'}).status_code==422
    assert api.get('/api/knowledge/notes?domain=devops').status_code==401


def test_retrieval_only_uses_explicit_domain(api,monkeypatch):
    import genie.conversation as c
    monkeypatch.setattr(c,'generate',lambda messages:' | '.join(m['content'] for m in messages if m['role']=='system'))
    api.post('/api/knowledge/notes',headers=auth(),json={'domain':'personal','title':'UniquePlanToken','body':'PRIVATE_NOTE_SHOULD_NEVER_CROSS'})
    api.post('/api/knowledge/notes',headers=auth(),json={'domain':'devops','title':'DevToken','body':'DEVOPS_NOTE_HERE'})
    r=api.post('/api/chat',headers=auth(),json={'domain':'devops','message':'Tell me about UniquePlanToken'})
    assert 'PRIVATE_NOTE_SHOULD_NEVER_CROSS' not in r.json()['answer']
    r2=api.post('/api/chat',headers=auth(),json={'domain':'personal','message':'Tell me about UniquePlanToken'})
    assert 'PRIVATE_NOTE_SHOULD_NEVER_CROSS' in r2.json()['answer']



def test_memory_lessons_and_cross_session_retrieval(api,monkeypatch):
    import genie.conversation as c
    headers=auth()
    lesson=api.post('/api/memory/lessons',headers=headers,json={
        'domain':'devops','title':'Spark retries','rule':'Do instead: inspect the driver termination reason before retrying.','source':'user'}).json()
    assert lesson['domain']=='devops'
    assert len(api.get('/api/memory/lessons?domain=devops',headers=headers).json())==1
    monkeypatch.setattr(c,'generate',lambda messages:'\n'.join(m['content'] for m in messages if m['role']=='system'))
    r=api.post('/api/chat',headers=headers,json={'domain':'devops','message':'How should I handle Spark retries?'})
    assert 'inspect the driver termination reason' in r.json()['answer']
    assert api.get('/api/memory/lessons?domain=personal',headers=headers).json()==[]
    assert api.delete('/api/memory/lessons/'+lesson['id']+'?domain=devops',headers=headers).status_code==200

def test_cross_session_history_is_same_domain_only(api,monkeypatch):
    import genie.conversation as c
    headers=auth()
    monkeypatch.setattr(c,'generate',lambda messages:'ok')
    api.post('/api/chat',headers=headers,json={'domain':'personal','message':'My UniqueMemoryToken is ORANGE-771'})
    api.post('/api/chat',headers=headers,json={'domain':'devops','message':'My DevMemoryToken is BLUE-882'})
    monkeypatch.setattr(c,'generate',lambda messages:'\n'.join(m['content'] for m in messages if m['role']=='system'))
    p=api.post('/api/chat',headers=headers,json={'domain':'personal','message':'What was my UniqueMemoryToken?'})
    assert 'ORANGE-771' in p.json()['answer'] and 'BLUE-882' not in p.json()['answer']
