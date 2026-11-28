# Commands — Image-AI-Backend

> Practical summary of the day-to-day commands. **Not the source of truth**: each section links to it.

## 1. Index

| Topic | Commands | Source of truth |
|-------|----------|-----------------|
| Day-to-day work | [§2](#2-day-to-day-work) | [AGENTS.md §1.3](../AGENTS.md#13-git-flow) |
| Run locally | [§3](#3-run-locally) | [README](../README.md#quick-start) |
| Tests and QA | [§4](#4-tests-and-qa) | [TESTING.md](TESTING.md#4-how-to-run) |
| E2E on staging | N/A — there is no staging environment | — |
| Deploy | [§5](#5-deploy) | [DEPLOYMENT.md](DEPLOYMENT.md) |
| Troubleshooting | N/A — no recurring routines yet | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) |

---

## 2. Day-to-day work

Source: [AGENTS.md §1.3](../AGENTS.md#13-git-flow)

### 2.1 Start a task

Switch to the integration branch.

```bash
git checkout develop
```

Download the latest changes from the remote.

```bash
git pull origin develop
```

Create the work branch for this task.

```bash
git checkout -b feature/short-description
```

### 2.2 Commit

Choose, piece by piece, which changes go into the commit.

```bash
git add -p
```

Create the commit (Conventional Commits, in English).

```bash
git commit -m "feat(scope): short summary"
```

### 2.3 Merge locally into develop

Run the checks of §4 and update `docs/STATUS.md` and `docs/CHANGELOG.md` first.

Run the PR checks on the work branch; it must exit with code `0`.

```bash
BASE_SHA=$(git merge-base develop HEAD) HEAD_SHA=HEAD BASE_REF=develop HEAD_REF=$(git branch --show-current) PR_BODY="- [x] local run" python3 .github/scripts/pr_checks.py
```

Switch to `develop`.

```bash
git checkout develop
```

Merge the work branch, keeping a merge commit.

```bash
git merge --no-ff feature/short-description
```

Delete the merged work branch.

```bash
git branch -d feature/short-description
```

### 2.4 "Close the changes"

Download the remote branches, so `origin/main` is current.

```bash
git fetch origin
```

Run the PR checks as the release PR (`develop` → `main`); it must exit with code `0`.

```bash
BASE_SHA=$(git merge-base origin/main develop) HEAD_SHA=develop BASE_REF=main HEAD_REF=develop PR_BODY="- [x] local run" python3 .github/scripts/pr_checks.py
```

Upload `develop` to the remote. Only when the user says "Close the changes".

```bash
git push origin develop
```

### 2.5 Release to main

Open the release pull request from `develop` to `main` (never push to `main`).

```bash
gh pr create --base main --head develop --title "Release vX.Y.Z" --body-file .github/pull_request_template.md
```

After the merge, download `main`.

```bash
git fetch origin
```

Create the annotated tag on the merge commit.

```bash
git tag -a vX.Y.Z -m "vX.Y.Z" origin/main
```

Upload the tag.

```bash
git push origin vX.Y.Z
```

Create the GitHub Release with the CHANGELOG entry as notes.

```bash
gh release create vX.Y.Z --verify-tag --title vX.Y.Z --notes-file release-notes.md
```

---

## 3. Run locally

Source: [README — Quick start](../README.md#quick-start)

### 3.1 Network

Create the shared Docker network `image-ia` (once).

```bash
bash network/create_docker_network.sh
```

### 3.2 Build

Go to the folder that holds the Dockerfile.

```bash
cd src
```

Build the image with the Python version from `.python-version`.

```bash
docker build --build-arg PYTHON_VERSION=$(cat ../.python-version) . -t python-1
```

### 3.3 Run

Run the API in the background on the `image-ia` network.

```bash
docker run --rm -d --name backend --network image-ia --ip 10.0.0.3 -p 8000:8000 python-1
```

Stop the container.

```bash
docker stop backend
```

---

## 4. Tests and QA

Source: [TESTING.md](TESTING.md#4-how-to-run)

### 4.1 Unit tests

Run pytest in a throwaway container with the Python version from `.python-version` (from the repository root).

```bash
docker run --rm -v "$PWD":/app:ro -w /app -e PYTHONDONTWRITEBYTECODE=1 "python:$(cat .python-version)-slim" sh -c "pip install -q -r requirements-dev.txt && python -m pytest tests -q -p no:cacheprovider"
```

### 4.2 Performance tests

Go to the folder that holds the JMeter plan (requires JMeter; see [test/README.md](../test/README.md)).

```bash
cd test
```

Run the plan and write the HTML report to `reports/`.

```bash
bash run_test.sh
```

---

## 5. Deploy

Source: [DEPLOYMENT.md](DEPLOYMENT.md)

Deployment is done by [Image-AI-Cloud-Infra](https://github.com/crmobeto97/Image-AI-Cloud-Infra): its EC2 user data clones `main` of this repository and builds the image. There is no command to run from this repository.
