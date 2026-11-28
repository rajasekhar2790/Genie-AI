"""Configuration is read at request time so tests and deployments can override it."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[2]


def setting(name: str, default: str = "") -> str:
    return os.getenv(name, default)


def database_path() -> str:
    return setting("GENIE_DB", "/data/genie.sqlite3")


def registry_path() -> Path:
    return Path(setting("GENIE_REGISTRY", str(ROOT / "manifest" / "upstreams.json")))


def token() -> str:
    return setting("GENIE_API_TOKEN")


def public_base_url() -> str:
    return setting("GENIE_PUBLIC_URL", "http://127.0.0.1:8765")
