# Security — Image-AI-Backend

## 1. Secrets

- No secrets are used today. `.env`, `.env.*`, keys and Terraform files are ignored by git.
- This repository is public: see [AGENTS.md §1.4](../AGENTS.md#14-public-repository).

## 2. Authentication and authorization

There are no user accounts. Each client sends a UUID token; files are grouped by it. Anyone who knows a token can read and delete its files.

## 3. Security checks

- Tokens must be UUIDs; file names are resolved inside the session folder (no path traversal); uploads must have an image extension.
- `pr-checks` workflow: blocks secret files and runs gitleaks on every PR.
- CI workflow: pytest. Dependabot: one weekly PR with every dependency update.

## 4. Known gaps

| Gap | Impact | Status |
|-----|--------|--------|
| No authentication; the session UUID is the only key | Anyone with a UUID can read or delete its files | Open |
| CORS allows every origin with credentials (`src/app/main.py`) | Any site can call the API from a browser | Open |
| No upload size limit | Disk can be filled | Open |
| `/detect/` runs synchronously and all sessions share `predictions.jpg` | Slow requests; concurrent runs can mix outputs | Open |
| Plain HTTP | Traffic is not encrypted | Open |
| Container runs as root | Larger blast radius if compromised | Open |

## 5. Reporting a vulnerability

Open a GitHub security advisory in this repository (Security → Report a vulnerability). Do not open a public issue.
