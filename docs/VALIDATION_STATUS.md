# Validation record — local package

Run from the repository root:

```bash
./scripts/test.sh
npm install --prefix frontend
npm run build --prefix frontend
python scripts/security_check.py
```

The tests exercise API authentication, domain isolation, upstream registry uniqueness, all 80 owner skills, approval-only capability planning, local knowledge, worker queue, model usage aggregates and resource lease semantics.

**Automated local evidence:** Python/pytest suite passes (count printed by test run), all manifest JSON parses, backend compiles, static source-hygiene check runs and produces `reports/security-summary.json`. The scanner checks for recognizable secret patterns and dangerous automatic-shell constructs in Genie source, not actual third-party projects.

**Not verified here:** full React production build (npm registry unavailable), full Docker Compose image build/running containers (Docker unavailable), dependency/CVE scan (network-dependent), source-level licenses for the majority of external projects, live Google OAuth, GitHub Actions results, Android device behavior. In GitHub CI, `pip-audit` and `npm audit` run after dependencies are installed, and must be reviewed before any production promotion.

**Release posture:** Testable source distribution and reviewed capability registry; not a certified production-secure distribution or 80 working external integrations.

## Observed verification in packaging session (2026-11-28)

| Check | Observed result |
|---|---|
| Python pytest | **32 passed** |
| Python syntax compilation | Passed |
| Manifest JSON parsing | Passed |
| Source hygiene scan | **110 files, 0 findings** for configured secret/dangerous-pattern rules |
| Docker Compose YAML parsing | Passed with four declared services |
| TypeScript TSX syntax parsing | Passed for App.tsx and main.tsx |
| npm package installation / React production build | **Not verified** — offline npm cache missing `@types/react` |
| Docker image build and running containers | **Not verified** — Docker binary unavailable |
| Dependency vulnerability SCA | **Not verified** — pip-audit and npm-audit require dependencies/network |
| External 80 project source review and runtime tests | **Not performed** — metadata-level catalog and native wrappers only |
