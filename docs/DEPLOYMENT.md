# Deployment — Image-AI-Backend

## 1. Overview

This repository does not deploy itself. [Image-AI-Cloud-Infra](https://github.com/crmobeto97/Image-AI-Cloud-Infra) creates an EC2 instance whose user data clones **`main`** of this repository, builds `src/Dockerfile` with `--build-arg PYTHON_VERSION=$(cat ../.python-version)`, compiles Darknet on the host, downloads the weights and runs the container on port 8000.

## 2. Environments

| Environment | How it runs |
|-------------|-------------|
| local | Docker on the `image-ia` network ([README](../README.md#quick-start)) |
| AWS (Terraform workspace) | Docker on EC2, built by the infra user data |

## 3. Release order

Release Image-AI-Cloud-Infra 1.1.0 or newer before (or together with) this repository's 2.0.0 or newer: the Dockerfile requires the `PYTHON_VERSION` build arg. Image-AI-UI 2.0.0 or newer requires this repository's 2.0.0 or newer.

## 4. Deploy steps

1. Release this repository to `main` ([COMMANDS §2.5](COMMANDS.md#25-release-to-main)).
2. Follow the deployment of [Image-AI-Cloud-Infra](https://github.com/crmobeto97/Image-AI-Cloud-Infra/blob/main/docs/DEPLOYMENT.md).

## 5. Smoke test

`http://<instance-public-ip>:8000/docs` opens the Swagger UI and `GET /images/list?uuid=<any-uuid>` returns `{"status": true, "data": []}`.

## 6. Rollback

Merge a revert into `main` (through a PR from `develop`) and recreate the instance. Uploaded images are lost when the container is replaced (no persistent storage).
