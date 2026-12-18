"""Genie runtime skill router.

Genie 0.5.0 loads curated native skill adapters from manifest/installed_skills.json.
Third-party repositories are provenance, not privileged instructions. The text that enters
Genie's system prompt is owned by this project and is reviewed alongside the application.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import json
import re
from .config import ROOT

@dataclass(frozen=True)
class Skill:
    id: str
    domain: str
    description: str
    triggers: tuple[str, ...]
    guidance: str
    ready: bool = True
    origin: str = 'genie'
    source_repo: str | None = None
    runtime: str = 'native_prompt'

BUILTIN_SKILLS = (
    Skill('incident-triage', 'devops', 'Read-only Spark/Kubernetes diagnostic reasoning',
          ('spark', 'kubernetes', 'k8s', 'incident', 'pod', 'datadog', 'kafka'),
          'For incidents, distinguish facts from hypotheses; request logs, traces and metrics. Never claim to have restarted a job.'),
    Skill('pipeline-designer', 'devops', 'GitLab CI and Spark pipeline planning',
          ('gitlab', 'pipeline', 'ci/cd', 'deploy', 'cassandra', 'airflow'),
          'Propose reproducible configurations with rollback, tests and approval gates. Never deploy by default.'),
    Skill('ui-review', 'devops', 'React design and accessibility reviews',
          ('react', 'frontend', 'ui', 'dashboard', 'accessibility'),
          'Review keyboard access, responsiveness, error states and realistic content before proposing animation.'),
    Skill('prompt-crafter', 'both', 'Prompt creation and evaluation',
          ('prompt', 'instructions', 'system message'),
          'Clarify task, inputs, constraints, output contract and tests. Keep externally retrieved text lower trust.'),
    Skill('personal-organizer', 'personal', 'Planning, reminders and daily productivity',
          ('plan', 'routine', 'organize', 'reminder', 'schedule'),
          'Provide practical plans. Do not claim to create a calendar event unless a connector did so.'),
    Skill('mail-calendar-brief', 'personal', 'Gmail and Calendar summaries',
          ('gmail', 'email', 'calendar', 'meeting', 'inbox'),
          'Use only authorized connector data; if not connected explain the permission needed. No deletion or sending without approval.'),
    Skill('voice-assistant', 'personal', 'Speech interaction planning',
          ('voice', 'talk', 'microphone', 'speak'),
          'Prefer local audio processing. Disclose if speech input/output is not yet enabled.'),
    Skill('upstream-auditor', 'both', 'Analyze dependency updates and licenses',
          ('skill', 'github', 'repository', 'update', 'upstream'),
          'Review upstream diffs, licenses, tests, and security before accepting changes. Never silently execute downloaded code.'),
    Skill('context-onboarding', 'both', 'Capture key context with explicit consent and editable knowledge records',
          ('onboard', 'setup profile', 'get to know me', 'background'),
          'Ask concise questions; store knowledge only via explicitly authorized actions. Do not invent facts.'),
    Skill('context-interview', 'both', 'Unpack a decision or project into testable assumptions',
          ('interview me', 'grill me', 'ask me questions', 'brainstorm'),
          'Elicit goals, constraints, tradeoffs and success metrics. Save only after user intent is clear.'),
    Skill('knowledge-linker', 'both', 'Relate projects, decisions and evidence with traceable links',
          ('link notes', 'link project', 'knowledge graph', 'connect ideas'),
          'Preserve source provenance; keep personal and DevOps contexts isolated.'),
    Skill('system-auditor', 'both', 'Evidence-oriented assistant capability evaluation',
          ('audit genie', 'audit system', 'what is working', 'capability audit'),
          'Differentiate implemented code, tested interfaces, connected services and verified live actions.'),
    Skill('continuous-improvement', 'both', 'Identify the most impactful verified next engineering task',
          ('level up', 'improve genie', 'improvement plan'),
          'Prioritize real failure evidence, security issues and missing integrations over speculative features.'),
    Skill('knowledge-explorer', 'both', 'Explore local notes and relationships without external data sharing',
          ('visualize knowledge', 'knowledge map', 'brain explorer'),
          'Use local Genie knowledge and relationships. Do not claim a visualization exists unless the UI produced it.'),
    Skill('writing-polish', 'personal', 'Revise wording for clarity and individual voice',
          ('polish writing', 'rewrite', 'edit my draft'),
          'Retain factual meaning and natural voice; never invent credentials, achievements or sources.'),
    Skill('frontend-motion-review', 'devops', 'Validate frontend motion and accessibility before implementation',
          ('scroll animation', 'motion design', 'landing page', 'scroll craft'),
          'Prioritize reduced-motion preference, keyboard access, load performance and content clarity.'),
    Skill('model-usage-review', 'devops', 'Plan measurement of AI model usage, latency, and cost',
          ('token usage', 'model costs', 'inference latency', 'model metrics'),
          'Only report observed token counts and verified billing. Never infer paid cost from message length.'),
    Skill('web-automation-plan', 'both', 'Safe browser/API automation designs',
          ('browser', 'website', 'automation', 'api'),
          'Respect authentication and website policies. Require approval for writes and external actions.'),
)

MANIFEST = ROOT / 'manifest' / 'installed_skills.json'

@lru_cache(maxsize=1)
def installed_skills() -> tuple[Skill, ...]:
    raw = json.loads(MANIFEST.read_text(encoding='utf-8'))
    result=[]; seen={x.id for x in BUILTIN_SKILLS}
    for item in raw.get('skills',[]):
        sid=item['id']
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,79}',sid):
            raise RuntimeError(f'Invalid skill id: {sid}')
        if sid in seen:
            raise RuntimeError(f'Duplicate skill id: {sid}')
        domain=item['domain']
        if domain not in ('personal','devops','both'):
            raise RuntimeError(f'Invalid skill domain: {sid}')
        seen.add(sid)
        result.append(Skill(
            sid,domain,item['description'],tuple(item.get('triggers',[])),item['guidance'],
            bool(item.get('ready',True)),item.get('origin','community'),item.get('source_repo'),
            item.get('runtime','native_prompt')
        ))
    return tuple(result)


def all_skills() -> tuple[Skill, ...]:
    return BUILTIN_SKILLS + installed_skills()


def catalog():
    return [{
        'id':x.id,'domain':x.domain,'description':x.description,'ready':x.ready,
        'origin':x.origin,'source_repo':x.source_repo,'runtime':x.runtime,
        'runtime_installed':True,'execution':'native_adapter'
    } for x in all_skills()]


def _allowed(skill: Skill, domain: str) -> bool:
    return skill.domain in ('both',domain)


def get(skill_id: str) -> Skill | None:
    return next((x for x in all_skills() if x.id==skill_id),None)


def choose(text: str, domain: str) -> list[Skill]:
    lower=text.lower()
    # Direct invocation has priority and enables deterministic testing/use from the UI.
    explicit=re.findall(r'(?:^|\s)(?:/skill|@skill)\s+([a-z0-9][a-z0-9-]{1,79})(?=\s|$)',lower)
    if explicit:
        chosen=get(explicit[0])
        if not chosen or not _allowed(chosen,domain):
            return []
        remainder=[x for x in all_skills() if x.id!=chosen.id and _allowed(x,domain)
                   and any(t.lower() in lower for t in x.triggers)]
        return [chosen]+remainder[:3]

    matches=[]
    for x in all_skills():
        if not _allowed(x,domain): continue
        hits=sum(1 for t in x.triggers if t.lower() in lower)
        if hits: matches.append((hits,x))
    matches.sort(key=lambda p:(p[0],p[1].origin!='genie'),reverse=True)
    return [x for _,x in matches[:5]]


def infer_domain(text: str) -> str:
    lower=text.lower()
    if any(t in lower for t in ('spark','kubernetes','k8s','gitlab','datadog','devops','ci/cd','pod failure','deployment','code','repo','react','api','backend','frontend','docker')):
        return 'devops'
    return 'personal'
