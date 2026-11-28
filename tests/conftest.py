import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture
def client(tmp_path, monkeypatch):
    import config
    from fastapi.testclient import TestClient
    from app.main import app

    monkeypatch.setattr(config, "TEMP_DIR", tmp_path)
    return TestClient(app)
