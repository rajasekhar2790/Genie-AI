import json
from pathlib import Path
from genie.skills import choose,infer_domain

ROOT=Path(__file__).resolve().parents[1]

def test_inferred_domain_and_skill_restrictions():
    assert infer_domain('Spark driver OOM')=='devops'
    assert infer_domain('Schedule weekend groceries')=='personal'
    assert all(s.domain in ('both','personal') for s in choose('read Gmail', 'personal'))
    assert all(s.domain in ('both','devops') for s in choose('debug Datadog','devops'))

def test_upstream_records_have_no_embedded_credentials():
    data=json.loads((ROOT/'manifest/upstreams.json').read_text())
    assert len({s['id'] for s in data['repositories']}) == len(data['repositories']) == 27
    assert all(s['repo'].startswith('https://github.com/') for s in data['repositories'])
    assert all('?' not in s['repo'] for s in data['repositories'])
    assert all(s['accepted_sha'] is None for s in data['repositories'])

def test_no_remote_auto_exec_in_compose():
    text=(ROOT/'compose.yaml').read_text()
    assert 'curl | sh' not in text
    assert 'privileged: true' not in text
    assert '127.0.0.1:8787:80' in text
    assert '127.0.0.1:8765:8000' in text


def test_upgrade_script_preserves_env_and_never_deletes_volumes():
    from pathlib import Path
    text=(Path(__file__).resolve().parents[1]/'scripts'/'upgrade_v050.sh').read_text()
    assert "--exclude='./.env'" in text
    assert 'cmp -s "$TARGET/.env"' in text
    forbidden='docker compose down' + ' -v'
    assert forbidden not in text
