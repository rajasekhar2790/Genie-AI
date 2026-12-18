import json
from pathlib import Path
from genie import capabilities, skills

ROOT=Path(__file__).resolve().parents[1]
AUTH={'X-Genie-Key':'test-only-token'}

def test_curated_capabilities_and_removed_android_clutter():
    items=capabilities.all_capabilities()
    assert len(items)==26
    assert len({x['id'] for x in items})==26
    assert all(x['runtime_installed'] is True for x in items)
    assert not any('ahmed-alnassif' in x['repo'] for x in items)
    assert {'remotion-dev','Jakeschincariol','blader','DietrichGebert','thedotmack','VoltAgent','nateherkai','thiruking'} <= {x['owner'] for x in items}

def test_installed_skill_families_are_live():
    catalog=skills.catalog(); ids={x['id'] for x in catalog}
    assert len(catalog)==91
    assert {'remotion-best-practices','remotion-render','replica-recon','replica-deploy',
            'founder-board','founder-cfo','napkin','ponytail','ponytail-audit',
            'claude-mem','awesome-design-md','ais-onboard','collision-guard','token-dashboard','ultron-local-voice','ultron-voice-privacy'} <= ids
    assert all(x['runtime_installed'] for x in catalog)

def test_direct_skill_invocation_routes_deterministically():
    selected=skills.choose('/skill remotion-render render my product demo','devops')
    assert selected and selected[0].id=='remotion-render'
    selected=skills.choose('/skill founder-cfo model my margins','personal')
    assert selected and selected[0].id=='founder-cfo'
    assert skills.choose('/skill founder-cfo model margins','devops')==[]

def test_capability_api_reports_native_adapters(api):
    r=api.get('/api/capabilities?owner=nateherkai',headers=AUTH)
    assert r.status_code==200 and r.json()['total']==10
    rem=next(x for x in capabilities.all_capabilities() if x['name']=='skills' and x['owner']=='remotion-dev')
    plan=api.post('/api/capabilities/'+rem['id']+'/plan',headers=AUTH,json={'objective':'Create a demo video'})
    assert plan.status_code==200
    assert plan.json()['runtime_installed'] is True
    assert plan.json()['can_execute'] is True
    assert api.get('/api/capabilities?owner=ahmed-alnassif',headers=AUTH).status_code==422
