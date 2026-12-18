# Nate Herk repositories — Genie integration review

Reviewed: 2026-11-28. Public account: https://github.com/nateherkai?tab=repositories

**Result:** 16 identifiable public repository entries/legacy references were added to Genie's upstream watchlist, alongside the 11 previously tracked projects. **Registration is not installation**; `accepted_sha` remains empty until a human-reviewed source import is accepted. This review is not a comprehensive security or current-license audit. A live GitHub API discovery job is available for new/renamed repositories. The execution environment could read public GitHub pages but could not clone code from GitHub, so no third-party source files were vendored or executed.

## High-value adaptations (original Genie implementation)

| Upstream | What we learned | Genie implementation | Runtime status |
|---|---|---|---|
| [AIS-OS](https://github.com/nateherkai/AIS-OS) | Context onboarding, connected knowledge, evidence-based audits, continuous improvement, 3D graph | `backend/genie/knowledge.py`; `GET/POST /api/knowledge/*`; `GET /api/assessment`; React 2D graph, first-party guidance skills | Implemented; backend tests passed; full Docker/React build not verified |
| [scroll-craft](https://github.com/nateherkai/scroll-craft) | Accessible, performant design engineering | Original `frontend-motion-review` skill | Guidance only |
| [token-dashboard](https://github.com/nateherkai/token-dashboard) | Measure model usage from actual logs | Original `model-usage-review` skill | Guidance only; no measured tokens or costs yet |
| [human-speak](https://github.com/nateherkai/human-speak) | Natural editorial feedback | Original `writing-polish` skill | Guidance only |
| [a-bunch-of-skills](https://github.com/nateherkai/a-bunch-of-skills) | Specialized instructions for coding assistants | Reviewed as reference catalog | Not installed |
| [snagtime](https://github.com/nateherkai/snagtime) | Scheduling links and Google Calendar sync | Consider as a later authorized calendar-booking workflow | Not installed, no Stripe/OAuth changes |

**AIS-OS specifics:** The original project describes `/onboard`, `/grill-me`, `/link`, `/audit`, `/level-up`, and `/3d-brain`. Genie implements its *own* knowledge intake, references, capability evidence, and 2D relationship view. It does **not** ship the original skill instructions, 3D renderer, Three Ms / Four Cs materials, brand artwork or trained models. Nate Herk identifies the named frameworks as trademarks. We avoid incorporating those marks into Genie branding.

## Other catalog entries — intentionally not installed

| Repository | Treatment | Reason |
|---|---|---|
| [herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) (formerly `hyperframes-student-kit`) | Media-reference only | Video editor and bundled media/templates need license and asset review |
| [dash](https://github.com/nateherkai/dash) | Reference only | Public GitHub Pages conflicts with private-user dashboard defaults |
| [gpt-image-2-vs-nano-banana-2](https://github.com/nateherkai/gpt-image-2-vs-nano-banana-2) | Reference only | Benchmark demo, not needed for Genie runtime |
| [advisor-tool-demo](https://github.com/nateherkai/advisor-tool-demo) | Reference only | Vendor-specific model comparison demo |
| [brand-assets](https://github.com/nateherkai/brand-assets) | Excluded from code imports | Trademark and artwork rights |
| [blender-website](https://github.com/nateherkai/blender-website) | Reference only | Standalone site rather than a reusable runtime capability |
| [claudewebtest](https://github.com/nateherkai/claudewebtest) | Reference only | Insufficient evidence for production integration |
| [fitcoach-ai-app](https://github.com/nateherkai/fitcoach-ai-app) | Reference only | Different application/product |
| [instant-ugc-app](https://github.com/nateherkai/instant-ugc-app) | Reference only | Different application/product |
| [hyperframes-video-pipeline](https://github.com/nateherkai/hyperframes-video-pipeline) | Superseded, no import | Legacy redirect/merged project, avoid double-installation |

Where a repository's license is marked `review_required`, no import should proceed until its actual license and file-level rights have been checked at the pinned commit. Public visibility does **not** grant unrestricted redistribution rights.

## Runtime usage

From the Genie UI, open **Knowledge & Audit** and select **Personal** or **DevOps**:

1. Save a source-backed note, project, or decision in its correct workspace.
2. Link related notes and view the locally rendered 2D graph.
3. Ask Genie a question related to those records. A bounded lexical search selects up to three relevant notes **from the selected workspace only**; text inside notes is treated as untrusted reference data.
4. Review audit evidence. Counts prove storage and recorded events; they do not prove OAuth, model quality or worker uptime.
5. Open **Upstream updates** to check known commit hashes or queue *Discover new projects*. The worker reviews the GitHub account's public repository listing but does not install new code.

Data is stored in Genie's SQLite database (plaintext local volume; protect it at rest and in backups). Workspace separation is **logical**, not separate-user RBAC: a holder of the current Genie API token can choose either domain. Never expose the dev instance publicly without stronger identity/authorization controls.

## What remains before claiming installation

- Validate the production React build and the Docker images on a connected machine.
- Run real GitHub owner discovery and commit checks; GitHub networking is unavailable in the present build sandbox.
- Optionally review/import pinned upstream source behind a PR and repeat unit/security/license tests.
- Verify 2D map usability, accessibility and mobile layouts in a browser.
- Integrate external read-only tools when credentials/permissions are supplied, then record real evidence in the audit.

Source references: https://github.com/nateherkai/AIS-OS , https://github.com/nateherkai/scroll-craft , https://github.com/nateherkai/token-dashboard , https://github.com/nateherkai/human-speak , https://github.com/nateherkai/snagtime .
