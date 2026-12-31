from genie import worker, upstreams
from genie.db import initialize,connect


def test_worker_checks_without_installing(tmp_path,monkeypatch):
    monkeypatch.setenv('GENIE_DB',str(tmp_path/'jobs.sqlite3'))
    initialize()
    sha='a'*40
    monkeypatch.setattr(upstreams,'fetch_head',lambda repo:sha)
    job=worker.queue_check()
    result=worker.process_one()
    assert result['status']=='completed'
    with connect() as db:
        expected = {row['id'] for row in db.execute('SELECT id FROM upstreams')}
    assert 'openultron' in expected
    assert {row['id'] for row in result['result']} == expected
    assert len(result['result']) == len(expected)
    assert all(x['state']=='baseline_needed' for x in result['result'])
    with connect() as db:
        assert db.execute('SELECT status FROM jobs WHERE id=?',(job,)).fetchone()['status']=='completed'
        assert db.execute('SELECT COUNT(*) n FROM upstreams WHERE seen_sha=?',(sha,)).fetchone()['n'] == len(expected)


def test_worker_doesnt_run_unknown_job_type(tmp_path,monkeypatch):
    import time
    monkeypatch.setenv('GENIE_DB',str(tmp_path/'jobs.sqlite3'))
    initialize()
    with connect() as db:
        db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?,?)',
                   ('bad','execute_shell','unknown','system','queued','{}','{}',time.time(),time.time()))
    result=worker.process_one()
    assert result['status']=='failed'
