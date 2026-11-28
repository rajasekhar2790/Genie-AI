# Genie AI ✨ — Unified personal and DevOps assistant

Genie is **one self-hosted application**, built with FastAPI, React/TypeScript, SQLite, Docker Compose and an optional Ollama LLM. It now includes a curated **80-project capability catalog** sourced from `ahmed-alnassif` (62 repos) and `nateherkai` (18 repos), plus the 11 earlier upstream references (**91 tracked projects** in total).

**Important:** All **80 original Genie instruction guides** are installed in the source and backend Docker image, selectable in chat. The upstream repositories' actual code, APKs, tools, services, models, privileged capabilities and media assets **are not installed**. This package is a secure foundation for selective future integrations, not 80 independent working applications.

## Quick start

Requirements: Docker Engine + Docker Compose v2, internet for Docker and model downloads, Python 3.10+ for testing.

```bash
./scripts/setup.sh
# Review the generated local .env secrets and configuration.
docker compose up --build -d
docker compose exec ollama ollama pull llama3.2:3b
curl http://127.0.0.1:8765/health
```

Open **http://127.0.0.1:8787**, and enter the `GENIE_API_TOKEN` from your local `.env`. The web/API ports bind to localhost by default. No live deployment was tested in this packaging environment.

## Implemented features

| Feature | Current state |
|---|---|
| Personal + DevOps chats in one API | Native backend, model runtime required |
| Native instruction skills | 18 existing + 80 external-project guidance wrappers |
| Knowledge notes, relationships and evidence-based assessment | First-party Genie implementation |
| External capabilities catalog/search/plan API | **80 available**; no third-party runtime execution |
| 91 upstream commit-watch records | Read-only watcher; requires GitHub access at runtime |
| Read-only Google OAuth integrations | Opt-in credentials and consent required |
| Model usage metrics | Provider-reported token counts and latency, by domain |
| Agent collision leases | Cooperative, token-protected resource reservations |
| Frontend | Chat, knowledge, skills, capabilities, token usage, upstreams and connections |
| Android/system/network security tools | **Registered, disabled** until platform, permissions and reviews exist |

## Directory layout

```text
backend/genie/            Original FastAPI application and safe adapters
frontend/src/             React UI, capability search and token usage
manifest/capabilities.json 80 reviewed repository metadata records
manifest/upstreams.json   91 watched repositories, no approved commit baseline
skills/community-guides/  80 original Genie SKILL.md instruction wrappers
scripts/                  Setup, tests, static source hygiene, upstream monitor
reports/                  Local security scan results with stated scope
.github/workflows/        CI validation and upstream checks; no automatic PR
```

## Use the guides

Under **Capabilities**, filter by `nateherkai` or `ahmed-alnassif`, open the repo, or select **Ask Genie about this**. The generated message uses the form:

```
/capability ext-nateherkai-ais-os How should Genie organize my knowledge?
```

The Genie model receives **original trusted first-party guidance only**. It will never execute the upstream project as a side effect of invoking the skill. The `GET /api/capabilities` API also supports search by name/category, and `POST /api/capabilities/{id}/plan` returns a review checklist without deployment.

## Documentation

- [Integration and security boundaries](docs/INTEGRATION_GUIDE.md)
- [All 80 repository decisions](docs/INTEGRATION_MATRIX.md)
- [Licenses and verification provenance](docs/LICENSE_MATRIX.md)
- [Security model](docs/SECURITY.md)
- [Validation record](docs/VALIDATION_STATUS.md)
- [Architecture](docs/ARCHITECTURE.md) · [API Reference](docs/API_REFERENCE.md)
- [Local deployment](docs/DEPLOYMENT.md) · [Google OAuth](docs/GOOGLE_CONNECTIONS.md)
- [Upstream review process](docs/UPSTREAM_UPDATES.md) · [Third-party notices](docs/THIRD_PARTY_NOTICES.md)
- [Publishing to your private Genie-AI GitHub repository](docs/GITHUB_PUBLISHING.md)
- [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## Run tests and security checks

```bash
./scripts/test.sh
python scripts/security_check.py
npm install --prefix frontend && npm run build --prefix frontend
```

The local static scan has limited scope and does **not** certify that dependencies or upstream projects have no CVEs. GitHub CI additionally requests `pip-audit` and `npm audit` on an online runner. See [validation status](docs/VALIDATION_STATUS.md).

## GitHub and ownership

Target repository: **https://github.com/rajasekhar2790/Genie-AI** (private). This source ZIP is **not pushed** and does **not** include a `.git` folder; follow the [safe publishing instructions](docs/GITHUB_PUBLISHING.md). The user requested **no pull request**; none was created. No auto-install or auto-merge of upstream code is permitted.

Genie's newly authored source is private under [LICENSE](LICENSE); upstream projects and brands retain their own ownership, license conditions and trademarks.
