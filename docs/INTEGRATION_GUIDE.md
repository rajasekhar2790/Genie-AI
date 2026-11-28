# Genie Community Capabilities — use and isolation guide

## Scope

Genie adds an **original guide for every one of the 80 repositories** listed under `ahmed-alnassif` and `nateherkai` on November 28, 2026. The repository stays a **single FastAPI/React application**, not a bundle of Android kernels, pentesting tools, media suites and third-party agent runtimes.

What's actually implemented in this release:

1. `manifest/upstreams.json`: **91 tracked GitHub projects** in total, with explicit import decisions; existing 11 retained.
2. `manifest/capabilities.json`: 80 records with license metadata, owner/fork, category, runtime permissions and guide mapping.
3. `skills/community-guides/*/SKILL.md`: **80 original first-party safe guide files**, packaged into the API Docker image.
4. `GET /api/capabilities` and `GET /api/skills`: authenticated browsing and discovery of all guides.
5. `/capability ext-<owner>-<project> <objective>`: chat routing to native Genie instructions for that project. **No remote prompt or source is loaded.**
6. `/api/capabilities/{id}/plan`: static, non-executing integration checklist for any registered repository.
7. Provider-reported model token telemetry in a separate SQLite table; only observed provider counters, not fabricated costs.
8. Cooperative resource leases intended for future agents editing shared resources. They only work when clients actually acquire a lease.
9. A frontend search/filter view, token usage view, offline static security check, and CI dependency-scanning commands.

## Usage

After starting Genie via Docker, open the **Capabilities** tab, filter by owner/category, then click **Ask Genie about this**. Or call:

```bash
curl -H 'X-Genie-Key: YOUR_GENIE_API_TOKEN' http://127.0.0.1:8765/api/capabilities?owner=ahmed-alnassif
```

To obtain an integration plan, use the API or type the corresponding command in Genie chat. Every guide explains prerequisites, allowed behavior, and approval requirements.

## What is not installed or validated

No `git clone` or `pip/npm install` of third-party owner projects was done. No APK or Linux kernel patch is installed; no automatic root access or network testing. No voice pipeline, AIS-OS 3D renderer, Claude Code mods, booking/payment system, Android companion, or Roast Room multi-agent runtime is running.

The 80 guides cannot supply their source applications' functionality without separate adapters, an approved environment, dependencies, and often credentials. This is deliberate, not a claim of complete functional integration.

## Source intake for an actual runtime adapter

Choose the specific project, pin a SHA, inspect the license including transitive dependency obligations, scan vulnerabilities and bundled binaries, build an isolation strategy, implement an original Genie adapter with least privilege, then test with synthetic inputs. Only after results are verified and you explicitly authorize deployment should privileged or external actions be enabled.
