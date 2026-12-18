#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then
  echo "Missing .env. Run ./scripts/setup.sh first." >&2
  exit 2
fi
printf 'Open http://127.0.0.1:3001, add provider keys, then copy the unified FreeLLMAPI API key.\n'
python3 - <<'PY'
from pathlib import Path
from getpass import getpass
p=Path('.env')
key=getpass('Unified FreeLLMAPI API key: ').strip()
if not key:
    raise SystemExit('Key cannot be empty.')
model=input('FreeLLMAPI model/profile [auto]: ').strip() or 'auto'
updates={'GENIE_FREELLMAPI_API_KEY':key,'GENIE_FREELLMAPI_MODEL':model,'GENIE_LLM_PROVIDER':'freellmapi'}
lines=p.read_text().splitlines(); out=[]; seen=set()
for line in lines:
    if '=' in line and not line.lstrip().startswith('#'):
        k=line.split('=',1)[0].strip()
        if k in updates:
            out.append(k+'='+updates[k]); seen.add(k); continue
    out.append(line)
for k,v in updates.items():
    if k not in seen: out.append(k+'='+v)
p.write_text('\n'.join(out)+'\n'); p.chmod(0o600)
PY
if command -v docker >/dev/null 2>&1; then
  docker compose up -d --force-recreate api
fi
echo 'Genie is now configured to use FreeLLMAPI. The unified key is stored only in local .env.'
