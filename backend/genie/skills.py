"""Original first-party skill specifications. External instructions are never system prompts."""
from dataclasses import dataclass
import re
from . import capabilities

@dataclass(frozen=True)
class Skill:
    id: str
    domain: str
    description: str
    triggers: tuple[str, ...]
    guidance: str
    ready: bool = True

SKILLS = (
    Skill('incident-triage', 'devops', 'Read-only Spark/Kubernetes diagnostic reasoning',
          ('spark', 'kubernetes', 'k8s', 'incident', 'pod', 'datadog', 'kafka'),
          'For incidents, distinguish facts from hypotheses; request logs, traces, metrics. Never claim to have restarted a job.'),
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
          'Review upstream diffs, licenses, tests, and security before accepting changes. Never silently install code.'),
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
          'Use Genie original 2D knowledge graph. AIS-OS 3D renderer is not installed.'),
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


def catalog():
    """First-party native skills, plus 80 safe instruction-only upstream capability guides."""
    builtins = [{**{k:getattr(x,k) for k in ('id','domain','description','ready')},
                 'origin':'genie','runtime_installed':True,'execution':'guidance_only'} for x in SKILLS]
    external = [{ 'id':entry['id'], 'domain':'both',
        'description':f"{entry['name']} ({entry['category']}); external source is not installed",
        'ready':True,'origin':entry['owner'], 'runtime_installed':False,
        'execution':entry['execution_policy']} for entry in capabilities.all_capabilities()]
    return builtins + external


def choose(text: str, domain: str) -> list[Skill]:
    lower = text.lower()
    matching = [x for x in SKILLS if x.domain in ('both',domain) and any(t in lower for t in x.triggers)]
    # An explicit /capability <id> or @capability <id> invokes a safe, native guide.
    # The remote repository's own instructions are never loaded into Genie prompts.
    ids = re.findall(r'(?:^|\s)(?:/capability|@capability)\s+(ext-[a-z0-9_-]{3,110})(?=\s|$)',lower)
    if ids:
        entry=capabilities.get_capability(ids[0])
        selected=Skill(entry['id'],'both',f"External capability guide for {entry['name']}",
                       (),capabilities.guidance(entry),True)
        return [selected] + matching[:2]
    return matching[:3]


def infer_domain(text: str) -> str:
    lower = text.lower()
    if any(t in lower for t in ('spark', 'kubernetes', 'k8s', 'gitlab', 'datadog', 'devops', 'ci/cd', 'pod failure', 'deployment')):
        return 'devops'
    return 'personal'
