---
name: ext-nateherkai-claude-code-mods
description: First-party Genie reference skill for claude-code-mods — safe guidance only.
---
# claude-code-mods — Genie capability guide

**Upstream:** https://github.com/nateherkai/claude-code-mods  
**Category:** agent_development  
**License:** MIT (github_metadata_only)  
**Fork:** false  
**Runtime policy:** `guidance_only`  
**Runtime installed:** No  
**First-party guide installed:** Yes

## Skill behavior

Produce reviewable task plans, clear ownership and locking. Require approval for tools that edit resources.

The upstream project is **registered but not bundled or executed**. When asked to
integrate it, prepare a technical plan, runtime/prerequisite check, pinned-version
review, dependency license audit, vulnerability scan, and rollback proposal.

## Invocation

`/capability ext-nateherkai-claude-code-mods <your objective>` in Genie chat.

## Safety and licensing

- Never execute fetched source, download or sideload a binary, or modify the
  operating system as a consequence of reading this skill.
- For root access, penetration testing, malware analysis, or device controls,
  remain in documentation/review mode until a separate authorized environment
  and explicit approvals are available.
- Unknown or NOASSERTION license metadata requires an actual source-level review.
- Never copy a codebase, asset pack or third-party prompts simply because this
  upstream appears in the catalog.
