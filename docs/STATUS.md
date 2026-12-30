# Status — Image-AI-Backend

_Last updated: 2026-12-30_

## Current state

| Component | State | Notes |
|-----------|-------|-------|
| Images API | working | Metadata list and delete added in 2.0.0 |
| Detection (`/detect/`) | working | Only `.jpg` raw images are processed |
| Dependencies | working | FastAPI 0.165 on Python 3.14 |
| CI / PR checks | in progress | Workflows added; first run on the next PR |
| Documentation | working | Repository rules and `docs/` added |

## Next step

- Run the new `CI` and `PR checks` workflows on the next release PR and mark them as required checks.
- Address the known gaps in [SECURITY.md](SECURITY.md) (CORS, upload limits, `/detect/` concurrency).

## Blockers

- None.

## Implemented locally, not deployed

- None.

## Session log

### 2026-12-30

- `pr_checks.py` accepts Dependabot's commit titles. Not released yet.

### 2026-12-29

- Merged the Dependabot update of GitHub Actions (`checkout` and `setup-python` v7). Not released yet.

### 2026-11-29

- Released 2.0.1 (repository rules, docs, CI, PR checks, Dependabot, `.gitignore` hardening).

### 2026-11-28

- Released 1.0.0 (JMeter tests) and 2.0.0 (metadata/delete endpoints, path validation, Python 3.14, pinned dependencies).
- Adopted the repository rules and documentation, CI, PR checks and Dependabot; removed local paths from the JMeter plan; hardened `.gitignore`.
