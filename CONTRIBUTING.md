# Contributing to Genie AI

Thanks for helping improve Genie. The project favors small, reviewable changes, explicit safety boundaries, and reproducible validation. By submitting a contribution, you agree that it may be licensed under the repository's Apache License 2.0.

## Development requirements

- Python 3.12+, Node.js 22+, npm, and Docker Compose v2 for integration testing.
- Never commit `.env`, OAuth tokens, application databases, model caches, credentials, or personal data.

## Validate changes

```bash
python3 -m pip install -r backend/requirements.txt pytest httpx
./scripts/test.sh
npm install --prefix frontend
npm run build --prefix frontend
```

## Pull requests

1. Create a feature branch and keep commits narrow and reviewable.
2. Add tests for changed behavior and update documentation for changed contracts.
3. Preserve Personal/DevOps data separation.
4. Do not represent untested external actions as completed.
5. Do not vendor upstream code without checking its license, attribution, and supply-chain risks.
6. Merge only after the relevant CI/build checks pass.

## Security

Do not include secrets or private data in issues, logs, fixtures, screenshots, or pull requests. Privileged integrations should remain approval-gated and least-privilege by default.
