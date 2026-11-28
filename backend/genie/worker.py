"""Durable worker: check upstream commits; no execution or automatic merge of foreign code."""
import json
import time
import os
import uuid
from .db import connect, initialize, audit
from .upstreams import check_all, discover_owner


def queue_check():
    job_id=str(uuid.uuid4())
    now=time.time()
    with connect() as db:
        db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?,?)',
                   (job_id,'upstream_check','all','system','queued','{}','{}',now,now))
    return job_id


def queue_discovery():
    job_id=str(uuid.uuid4()); now=time.time()
    with connect() as db:
        db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?,?)',
                   (job_id,'owner_discovery','nateherkai','system','queued','{}','{}',now,now))
    return job_id


def process_one():
    with connect() as db:
        job=db.execute("SELECT * FROM jobs WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
        if job is None: return None
        db.execute("UPDATE jobs SET status='running', updated_at=? WHERE id=?",(time.time(),job['id']))
        job_id, category=job['id'],job['category']
    try:
        if category == 'upstream_check': result=check_all()
        elif category == 'owner_discovery': result=discover_owner('nateherkai')
        else: raise ValueError('Unsupported job type')
        status='completed'
    except Exception as exc:
        result={'error':type(exc).__name__}
        status='failed'
    with connect() as db:
        db.execute('UPDATE jobs SET status=?, result=?, updated_at=? WHERE id=?',
                   (status,json.dumps(result),time.time(),job_id))
    audit('job_'+status,'system',job_id)
    return {'job_id':job_id,'status':status,'result':result}


def run():
    initialize()
    interval=int(os.getenv('UPSTREAM_CHECK_INTERVAL_HOURS','24'))
    interval=max(1,interval)
    last_check=0.0
    while True:
        now=time.time()
        if now-last_check>=interval*3600:
            queue_check()
            queue_discovery()
            last_check=now
        try: process_one()
        except Exception as exc: print(f'worker error {type(exc).__name__}',flush=True)
        time.sleep(5)

if __name__=='__main__': run()
