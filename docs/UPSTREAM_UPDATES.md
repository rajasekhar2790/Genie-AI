# Upstream review policy — v0.6.0

`manifest/upstreams.json` contains **26 curated source families**. It is a provenance/update-watch list; it is not permission to execute arbitrary upstream code.

1. `python scripts/check_upstreams.py` checks current GitHub revisions against recorded review state.
2. Review license, diff, dependencies and security implications before accepting new source behavior.
3. Prefer updating Genie's native adapter rather than automatically replacing it with upstream code.
4. Never auto-merge or auto-execute downloaded code.
5. Preserve source attribution when behavior or source material materially derives from an upstream project.

The prior 91-entry broad registry and Ahmed Alnassif catalog were intentionally pruned in v0.5.1 and remain excluded in v0.6.0.
