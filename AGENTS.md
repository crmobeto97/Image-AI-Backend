# AGENTS.md — Image-AI-Backend

> **Read this document before anything else.** It holds every rule for working in this repository.

## 1. Working rules

These rules apply to every task in this repository (people and AI agents).

### 1.1 Language

- Commit messages and documentation (README, AGENTS, `docs/`, code comments) are in **English**.

### 1.2 Commits

[Conventional Commits](https://www.conventionalcommits.org/): `<type>(<optional scope>): <summary>`.

- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`, `perf`, `build`, `revert`.
- One logical change per commit; summary in imperative mood, lowercase, no trailing period, at most 72 characters.
- A `fix` commit ships with a regression test.

### 1.3 Git flow

1. **One branch per task**, created from `develop`: `<type>/<short-kebab-description>`
   (`feature/`, `fix/`, `docs/`, `chore/`, `ci/`, `refactor/`, `test/`, `perf/`, `build/`, `hotfix/`).
   Never work directly on `develop` or `main`.
2. **Merge locally** into `develop` with `git merge --no-ff <branch>` once the checks pass, then delete the branch.
3. **Run `.github/scripts/pr_checks.py` locally**: on the work branch before merging into `develop`,
   and as the release PR (`develop` → `main`) before every push. It must exit with code `0`
   ([commands](docs/COMMANDS.md#2-day-to-day-work)).
4. **Push only on "Close the changes"** ("Cerrar los cambios"): then push `develop`.
   Work branches are not pushed and no pull requests go into `develop`.
5. **`main` changes only through a pull request** `develop` → `main`, merged with a merge commit.
   Never push or force-push to `main`; never force-push `develop`.
6. **After the release PR is merged**: annotated tag `vX.Y.Z` on the merge commit in `main` and a
   GitHub Release with the [CHANGELOG](docs/CHANGELOG.md) entry.

### 1.4 Public repository

This repository is **public**. Never commit, in code, docs, tests or commit messages:

- credentials, tokens, keys, `.env` files, `*.tfvars` or Terraform state;
- real IP addresses, AWS account IDs, ARNs, key pair names or instance profiles;
- personal data: emails, full names, local paths (`/home/<user>`, `C:\Users\<user>`).

Write `TBD` or a placeholder such as `<backend-host>` instead. The `pr-checks` workflow runs gitleaks on every PR.

## 2. Start of session

1. Read [docs/STATUS.md](docs/STATUS.md): current state, next step, blockers.
2. Check it against git: `git status` and `git log -5`.
3. Use the commands in [docs/COMMANDS.md](docs/COMMANDS.md); don't invent new ones.

## 3. Project overview

FastAPI backend of Image-AI. It stores the images of each anonymous session (grouped by a UUID token) on disk, lists them with their metadata, serves and deletes them, and runs the YOLOv3 object detector (Darknet) over the raw images. [Image-AI-UI](https://github.com/crmobeto97/Image-AI-UI) is its client and [Image-AI-Cloud-Infra](https://github.com/crmobeto97/Image-AI-Cloud-Infra) deploys it. Endpoints: [docs/API.md](docs/API.md).

Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 4. Folder layout

```
Image-AI-Backend/
├── .github/            # PR template, pr-checks + CI workflows, dependabot
├── docs/               # project documentation
├── network/            # shared Docker network script
├── src/
│   ├── app/            # FastAPI app (main.py) and routes
│   ├── ia_model/       # detector interface and Darknet implementation
│   ├── utils/          # image helpers
│   ├── config.py       # folders and model configuration
│   ├── requirements.txt
│   └── Dockerfile
├── tests/              # pytest unit tests
├── test/               # JMeter performance plan
├── requirements-dev.txt
├── .python-version     # Python version (single source of truth)
├── AGENTS.md
├── CLAUDE.md
└── README.md
```

## 5. Build, test and lint

[docs/COMMANDS.md](docs/COMMANDS.md) is the **quick reference** for day-to-day commands. It is **not** the source of truth: for details go to the [README](README.md#quick-start), [TESTING](docs/TESTING.md), [DEPLOYMENT](docs/DEPLOYMENT.md) or [TROUBLESHOOTING](docs/TROUBLESHOOTING.md). A new command goes into its source document **and** into COMMANDS, in the same commit.

| Task | Where |
|------|-------|
| Day-to-day Git flow | [docs/COMMANDS.md §2](docs/COMMANDS.md#2-day-to-day-work) |
| Run locally | [docs/COMMANDS.md §3](docs/COMMANDS.md#3-run-locally) |
| Unit tests | [docs/COMMANDS.md §4](docs/COMMANDS.md#4-tests-and-qa) |
| Deploy | [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) |

All checks must pass before merging into `develop`. Rules: [docs/TESTING.md](docs/TESTING.md).

## 6. Code style

- Language / version: Python from [`.python-version`](.python-version); FastAPI.
- Formatter / linter: none configured yet (TBD); follow PEP 8 and keep the style of the surrounding code.
- Naming: `snake_case` for functions, variables and modules; `PascalCase` for classes; one router module per resource in `src/app/routes/`.
- Paths built from user input always go through `_safe_file` / `_user_dir` in `src/app/routes/images.py` (UUID token, no path separators).
- API messages are in Spanish (product language); code, comments and docs are in English.
- Keep the existing line endings of each file (several files use CRLF).

## 7. Project-specific rules

- The Python version lives **only** in `.python-version`; the Dockerfile requires `--build-arg PYTHON_VERSION` ([DECISIONS](docs/DECISIONS.md)).
- Dependencies are pinned in `src/requirements.txt` and `requirements-dev.txt`.
- pytest and Docker builds run inside containers (`python:<.python-version>-slim`); when an AI agent does the work, a background agent runs them.
- Every endpoint change updates [docs/API.md](docs/API.md) and the tests in `tests/`.
- Image-AI-UI depends on this API: breaking changes need a coordinated UI release.

## 8. End of task

Before merging into `develop`, update:

- [docs/STATUS.md](docs/STATUS.md): always.
- [docs/CHANGELOG.md](docs/CHANGELOG.md): under `[Unreleased]`.
- [docs/DECISIONS.md](docs/DECISIONS.md): if a decision was taken.
- The source of any command you added or changed ([README](README.md), [docs/TESTING.md](docs/TESTING.md), [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md), [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)) **and** its extract in [docs/COMMANDS.md](docs/COMMANDS.md).
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/SECURITY.md](docs/SECURITY.md): if they changed.
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md): **every** problem you hit, solved or not, with its full fix. Entries are never replaced.
