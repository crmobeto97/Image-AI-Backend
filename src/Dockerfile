# Python version comes from ../.python-version (single source of truth):
#   docker build --build-arg PYTHON_VERSION=$(cat ../.python-version) . -t python-1
ARG PYTHON_VERSION
FROM python:${PYTHON_VERSION}-slim

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=America/Mexico_City \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# tzdata for TZ; git, make, gcc and wget to build Darknet and fetch the YOLO weights
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata git build-essential wget ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /home

## Install code dependencies first to reuse the layer cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

## Copy code
COPY . .

## Build the YOLO model (Darknet)
WORKDIR /home/ia_model
RUN git clone https://github.com/pjreddie/darknet
WORKDIR /home/ia_model/darknet
RUN make
RUN wget https://data.pjreddie.com/files/yolov3.weights
WORKDIR /home

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
