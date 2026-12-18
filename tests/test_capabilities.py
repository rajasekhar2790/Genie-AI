import json
from pathlib import Path
import pytest
from genie import capabilities, skills

ROOT=Path(__file__).resolve().parents[1]
AUTH={'X-Genie-Key':'test-only-token'}


def test_full_owner_inventory_and_unique_ids():
    items=capabilities.all_capabilities()
    assert len(items)==80
    assert sum(x['owner']=='ahmed-alnassif' for x in items)==62
    assert sum(x['owner']=='nateherkai' for x in items)==18
    assert len({x['id'] for x in items})==80
    upstream=json.loads((ROOT/'manifest/upstreams.json').read_text())['repositories']
    assert len(upstream)==91
    assert set(x['repo'] for x in items) <= set(x['repo'] for x in upstream)
    assert all(x['runtime_installed'] is False for x in items)
    assert all(x['review_required'] for x in items)


def test_approved_owner_only_and_read_only_planning(api):
    assert api.get('/api/capabilities').status_code==401
    r=api.get('/api/capabilities?owner=nateherkai',headers=AUTH)
    assert r.status_code==200 and r.json()['total']==18
    assert api.get('/api/capabilities?owner=unknown',headers=AUTH).status_code==422
    ais=next(x for x in capabilities.all_capabilities() if x['name']=='AIS-OS')
    a=api.post('/api/capabilities/'+ais['id']+'/plan',headers=AUTH,json={'objective':'Organize incident notes'})
    assert a.status_code==200 and a.json()['can_execute'] is False
    assert a.json()['runtime_installed'] is False
    assert api.post('/api/capabilities/'+ais['id']+'/plan',headers=AUTH,json={'objective':''}).status_code==422
    assert api.get('/api/capabilities/ext-unknown-xyz',headers=AUTH).status_code==404


def test_explicit_capability_routing_without_source_injection():
    native=next(x for x in capabilities.all_capabilities() if x['name']=='AIS-OS')
    s=skills.choose('/capability '+native['id']+' audit knowledge', 'devops')
    assert s[0].id==native['id']
    assert 'not installed' in s[0].guidance.lower()
    privileged=next(x for x in capabilities.all_capabilities() if x['name']=='Magisk')
    t=skills.choose('@capability '+privileged['id'],'personal')
    assert t[0].id==privileged['id']
    assert 'NON-EXECUTABLE' in t[0].guidance
    assert all(x['origin']=='genie' or x['runtime_installed'] is False for x in skills.catalog())


def test_owners_have_no_remote_autoexecution(api):
    r=api.get('/api/capabilities?q=KernelSU',headers=AUTH)
    assert r.status_code==200
    assert r.json()['total']>0
    assert all(x['runtime_installed'] is False for x in r.json()['items'])
    assert not api.post('/api/capabilities/ext-ahmed_alnassif-magisk/run',headers=AUTH).status_code==200
