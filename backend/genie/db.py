"""SQLite persistence with explicit domain boundaries and job durability."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import time
from .config import database_path, registry_path
import json

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS conversations (
  id TEXT PRIMARY KEY, domain TEXT NOT NULL CHECK(domain IN ('personal','devops')),
  created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
  id TEXT PRIMARY KEY, conversation_id TEXT NOT NULL, domain TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('user','assistant')),
  body TEXT NOT NULL, created_at REAL NOT NULL,
  FOREIGN KEY(conversation_id) REFERENCES conversations(id)
);
CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, created_at);
CREATE TABLE IF NOT EXISTS jobs (
 id TEXT PRIMARY KEY, category TEXT NOT NULL, subject TEXT NOT NULL,
 domain TEXT NOT NULL, status TEXT NOT NULL,
 payload TEXT NOT NULL DEFAULT '{}', result TEXT NOT NULL DEFAULT '{}',
 created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS upstreams (
 id TEXT PRIMARY KEY, repo TEXT NOT NULL, kind TEXT NOT NULL, license TEXT NOT NULL,
 decision TEXT NOT NULL, accepted_sha TEXT, seen_sha TEXT,
 last_checked REAL, notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS oauth_states (
 state TEXT PRIMARY KEY, service TEXT NOT NULL, verifier TEXT NOT NULL,
 expires_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS oauth_tokens (
 service TEXT PRIMARY KEY, encrypted TEXT NOT NULL, scope TEXT NOT NULL,
 updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS knowledge_notes (
 id TEXT PRIMARY KEY, domain TEXT NOT NULL CHECK(domain IN ('personal','devops')),
 title TEXT NOT NULL, body TEXT NOT NULL, kind TEXT NOT NULL,
 source_url TEXT, created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_knowledge_domain ON knowledge_notes(domain,updated_at);
CREATE TABLE IF NOT EXISTS knowledge_links (
 id TEXT PRIMARY KEY, domain TEXT NOT NULL CHECK(domain IN ('personal','devops')),
 from_id TEXT NOT NULL REFERENCES knowledge_notes(id),
 to_id TEXT NOT NULL REFERENCES knowledge_notes(id),
 relation TEXT NOT NULL, created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_knowledge_links ON knowledge_links(domain);
CREATE TABLE IF NOT EXISTS model_usage (
 id TEXT PRIMARY KEY, domain TEXT NOT NULL CHECK(domain IN ('personal','devops')),
 conversation_id TEXT NOT NULL, provider TEXT NOT NULL, model TEXT NOT NULL,
 input_tokens INTEGER, output_tokens INTEGER, latency_ms REAL, recorded_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_model_usage_domain ON model_usage(domain,recorded_at);
CREATE TABLE IF NOT EXISTS resource_leases (
 domain TEXT NOT NULL CHECK(domain IN ('personal','devops')),
 resource TEXT NOT NULL, holder TEXT NOT NULL,
 lease_key TEXT NOT NULL, expires_at REAL NOT NULL,
 PRIMARY KEY (domain,resource)
);

CREATE TABLE IF NOT EXISTS memory_lessons (
 id TEXT PRIMARY KEY, domain TEXT NOT NULL CHECK(domain IN ('personal','devops')),
 title TEXT NOT NULL, rule TEXT NOT NULL, source TEXT NOT NULL DEFAULT 'user',
 created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_memory_lessons_domain ON memory_lessons(domain,updated_at);
CREATE TABLE IF NOT EXISTS audit_events (
 id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
 domain TEXT NOT NULL, details TEXT NOT NULL, created_at REAL NOT NULL
);
"""

@contextmanager
def connect():
    path = database_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    conn.execute('PRAGMA busy_timeout=20000')
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize():
    with connect() as conn:
        conn.executescript(SCHEMA)
        items=json.loads(registry_path().read_text(encoding='utf-8'))['repositories']
        active={item['id'] for item in items}
        # Prune only the upstream metadata registry. User conversations, knowledge,
        # OAuth tokens, lessons and model data are never touched by registry upgrades.
        if active:
            marks=','.join('?' for _ in active)
            conn.execute(f'DELETE FROM upstreams WHERE id NOT IN ({marks})',tuple(sorted(active)))
        for item in items:
            conn.execute("""INSERT INTO upstreams (id, repo, kind, license, decision, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET repo=excluded.repo, kind=excluded.kind,
                license=excluded.license, decision=excluded.decision, notes=excluded.notes""",
                (item['id'], item['repo'], item['kind'], item['license'],
                 item['decision'], item.get('notes', '')))


def audit(action: str, domain: str, details: str):
    with connect() as conn:
        conn.execute('INSERT INTO audit_events (action, domain, details, created_at) VALUES (?,?,?,?)',
                     (action, domain, details[:1000], time.time()))
