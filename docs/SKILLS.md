# Genie skills — v0.6.0

Genie exposes **91 runtime-loaded skills**: 18 built-ins and 73 installed adapters. Definitions are loaded from `manifest/installed_skills.json`; review copies live in `skills/installed/<id>/SKILL.md`.

Use a skill explicitly:

```text
/skill remotion-create Create a 30-second product demo plan
/skill replica-recon Analyze this app's observable behavior
/skill founder-board Stress-test this business idea
/skill ponytail-review Review this code for unnecessary complexity
/skill napkin Capture the reusable lesson from this failure
/skill ultron-local-voice Check the local voice companion setup
```

Otherwise Genie routes by trigger phrases and domain. `GET /api/skills` is the authoritative runtime inventory.

An installed adapter is not the same thing as installing an entire external product. The adapter supplies reviewed Genie-native behavior. Tool-specific execution still requires an actual approved tool/runtime.
