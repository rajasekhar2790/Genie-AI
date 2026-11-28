"""Independent model adapter. Ollama remains an optional runtime dependency."""
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json
import os
import time
from fastapi import HTTPException


class ModelReply(str):
    """String-compatible result with optional verified provider metadata."""
    def __new__(cls, text: str, usage: dict, provider: str, model: str):
        obj = str.__new__(cls, text)
        obj.usage = usage
        obj.provider = provider
        obj.model = model
        return obj


def generate(messages: list[dict]) -> str:
    provider = os.getenv('GENIE_LLM_PROVIDER', 'ollama')
    model = os.getenv('GENIE_MODEL', 'llama3.2:3b')
    if provider == 'ollama':
        base = os.getenv('OLLAMA_URL', 'http://ollama:11434').rstrip('/')
        url = base + '/api/chat'
        payload = {'model': model, 'messages': messages, 'stream': False,
                   'options': {'temperature': 0.3}}
        headers = {'Content-Type': 'application/json'}
    elif provider == 'openai_compatible':
        base = os.getenv('GENIE_LLM_BASE_URL', '').rstrip('/')
        if not base:
            raise HTTPException(503, 'Configure GENIE_LLM_BASE_URL')
        url = base + '/chat/completions'
        payload = {'model': model, 'messages': messages, 'stream': False, 'temperature': 0.3}
        headers = {'Content-Type': 'application/json'}
        key = os.getenv('GENIE_LLM_API_KEY', '')
        if key: headers['Authorization'] = 'Bearer ' + key
    else:
        raise HTTPException(503, 'Unsupported GENIE_LLM_PROVIDER')
    req = Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    started=time.perf_counter()
    try:
        with urlopen(req, timeout=90) as response:
            result = json.loads(response.read(3_000_000))
    except (URLError, TimeoutError, HTTPError, OSError) as exc:
        raise HTTPException(503, 'AI model unavailable. Start Ollama and pull the configured model.') from exc
    if provider == 'ollama':
        answer = (result.get('message') or {}).get('content')
    else:
        choices = result.get('choices') or []
        answer = (choices[0].get('message') or {}).get('content') if choices else None
    if not isinstance(answer, str):
        raise HTTPException(502, 'Model returned an invalid response')
    # Do not infer tokens from text. Only record counters actually reported by the provider.
    raw = result.get('usage') if provider != 'ollama' else {}
    raw = raw if isinstance(raw, dict) else {}
    if provider == 'ollama':
        raw = {'prompt_tokens':result.get('prompt_eval_count'), 'completion_tokens':result.get('eval_count')}
    usage = {k:raw.get(k) for k in ('prompt_tokens','completion_tokens') if type(raw.get(k)) is int}
    if usage:
        usage['latency_ms'] = round((time.perf_counter()-started)*1000,2)
    return ModelReply(answer, usage, provider, model)
