# Configuration — Image-AI-Backend

## 1. Environment variables

| Variable | Purpose | Example | Required |
|----------|---------|---------|----------|
| `IMAGE_AI_TEMP_DIR` | Root folder for the session images | `/data` | No (default `/temp`) |

## 2. Configuration files

| File | Purpose |
|------|---------|
| `.python-version` | Python version (single source of truth for Docker, CI and the test command) |
| `src/config.py` | `TEMP_DIR`, `RAW_FOLDER`, `PROCESSED_FOLDER`, `MODEL`, `GENERATED_FILENAME`, `MODEL_WORKING_DIR`, `OUTPUT_SUFFIX` |
| `src/requirements.txt` | Pinned runtime dependencies |
| `requirements-dev.txt` | Runtime + test dependencies |
| `src/app/main.py` | CORS settings |
| `network/create_docker_network.sh` | Shared Docker network `image-ia` (`10.0.0.0/24`) |

## 3. Secrets

The backend uses no secrets today. `.env`, `.env.*`, keys and Terraform files are ignored by git; never commit them (see [AGENTS.md §1.4](../AGENTS.md#14-public-repository)).
