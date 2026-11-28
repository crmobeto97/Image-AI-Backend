# API — Image-AI-Backend

Base URL: `http://<backend-host>:8000/`. Interactive docs: `/docs` (Swagger UI; `/` redirects there).

Every session is identified by a UUID token (`uuid` query parameter or `token` form field). Tokens that are not UUIDs, and file names with path separators or `..`, are rejected with `400`. Files live in `TEMP_DIR/<token>/raw` and `TEMP_DIR/<token>/processed`; original names are kept in `TEMP_DIR/<token>/metadata.json`.

## Images (`/images`)

| Method | Path | Parameters | Response |
|--------|------|------------|----------|
| `POST` | `/images/raw` | form: `token`, `files[]` (images only: jpg, jpeg, png, gif, bmp, tiff, webp) | `{"message", "data": [{"filename", "original_name", "uploaded_at"}]}`; `400` for non-images |
| `GET` | `/images/list` | `uuid` | `{"status": true, "data": [{"filename", "original_name", "type", "size", "created_at", "processed"}]}`, newest first |
| `GET` | `/images/raw` | `uuid` | `{"status", "message", "data": [<file name>]}` (kept for compatibility) |
| `GET` | `/images/processed` | `uuid` | same as `/images/raw`, for processed images |
| `GET` | `/images/file` | `uuid`, `status_process` (`false` raw / `true` processed), `filename` | the file, with its real media type; `404` if missing |
| `DELETE` | `/images/file` | `uuid`, `status_process`, `filename` | `{"status": true, "message"}`; `404` if missing |
| `GET` / `POST` | `/images/` | legacy flat folder `TEMP_DIR/<token>` | not used by the UI |

## Detection (`/detect`)

| Method | Path | Parameters | Response |
|--------|------|------------|----------|
| `POST` | `/detect/` | form: `token` | list of per-image results; each raw `.jpg` is processed by `config.MODEL` and the output is saved as `<name>-processed.jpg` in `processed/` |

## Legacy (`/model`)

`POST /model/` is the original detection route that calls Darknet directly. It is still mounted but not used; prefer `/detect/`.

## Errors

| Status | When |
|--------|------|
| `400` | invalid token or file name, or a non-image upload |
| `404` | file or session folder not found |
| `500` | unexpected error (message in `detail`) |
