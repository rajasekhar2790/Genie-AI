#!/usr/bin/env python3
"""Standard-library source hygiene and inventory check; NOT a CVE/dependency scanner."""
from __future__ import annotations
import json
import re
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ['backend/genie','frontend/src','desktop_voice','scripts','.github/workflows','manifest','skills/installed']
FILES = [ROOT/'compose.yaml', ROOT/'.env.example']
MAX_BYTES = 1_500_000
# Look for recognizable actual secret formats, not the word 'token'.
SENSITIVE = {
  'private_key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
  'github_token': re.compile(r'\b(?:ghp_|gho_|ghu_|ghs_|ghr_|github_pat_)[a-zA-Z0-9_]{20,}\b'),
  'aws_access_key': re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
  'google_api_key': re.compile(r'\bAIza[A-Za-z0-9_-]{30,}\b'),
  'stripe_secret_key': re.compile(r'\bsk_(?:live|test)_[A-Za-z0-9]{16,}\b'),
}
DISALLOWED = {
 'shell_pipeline': re.compile(r'curl\b[^\n]{0,150}\|\s*(?:sh|bash)\b'),
 'privileged_compose': re.compile(r'^\s*privileged\s*:\s*true\s*$',re.M),
 'inline_python_eval': re.compile(r'(?<![a-zA-Z0-9_])(?:eval|exec)\s*\('),
 'shell_true': re.compile(r'\bshell\s*=\s*True\b'),
}

def scan():
    findings=[]; checked=0
    targets=list(FILES)
    for folder in FOLDERS:
        targets.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in {'.py','.js','.ts','.tsx','.json','.yaml','.yml','.sh','.ps1','.md'})
    for path in targets:
        if path.stat().st_size>MAX_BYTES:
            findings.append({'severity':'manual_review','file':str(path.relative_to(ROOT)),'reason':'Too large for static check'})
            continue
        value=path.read_text('utf-8',errors='replace');checked+=1
        for label,pattern in SENSITIVE.items():
            if pattern.search(value): findings.append({'severity':'high','file':str(path.relative_to(ROOT)),'reason':label})
        # Only check actual operational sources to avoid matching our own scanner patterns.
        if path.name!='security_check.py':
            for label,pattern in DISALLOWED.items():
                if pattern.search(value):findings.append({'severity':'manual_review','file':str(path.relative_to(ROOT)),'reason':label})
    capabilities=json.loads((ROOT/'manifest/capabilities.json').read_text())['repositories']
    upstream=json.loads((ROOT/'manifest/upstreams.json').read_text())['repositories']
    installed=json.loads((ROOT/'manifest/installed_skills.json').read_text())['skills']
    installed_ids={x['id'] for x in installed}
    if len({x['repo'].lower() for x in upstream})!=len(upstream):
        findings.append({'severity':'high','file':'manifest/upstreams.json','reason':'Duplicate upstream URLs'})
    if len(installed_ids)!=len(installed):
        findings.append({'severity':'high','file':'manifest/installed_skills.json','reason':'Duplicate installed skill IDs'})
    missing=[sid for sid in installed_ids if not (ROOT/'skills/installed'/sid/'SKILL.md').exists()]
    if missing:
        findings.append({'severity':'high','file':'skills/installed','reason':'Missing generated skill adapters: '+','.join(sorted(missing)[:10])})
    if any(not x.get('runtime_installed') for x in capabilities):
        findings.append({'severity':'high','file':'manifest/capabilities.json','reason':'Curated native adapter marked not installed'})
    if any('ahmed-alnassif' in x['repo'] for x in capabilities):
        findings.append({'severity':'high','file':'manifest/capabilities.json','reason':'Pruned Android repository returned to active registry'})
    return {'date':date.today().isoformat(),'scope':'local Genie first-party sources and registry metadata',
     'source_files_scanned':checked,'catalog_entries':len(capabilities),'upstreams':len(upstream),
     'installed_skill_adapters':len(installed),'capability_sources':len(capabilities),
     'runtime_installed':sum(bool(x['runtime_installed']) for x in capabilities),
     'findings':findings,
     'not_verified':['Standalone upstream application source was not bulk-vendored or executed',
       'Python/npm/container dependencies are not a full CVE scan in this offline environment',
       'Docker deployment, React production build, Remotion rendering and live OAuth are not verified here',
       'Transitive license obligations and external binaries/models require independent review'],
     'pass':not any(x['severity'] in ('high','manual_review') for x in findings)}

if __name__=='__main__':
    report=scan()
    out=ROOT/'reports/security-summary.json';out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(f"First-party hygiene scan: {report['source_files_scanned']} files, {len(report['findings'])} findings; report: {out.relative_to(ROOT)}")
    raise SystemExit(0 if report['pass'] else 1)
