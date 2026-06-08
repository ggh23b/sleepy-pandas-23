from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    from app import database

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")

    from app.main import app

    with TestClient(app) as c:
        yield c
