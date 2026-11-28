# Image-AI-Backend

FastAPI backend of Image-AI: stores the images of each anonymous session and runs an object-detection model (YOLOv3 on [Darknet](https://github.com/pjreddie/darknet)) over them.

Related repositories: [Image-AI-UI](https://github.com/crmobeto97/Image-AI-UI) (front-end) and [Image-AI-Cloud-Infra](https://github.com/crmobeto97/Image-AI-Cloud-Infra) (AWS infrastructure and deployment).

## Table of contents

- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Configuration](#configuration)
- [Switching the AI model](#switching-the-ai-model)
- [Quick start](#quick-start)
- [Documentation](#documentation)
- [License](#license)

---

## Tech stack

Python (version in [`.python-version`](.python-version)) · [FastAPI](https://fastapi.tiangolo.com) · Uvicorn · Darknet / YOLOv3 · Docker · pytest · JMeter (performance tests).

## Project structure

```
Image-AI-Backend/
├── network/                 # script that creates the shared Docker network
├── src/
│   ├── app/
│   │   ├── main.py          # FastAPI app, CORS, routers
│   │   └── routes/          # images.py, detect.py, model.py (legacy)
│   ├── ia_model/            # base_detector.py, darknet_detector.py (darknet/ is built in Docker)
│   ├── utils/               # image_utils.py
│   ├── config.py            # folders and model configuration
│   ├── requirements.txt
│   └── Dockerfile
├── tests/                   # pytest unit tests
├── test/                    # JMeter performance plan and sample images
├── requirements-dev.txt
└── .python-version          # Python version (single source of truth)
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Endpoints: [docs/API.md](docs/API.md).

## Configuration

All settings are centralized in `src/config.py`:

```python
TEMP_DIR = Path(os.getenv("IMAGE_AI_TEMP_DIR", "/temp"))
RAW_FOLDER = Path("raw")
PROCESSED_FOLDER = Path("processed")
MODEL = DarknetDetector()
GENERATED_FILENAME = "predictions.jpg"
MODEL_WORKING_DIR = Path("ia_model/darknet")
OUTPUT_SUFFIX = "-processed"
```

`IMAGE_AI_TEMP_DIR` overrides where images are stored. Full reference: [docs/CONFIGURATION.md](docs/CONFIGURATION.md).

The Python version lives **only** in [`.python-version`](.python-version): `pyenv` and `uv` read it locally, the Docker build receives it as `--build-arg PYTHON_VERSION=$(cat ../.python-version)` (the build fails without it) and CI and the test command use it too.

## Switching the AI model

The default model is YOLOv3 via [pjreddie/darknet](https://github.com/pjreddie/darknet).

1. **Update `src/Dockerfile`**: replace the "Build the YOLO model (Darknet)" block with the setup of your model, for example:

   ```dockerfile
   RUN git clone https://github.com/your-org/your-model.git
   WORKDIR /home/ia_model/your-model
   RUN make
   ```

2. **Create your detector class** in `src/ia_model/your_detector.py`, inheriting from `BaseDetector` (`base_detector.py`) and implementing `detect(image_path)`.
3. **Update `src/config.py`**:

   ```python
   from ia_model.your_detector import YourDetector
   MODEL = YourDetector()
   GENERATED_FILENAME = "output.jpg"
   MODEL_WORKING_DIR = Path("ia_model/your-model")
   OUTPUT_SUFFIX = "-result"
   ```

No change is needed in `detect.py`.

## Quick start

1. Create the shared Docker network once (name `image-ia`, subnet `10.0.0.0/24`):

   ```bash
   bash network/create_docker_network.sh
   ```

2. Build the image from `src/` (clones and compiles Darknet and downloads the YOLOv3 weights, about 240 MB):

   ```bash
   cd src
   docker build --build-arg PYTHON_VERSION=$(cat ../.python-version) . -t python-1
   ```

3. Run it in the background:

   ```bash
   docker run --rm -d --name backend --network image-ia --ip 10.0.0.3 -p 8000:8000 python-1
   ```

   Or start an interactive shell with the code mounted from the host (changes apply without rebuilding):

   ```bash
   docker run -it --rm --name backend --network image-ia --ip 10.0.0.3 -p 8000:8000 -v "$(pwd)":/home/realtime python-1 bash
   ```

   Inside the container, run `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload` from `/home/realtime/src`.

4. Open `http://localhost:8000/docs` (Swagger UI).

Flags: `--rm` removes the container when it stops, `-d` runs it in the background, `-it` opens an interactive session, `--name` names the container, `-p <host>:<container>` publishes a port. More: [docker container run](https://docs.docker.com/reference/cli/docker/container/run/#options).

## Documentation

- [AGENTS.md](AGENTS.md): working rules (read first)
- [API](docs/API.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Commands](docs/COMMANDS.md)
- [Configuration](docs/CONFIGURATION.md)
- [Testing](docs/TESTING.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Security](docs/SECURITY.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Decisions](docs/DECISIONS.md)
- [Changelog](docs/CHANGELOG.md)
- [Status](docs/STATUS.md)
- [JMeter performance tests](test/README.md)

## License

[MIT](LICENSE)
