# Genie HTTP API — v0.6.0

All `/api/*` endpoints require `X-Genie-Key: <GENIE_API_TOKEN>` unless otherwise noted.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Public local health/version check |
| GET | `/api/status` | Unified Genie status |
| POST | `/api/chat` | Personal/DevOps conversation |
| GET | `/api/skills` | 91 runtime-loaded skills |
| GET | `/api/capabilities` | Search 26 curated source families |
| GET | `/api/voice/status` | Voice companion configuration + recent heartbeat |
| POST | `/api/voice/heartbeat` | Host companion heartbeat; no audio payload |
| GET | `/api/llm/status` | Current model provider status |
| GET | `/api/llm/freellmapi/probe` | Probe isolated FreeLLMAPI gateway |
| GET | `/api/upstreams` | Curated provenance/update registry |
| POST | `/api/upstreams/check` | Queue read-only upstream commit checks |
| GET/POST | `/api/memory/*` | Persistent lessons/search |
| GET/POST | `/api/knowledge/*` | Notes/links/graph |
| GET | `/api/telemetry/summary` | Provider-reported token/latency summary |
| GET | `/api/google/status` | Gmail/Calendar connector status |

The voice heartbeat contains only client/version/wake-word/STT-model metadata. Microphone audio is never posted to the Genie API by the bundled companion.
