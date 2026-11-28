#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=backend python3 -m pytest -q tests
python3 -m compileall -q backend scripts
python3 - <<'PY'
import json
from pathlib import Path
for file in Path('manifest').glob('*.json'):
    json.loads(file.read_text())
print('Manifests valid')
PY

python3 scripts/security_check.py
