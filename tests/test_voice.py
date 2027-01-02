import hashlib
import runpy
from pathlib import Path
from unittest.mock import Mock

import pytest
from genie import voice


def launcher():
    return runpy.run_path(str(Path(__file__).parents[1] / "desktop_voice/genie_voice.py"))


def test_client_integrity(tmp_path):
    client = launcher()
    with pytest.raises(SystemExit):
        client["verify"](tmp_path)
    client["DIGESTS"].clear()
    client["DIGESTS"]["example"] = hashlib.sha256(b"ok").hexdigest()
    path = tmp_path / "example"
    path.write_bytes(b"ok")
    client["verify"](tmp_path)
    path.write_bytes(b"changed")
    with pytest.raises(SystemExit):
        client["verify"](tmp_path)


def test_launch_reuses_configuration(tmp_path, monkeypatch):
    main = launcher()["main"]
    call = Mock(return_value=0)
    monkeypatch.setitem(main.__globals__, "ROOT", tmp_path)
    monkeypatch.setitem(main.__globals__, "CLIENT", tmp_path)
    monkeypatch.setitem(main.__globals__, "verify", Mock())
    monkeypatch.setattr("subprocess.call", call)
    assert main(["--health"]) == 0
    assert call.call_args.args[0][-3:] == ["--env", str(tmp_path / ".env"), "--health"]


def test_voice_heartbeat_status(monkeypatch):
    monkeypatch.setenv('GENIE_VOICE_ENABLED','true')
    voice.heartbeat('test-client','0.6.0','genie','tiny.en')
    s=voice.status()
    assert s['connected'] is True
    assert s['wake_word']=='genie'
    assert s['privacy'].startswith('local')
