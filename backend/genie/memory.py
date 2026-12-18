"""Genie persistent learning and cross-session retrieval.

This is a native implementation inspired by the problem solved by Napkin and
Claude-Mem. It reuses Genie's existing SQLite store rather than starting a
second worker, database, analytics service, or third-party telemetry channel.
"""
from __future__ import annotations
import re, time, uuid
from fastapi import HTTPException
from .db import connect, audit

STOP=frozenset({'this','that','with','from','have','your','about','what','when','where','which','please','would','could','should','into','then','than','genie'})

def _domain(domain):
    if domain not in ('personal','devops'): raise HTTPException(422,'Invalid memory domain')

def _tokens(text):
    return {x for x in re.findall(r'[a-zA-Z0-9_.-]{4,}',text.lower()) if x not in STOP}

def add_lesson(domain: str, title: str, rule: str, source: str='user'):
    _domain(domain); title=title.strip(); rule=rule.strip(); source=source.strip() or 'user'
    if not title or len(title)>160 or not rule or len(rule)>3000 or len(source)>40:
        raise HTTPException(422,'Invalid lesson')
    now=time.time(); ident=str(uuid.uuid4())
    with connect() as db:
        db.execute('INSERT INTO memory_lessons (id,domain,title,rule,source,created_at,updated_at) VALUES (?,?,?,?,?,?,?)',
                   (ident,domain,title,rule,source,now,now))
    audit('memory_lesson_added',domain,f'id={ident};source={source}')
    return {'id':ident,'domain':domain,'title':title,'rule':rule,'source':source,'created_at':now,'updated_at':now}

def list_lessons(domain: str):
    _domain(domain)
    with connect() as db:
        return [dict(x) for x in db.execute('SELECT * FROM memory_lessons WHERE domain=? ORDER BY updated_at DESC LIMIT 200',(domain,))]

def delete_lesson(domain: str, lesson_id: str):
    _domain(domain)
    with connect() as db:
        found=db.execute('SELECT 1 FROM memory_lessons WHERE id=? AND domain=?',(lesson_id,domain)).fetchone()
        if not found: raise HTTPException(404,'Lesson not found')
        db.execute('DELETE FROM memory_lessons WHERE id=? AND domain=?',(lesson_id,domain))
    audit('memory_lesson_deleted',domain,f'id={lesson_id}')
    return {'deleted':True,'id':lesson_id}

def search_lessons(domain: str, query: str, limit: int=4):
    _domain(domain); terms=_tokens(query)
    if not terms:return []
    rows=list_lessons(domain); scored=[]
    for row in rows:
        title=row['title'].lower(); rule=row['rule'].lower()
        score=sum(4 for t in terms if t in title)+sum(1 for t in terms if t in rule)
        if score:scored.append((score,row))
    scored.sort(key=lambda x:(x[0],x[1]['updated_at']),reverse=True)
    return [x for _,x in scored[:max(0,min(limit,8))]]

def search_history(domain: str, query: str, current_conversation_id: str|None=None, limit: int=4):
    """Lexically retrieve prior same-domain messages without adding a second memory service."""
    _domain(domain); terms=_tokens(query)
    if not terms:return []
    with connect() as db:
        rows=[dict(x) for x in db.execute('''SELECT m.id,m.conversation_id,m.role,m.body,m.created_at
            FROM messages m WHERE m.domain=? ORDER BY m.created_at DESC LIMIT 600''',(domain,))]
    scored=[]
    for row in rows:
        if current_conversation_id and row['conversation_id']==current_conversation_id: continue
        body=row['body'].lower()
        score=sum(1 for t in terms if t in body)
        if score:
            clean=' '.join(row['body'].split())[:700]
            scored.append((score,row['created_at'],{**row,'body':clean}))
    scored.sort(key=lambda x:(x[0],x[1]),reverse=True)
    return [x for _,__,x in scored[:max(0,min(limit,8))]]

def context(domain: str, query: str, current_conversation_id: str|None=None):
    lessons=search_lessons(domain,query,4)
    history=search_history(domain,query,current_conversation_id,4)
    return {'lessons':lessons,'history':history}
