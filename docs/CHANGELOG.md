# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning: [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- GitHub Actions `checkout` and `setup-python` updated to v7.
- `pr_checks.py` skips the commits written by Dependabot in the commit format check.

## [2.0.1] - 2026-11-29

### Added

- Project rules and documentation: `AGENTS.md`, `CLAUDE.md` and `docs/` (API, architecture, commands, configuration, decisions, deployment, security, status, testing, troubleshooting).
- PR template, `pr-checks` workflow (branch flow, commit format, docs, secret files, gitleaks), CI workflow (pytest) and a grouped weekly Dependabot configuration.
- MIT license.

### Changed

- README restructured (stack, structure, configuration, model switching, quick start, documentation); the endpoint table moved to `docs/API.md`.

### Fixed

- `test/run_test.sh` pointed to a JMeter plan that does not exist.
- `test/README.md` linked to files that are not in this repository.

### Security

- `.gitignore` now covers `.env.*`, keys (`*.pem`, `*.key`) and Terraform variable/state files.
- Local machine paths removed from the JMeter plan (`test/Flow_Base_Performance_Plan_Test.jmx`); its file paths are now relative to `test/`.

## [2.0.0] - 2026-11-28

### Added

- `GET /images/list` with original name, type, size and creation date; `DELETE /images/file`.
- Uploads return the stored files; original names kept in a per-session `metadata.json`.
- pytest suite (10 tests).

### Changed

- The Python version lives only in `.python-version` (3.14); `docker build` requires `--build-arg PYTHON_VERSION`.
- Base image `python:3.14-slim` (was `ubuntu:22.04`); no `--reload` in the container.
- `fastapi[standard]==0.165.0` and `pytest==9.2.0` pinned; unused `python-dotenv` and obsolete `uuid` removed.
- `TEMP_DIR` configurable with `IMAGE_AI_TEMP_DIR`.

### Security

- Session tokens must be UUIDs and file names cannot contain path separators (path traversal in `/images/file`).
- Non-image uploads are rejected.

## [1.0.0] - 2026-11-28

### Added

- First major release: image upload, list of raw and processed images, file download, YOLOv3 detection through a pluggable detector, centralized `config.py`, Docker image and JMeter performance plan.
