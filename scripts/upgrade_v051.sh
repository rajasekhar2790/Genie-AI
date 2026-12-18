#!/usr/bin/env bash
set -euo pipefail

SOURCE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-}"
if [[ -z "$TARGET" ]]; then
  echo "Usage: $0 /path/to/existing/Genie-AI" >&2
  exit 2
fi
TARGET="$(cd "$TARGET" 2>/dev/null && pwd || true)"
if [[ -z "$TARGET" || ! -d "$TARGET" || ! -f "$TARGET/compose.yaml" || ! -f "$TARGET/.env" ]]; then
  echo "Refusing upgrade: target must be an existing Genie installation with compose.yaml and .env." >&2
  exit 2
fi
if [[ "$SOURCE_ROOT" == "$TARGET" ]]; then
  echo "Extract v0.5.1 beside the existing installation, then point this script at the existing Genie directory." >&2
  exit 2
fi

stamp="$(date +%Y%m%d-%H%M%S)"
backup_dir="$TARGET/.upgrade-backups/v0.5.1-$stamp"
mkdir -p "$backup_dir"
cp -p "$TARGET/.env" "$backup_dir/.env"
chmod 600 "$backup_dir/.env" 2>/dev/null || true

echo "[1/7] Backed up existing .env without changing any Genie secret."

if command -v docker >/dev/null 2>&1; then
  if docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" ps --status running api >/dev/null 2>&1; then
    db_backup="/data/genie.sqlite3.pre-v0.5.1-$stamp"
    if docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" exec -T api \
      python -c "import sqlite3; s=sqlite3.connect('/data/genie.sqlite3'); d=sqlite3.connect('$db_backup'); s.backup(d); d.close(); s.close()" >/dev/null 2>&1; then
      echo "[2/7] Created SQLite backup inside the existing genie_data volume: $db_backup"
    else
      echo "[2/7] WARNING: optional SQLite backup failed; the existing volume is still untouched." >&2
    fi
  else
    echo "[2/7] Existing API is not running; skipped optional live SQLite backup."
  fi
else
  echo "[2/7] Docker unavailable; source can be upgraded but containers will not be rebuilt." >&2
fi

(
  cd "$SOURCE_ROOT"
  tar --exclude='./.env' --exclude='./.git' --exclude='./.pytest_cache' \
      --exclude='./**/__pycache__' --exclude='./frontend/node_modules' --exclude='./.upgrade-backups' -cf - .
) | (cd "$TARGET" && tar -xf -)

echo "[3/7] Installed Genie v0.5.1 source; .env, .git and persistent volumes were not overwritten."

# Existing secrets/lines must remain exact. Only append new v0.5.1 settings when absent.
python3 - "$TARGET/.env" <<'PY'
from pathlib import Path
import secrets, sys
p=Path(sys.argv[1])
original=p.read_text()
existing={line.split('=',1)[0].strip() for line in original.splitlines() if '=' in line and not line.lstrip().startswith('#')}
add=[]
def ensure(k,v):
    if k not in existing:
        add.append(f'{k}={v}')
ensure('FREELLMAPI_ENCRYPTION_KEY', secrets.token_hex(32))
ensure('FREELLMAPI_IMAGE', 'ghcr.io/tashfeenahmed/freellmapi:v0.16.57')
ensure('GENIE_FREELLMAPI_BASE_URL', 'http://freellmapi:3001/v1')
ensure('GENIE_FREELLMAPI_API_KEY', '')
ensure('GENIE_FREELLMAPI_MODEL', 'auto')
if add:
    prefix='' if original.endswith('\n') else '\n'
    p.write_text(original + prefix + '\n# Added by Genie v0.5.1 FreeLLMAPI integration\n' + '\n'.join(add) + '\n')
p.chmod(0o600)
print('Appended '+str(len(add))+' missing FreeLLMAPI setting(s); existing .env values were preserved.')
PY

echo "[4/7] Added only missing FreeLLMAPI settings; existing access/encryption keys were preserved."

if command -v docker >/dev/null 2>&1; then
  docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" config -q
  echo "[5/7] Docker Compose configuration validates."
  (cd "$TARGET" && docker compose up -d --build --remove-orphans)
  echo "[6/7] Rebuilt/recreated Genie and started the isolated FreeLLMAPI service without deleting named volumes."
  if command -v curl >/dev/null 2>&1; then
    curl --fail --silent --show-error http://127.0.0.1:8765/health || true; echo
    curl --fail --silent --show-error http://127.0.0.1:3001/api/ping >/dev/null \
      && echo "[7/7] FreeLLMAPI is reachable on localhost:3001." \
      || echo "[7/7] FreeLLMAPI container started but is not ready yet; inspect: docker compose logs freellmapi"
  else
    echo "[7/7] curl unavailable; skip live HTTP checks."
  fi
else
  echo "[5/7] Docker validation skipped."
  echo "[6/7] Run 'docker compose up -d --build --remove-orphans' later from $TARGET"
  echo "[7/7] Then open http://127.0.0.1:3001 to configure FreeLLMAPI provider keys."
fi

echo "Upgrade complete. Genie still defaults to your existing provider until you explicitly select freellmapi."
