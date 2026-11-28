"""Read-only upstream commit tracking. Never downloads or executes repository code."""
import json
import re
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import os
from fastapi import HTTPException
from .db import connect

REPO_RE = re.compile(r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$')


def fetch_head(repo: str) -> str:
    match = REPO_RE.fullmatch(repo)
    if not match: raise ValueError('Repository is not an approved GitHub URL')
    owner, name = match.groups()
    url = f'https://api.github.com/repos/{owner}/{name}/commits/HEAD'
    headers={'Accept':'application/vnd.github+json','User-Agent':'genie-upstream-auditor/0.1',
             'X-GitHub-Api-Version':'2022-11-28'}
    gh_token=os.getenv('GITHUB_TOKEN','')
    if gh_token: headers['Authorization']='Bearer '+gh_token
    try:
        with urlopen(Request(url,headers=headers),timeout=12) as resp:
            data=json.loads(resp.read(300_000))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError('Unable to check GitHub upstream') from exc
    sha=data.get('sha','')
    if not re.fullmatch('[0-9a-f]{40}',sha): raise ValueError('GitHub returned invalid commit hash')
    return sha


def check_all():
    with connect() as db:
        items=[dict(row) for row in db.execute('SELECT * FROM upstreams ORDER BY id')]
    results=[]
    for item in items:
        try:
            head=fetch_head(item['repo'])
            with connect() as db:
                db.execute('UPDATE upstreams SET seen_sha=?, last_checked=? WHERE id=?',
                           (head,time.time(),item['id']))
            baseline=item['accepted_sha']
            state='baseline_needed' if not baseline else ('current' if baseline == head else 'update_available')
            results.append({'id':item['id'],'state':state,'upstream_sha':head,'accepted_sha':baseline})
        except Exception as exc:
            results.append({'id':item['id'],'state':'error','error':type(exc).__name__})
    return results


def list_upstreams():
    with connect() as db:
        return [dict(r) for r in db.execute('SELECT * FROM upstreams ORDER BY id')]


def discover_owner(owner: str = 'nateherkai'):
    """Find currently listed public repositories. Discovery is read-only; no import/install."""
    if owner != 'nateherkai':
        raise ValueError('Owner not on approved watchlist')
    headers={'Accept':'application/vnd.github+json','User-Agent':'genie-owner-discovery/0.3',
             'X-GitHub-Api-Version':'2022-11-28'}
    token=os.getenv('GITHUB_TOKEN','')
    if token: headers['Authorization']='Bearer '+token
    with connect() as db:
        tracked={r['repo'].lower().removesuffix('.git') for r in db.execute('SELECT repo FROM upstreams')}
    observed=[]
    for page in range(1,4):
        url=f'https://api.github.com/users/{owner}/repos?per_page=100&page={page}&type=public'
        try:
            with urlopen(Request(url,headers=headers),timeout=12) as resp:
                data=json.loads(resp.read(1_000_000))
        except (HTTPError,URLError,TimeoutError) as exc:
            raise RuntimeError('GitHub owner discovery unavailable') from exc
        if not isinstance(data,list): raise ValueError('Invalid GitHub owner listing')
        for item in data:
            url=item.get('html_url','')
            if not REPO_RE.fullmatch(url) or not url.lower().startswith('https://github.com/nateherkai/'):
                continue
            observed.append({'repo':url,'name':item.get('name',''),'fork':bool(item.get('fork')),
                             'status':'tracked' if url.lower() in tracked else 'review_candidate'})
        if len(data)<100: break
    return {'owner':owner,'observed_count':len(observed),
            'new_candidates':[x for x in observed if x['status']=='review_candidate'],
            'repositories':observed,
            'policy':'Review candidates only; never install automatically.'}
