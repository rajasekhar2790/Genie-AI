"""Privacy-preserving first-party AI usage tracking (metadata, no prompt bodies)."""
from __future__ import annotations
from .db import connect
from uuid import uuid4
import time


def record(domain: str, conversation_id: str, provider: str, model: str, usage: dict):
    if not isinstance(usage, dict) or not usage:
        return
    input_count = usage.get('prompt_tokens')
    output_count = usage.get('completion_tokens')
    if input_count is None and output_count is None:
        return
    if any(type(n) is not int or n < 0 or n > 100_000_000 for n in (input_count, output_count) if n is not None):
        return
    latency_ms = usage.get('latency_ms')
    if type(latency_ms) not in (int,float) or not 0 <= latency_ms <= 3_600_000:
        latency_ms=None
    with connect() as db:
        db.execute('''INSERT INTO model_usage (id,domain,conversation_id,provider,model,input_tokens,output_tokens,latency_ms,recorded_at)
          VALUES (?,?,?,?,?,?,?,?,?)''', (str(uuid4()),domain,conversation_id,provider[:48],model[:120],
            input_count,output_count,latency_ms,time.time()))


def summary(domain: str):
    if domain not in ('personal','devops'):
        raise ValueError('Invalid domain')
    with connect() as db:
        rows=db.execute('''SELECT provider,model,COUNT(*) calls, COALESCE(SUM(input_tokens),0) input_tokens,
             COALESCE(SUM(output_tokens),0) output_tokens, ROUND(AVG(latency_ms),1) avg_latency_ms
             FROM model_usage WHERE domain=? GROUP BY provider,model ORDER BY calls DESC''',(domain,)).fetchall()
    return {'domain':domain,'verified_events':sum(x['calls'] for x in rows),
            'providers':[dict(x) for x in rows],
            'note':'Only provider-reported token counts are recorded. No financial cost is estimated, and no prompt text is stored.'}
