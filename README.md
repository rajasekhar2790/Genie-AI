# Genie AI ✨

**A self-hosted personal + DevOps AI assistant designed to keep model choice, data, tools, and infrastructure under the operator's control.**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Release](https://img.shields.io/badge/release-v0.6.0-informational.svg)](RELEASE_NOTES.md)

Genie combines a FastAPI backend, React/TypeScript UI, local persistence, model routing, curated skills, and an optional Windows voice companion in one project. It can use **Ollama locally**, an **OpenAI-compatible endpoint**, or the isolated **FreeLLMAPI** gateway.

> **Status:** active development. Genie is currently a local, single-user application—not an internet-ready multi-tenant service.

## Why Genie?

- **One assistant, multiple domains.** Personal and DevOps workflows share one application while keeping conversation, knowledge, and memory domains separated.
- **Local-first model support.** Ollama remains available even when a cloud-compatible provider or FreeLLMAPI is configured.
- **Skills without blind code execution.** Curated upstream projects can inform Genie-native skills without automatically cloning and executing arbitrary third-party repositories.
- **Persistent context.** Conversations, knowledge notes, and high-signal lessons survive across sessions in local storage.
- **Safety before autonomy.** Privileged/destructive operations are not silently enabled.
- **Voice without a second brain.** The Windows companion handles microphone/STT/TTS locally and talks to the existing Genie backend.

## Current capabilities

| Capability | v0.6.0 |
|---|---|
| React UI + FastAPI API | ✅ |
| Ollama local models | ✅ |
| OpenAI-compatible provider adapter | ✅ |
| FreeLLMAPI gateway | ✅ pinned, isolated service |
| Persistent conversations / knowledge / lessons | ✅ |
| Personal / DevOps domain separation | ✅ |
| Curated skill routing | ✅ 91 active Genie skills |
| Google Gmail / Calendar | ✅ optional read-only OAuth |
| Windows voice companion | ✅ optional |
| Local faster-whisper STT | ✅ |
| Configurable `Genie` wake phrase | ✅ |
| Offline TTS fallback | ✅ |
| Sensitive-data redaction | ✅ |
| Arbitrary shell / cluster mutation | ❌ not enabled by default |
| Multi-user production authentication | ❌ not implemented |

The skill count represents Genie-native packaged skills/adapters—not a claim that every upstream application is bundled or executable.

## Architecture

```text
React Web UI
     │
FastAPI API ── Skills / Memory / Knowledge
     │
 LLM Router
  ├── Ollama
  ├── FreeLLMAPI
  └── OpenAI-compatible providers

Windows host (optional)
Genie Voice → faster-whisper → Genie API → TTS
```

## Quick start

Requirements: Docker + Docker Compose v2 and Git. Development additionally uses Python 3.12+ and Node.js 22+.

```bash
git clone https://github.com/rajasekhar2790/Genie-AI.git
cd Genie-AI
cp .env.example .env
```

Generate your own `GENIE_API_TOKEN` and `GENIE_TOKEN_ENCRYPTION_KEY`; **never commit `.env`**.

```bash
./scripts/setup.sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:3b
```

Open `http://127.0.0.1:8787`.

## Windows voice companion 🎙️

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_voice_windows.ps1 -FixMicLevel -WarmModel
.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py
```

The companion provides local faster-whisper transcription, a configurable wake phrase, quiet-microphone compensation, echo suppression, offline TTS fallback, and heartbeat reporting. Desktop mutation features from the reviewed Ultron/OpenJarvis source are intentionally **not enabled** in v0.6.0.

## Skills and upstream projects

Genie v0.6.0 exposes **91 active skills**: 18 built-ins plus 73 packaged Genie-native adapters. External repositories are treated as **provenance and design input**, not trusted executable authority. Third-party dependencies and upstream projects remain governed by their respective licenses.

## Security

Genie is designed for **local single-user operation** today.

- API endpoints are protected by `GENIE_API_TOKEN` except documented health/OAuth flows.
- API/web/gateway ports are loopback-bound by default.
- OAuth tokens are encrypted locally when Google integration is configured.
- Never commit `.env`, databases, model caches, logs, credentials, or personal data.
- Retrieved web/email/repository content is untrusted input.
- Do not expose Genie directly to the public internet without proper identity, TLS, rate limiting, secret rotation, backups, and a security review.

See `docs/SECURITY.md` for the threat model and limitations.

## Development

```bash
python3 -m pip install -r backend/requirements.txt pytest httpx
./scripts/test.sh
npm install --prefix frontend
npm --prefix frontend run dev
```

## Roadmap

Near-term work includes stronger agent planning/evaluation, approval-gated write actions, Kubernetes/Spark/GitLab/Datadog integrations, richer desktop/browser interaction, specialist-agent routing, supply-chain validation, and better model/tool observability.

Roadmap items are directional and are not claims of implemented functionality.

## Contributing

Contributions are welcome. Keep changes focused, add tests for changed behavior, never commit secrets or private data, and verify third-party licensing before adding code or dependencies. See `CONTRIBUTING.md`.

## License

Genie AI is licensed under the **Apache License 2.0**. See `LICENSE`.

Third-party dependencies, models, services, and referenced upstream projects retain their respective licenses.

---

If you're experimenting with local-first assistants, agent tooling, DevOps automation, model routing, or privacy-aware voice interfaces, issues and focused pull requests are welcome. ✨
