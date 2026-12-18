"""Curated provenance/source families for Genie-native skill integrations."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import json, re
from fastapi import HTTPException
from .config import ROOT

REGISTRY=ROOT/'manifest'/'capabilities.json'

@lru_cache(maxsize=1)
def all_capabilities() -> tuple[dict,...]:
    raw=json.loads(REGISTRY.read_text(encoding='utf-8'))
    items=raw['repositories']; ids=set()
    for x in items:
        if not re.fullmatch(r'ext-[a-z0-9-]{3,120}',x['id']) or x['id'] in ids:
            raise RuntimeError('Invalid/duplicate capability id')
        if not x['repo'].startswith('https://github.com/'):
            raise RuntimeError('Unexpected source URL')
        ids.add(x['id'])
    return tuple(items)

def list_capabilities(owner=None,category=None,query='',risk=None):
    term=query.strip().casefold()
    if len(term)>120: raise HTTPException(422,'Search query too long')
    owners={x['owner'] for x in all_capabilities()}
    if owner is not None and owner not in owners: raise HTTPException(422,'Unsupported owner')
    return [x for x in all_capabilities()
            if (owner is None or x['owner']==owner)
            and (category is None or x['category']==category)
            and (risk is None or x['risk']==risk)
            and (not term or any(term in str(x.get(k,'')).casefold() for k in ('name','owner','category','notes')))]

def get_capability(capability_id):
    for x in all_capabilities():
        if x['id']==capability_id:return x
    raise HTTPException(404,'Capability not registered')

def build_plan(capability_id,objective):
    x=get_capability(capability_id); objective=objective.strip()
    if not objective or len(objective)>1000: raise HTTPException(422,'Objective must be 1–1000 characters')
    return {'capability_id':x['id'],'objective':objective,'repository':x['repo'],'policy':x['execution_policy'],
            'runtime_installed':True,'can_execute':True,'adapter':x['adapter'],
            'review_steps':['Select the matching installed Genie skill','Confirm external side effects/credentials needed by the task','Run with least privilege and preserve evidence','Validate output before any deployment or external write'],
            'notice':'The Genie-native adapter is installed. Separate upstream applications/runtimes may still be required for actions such as rendering, browser control or external services.'}
