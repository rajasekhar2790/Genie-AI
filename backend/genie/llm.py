"""Model adapters for Ollama, generic OpenAI-compatible APIs, and FreeLLMAPI."""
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


def status() -> dict:
    provider = os.getenv('GENIE_LLM_PROVIDER', 'ollama')
    return {
        'selected_provider': provider,
        'ollama': {
            'base_url': os.getenv('OLLAMA_URL', 'http://ollama:11434'),
            'model': os.getenv('GENIE_MODEL', 'llama3.2:3b'),
            'configured': True,
        },
        'freellmapi': {
            'base_url': os.getenv('GENIE_FREELLMAPI_BASE_URL', 'http://freellmapi:3001/v1'),
            'model': os.getenv('GENIE_FREELLMAPI_MODEL', 'auto'),
            'api_key_configured': bool(os.getenv('GENIE_FREELLMAPI_API_KEY', '')),
            'release': 'v0.16.57',
        },
        'openai_compatible': {
            'base_url': os.getenv('GENIE_LLM_BASE_URL', ''),
            'api_key_configured': bool(os.getenv('GENIE_LLM_API_KEY', '')),
        },
    }


def probe_freellmapi(timeout: float = 2.5) -> dict:
    base = os.getenv('GENIE_FREELLMAPI_BASE_URL', 'http://freellmapi:3001/v1').rstrip('/')
    origin = base[:-3] if base.endswith('/v1') else base
    req = Request(origin + '/api/ping', method='GET')
    try:
        with urlopen(req, timeout=timeout) as response:
            return {'reachable': 200 <= int(getattr(response, 'status', 200)) < 300, 'base_url': base}
    except (URLError, TimeoutError, HTTPError, OSError):
        return {'reachable': False, 'base_url': base}


def _openai_request(base: str, key: str, model: str, messages: list[dict]) -> tuple[str, dict, str]:
    if not base:
        raise HTTPException(503, 'Configure the model provider base URL')
    url = base.rstrip('/') + '/chat/completions'
    payload = {'model': model, 'messages': messages, 'stream': False, 'temperature': 0.3}
    headers = {'Content-Type': 'application/json'}
    if key:
        headers['Authorization'] = 'Bearer ' + key
    req = Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    with urlopen(req, timeout=90) as response:
        result = json.loads(response.read(3_000_000))
    choices = result.get('choices') or []
    answer = (choices[0].get('message') or {}).get('content') if choices else None
    if not isinstance(answer, str):
        raise HTTPException(502, 'Model returned an invalid response')
    raw = result.get('usage') if isinstance(result.get('usage'), dict) else {}
    served_model = result.get('model') if isinstance(result.get('model'), str) else model
    return answer, raw, served_model


def generate(messages: list[dict]) -> str:
    provider = os.getenv('GENIE_LLM_PROVIDER', 'ollama')
    started = time.perf_counter()
    try:
        if provider == 'ollama':
            model = os.getenv('GENIE_MODEL', 'llama3.2:3b')
            base = os.getenv('OLLAMA_URL', 'http://ollama:11434').rstrip('/')
            url = base + '/api/chat'
            payload = {'model': model, 'messages': messages, 'stream': False, 'options': {'temperature': 0.3}}
            req = Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
            with urlopen(req, timeout=90) as response:
                result = json.loads(response.read(3_000_000))
            answer = (result.get('message') or {}).get('content')
            if not isinstance(answer, str):
                raise HTTPException(502, 'Model returned an invalid response')
            raw = {'prompt_tokens': result.get('prompt_eval_count'), 'completion_tokens': result.get('eval_count')}
            served_model = model
        elif provider == 'freellmapi':
            model = os.getenv('GENIE_FREELLMAPI_MODEL', 'auto')
            key = os.getenv('GENIE_FREELLMAPI_API_KEY', '')
            if not key:
                raise HTTPException(503, 'FreeLLMAPI is running but Genie is not authorized. Configure GENIE_FREELLMAPI_API_KEY.')
            answer, raw, served_model = _openai_request(
                os.getenv('GENIE_FREELLMAPI_BASE_URL', 'http://freellmapi:3001/v1'), key, model, messages
            )
        elif provider == 'openai_compatible':
            model = os.getenv('GENIE_MODEL', 'llama3.2:3b')
            answer, raw, served_model = _openai_request(
                os.getenv('GENIE_LLM_BASE_URL', ''), os.getenv('GENIE_LLM_API_KEY', ''), model, messages
            )
        else:
            raise HTTPException(503, 'Unsupported GENIE_LLM_PROVIDER')
    except HTTPException:
        raise
    except (URLError, TimeoutError, HTTPError, OSError) as exc:
        label = 'FreeLLMAPI' if provider == 'freellmapi' else ('Ollama' if provider == 'ollama' else 'AI provider')
        raise HTTPException(503, f'{label} is unavailable or returned an upstream error.') from exc

    raw = raw if isinstance(raw, dict) else {}
    usage = {k: raw.get(k) for k in ('prompt_tokens', 'completion_tokens') if type(raw.get(k)) is int}
    if usage:
        usage['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
    return ModelReply(answer, usage, provider, served_model)
