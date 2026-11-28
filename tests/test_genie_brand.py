"""Regression tests for the Genie rename and service wiring."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]

def test_no_legacy_product_identifiers():
    # The upstream manifest keeps the *external* OpenJarvis name and URL for provenance.
    # We never rename another author's repository or falsify their attribution.
    bad=[]
    for folder in ('backend','frontend','scripts','tests','.github'):
        for f in (ROOT/folder).rglob('*'):
            if f.name == 'test_genie_brand.py':
                continue
            if f.suffix not in ('.py','.ts','.tsx','.css','.json','.yml','.yaml','.sh','.md','.html','.txt'):
                continue
            content=f.read_text(encoding='utf-8')
            if re.search(r'(?i)(?<!open[-])\bjarvis\b|jarvis_|x-jarvis-key',content):
                bad.append(str(f.relative_to(ROOT)))
    assert not bad, f'Unexpected legacy identifiers: {bad}'

def test_compose_and_frontend_brand():
    compose=(ROOT/'compose.yaml').read_text()
    ui=(ROOT/'frontend/src/App.tsx').read_text()
    env=(ROOT/'.env.example').read_text()
    assert 'name: genie' in compose
    assert 'GENIE_API_TOKEN' in compose and 'GENIE_API_TOKEN' in env
    assert 'python", "-m", "genie.worker' in compose
    assert 'X-Genie-Key' in ui
    assert '>Genie<' in ui and 'Unlock Genie' in ui
    assert (ROOT/'backend/genie/main.py').is_file()
    assert not (ROOT/'backend/jarvis').exists()
