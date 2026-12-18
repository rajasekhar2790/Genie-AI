# Genie architecture

```text
 User browser (http://127.0.0.1:8787)
         | React / TypeScript
         v
  Nginx serving UI and proxying /api
         |
         v
  FastAPI (one application)
    |       |         |           |
  Chat    Skills    Google       Updates
    |    routing   OAuth APIs   queue API
    v                           |
  LLM adapter                  SQLite <--- background worker
    |                             |
  Ollama (local)             GitHub read-only checks

  SQLite stores Personal and DevOps conversation labels and encrypted Google tokens.
```

**Deployment units:** `web`, `api`, `worker`, `ollama`, all under Compose project `genie`. The API and worker share the `genie_data` volume. The AI model has a separate `ollama_models` volume. The worker can check repository commits but cannot execute arbitrary shells or install projects.

**Request flow:** frontend sends an authenticated `X-Genie-Key` header → API chooses a Personal/DevOps domain → selects up to three first-party skills by text triggers → invokes a configured LLM → records response and audit metadata. History cannot be loaded through another domain's conversation ID. A chosen UI domain is **data partitioning, not a separate user identity**.

**Google:** separate read-only OAuth scopes for Gmail and Calendar, consented by the local user. Google access tokens are encrypted with the locally configured Fernet key. These integrations expose separate read-only API endpoints; they are **not yet bound as callable tools into model chat**.

**Upstreams:** eleven GitHub references in `manifest/upstreams.json`. The worker resolves repository HEADs; GitHub Actions can publish a review issue. Source staging is quarantined and never automatically executed or merged.

**Out of scope so far:** production access to Kubernetes, Datadog, Gmail mutations, browser execution, real voice chat, approval workflow implementation, multi-user RBAC, internet-facing API security. See [Security](SECURITY.md).


## Local Knowledge & Audit

`backend/genie/knowledge.py` owns CRUD-light note creation, project/decision/source records, same-domain edges, bounded lexical retrieval, and evidence reporting. The worker remains separate. React's `Knowledge & Audit` screen renders a first-party 2D SVG graph. No third-party 3D renderer is installed. The SQLite schema is additive for existing deployments, with no destructive migration or data copying.
