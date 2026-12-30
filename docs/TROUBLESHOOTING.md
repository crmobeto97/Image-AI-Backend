# Troubleshooting — Image-AI-Backend

Record of every known problem: symptom → cause → fix → prevention. Entries are never replaced or moved.

## 1. `python3 -m venv` fails: ensurepip is not available

- **Symptom**: "The virtual environment was not created successfully because ensurepip is not available".
- **Cause**: the Debian/Ubuntu host lacks the `python3.X-venv` package.
- **Fix**: run the tests in a container ([TESTING §4](TESTING.md#4-how-to-run)), or install the package (`sudo apt install python3.X-venv`).

## 2. Docker build fails with `invalid reference format`

- **Symptom**: `failed to parse stage name "python:-slim": invalid reference format`.
- **Cause**: `docker build` ran without `--build-arg PYTHON_VERSION`.
- **Fix**: `docker build --build-arg PYTHON_VERSION=$(cat ../.python-version) . -t python-1` from `src/`.

## 3. FastAPI 0.165 does not install on the old image

- **Symptom**: pip cannot find a compatible FastAPI on `ubuntu:22.04`.
- **Cause**: FastAPI 0.165 requires Python 3.11+; Ubuntu 22.04 ships 3.10.
- **Fix**: base image `python:<.python-version>-slim` ([DECISIONS](DECISIONS.md)).

## 4. Docker Desktop cannot mount `/tmp`

- **Symptom**: `mounts denied: The path /tmp/... is not shared from the host`.
- **Cause**: Docker Desktop only shares configured host paths.
- **Fix**: keep `IMAGE_AI_TEMP_DIR` inside the container or mount a path under the home directory.

## 5. Uploads failed before the session folder existed

- **Symptom**: `POST /images/raw` returned 500 for a new token.
- **Cause**: the folder was only created by `GET /images/raw`.
- **Fix**: uploads create the folder (`mkdir(parents=True, exist_ok=True)`) since 2.0.0.

## 6. `test/run_test.sh` could not find the plan

- **Symptom**: JMeter reports that `Backend.jmx` does not exist.
- **Cause**: the script referenced an old plan name.
- **Fix**: the script runs `Flow_Base_Performance_Plan_Test.jmx` and writes the HTML report to `reports/html_<date>`.

## 7. Release PR into `main` cannot be merged

- **Symptom**: `gh pr merge` fails with "the base branch policy prohibits the merge".
- **Cause**: the `main` ruleset requires one code-owner approval.
- **Fix**: the repository owner merges the PR (admin bypass) in GitHub. Tag only after the PR shows `MERGED`.

## 8. `pr_checks.py` rejects the commit titles of Dependabot

- **Symptom**: the release check (`develop` → `main`) fails with "summary must start in lowercase" for `chore(deps): Bump ...`.
- **Cause**: Dependabot writes its own titles, and a commit already merged into `develop` cannot be reworded without a force-push.
- **Fix**: `check_commits` in `.github/scripts/pr_checks.py` skips the commits whose author is `dependabot[bot]`, since 2026-12-30.
