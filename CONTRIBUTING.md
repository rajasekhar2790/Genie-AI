# Development guide

## Requirements

- Python 3.12 for CI, Node 22, npm, Docker Compose v2 for integration testing
- Do **not** commit `.env`, OAuth tokens, application DBs, model caches or credentials.

## Run backend tests

```bash
python3 -m pip install -r backend/requirements.txt pytest httpx
./scripts/test.sh
```

## Run the frontend locally

```bash
npm install --prefix frontend
npm run build --prefix frontend
npm --prefix frontend run dev
```

Vite development uses the frontend's normal origin; `/api` requests require a reverse proxy or the Compose Nginx frontend. The recommended fully integrated run is `docker compose up --build -d`.

## Changes and pull requests

1. Create a feature branch and make narrow, reviewable commits.
2. Add tests for API changes and update docs for changed contracts.
3. Keep Personal and DevOps conversation data separate.
4. Run test and build commands; do not represent untested external actions as completed.
5. Do not vendor upstream code without checking its license, attribution and supply-chain risks.
6. Merge only after CI passes. Production configuration and secrets must never be part of a pull request.

## Code ownership

First-party skills are defined in `backend/genie/skills.py`. Source references are registered in `manifest/upstreams.json`; they are not executable tools. Installation of reviewed capabilities requires explicit implementation and testing.
