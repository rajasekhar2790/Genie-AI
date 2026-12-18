#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -f .env ]]; then
  echo '.env exists; preserving existing secrets and adding only missing v0.6.0 settings.'
  python3 - <<'PY2'
from pathlib import Path
import secrets
p=Path('.env'); original=p.read_text(); keys={x.split('=',1)[0].strip() for x in original.splitlines() if '=' in x and not x.lstrip().startswith('#')}
items={'FREELLMAPI_ENCRYPTION_KEY':secrets.token_hex(32),'FREELLMAPI_IMAGE':'ghcr.io/tashfeenahmed/freellmapi:v0.16.57','GENIE_FREELLMAPI_BASE_URL':'http://freellmapi:3001/v1','GENIE_FREELLMAPI_API_KEY':'','GENIE_FREELLMAPI_MODEL':'auto','GENIE_VOICE_ENABLED':'true','GENIE_VOICE_API_URL':'http://127.0.0.1:8765','GENIE_VOICE_WAKE_WORD':'genie','GENIE_VOICE_STT_MODEL':'tiny.en','GENIE_VOICE_DOMAIN':'personal','GENIE_VOICE_ECHO_TAIL':'0.8','GENIE_VOICE_TTS_RATE':'175','GENIE_VOICE_MIC':''}
missing=[f'{k}={v}' for k,v in items.items() if k not in keys]
if missing:
    p.write_text(original + ('' if original.endswith('\n') else '\n') + '\n# Added by Genie v0.6.0 runtime integration\n' + '\n'.join(missing) + '\n')
p.chmod(0o600)
print(f'Added {len(missing)} missing Genie v0.6.0 setting(s).')
PY2
  exit 0
fi
python3 - <<'PY'
from pathlib import Path
import base64, secrets
base=Path('.env.example').read_text()
base=base.replace('REPLACE_WITH_RANDOM_SECRET',secrets.token_urlsafe(48))
base=base.replace('REPLACE_WITH_FERNET_KEY',base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())
base=base.replace('REPLACE_WITH_64_HEX_SECRET',secrets.token_hex(32))
Path('.env').write_text(base)
Path('.env').chmod(0o600)
print('Generated .env with Genie, FreeLLMAPI and optional voice defaults (chmod 600).')
PY
printf 'Next: docker compose up -d --build\nThen: docker compose exec ollama ollama pull llama3.2:3b\nGenie: http://127.0.0.1:8787\nFreeLLMAPI: http://127.0.0.1:3001\n'
