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

## FreeLLMAPI provider boundary (v0.5.1)

FreeLLMAPI is an isolated service on the same private Docker network. Genie calls its OpenAI-compatible API at `http://freellmapi:3001/v1`; individual provider credentials remain inside FreeLLMAPI's encrypted SQLite store. Only the gateway's unified bearer token is stored in Genie's local `.env`. The service is published to the host only at `127.0.0.1:3001`. Ollama remains a separate local-inference path and is not replaced.


## Windows voice boundary (v0.6.0)

The microphone/TTS loop runs in `desktop_voice/` on the Windows host. It authenticates to the existing localhost Genie API and sends only redacted transcript text. This avoids a second OpenJarvis/Ultron server and keeps Genie memory, model routing and permissions authoritative. The companion exposes only read-only local instant intents in v0.6.0; desktop mutations remain disabled.
