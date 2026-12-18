"""Curated, first-party skill guidance derived from repository categories.

No remote README, executable, instruction bundle or project source is loaded here.
All third-party executables are absent. An entry grants no operating-system privilege.
"""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import json
import re
from fastapi import HTTPException

REGISTRY = Path(__file__).resolve().parents[2] / 'manifest' / 'capabilities.json'
OWNER_ALLOWLIST = frozenset({'ahmed-alnassif', 'nateherkai'})

CATEGORY_GUIDANCE = {
    'knowledge_agent': 'Use local consent-based notes, relationships, dated audits and explicit source citations. Never assume a live connection.',
    'agent_development': 'Produce reviewable task plans, clear ownership and locking. Require approval for tools that edit resources.',
    'observability': 'Use provider-reported usage data; separate observed token counts from estimates and never invent charges.',
    'productivity': 'Propose scheduling or writing workflows, respecting private inputs and requiring consent before sending or booking.',
    'ui_design': 'Review accessible mobile-first UI with a reduced-motion option, semantic controls and verified content.',
    'media': 'Plan original media workflows; check asset rights and avoid importing third-party footage or copyrighted templates.',
    'sample_application': 'Explain architecture and produce an integration assessment. Do not deploy demos as production services.',
    'android_system': 'Android-only capability. Explain device prerequisites; never elevate to root, sideload binaries or bypass platform security.',
    'security_testing': 'Only discuss defensive, scoped, authorized testing. Do not execute scans or access third-party networks.',
    'web_development': 'Review approved web development patterns; no unrestricted crawling, scraping or site cloning.',
    'miscellaneous': 'Summarize possible relevance and boundaries; no external execution.',
}

@lru_cache(maxsize=1)
def all_capabilities() -> tuple[dict, ...]:
    content = json.loads(REGISTRY.read_text(encoding='utf8'))
    entries = content['repositories']
    ids = set()
    for entry in entries:
        if not re.fullmatch(r'ext-[a-z0-9_-]{3,110}', entry['id']) or entry['id'] in ids:
            raise RuntimeError('Invalid capability ID or duplicate')
        if entry['owner'] not in OWNER_ALLOWLIST:
            raise RuntimeError('Unexpected capability owner')
        if entry['repo'] != f"https://github.com/{entry['owner']}/{entry['name']}":
            raise RuntimeError('Unexpected repository URL')
        if entry['category'] not in CATEGORY_GUIDANCE:
            raise RuntimeError('Unexpected category')
        ids.add(entry['id'])
    return tuple(entries)


def list_capabilities(owner: str | None = None, category: str | None = None,
                      query: str = '', risk: str | None = None) -> list[dict]:
    if owner is not None and owner not in OWNER_ALLOWLIST:
        raise HTTPException(422, 'Unsupported owner')
    term = query.strip().casefold()
    if len(term) > 120:
        raise HTTPException(422, 'Search query too long')
    return [entry for entry in all_capabilities()
            if (owner is None or owner == entry['owner'])
            and (category is None or category == entry['category'])
            and (risk is None or risk == entry['risk'])
            and (not term or any(term in str(entry[k]).casefold() for k in ('name', 'owner', 'category', 'notes')))]


def get_capability(capability_id: str) -> dict:
    for entry in all_capabilities():
        if entry['id'] == capability_id:
            return entry
    raise HTTPException(404, 'Capability not registered')


def guidance(entry: dict) -> str:
    """Original Genie instructions, never untrusted upstream README content."""
    core = CATEGORY_GUIDANCE[entry['category']]
    if entry['execution_policy'] == 'blocked_privileged':
        return f'{core} This project is registered as NON-EXECUTABLE. Provide a safety/compatibility assessment only; never run or install code.'
    if entry['execution_policy'] == 'external_runtime_required':
        return f'{core} External device or application required. Genie has NOT installed it; give a prerequisite checklist only.'
    return f'{core} Genie guidance is available. Upstream application code is NOT installed; do not claim execution.'


def build_plan(capability_id: str, objective: str) -> dict:
    """Non-executing integration/workflow plan; safe even for high-risk projects."""
    entry = get_capability(capability_id)
    objective = objective.strip()
    if not objective or len(objective) > 1000:
        raise HTTPException(422, 'Objective must be 1–1000 characters')
    policy = entry['execution_policy']
    checklist = [
        'Confirm this capability is appropriate for the requested task and platform',
        'Verify the exact upstream commit SHA, its license and all transitive dependency licenses',
        'Perform security, secrets and dependency scanning on a pinned, isolated source snapshot',
        'Define the minimum permissions and test with synthetic data',
        'Require human review and approval before any external action or deployment',
    ]
    if policy in ('blocked_privileged','external_runtime_required'):
        checklist.insert(0, 'NO EXECUTION: external or privileged runtime is not connected or authorized')
    return {'capability_id':entry['id'], 'objective':objective, 'repository':entry['repo'],
            'policy':policy, 'runtime_installed':False, 'can_execute':False,
            'guidance':guidance(entry), 'review_steps':checklist,
            'notice':'This is a static review plan only. It does not install, connect, invoke or approve the upstream software.'}
