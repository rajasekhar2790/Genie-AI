"""Optional, read-only, individually approved Google connectors (Gmail/Calendar).

This module intentionally does not support sending mail, deleting mail, or changing events.
Credentials are encrypted at rest with an operator-supplied Fernet key.
"""
import base64
import hashlib
import json
import os
import secrets
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException
from .config import public_base_url
from .db import connect, audit

SCOPES = {
    'gmail': 'https://www.googleapis.com/auth/gmail.readonly',
    'calendar': 'https://www.googleapis.com/auth/calendar.readonly',
}


def _cipher():
    key = os.getenv('GENIE_TOKEN_ENCRYPTION_KEY', '')
    if not key:
        raise HTTPException(503, 'Set GENIE_TOKEN_ENCRYPTION_KEY before connecting Google')
    try:
        return Fernet(key.encode())
    except (ValueError, TypeError) as exc:
        raise HTTPException(503, 'Invalid Fernet encryption key') from exc


def configured():
    return bool(os.getenv('GOOGLE_CLIENT_ID') and os.getenv('GOOGLE_CLIENT_SECRET') and os.getenv('GENIE_TOKEN_ENCRYPTION_KEY'))


def status():
    with connect() as db:
        rows = db.execute('SELECT service, scope FROM oauth_tokens').fetchall()
    services = {row['service'] for row in rows}
    return {'configured': configured(), 'gmail': 'connected_read_only' if 'gmail' in services else 'disconnected',
            'calendar': 'connected_read_only' if 'calendar' in services else 'disconnected'}


def start(service: str):
    if service not in SCOPES: raise HTTPException(400, 'Unsupported service')
    if not configured(): raise HTTPException(503, 'Google OAuth client not configured')
    state = secrets.token_urlsafe(36)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    with connect() as db:
        db.execute('DELETE FROM oauth_states WHERE expires_at<?', (time.time(),))
        db.execute('INSERT INTO oauth_states VALUES (?,?,?,?)', (state,service,verifier,time.time()+600))
    auth_query = {
        'client_id': os.environ['GOOGLE_CLIENT_ID'],
        'redirect_uri': public_base_url() + '/api/google/callback',
        'response_type': 'code',
        'scope': SCOPES[service],
        'state': state,
        'access_type': 'offline',
        'prompt': 'consent',
        'code_challenge': challenge,
        'code_challenge_method': 'S256',
    }
    return {'url': 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode(auth_query),
            'service': service, 'scope': SCOPES[service]}


def _request_json(url: str, params: dict | None = None, bearer: str | None = None):
    if params is not None:
        encoded = urlencode(params).encode()
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    else:
        encoded = None
        headers = {}
    if bearer: headers['Authorization'] = 'Bearer ' + bearer
    try:
        with urlopen(Request(url, data=encoded, headers=headers), timeout=15) as resp:
            return json.loads(resp.read(1_000_000))
    except (URLError, TimeoutError, HTTPError, ValueError) as exc:
        raise HTTPException(502, 'Google API request failed') from exc


def finish(state: str, code: str):
    if not configured(): raise HTTPException(503,'Google OAuth not configured')
    with connect() as db:
        row = db.execute('SELECT * FROM oauth_states WHERE state=?',(state,)).fetchone()
        db.execute('DELETE FROM oauth_states WHERE state=?',(state,))
        if not row or row['expires_at'] < time.time():
            raise HTTPException(400, 'Invalid or expired OAuth state')
        service, verifier = row['service'], row['verifier']
    result = _request_json('https://oauth2.googleapis.com/token', {
        'code': code,
        'client_id': os.environ['GOOGLE_CLIENT_ID'],
        'client_secret': os.environ['GOOGLE_CLIENT_SECRET'],
        'redirect_uri': public_base_url() + '/api/google/callback',
        'grant_type': 'authorization_code',
        'code_verifier': verifier,
    })
    if 'access_token' not in result:
        raise HTTPException(502,'Google did not return a usable token')
    granted = set(result.get('scope','').split())
    if SCOPES[service] not in granted:
        raise HTTPException(403,'Required read-only scope not granted')
    result['expires_at'] = time.time() + int(result.get('expires_in', 3600))
    cipher = _cipher()
    with connect() as db:
        db.execute('INSERT OR REPLACE INTO oauth_tokens VALUES (?,?,?,?)',
                   (service,cipher.encrypt(json.dumps(result).encode()).decode(),SCOPES[service],time.time()))
    audit('google_oauth_connected', 'personal', service)
    return service


def disconnect(service: str):
    if service not in SCOPES: raise HTTPException(400, 'Unsupported service')
    with connect() as db:
        db.execute('DELETE FROM oauth_tokens WHERE service=?',(service,))
    audit('google_oauth_disconnected','personal',service)
    return {'service':service, 'connected':False, 'note':'Local token deleted; revoke access at Google for full revocation.'}


def _token(service: str):
    with connect() as db:
        row = db.execute('SELECT encrypted FROM oauth_tokens WHERE service=?',(service,)).fetchone()
    if not row: raise HTTPException(409, f'{service} is not connected')
    try:
        payload = json.loads(_cipher().decrypt(row['encrypted'].encode()))
    except (InvalidToken, ValueError) as exc:
        raise HTTPException(503,'Stored token cannot be decrypted') from exc
    if payload['expires_at'] > time.time()+60:
        return payload['access_token']
    if not payload.get('refresh_token'):
        raise HTTPException(409,'Google session expired; reconnect')
    refreshed = _request_json('https://oauth2.googleapis.com/token',{
        'client_id':os.environ['GOOGLE_CLIENT_ID'], 'client_secret':os.environ['GOOGLE_CLIENT_SECRET'],
        'refresh_token':payload['refresh_token'], 'grant_type':'refresh_token',
    })
    payload['access_token']=refreshed['access_token']
    payload['expires_at']=time.time()+int(refreshed.get('expires_in',3600))
    with connect() as db:
        db.execute('UPDATE oauth_tokens SET encrypted=?, updated_at=? WHERE service=?',
                   (_cipher().encrypt(json.dumps(payload).encode()).decode(), time.time(),service))
    return payload['access_token']


def gmail_recent():
    tok = _token('gmail')
    data = _request_json('https://gmail.googleapis.com/gmail/v1/users/me/messages?maxResults=10', bearer=tok)
    result=[]
    for m in data.get('messages',[])[:10]:
        details=_request_json('https://gmail.googleapis.com/gmail/v1/users/me/messages/'+m['id']+'?format=metadata&metadataHeaders=From&metadataHeaders=Subject',bearer=tok)
        headers={h['name'].lower():h['value'] for h in (details.get('payload') or {}).get('headers',[])}
        result.append({'id':m['id'],'from':headers.get('from',''), 'subject':headers.get('subject',''),
                       'snippet':details.get('snippet','')[:500]})
    audit('gmail_read','personal',f'{len(result)} metadata messages')
    return {'read_only':True,'messages':result}


def calendar_upcoming():
    tok=_token('calendar')
    now=datetime.now(timezone.utc)
    query=urlencode({'maxResults':20,'singleEvents':'true','orderBy':'startTime',
        'timeMin':now.isoformat(),'timeMax':(now+timedelta(days=7)).isoformat()})
    data=_request_json('https://www.googleapis.com/calendar/v3/calendars/primary/events?'+query,bearer=tok)
    result=[{'id':e.get('id'),'summary':e.get('summary',''),
             'start':(e.get('start') or {}).get('dateTime') or (e.get('start') or {}).get('date'),
             'end':(e.get('end') or {}).get('dateTime') or (e.get('end') or {}).get('date')}
            for e in data.get('items',[])[:20]]
    audit('calendar_read','personal',f'{len(result)} events')
    return {'read_only':True,'events':result}
