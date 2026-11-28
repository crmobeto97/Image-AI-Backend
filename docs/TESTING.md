# Testing — Image-AI-Backend

## 1. Overview

| Suite | Location | Tool |
|-------|----------|------|
| Unit / API tests | `tests/` | pytest + FastAPI `TestClient` |
| Performance | `test/` | JMeter ([test/README.md](../test/README.md)) |

## 2. Strategy and rules

- Every change passes the unit tests before merging into `develop`.
- A `fix` commit ships with a regression test (enforced by `pr_checks.py`).
- Every endpoint change updates its tests in `tests/` and [API.md](API.md).
- Tests use a temporary `TEMP_DIR` (`tests/conftest.py` patches `config.TEMP_DIR`) and never call the model.
- Coverage target: TBD.

## 3. Test layout

- `tests/conftest.py`: adds `src/` to `sys.path` and provides the `client` fixture.
- `tests/test_images.py`: upload, list, file media type, delete, path traversal, token validation, non-image uploads.

## 4. How to run

Unit tests run in a throwaway container with the Python version from `.python-version`, from the repository root:

```bash
docker run --rm -v "$PWD":/app:ro -w /app -e PYTHONDONTWRITEBYTECODE=1 "python:$(cat .python-version)-slim" sh -c "pip install -q -r requirements-dev.txt && python -m pytest tests -q -p no:cacheprovider"
```

Performance tests: install JMeter, start the backend, set the `PublicIP` variable of `test/Flow_Base_Performance_Plan_Test.jmx` to the backend host and run `bash test/run_test.sh` from `test/`.

## 5. End-to-end tests on staging

N/A — there is no staging environment.

## 6. CI

| Workflow | When | What |
|----------|------|------|
| `CI` (`.github/workflows/ci.yml`) | PRs into `main`/`develop`, pushes to `develop` | pytest on the Python version from `.python-version` |
| `PR checks` (`.github/workflows/pr-checks.yml`) | PRs into `main`/`develop` | `pr_checks.py` and gitleaks |

## 7. Test data

Sample images in `test/images/` and their names in `test/ImageName.csv`. Unit tests generate their own PNG bytes.
