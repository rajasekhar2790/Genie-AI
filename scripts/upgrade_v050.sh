#!/usr/bin/env bash
set -euo pipefail

SOURCE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-}"

if [[ -z "$TARGET" ]]; then
  echo "Usage: $0 /path/to/existing/Genie-AI" >&2
  exit 2
fi
TARGET="$(cd "$TARGET" 2>/dev/null && pwd || true)"
if [[ -z "$TARGET" || ! -d "$TARGET" ]]; then
  echo "Target directory does not exist." >&2
  exit 2
fi
if [[ "$SOURCE_ROOT" == "$TARGET" ]]; then
  echo "Extract v0.5.0 beside the existing installation, then point this script at the old installation." >&2
  exit 2
fi
if [[ ! -f "$TARGET/compose.yaml" ]]; then
  echo "Refusing upgrade: $TARGET/compose.yaml was not found." >&2
  exit 2
fi
if [[ ! -f "$TARGET/.env" ]]; then
  echo "Refusing upgrade: $TARGET/.env was not found. Existing secrets/config must be preserved." >&2
  exit 2
fi

stamp="$(date +%Y%m%d-%H%M%S)"
backup_dir="$TARGET/.upgrade-backups/v0.5.0-$stamp"
mkdir -p "$backup_dir"
cp -p "$TARGET/.env" "$backup_dir/.env"
chmod 600 "$backup_dir/.env" 2>/dev/null || true

echo "[1/6] Preserved existing .env at $backup_dir/.env"

# Best-effort transactionally consistent SQLite backup inside the existing named volume.
if command -v docker >/dev/null 2>&1; then
  if docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" ps --status running api >/dev/null 2>&1; then
    db_backup="/data/genie.sqlite3.pre-v0.5.0-$stamp"
    if docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" exec -T api \
      python -c "import sqlite3; s=sqlite3.connect('/data/genie.sqlite3'); d=sqlite3.connect('$db_backup'); s.backup(d); d.close(); s.close()" >/dev/null 2>&1; then
      echo "[2/6] Created SQLite backup in genie_data: $db_backup"
    else
      echo "[2/6] WARNING: could not create the optional SQLite backup; existing volume is still left untouched." >&2
    fi
  else
    echo "[2/6] Existing API container not running; skipping optional live SQLite backup."
  fi
else
  echo "[2/6] Docker not available; source will be upgraded but containers will not be rebuilt." >&2
fi

# Remove the obsolete v0.4 broad catalog. This directory contains code/config only, not user data.
rm -rf "$TARGET/skills/community-guides"

# Overlay release source while deliberately preserving local secrets, Git metadata and caches.
(
  cd "$SOURCE_ROOT"
  tar \
    --exclude='./.env' \
    --exclude='./.git' \
    --exclude='./.pytest_cache' \
    --exclude='./**/__pycache__' \
    --exclude='./frontend/node_modules' \
    --exclude='./.upgrade-backups' \
    -cf - .
) | (
  cd "$TARGET"
  tar -xf -
)

echo "[3/6] Installed Genie v0.5.0 source; existing .env and .git were not overwritten."

# Confirm secret values survived byte-for-byte.
if ! cmp -s "$TARGET/.env" "$backup_dir/.env"; then
  echo "ERROR: .env changed during upgrade. Restoring the preserved copy." >&2
  cp -p "$backup_dir/.env" "$TARGET/.env"
  exit 1
fi
echo "[4/6] Verified .env is unchanged."

if command -v docker >/dev/null 2>&1; then
  docker compose -f "$TARGET/compose.yaml" --env-file "$TARGET/.env" config -q
  echo "[5/6] Docker Compose configuration validates."
  (
    cd "$TARGET"
    docker compose up -d --build --remove-orphans
  )
  echo "[6/6] Genie containers rebuilt/recreated without deleting named volumes."
  if command -v curl >/dev/null 2>&1; then
    echo "Health check:"
    curl --fail --silent --show-error http://127.0.0.1:8765/health || true
    echo
  fi
else
  echo "[5/6] Docker validation skipped (docker command not found)."
  echo "[6/6] Run 'docker compose up -d --build --remove-orphans' later from: $TARGET"
fi

echo "Upgrade complete. Access/encryption keys and persistent Docker volumes were preserved."
