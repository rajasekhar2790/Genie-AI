import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from genie.main import app

@pytest.fixture
def api(tmp_path,monkeypatch):
    monkeypatch.setenv('GENIE_DB',str(tmp_path/'genie.sqlite3'))
    monkeypatch.setenv('GENIE_API_TOKEN','test-only-token')
    monkeypatch.delenv('GOOGLE_CLIENT_ID',raising=False)
    monkeypatch.delenv('GOOGLE_CLIENT_SECRET',raising=False)
    with TestClient(app) as client:
        yield client
