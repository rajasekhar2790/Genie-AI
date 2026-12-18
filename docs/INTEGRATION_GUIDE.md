# v0.6.0 integration model

Genie deliberately moved from “register everything” to **curated runtime integration**.

- `manifest/upstreams.json` contains 26 retained source families for provenance/update review.
- `manifest/installed_skills.json` contains 70 runtime-loaded Genie-native adapters.
- `skills/installed/*/SKILL.md` contains local reviewable skill guidance.
- `backend/genie/skills.py` loads those adapters into the chat router.
- `backend/genie/memory.py` provides native persistent lessons and cross-session recall.

The earlier Ahmed Alnassif Android/kernel/root/security catalog is not active in v0.6.0.

## Runtime levels

**Native prompt adapter:** active immediately in the router and changes how Genie reasons/responds.

**Native service behavior:** implemented in Genie code/data, such as memory lessons, same-domain history retrieval, telemetry and leases.

**External runtime required:** some skills describe workflows that ultimately require a separately available tool or service. Remotion rendering, live browser control, voice I/O and third-party SaaS actions are examples. Genie must not claim execution until that runtime actually runs.
