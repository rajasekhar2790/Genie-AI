#!/usr/bin/env bash
set -euo pipefail
SOURCE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-}"
if [[ -z "$TARGET" ]]; then echo "Usage: $0 /path/to/existing/Genie-AI" >&2; exit 2; fi
TARGET="$(cd "$TARGET" 2>/dev/null && pwd || true)"
if [[ -z "$TARGET" || ! -d "$TARGET" || ! -f "$TARGET/compose.yaml" || ! -f "$TARGET/.env" ]]; then
  echo "Refusing upgrade: target must be an existing Genie installation with compose.yaml and .env." >&2; exit 2
fi
if [[ "$SOURCE_ROOT" == "$TARGET" ]]; then
  echo "Extract v0.6.0 beside the existing installation, then point this script at the existing Genie directory." >&2; exit 2
fi
stamp="$(date +%Y%m%d-%H%M%S)"
backup_dir="$TARGET/.upgrade-backups/v0.6.0-$stamp"
mkdir -p "$backup_dir"; cp -p "$TARGET/.env" "$backup_dir/.env"; chmod 600 "$backup_dir/.env" 2>/dev/null || true
echo "[1/7] Backed up .env without changing secrets."
if command -v docker >/dev/null 2>&1 && docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" ps --status running api >/dev/null 2>&1; then
  db_backup="/data/genie.sqlite3.pre-v0.6.0-$stamp"
  docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" exec -T api python -c "import sqlite3; s=sqlite3.connect('/data/genie.sqlite3'); d=sqlite3.connect('$db_backup'); s.backup(d); d.close(); s.close()" >/dev/null 2>&1 || true
  echo "[2/7] Requested SQLite backup inside the existing genie_data volume."
else echo "[2/7] Live SQLite backup skipped; existing named volume remains untouched."; fi
(
 cd "$SOURCE_ROOT"
 tar --exclude='./.env' --exclude='./.git' --exclude='./.pytest_cache' --exclude='./**/__pycache__' --exclude='./frontend/node_modules' --exclude='./.venv-voice' --exclude='./.upgrade-backups' -cf - .
) | (cd "$TARGET" && tar -xf -)
echo "[3/7] Installed v0.6.0 source without overwriting .env, .git or volumes."
python3 - "$TARGET/.env" <<'PY'
from pathlib import Path
import secrets
import sys
p=Path(sys.argv[1]); original=p.read_text(); keys={x.split('=',1)[0].strip() for x in original.splitlines() if '=' in x and not x.lstrip().startswith('#')}
items={
 'FREELLMAPI_ENCRYPTION_KEY':secrets.token_hex(32),
 'FREELLMAPI_IMAGE':'ghcr.io/tashfeenahmed/freellmapi:v0.16.57',
 'GENIE_FREELLMAPI_BASE_URL':'http://freellmapi:3001/v1',
 'GENIE_FREELLMAPI_API_KEY':'',
 'GENIE_FREELLMAPI_MODEL':'auto',
 'GENIE_VOICE_ENABLED':'true','GENIE_VOICE_API_URL':'http://127.0.0.1:8765','GENIE_VOICE_WAKE_WORD':'genie',
 'GENIE_VOICE_STT_MODEL':'tiny.en','GENIE_VOICE_DOMAIN':'personal','GENIE_VOICE_ECHO_TAIL':'0.8','GENIE_VOICE_TTS_RATE':'175','GENIE_VOICE_MIC':''}
missing=[f'{k}={v}' for k,v in items.items() if k not in keys]
if missing:
    p.write_text(original+('' if original.endswith('\n') else '\n')+'\n# Added by Genie v0.6.0 (v0.5.1 gateway compatibility + voice companion)\n'+'\n'.join(missing)+'\n')
p.chmod(0o600); print(f'Added {len(missing)} missing v0.5.1/v0.6.0 setting(s); existing values preserved.')
PY
echo "[4/7] Added only missing v0.5.1/v0.6.0 settings; existing provider selection preserved."
if command -v docker >/dev/null 2>&1; then
 docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" config -q
 echo "[5/7] Compose configuration validates."
 (cd "$TARGET" && docker compose up -d --build --remove-orphans)
 echo "[6/7] Rebuilt Genie without deleting named volumes."
 if command -v curl >/dev/null 2>&1; then curl --fail --silent --show-error http://127.0.0.1:8765/health || true; echo; fi
 echo "[7/7] Docker side upgraded. Install the optional Windows microphone companion separately with scripts/setup_voice_windows.ps1."
else
 echo "[5/7] Docker validation skipped."; echo "[6/7] Rebuild later with docker compose up -d --build --remove-orphans"; echo "[7/7] Run scripts/setup_voice_windows.ps1 on Windows for voice."
fi
