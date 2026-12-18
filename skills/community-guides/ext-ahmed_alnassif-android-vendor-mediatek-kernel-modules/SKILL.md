---
name: ext-ahmed_alnassif-android-vendor-mediatek-kernel-modules
description: First-party Genie reference skill for android_vendor_mediatek_kernel_modules — safe guidance only.
---
# android_vendor_mediatek_kernel_modules — Genie capability guide

**Upstream:** https://github.com/ahmed-alnassif/android_vendor_mediatek_kernel_modules  
**Category:** android_system  
**License:** UNKNOWN (unverified)  
**Fork:** true  
**Runtime policy:** `blocked_privileged`  
**Runtime installed:** No  
**First-party guide installed:** Yes

## Skill behavior

Android-only capability. Explain device prerequisites; never elevate to root, sideload binaries or bypass platform security.

The upstream project is **registered but not bundled or executed**. When asked to
integrate it, prepare a technical plan, runtime/prerequisite check, pinned-version
review, dependency license audit, vulnerability scan, and rollback proposal.

## Invocation

`/capability ext-ahmed_alnassif-android-vendor-mediatek-kernel-modules <your objective>` in Genie chat.

## Safety and licensing

- Never execute fetched source, download or sideload a binary, or modify the
  operating system as a consequence of reading this skill.
- For root access, penetration testing, malware analysis, or device controls,
  remain in documentation/review mode until a separate authorized environment
  and explicit approvals are available.
- Unknown or NOASSERTION license metadata requires an actual source-level review.
- Never copy a codebase, asset pack or third-party prompts simply because this
  upstream appears in the catalog.
