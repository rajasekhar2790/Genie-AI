# Genie AI ✨ — Unified personal and DevOps assistant

Genie is one self-hosted FastAPI + React/TypeScript application with SQLite, Docker Compose and an Ollama-compatible model layer. **v0.6.0 keeps the v0.5.1 FreeLLMAPI/Ollama stack and adds a real Windows host-side voice companion** adapted from Open Ultron: local faster-whisper STT, a "Genie" wake phrase, echo suppression, offline TTS, microphone-level repair, sensitive-text redaction and model-free instant intents. The skill router now exposes 18 Genie built-ins plus 73 installed Genie-native adapters, for **91 active skills**.

The 73 adapters cover 26 retained source families, including AIS-OS, Claude Code Mods, Token Dashboard, Remotion Skills, Replica Skill, Founder Skill, Napkin, Ponytail, Claude-Mem concepts and Awesome DESIGN.md. Low-value Android/kernel/root repositories from the earlier broad catalog were removed from the active registry.

> **What “installed” means here:** the skill is packaged locally, loaded by `genie.skills`, selectable through `/skill <id>`, and eligible for automatic routing. Genie does **not** silently vendor or execute whole third-party applications. Where a source project normally needs its own runtime (for example a browser driver or Remotion rendering dependencies), the Genie skill can plan/use that capability only when the required runtime/tool is separately available.

## Upgrade an existing Genie install

Do **not** delete your current `.env`, database or Docker volumes. Extract this release beside the existing installation, then run:

```bash
cd Genie-AI
./scripts/upgrade_v060.sh ~/test-ai/Genie-AI
```

The upgrader preserves the target `.env`, `GENIE_API_TOKEN`, `GENIE_TOKEN_ENCRYPTION_KEY`, `.git` directory and the existing `genie_data` / `ollama_models` Docker volumes. It never calls `docker compose down -v`.

For a fresh install:

```bash
./scripts/setup.sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:3b
```

Open **http://127.0.0.1:8787** and enter the `GENIE_API_TOKEN` from the local `.env`.

## v0.6.0 runtime

| Area | State |
|---|---|
| Skill router | **91 active skills**: 18 built-ins + 73 installed adapters |
| Curated upstream provenance | **26 retained source families** |
| Explicit skill invocation | `/skill <skill-id> your request` |
| Automatic skill routing | Up to 5 domain-appropriate matches per request |
| Napkin-style learning | Persistent `memory_lessons` stored in existing SQLite |
| Claude-Mem-style continuity | Same-domain retrieval from prior Genie conversations; no second worker/database |
| Personal / DevOps isolation | Enforced for conversations, knowledge and memory |
| Knowledge notes/links | Local SQLite-backed implementation |
| Usage telemetry | Provider-reported token/latency data |
| Collision guard | Cooperative resource leases |
| Google Gmail/Calendar | Read-only OAuth integration when configured |
| FreeLLMAPI | **Pinned isolated service v0.16.57**, localhost-only, persistent volume |
| Whole third-party apps/binaries | **Not bundled or auto-executed** except the explicitly isolated FreeLLMAPI gateway |


## Windows voice companion

The microphone runtime intentionally runs on the **Windows host**, while the Genie API/Web/worker/Ollama/FreeLLMAPI services remain in Docker/WSL. This avoids duplicating the assistant brain and gives the companion direct access to Windows audio.

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_voice_windows.ps1 -FixMicLevel -WarmModel
.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py
```

Open the **Voice** page in Genie to see the companion heartbeat. See [`docs/VOICE_DESKTOP.md`](docs/VOICE_DESKTOP.md) for privacy, configuration and troubleshooting. Desktop mutation tools from Ultron are **not enabled** in this release; they require a separate reviewed approval-gated implementation.

## FreeLLMAPI gateway

Genie v0.6.0 retains the separate `freellmapi` Docker service pinned to **v0.16.57**. It binds only to `127.0.0.1:3001`, stores its own encrypted provider keys in the `freellmapi_data` volume, and does not replace Ollama.

1. Start/upgrade Genie and open **http://127.0.0.1:3001**.
2. Complete FreeLLMAPI setup and add only the provider keys you choose.
3. Copy its unified API key.
4. Run `./scripts/configure_freellmapi.sh` to store that key in your local `.env` and switch Genie to the gateway.
5. Switch back at any time by setting `GENIE_LLM_PROVIDER=ollama` and recreating the API container.

Genie never stores individual upstream provider keys; those remain isolated in FreeLLMAPI.

## Installed skill sources

The complete mapping lives in [`manifest/installed_skills.json`](manifest/installed_skills.json) and [`docs/SKILL_SOURCES.md`](docs/SKILL_SOURCES.md). Major suites include:

- **Remotion Skills** — 14 video-generation workflow skills.
- **Replica Skill** — 11 app engineering/reconstruction workflow skills.
- **Founder Skill** — 11 business/strategy skills.
- **Ponytail** — 5 minimal-engineering/review skills.
- **AIS-OS** — 5 knowledge/audit/link/improvement skills.
- **Claude Code Mods** — 4 agent coordination skills.
- **A Bunch of Skills** — infographic, visualization and skill-building adapters.
- **Napkin** — persistent high-signal lessons/runbook behavior.
- **Claude-Mem** — native cross-session memory behavior using Genie's own database.
- **Awesome DESIGN.md** — design-system reasoning/reference skill.
- Existing sources such as agent-browser, Paperclip, VoiceStudio, OpenJarvis, API Anything and Prompt Master remain represented by Genie-native adapters.

## Directory layout

```text
backend/genie/                 FastAPI app, router, memory, knowledge, telemetry
frontend/src/                  React dashboard
manifest/installed_skills.json 73 installed adapter definitions
manifest/upstreams.json        26 curated provenance/update records
manifest/capabilities.json     26 active capability-source records
skills/installed/*/SKILL.md    Local skill documentation used for review/provenance
scripts/upgrade_v060.sh        Direct v0.4.x/v0.5.x -> v0.6.0 upgrade preserving data, secrets and provider selection
scripts/test.sh                Backend/manifest/security validation
reports/security-summary.json  Limited local source-hygiene scan output
```

## Validate

```bash
./scripts/test.sh
```

The packaging environment validates Python tests, Python compilation, manifest parsing and the local source-hygiene rules. A production React build, live v0.6.0 Docker deployment and full dependency CVE/SCA audit still require an environment with the relevant dependencies/network. See [`docs/VALIDATION_STATUS.md`](docs/VALIDATION_STATUS.md).

## Security and provenance

External repositories are treated as **provenance/inspiration**, not trusted executable authority. Genie-native adapter text is reviewed with the application. Privileged external operations remain subject to tool availability and approval gates. See [`docs/THIRD_PARTY_NOTICES.md`](docs/THIRD_PARTY_NOTICES.md), [`docs/LICENSE_MATRIX.md`](docs/LICENSE_MATRIX.md) and [`docs/SECURITY.md`](docs/SECURITY.md).

No pull request is created by this release package, and the ZIP contains no `.env` or user credentials.
