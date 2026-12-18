# Validation record — Genie v0.6.0

This release is validated in the packaging environment with the local Python test suite, Python compilation, JSON/YAML manifest/config parsing, source-hygiene scan, TypeScript/TSX syntax transpilation, a direct v0.4.0 → v0.6.0 preservation simulation, and ZIP integrity/hash verification.

Validated behaviors include authentication, Personal/DevOps isolation, **26-source curated registry**, **91 runtime-loaded skills**, direct `/skill` routing, memory/knowledge APIs, worker queues, telemetry, collision leases, FreeLLMAPI provider routing, voice heartbeat/status, wake-phrase parsing and sensitive voice-text redaction.

| Item | Result |
|---|---|
| Installed skill inventory | **18 built-ins + 73 adapters = 91 active** |
| Curated upstream registry | **26 source families** |
| Ultron/OpenJarvis whole runtime | **Not duplicated**; reviewed capabilities adapted into Genie |
| Voice microphone/TTS live hardware | Requires the user's Windows host; not claimed by offline packaging tests |
| Desktop mutation/control | Disabled in v0.6.0 |
| Existing `.env`/volumes during upgrade | Preserved by `upgrade_v060.sh`; direct v0.4.0 → v0.6.0 simulation passed |
| FreeLLMAPI | Retained as isolated pinned v0.16.57 service |

Packaging checks: **41 pytest tests passed**, Python compile passed, Compose YAML parsed, frontend TS/TSX syntax transpiled, manifests parsed, and the first-party hygiene scan reported **115 files / 0 findings**. A full frontend production build was not run because local npm dependencies are not installed. A live microphone, Windows audio endpoint, Docker daemon and external model providers are environment-dependent and therefore not falsely reported as validated here.
