# Genie AI

[![Genie validation](https://github.com/rajasekhar2790/Genie-AI/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/rajasekhar2790/Genie-AI/actions/workflows/ci.yml)
[![License Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

Genie is a self-hosted assistant for personal projects and DevOps work. Run a local model with Ollama, keep conversations and notes in SQLite, and switch between separate Personal and DevOps histories in one web app.

Try a read-only incident review in **DevOps** with a sanitized log excerpt, or plan a narration project in **Personal**.

```text
/skill incident-triage My Spark executors keep restarting. Which events should I check first?
/skill voice-studio Help me turn a two-page story into a narrated WAV using a saved voice.
```

Genie v0.6.0 includes 18 built-in skills and 73 [prompt adapters](manifest/installed_skills.json). A skill guides the model. External actions require a connected tool, and audio generation requires an audio backend.

## Run locally

Install Git, Python 3, Bash and Docker with Compose v2. On Windows, run these commands in WSL with Docker integration enabled.

```bash
git clone https://github.com/rajasekhar2790/Genie-AI.git
cd Genie-AI
bash scripts/setup.sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:3b
curl -fsS http://127.0.0.1:8765/health
```

The setup script generates secrets in a new `.env` and preserves existing values. Keep this file private. Once the health check returns `"ok":true`, open [Genie](http://127.0.0.1:8787) and enter the `GENIE_API_TOKEN` from that file. If startup fails, inspect `docker compose ps` and `docker compose logs api` before sharing redacted diagnostics.

For an existing v0.4 or v0.5 installation, back up your data and run `bash scripts/upgrade_v060.sh /path/to/existing/Genie-AI` from a separate fresh checkout. The [upgrade script](scripts/upgrade_v060.sh) updates files in place and can rebuild containers. Keep your named volumes.

## Optional integrations

### VoiceStudio for narration and transcription

Use `/skill voice-studio` in Personal for workflow guidance. For an agent that supports user skills, install the [official VoiceStudio skill](https://github.com/debpalash/VoiceStudio/tree/2d3d5067b164a4e6859b1790c56a10bb6ffa2338/skills/voicestudio) on the machine running the agent.

```bash
python3 scripts/install_voicestudio_skill.py
```

The installer verifies a pinned SHA-256 digest and preserves existing edits in `~/.agents/skills/voicestudio`. Restart the agent to discover the skill. Install and launch [VoiceStudio](https://github.com/debpalash/VoiceStudio) separately, then check [backend health](http://localhost:3900/health) on that host. A container has its own localhost. Use only authorized voices and review model licenses before distributing audio.

### Windows microphone companion

[Genie-Voice](https://github.com/rajasekhar2790/Genie-Voice) handles microphone input, local transcription, timers and spoken replies. Genie AI owns the API, model routing, skills and memory. Run one voice client per machine. It uses the existing Genie API token and needs no second assistant server.

Run setup once after upgrading to the separate client. From the Genie-AI checkout on Windows with Python 3.12, run these commands in PowerShell.

```powershell
.\scripts\setup_voice_windows.ps1 -WarmModel
.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py
```

The optional `-FixMicLevel` flag unmutes the default microphone and sets its level to 100%. See [voice setup and privacy](docs/VOICE_DESKTOP.md) before enabling it.

### Model providers

Ollama is the default. To use an external provider, configure [FreeLLMAPI](docs/FREELLMAPI.md) at [port 3001](http://127.0.0.1:3001) and run `bash scripts/configure_freellmapi.sh`. Requests may leave your machine when you select a remote provider.

## Contribute

Start with the [contributor guide](CONTRIBUTING.md) and [architecture](docs/ARCHITECTURE.md). The [FastAPI backend](backend/genie) handles routing and persistence. The [React frontend](frontend/src) provides the dashboard.

For a first contribution, add a routing example to the [tests](tests) or reproduce a setup problem on a clean machine. Include your operating system, steps and expected result in an [issue](https://github.com/rajasekhar2790/Genie-AI/issues). Keep credentials, private logs and voice recordings out of public reports.

Run the same core checks as CI with Python 3.12 and Node.js 22 in a clean development environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r backend/requirements.txt pytest httpx
bash scripts/test.sh
npm install --prefix frontend
npm run build --prefix frontend
```

[Security](docs/SECURITY.md) · [API reference](docs/API_REFERENCE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Changelog](CHANGELOG.md)

## License

Genie's first-party code is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution and [third-party notices](docs/THIRD_PARTY_NOTICES.md) for separately licensed projects. VoiceStudio is an independent AGPL-3.0 project.
