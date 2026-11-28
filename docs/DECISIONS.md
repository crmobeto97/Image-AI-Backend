# Decisions — Image-AI-Backend

Dated log of technical and process decisions. Newest first.

## 2026-11-28 — Self-contained AGENTS.md

- **Decision**: `AGENTS.md` holds every working rule (git flow, commits, documentation, public repository rules) and is the only place where they are defined.

## 2026-11-28 — No history rewrite for old identifiers

- **Context**: old commits of the JMeter plan contain public IPs of EC2 instances that no longer exist and a local machine path.
- **Decision**: remove local machine paths from the current files and keep the history (no force-push); never add such data again ([AGENTS.md §1.4](../AGENTS.md#14-public-repository)).
- **Alternatives**: `git filter-repo` + force-push of `main` and `develop` and re-creating the 1.0.0 and 2.0.0 tags (breaks clones and the no-force-push rule).

## 2026-11-28 — Dependabot without Docker

- **Decision**: Dependabot tracks `pip` (`/src`) and `github-actions`, in one weekly grouped PR into `develop`.
- **Reason**: the Dockerfile's `FROM` takes the Python version from a build arg filled from `.python-version`.

## 2026-11-28 — Python version only in `.python-version`, `python:slim` base image

- **Context**: FastAPI 0.165 requires Python 3.11+; `ubuntu:22.04` ships 3.10.
- **Decision**: `.python-version` (3.14) is the single source; the Dockerfile requires `--build-arg PYTHON_VERSION` (no default) and uses `python:<version>-slim` plus `build-essential` for Darknet.

## 2026-11-28 — Pinned dependencies

- **Decision**: pin exact versions (`fastapi[standard]==…`, `pytest==…`); Dependabot proposes the updates.
