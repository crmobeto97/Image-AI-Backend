import json
import mimetypes
import uuid as uuidlib
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

import config

router = APIRouter()

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"}
METADATA_FILE = "metadata.json"


# --- helpers -----------------------------------------------------------------

def _user_dir(token: str) -> Path:
    """Return the folder of a session token, rejecting anything that is not a UUID."""
    try:
        normalized = str(uuidlib.UUID(token))
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(status_code=400, detail="Token inválido")
    return config.TEMP_DIR / normalized


def _folder(token: str, processed: bool) -> Path:
    sub = config.PROCESSED_FOLDER if processed else config.RAW_FOLDER
    return _user_dir(token) / sub


def _safe_file(token: str, processed: bool, filename: str) -> Path:
    """Resolve a file inside the session folder, blocking path traversal."""
    if not filename or filename in {".", ".."} or Path(filename).name != filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Nombre de archivo inválido")
    folder = _folder(token, processed)
    path = (folder / filename).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise HTTPException(status_code=400, detail="Nombre de archivo inválido")
    return path


def _list_images(folder: Path) -> List[Path]:
    if not folder.exists():
        return []
    return [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS]


def _load_metadata(user_dir: Path) -> dict:
    path = user_dir / METADATA_FILE
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _save_metadata(user_dir: Path, metadata: dict) -> None:
    user_dir.mkdir(parents=True, exist_ok=True)
    tmp = user_dir / f"{METADATA_FILE}.tmp"
    tmp.write_text(json.dumps(metadata, ensure_ascii=False), encoding="utf-8")
    tmp.replace(user_dir / METADATA_FILE)


def _original_name(metadata: dict, filename: str) -> str:
    """Original upload name; processed files inherit it from their raw source."""
    entry = metadata.get(filename)
    if entry:
        return entry.get("original_name", filename)
    suffix = config.OUTPUT_SUFFIX
    stem = Path(filename).stem
    if stem.endswith(suffix):
        raw_stem = stem[: -len(suffix)]
        for stored, data in metadata.items():
            if Path(stored).stem == raw_stem:
                original = Path(data.get("original_name", stored))
                return f"{original.stem}{suffix}{Path(filename).suffix}"
    return filename


def _describe(path: Path, processed: bool, metadata: dict) -> dict:
    stat = path.stat()
    entry = metadata.get(path.name, {})
    created_at = entry.get("uploaded_at") or datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
    return {
        "filename": path.name,
        "original_name": _original_name(metadata, path.name),
        "type": path.suffix.lstrip(".").upper(),
        "size": stat.st_size,
        "created_at": created_at,
        "processed": processed,
    }


def _store_uploads(folder: Path, files: List[UploadFile]) -> List[dict]:
    folder.mkdir(parents=True, exist_ok=True)
    stored = []
    for file in files:
        extension = Path(file.filename or "").suffix.lower()
        if extension not in IMAGE_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Tipo de archivo no permitido: {file.filename}")
        new_filename = f"{uuidlib.uuid4()}{extension}"
        with open(folder / new_filename, "wb") as file_object:
            file_object.write(file.file.read())
        stored.append({
            "filename": new_filename,
            "original_name": Path(file.filename).name,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        })
    return stored


# --- legacy flat folder (TEMP_DIR/<token>) -------------------------------------

@router.get("/")
async def list_root_images(uuid: str = Query(..., title="UUID de la carpeta")):
    folder = _user_dir(uuid)
    return {"status": True, "message": "Carpeta encontrada", "data": [f.name for f in _list_images(folder)]}


@router.post("/")
def upload_root_images(token: str = Form(...), files: List[UploadFile] = File(...)):
    _store_uploads(_user_dir(token), files)
    return {"message": "Archivos guardados exitosamente"}


# --- raw / processed ---------------------------------------------------------

@router.get("/list")
async def list_images(uuid: str = Query(..., title="UUID de la carpeta")):
    """Raw and processed images with metadata, newest first."""
    user_dir = _user_dir(uuid)
    metadata = _load_metadata(user_dir)
    items = [_describe(p, False, metadata) for p in _list_images(_folder(uuid, False))]
    items += [_describe(p, True, metadata) for p in _list_images(_folder(uuid, True))]
    items.sort(key=lambda item: item["created_at"], reverse=True)
    return {"status": True, "data": items}


@router.get("/raw")
async def list_raw_images(uuid: str = Query(..., title="UUID de la carpeta")):
    return {"status": True, "message": "Carpeta encontrada", "data": [f.name for f in _list_images(_folder(uuid, False))]}


@router.post("/raw")
def upload_raw_images(token: str = Form(...), files: List[UploadFile] = File(...)):
    user_dir = _user_dir(token)
    stored = _store_uploads(_folder(token, False), files)
    metadata = _load_metadata(user_dir)
    for item in stored:
        metadata[item["filename"]] = {"original_name": item["original_name"], "uploaded_at": item["uploaded_at"]}
    _save_metadata(user_dir, metadata)
    return {"message": "Archivos guardados exitosamente", "data": stored}


@router.get("/processed")
async def list_processed_images(uuid: str = Query(..., title="UUID de la carpeta")):
    return {"status": True, "message": "Carpeta encontrada", "data": [f.name for f in _list_images(_folder(uuid, True))]}


@router.get("/file")
async def get_image_file(
    uuid: str = Query(..., title="UUID de la carpeta"),
    status_process: bool = Query(..., title="false = raw, true = processed"),
    filename: str = Query(..., title="nombre del archivo"),
):
    file_path = _safe_file(uuid, status_process, filename)
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    media_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    return FileResponse(path=file_path, media_type=media_type, filename=filename)


@router.delete("/file")
async def delete_image_file(
    uuid: str = Query(..., title="UUID de la carpeta"),
    status_process: bool = Query(..., title="false = raw, true = processed"),
    filename: str = Query(..., title="nombre del archivo"),
):
    file_path = _safe_file(uuid, status_process, filename)
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    file_path.unlink()
    user_dir = _user_dir(uuid)
    metadata = _load_metadata(user_dir)
    if metadata.pop(filename, None) is not None:
        _save_metadata(user_dir, metadata)
    return {"status": True, "message": "Archivo eliminado"}
