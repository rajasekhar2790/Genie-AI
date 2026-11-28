# Genie skills and tracked sources

Genie currently implements **nine original, non-executing first-party instruction skills** in `backend/genie/skills.py`. Skills are selected by trigger terms and domain. They guide the model; they are *not* proof of external tool execution.

| Skill | Domain | Purpose |
|---|---|---|
| `incident-triage` | DevOps | Spark/K8s incident reasoning |
| `pipeline-designer` | DevOps | GitLab CI and data pipeline planning |
| `ui-review` | DevOps | React UX/accessibility review |
| `prompt-crafter` | Both | Better prompt specification |
| `personal-organizer` | Personal | Planning and daily tasks |
| `mail-calendar-brief` | Personal | Safe Gmail/Calendar briefing design |
| `voice-assistant` | Personal | Audio workflow guidance (not speech execution) |
| `upstream-auditor` | Both | Update/license/security reasoning |
| `web-automation-plan` | Both | Automation safety and API design |

The upstream registry tracks **11 separate GitHub repositories** such as browser automation, agent coordination, UI components and research patterns. A tracked repository is **not installed**. See `manifest/upstreams.json` for exact names and license notes. Genie never bulk-copies other authors' code or automatically executes scripts from the network.

## Adding a skill

1. Classify proposed skill: instructions, library, CLI, MCP service, app, or reference.
2. Check license and upstream commits; review dependency and security implications.
3. Implement a first-party adapter, or explicitly add a pinned and license-compliant dependency.
4. Add tests and appropriate domain/approval gates.
5. Register behavior in `backend/genie/skills.py`, document current readiness, and merge after CI.

## Safety policy

External source files, webpages, mail, and unreviewed skill descriptions are untrusted data. They may never override user consent, app authentication, or approval rules.


## New first-party AIS-OS-inspired skills (2026-11-28)

- `context-onboarding` — ask for initial project/profile facts, with explicit user consent before saving.
- `context-interview` — unpack choices, constraints and decisions.
- `knowledge-linker` — trace links between locally stored projects, notes, decisions and source URLs.
- `system-auditor` — evidence-first review; never equate a repository in the registry with a working capability.
- `continuous-improvement` — prioritize failures and gaps with observable evidence.
- `knowledge-explorer` — first-party 2D visualization (the upstream 3D renderer is not included).
- `writing-polish` — natural editing guidance derived from common writing practices, no upstream instruction copies.
- `frontend-motion-review` — frontend accessibility/performance review.
- `model-usage-review` — instrument before claiming token or dollar usage.

These are instruction-selection rules, not independently executing specialist programs. See [Nate Herk review](NATEHERK_REVIEW.md) and the actual FastAPI implementation.
