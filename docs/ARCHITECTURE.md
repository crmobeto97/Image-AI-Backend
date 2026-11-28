# Architecture — Image-AI-Backend

## 1. Overview

```
Image-AI-UI ──HTTP──▶ FastAPI (uvicorn, port 8000)
                         ├── /images  → files on disk (TEMP_DIR/<token>/raw|processed, metadata.json)
                         └── /detect  → config.MODEL (DarknetDetector) → ./darknet detect … → predictions.jpg → processed/
```

## 2. Components

| Component | Path | Responsibility |
|-----------|------|----------------|
| App | `src/app/main.py` | FastAPI app, CORS, routers, `/` → `/docs` |
| Images routes | `src/app/routes/images.py` | Upload, list (with metadata), serve and delete images; token and path validation |
| Detect route | `src/app/routes/detect.py` | Runs `config.MODEL` over the session's raw `.jpg` images |
| Model route (legacy) | `src/app/routes/model.py` | Old direct Darknet call |
| Detector interface | `src/ia_model/base_detector.py` | `BaseDetector.detect(image_path)` |
| Darknet detector | `src/ia_model/darknet_detector.py` | Runs `./darknet detect cfg/yolov3.cfg yolov3.weights <image>` |
| Image utils | `src/utils/image_utils.py` | Moves the model output into `processed/` with the configured suffix |
| Config | `src/config.py` | Folders, model injection, model settings |

## 3. Data

No database. Per session: `TEMP_DIR/<token>/raw/`, `TEMP_DIR/<token>/processed/` and `TEMP_DIR/<token>/metadata.json` (original names and upload times). `TEMP_DIR` defaults to `/temp` inside the container and is not persisted.

## 4. Infrastructure

Docker image `python:<.python-version>-slim` with Darknet compiled and the YOLOv3 weights downloaded at build time. Deployed on EC2 by [Image-AI-Cloud-Infra](https://github.com/crmobeto97/Image-AI-Cloud-Infra) ([DEPLOYMENT.md](DEPLOYMENT.md)).

## 5. External services

| Service | Use |
|---------|-----|
| github.com/pjreddie/darknet | Darknet source, cloned at build time |
| data.pjreddie.com | YOLOv3 weights, downloaded at build time |
