#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -f .env ]]; then
  echo '.env exists; preserving existing secrets.'
  exit 0
fi
python3 - <<'PY'
from pathlib import Path
import base64, secrets
base=Path('.env.example').read_text()
base=base.replace('REPLACE_WITH_RANDOM_SECRET',secrets.token_urlsafe(48))
base=base.replace('REPLACE_WITH_FERNET_KEY',base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())
Path('.env').write_text(base)
Path('.env').chmod(0o600)
print('Generated .env with new API and encryption secrets (chmod 600).')
PY
printf 'Next: docker compose up -d --build\nThen: docker compose exec ollama ollama pull llama3.2:3b\nOpen: http://127.0.0.1:8787\n'
