# Deploy Genie with Docker

## Prerequisites

- Docker Engine and Docker Compose v2 with sufficient local disk/memory
- Git, network access to Docker Hub/npm/PyPI for the initial image build
- Ollama model download (required for live local chat). Docker uses `OLLAMA_IMAGE=ollama/ollama:latest` for first setup; pin a known image digest before production
- Localhost access to ports `8787` (UI) and `8765` (API), both bound to loopback only

## Start

```bash
./scripts/setup.sh
# Edit .env to set optional Google and model configuration
docker compose config             # verify substitutions; avoid sharing output containing secrets
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:3b
docker compose ps
curl --fail http://127.0.0.1:8765/health
```

Web: `http://127.0.0.1:8787`. API health: `http://127.0.0.1:8765/health`.

For API access: `curl -H "X-Genie-Key: YOUR_TOKEN" http://127.0.0.1:8765/api/status`.

## Runtime checks

```bash
docker compose logs --tail=100 api
docker compose logs --tail=100 web
docker compose logs --tail=100 worker
docker compose logs --tail=100 ollama
docker compose exec ollama ollama list
```

## Update/rollback

Before any upgrade, back up the SQLite data volume and save the exact encryption key separately. Use version-controlled commits/tags; build and test before replacing production. A GitHub upstream notification is **not** a deploy command. Review all external changes and use `git revert` or previous tagged source to roll back if needed.

## Mobile or remote use

This configuration is local-machine-only. For an iPhone or another PC, use a properly authenticated VPN or HTTPS reverse proxy and revisit OAuth callback addresses. Do **not** change `127.0.0.1` to `0.0.0.0` and publish unprotected secrets. The single shared API token is appropriate only for a trusted local single-user prototype.

## Volumes and data

`genie_genie_data` holds the SQLite database. `genie_ollama_models` holds downloaded local model weights. They persist through container rebuilds; `docker compose down -v` **deletes volumes and their contents**. Never use `-v` casually.

## Google OAuth

Open [Google Connections](GOOGLE_CONNECTIONS.md) after confirming your API URL and consent screen configuration.

## Enable FreeLLMAPI

v0.6.0 retains the isolated gateway with the rest of the Compose stack. Its dashboard is localhost-only at `http://127.0.0.1:3001`. After adding provider keys there, run `./scripts/configure_freellmapi.sh` to switch Genie from its current model provider to the gateway. This does not delete Ollama models or Genie data.


## Windows voice companion

After the Docker stack is healthy, optionally install the host-side microphone companion from Windows PowerShell with `scripts/setup_voice_windows.ps1`. It is deliberately not a Compose service because WSL/Docker should not own the Windows audio endpoint. See `VOICE_DESKTOP.md`.
