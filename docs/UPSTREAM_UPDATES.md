# How updates work without surrendering ownership

The 91 upstream repository references are **inspiration and optional reviewed source**, not active runtime dependencies. We own the GENIE application code. `manifest/upstreams.json` declares each project, its license, role and last accepted commit.

1. `python scripts/check_upstreams.py` checks GitHub's current HEAD hashes and compares them to accepted baselines. With no accepted baseline, the status is `baseline_needed`, not a fabricated update.
2. The GitHub Actions workflow runs each day and opens/edits one upstream-review issue. It **never merges commits** or runs downloaded code.
3. Review an upstream commit and license. For instruction-only updates, use `python scripts/stage_upstream.py prompt-master FULL_40_CHAR_SHA` to stage documentation into `.review/` (not tracked). For source reviews, use `--include-code` consciously; VoiceStudio requires a copyleft review, and Vaul requires an unmaintained-code exception.
4. Inspect the staged files, preserve original notices, decide which ideas to implement in our own code, run tests, and prepare a pull request. To record a reviewed commit after acceptance, use `python scripts/accept_upstream.py REPO_ID SHA --reviewed`, then commit the manifest change.
5. CI tests must pass before a manual merge. This leaves a traceable provenance record.

**Tradeoff:** A repository containing your own implementation is maintainable and auditable, but you cannot automatically absorb third-party commits while also remaining fully independent of third-party code. Rebased forks and `git subtree` are available for permissively licensed components, but importing all 91 would expand complexity and licensing obligations. Copyleft repositories and restricted assets are intentionally excluded from bulk imports.

Do not add user credentials, Gmail tokens, service-account keys or `.env` to Git. Review third-party licenses before redistribution, including VoiceStudio's AGPL and separately licensed model weights and Coucou's separately protected media assets.


## Discovering new Nate Herk projects

The owner discovery job (`POST /api/upstreams/discover`) performs a *read-only* lookup of `https://api.github.com/users/nateherkai/repos`, compares each public repository with `manifest/upstreams.json`, and reports candidates. It does **not** execute any code, write to the registry or merge commits. The persistent worker queues discovery on its normal interval; it requires outbound GitHub access and can fail without changing the registry.

Do not accept a SHA in `manifest/upstreams.json` unless pinned source, license and tests have been reviewed. Some names are historic redirects and are deliberately tracked as superseded.

## Extended registry — 2026-11-28

The additional 80 repositories include **all 62** repositories listed on `ahmed-alnassif` and **all 18** on `nateherkai` at review time. Their commit hashes are intentionally not marked approved. The metadata and guidance are bundled, not upstream implementations. Any future code import must use a pinned SHA, source/license audit, dependency review and a separate explicit approval. See [capability matrix](INTEGRATION_MATRIX.md).
