import uuid

TOKEN = str(uuid.uuid4())
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


def upload(client, name="photo.png", content=PNG):
    return client.post("/images/raw", data={"token": TOKEN}, files=[("files", (name, content, "image/png"))])


def test_upload_creates_folder_and_returns_stored_files(client, tmp_path):
    response = upload(client)
    assert response.status_code == 200
    [stored] = response.json()["data"]
    assert stored["original_name"] == "photo.png"
    assert stored["filename"].endswith(".png")
    assert (tmp_path / TOKEN / "raw" / stored["filename"]).is_file()


def test_list_returns_metadata(client):
    stored = upload(client).json()["data"][0]
    response = client.get("/images/list", params={"uuid": TOKEN})
    assert response.status_code == 200
    [item] = response.json()["data"]
    assert item == {
        "filename": stored["filename"],
        "original_name": "photo.png",
        "type": "PNG",
        "size": len(PNG),
        "created_at": stored["uploaded_at"],
        "processed": False,
    }


def test_list_names_processed_file_after_its_source(client, tmp_path):
    stored = upload(client).json()["data"][0]
    processed_dir = tmp_path / TOKEN / "processed"
    processed_dir.mkdir(parents=True)
    stem = stored["filename"].rsplit(".", 1)[0]
    (processed_dir / f"{stem}-processed.jpg").write_bytes(b"x")
    items = client.get("/images/list", params={"uuid": TOKEN}).json()["data"]
    processed = next(i for i in items if i["processed"])
    assert processed["original_name"] == "photo-processed.jpg"


def test_list_empty_session(client):
    response = client.get("/images/list", params={"uuid": TOKEN})
    assert response.json()["data"] == []


def test_get_file_uses_matching_media_type(client):
    stored = upload(client).json()["data"][0]
    response = client.get("/images/file", params={"uuid": TOKEN, "status_process": False, "filename": stored["filename"]})
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content == PNG


def test_get_missing_file_returns_404(client):
    response = client.get("/images/file", params={"uuid": TOKEN, "status_process": False, "filename": "nope.png"})
    assert response.status_code == 404


def test_delete_file_removes_file_and_metadata(client, tmp_path):
    stored = upload(client).json()["data"][0]
    params = {"uuid": TOKEN, "status_process": False, "filename": stored["filename"]}
    assert client.delete("/images/file", params=params).status_code == 200
    assert not (tmp_path / TOKEN / "raw" / stored["filename"]).exists()
    assert client.get("/images/list", params={"uuid": TOKEN}).json()["data"] == []
    assert client.delete("/images/file", params=params).status_code == 404


def test_rejects_path_traversal_in_filename(client):
    for name in ["../metadata.json", "../../etc/passwd", "..", "a/b.png", "a\\b.png"]:
        response = client.get("/images/file", params={"uuid": TOKEN, "status_process": False, "filename": name})
        assert response.status_code == 400, name


def test_rejects_non_uuid_token(client):
    assert client.get("/images/list", params={"uuid": "../.."}).status_code == 400
    assert client.post("/images/raw", data={"token": "../x"}, files=[("files", ("a.png", PNG, "image/png"))]).status_code == 400


def test_rejects_non_image_upload(client):
    response = upload(client, name="script.sh", content=b"echo hi")
    assert response.status_code == 400
