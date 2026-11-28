# Genie HTTP API (v0.2)

Base URL when running locally: `http://127.0.0.1:8765` (or `/api` from the dashboard). All routes except `GET /health` and the one-time Google callback require the header `X-Genie-Key: <GENIE_API_TOKEN>`.

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Liveness and service name |
| GET | `/api/status` | Runtime configuration summary |
| GET | `/api/skills` | Nine built-in skill descriptors |
| POST | `/api/chat` | Submit chat message and selected domain |
| GET | `/api/conversations?domain=personal` | List domain conversations |
| GET | `/api/conversations/{id}/messages?domain=devops` | Read one conversation in its own domain |
| GET | `/api/upstreams` | Registry and last checked revisions |
| POST | `/api/upstreams/check` | Queue a read-only update check |
| GET | `/api/jobs` | Show recent worker jobs |
| GET | `/api/patterns?domain=personal` | Read reference patterns |
| GET | `/api/google/status` | Gmail/Calendar OAuth connection state |
| GET | `/api/google/start?service=gmail` | Create Google consent link |
| GET | `/api/google/callback?state=...&code=...` | Google redirect, state-verified |
| DELETE | `/api/google/gmail` or `/api/google/calendar` | Delete locally stored OAuth token |
| GET | `/api/google/gmail/recent` | List recent email metadata, read-only |
| GET | `/api/google/calendar/upcoming` | List upcoming events, read-only |

## Chat request

```bash
curl -X POST http://127.0.0.1:8765/api/chat \
  -H 'Content-Type: application/json' \
  -H 'X-Genie-Key: YOUR_TOKEN' \
  -d '{"message":"Help plan my day","domain":"personal"}'
```

`domain` accepts `personal`, `devops`, or `auto`. Reusing `conversation_id` with another domain returns `404`. All external infrastructure actions and Gmail/Calendar writes remain unimplemented; model output is advisory only.

## Error behavior

401 unauthorized (missing/invalid key); 404 missing domain-specific conversation; 409 Google not connected; 422 bad input; 502/503 model or external service unavailable. Real model calls require Ollama or another configured provider.


## Knowledge / reliability APIs (Genie v0.3)

All endpoints require `X-Genie-Key`; `domain` is `personal` or `devops`.

- `GET /api/knowledge/notes?domain=personal` — list up to 250 notes.
- `POST /api/knowledge/notes` — `{"domain":"personal","title":"...","body":"...","kind":"note|decision|project|source","source_url":null}`. Returns HTTP 201.
- `POST /api/knowledge/links` — `{"domain":"personal","from_id":"...","to_id":"...","relation":"related to"}`. Both notes must be in that domain. Returns HTTP 201.
- `GET /api/knowledge/graph?domain=personal` — nodes, edges, 2D status.
- `GET /api/assessment?domain=personal` — evidence from actual records, not a fabricated numerical health score.
- `POST /api/upstreams/discover` — queues read-only discovery of the `nateherkai` public GitHub repositories. Check `/api/jobs` for outcome. No auto-installation.

Saved notes are regular local application data; they are not automatically added to any LLM's training set. Genie only injects up to three lexical matches per chat, and only from the explicit domain.


## Capability registry / safe skill guidance

- `GET /api/capabilities?owner=nateherkai` — 18 repository entries from Nate; `owner=ahmed-alnassif` returns 62.
- `GET /api/capabilities?q=Android&category=android_system` — search/filter entries.
- `GET /api/capabilities/{id}` — get one registry entry; includes license provenance and execution policy.
- `POST /api/capabilities/{id}/plan` with `{"objective":"..."}` — non-executing review checklist, never installs source.
- `GET /api/skills` — original Genie skills plus 80 selectable first-party guidance wrappers.
- In a chat, `/capability <id> ...` injects only the original policy-checked Genie guidance, not remote README or tool outputs.

## Model usage and agent resource leases

- `GET /api/telemetry/summary?domain=personal|devops` — provider-reported token and latency aggregates; no invented billing amounts.
- `POST /api/leases` with `{"domain":"devops","resource":"repo/path","holder":"agent-a","ttl_seconds":300}` — acquire a cooperative lease. Returns an unguessable `lease_key`.
- `GET /api/leases?domain=devops` — list active leases without lease keys.
- `DELETE /api/leases` with `{"domain":"devops","resource":"repo/path","lease_key":"..."}` — release only when the key matches.

All require `X-Genie-Key`; health and the OAuth callback retain their existing access rules.
