from io import BytesIO
from pathlib import Path
import runpy

import pytest
from genie.skills import choose


def test_voice_studio_routing():
    assert choose('VoiceStudio audiobook narration', 'personal')[0].id == 'voice-studio'
    assert not choose('/skill voice-studio test', 'devops')


def test_skill_installer_checks_content_and_preserves_edits(tmp_path, monkeypatch):
    install = runpy.run_path(str(Path(__file__).parents[1] / 'scripts/install_voicestudio_skill.py'))['install']
    target = tmp_path / 'SKILL.md'
    monkeypatch.setitem(install.__globals__, 'urlopen', lambda *a, **kw: BytesIO(b'wrong'))
    with pytest.raises(SystemExit, match='checksum'):
        install(target)
    assert not target.exists()
    target.write_text('my edits')
    with pytest.raises(SystemExit, match='Preserving'):
        install(target)
    assert target.read_text() == 'my edits'
