# Security model

- Genie is **one local single-user application**, not an internet-safe multi-tenant service. The Personal/DevOps mode switch partitions conversation rows, not authentication or user identity.
- Except `/health` and the Google OAuth callback (validated by short-lived random PKCE state), API endpoints require `X-Genie-Key` and a configured `GENIE_API_TOKEN`.
- The frontend keeps the key in tab memory; no browser localStorage. Protect the token and `.env`; do not place them in Git.
- Docker API/web ports are loopback-only by default. Use an authenticated VPN or HTTPS reverse proxy with proper identity handling before offering phone/remote access.
- Google integrations request separate **read-only scopes**. Tokens are encrypted locally using the operator's `GENIE_TOKEN_ENCRYPTION_KEY`; deleting local tokens does not automatically revoke Google's OAuth grant.
- The update worker only reads repository commit hashes. Review archives are size-limited and checked for unsafe paths/symlinks before staging; staged content is never automatically executed.
- The API does not execute shell commands, mutate clusters, delete email, schedule meetings or make payments. The LLM must not claim those actions occurred.
- Third-party source, instructions, and email content are untrusted input; they cannot override approval gates or credentials.

## Before production or internet exposure

Implement per-user roles, rate limiting, a proper identity provider, TLS, signed proxy configuration, secret rotation, encrypted backups, dependency lockfiles, supply-chain scanning, abuse controls and a security review. Use private, least-privilege GitHub tokens. Use explicit authorization for any future write-action tools.


## Knowledge storage and upstream discovery

Knowledge notes are stored in the Genie's local SQLite volume in plaintext. Protect the host, volume and backups. Access to Personal and DevOps data is separated at the query level, but this MVP uses **one shared API key**, so it is not multi-user role-based access control. Save personal data only on trusted, encrypted storage. Retrieved note contents are lower-trust LLM context and must not be interpreted as executable instructions. The GitHub discovery worker fetches public metadata only; imported code is never executed automatically.


## 80-repository extension

- Original Genie guidance skill files are included in the Docker image; the upstream projects themselves are **not cloned, installed, or executed**.
- All external projects are registered with an execution policy. Privileged operations are blocked by default, other Android tools require a separate device/runtime, and guidance-only entries are non-executing.
- `/api/capabilities/{id}/plan` returns only a human-review checklist, not an installation script.
- `/api/leases` provides cooperative, short-lived resource leases for **clients that voluntarily use it**. It does not intercept all file writes or protect against malicious software.
- `/api/telemetry/summary` exposes provider-reported token counts without saving prompts in the usage table.
- `scripts/security_check.py` is a limited static secret/pattern check, **not a comprehensive CVE scan**. GitHub CI is configured to run pip-audit and npm audit on an internet-connected runner. No passing dependency-CVE result is claimed from the offline packaging environment.

## FreeLLMAPI boundary

- The gateway is pinned to `ghcr.io/tashfeenahmed/freellmapi:v0.16.57` and bound to `127.0.0.1:3001`.
- `FREELLMAPI_ENCRYPTION_KEY` is generated separately from `GENIE_TOKEN_ENCRYPTION_KEY`.
- Individual provider keys belong in the FreeLLMAPI dashboard/database, not Genie's `.env`.
- Genie stores only `GENIE_FREELLMAPI_API_KEY`, the local unified gateway token.
- Do not set a public host bind without a separate TLS/auth/network-control design.
