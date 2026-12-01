from unittest.mock import MagicMock

import pg8000.dbapi
import pytest
from fastapi.testclient import TestClient

from src.my_rest_api.main import app

client = TestClient(app)

@pytest.fixture
def connection(monkeypatch):
    monkeypatch.delenv("DB_PASSWORD_FILE", raising=False)
    monkeypatch.setenv("DB_PASSWORD", "test-password")

    db = MagicMock()
    monkeypatch.setattr(pg8000.dbapi, "connect", MagicMock(return_value=db))
    return db

def test_create_note(connection):
    cursor = connection.cursor.return_value
    cursor.fetchone.return_value = (7,)

    response = client.post("/notes", json={"text": "Lab 7 test"})

    assert response.status_code == 201
    assert response.json() == {"id": 7, "text": "Lab 7 test"}
    connection.commit.assert_called_once()

def test_read_note(connection):
    cursor = connection.cursor.return_value
    cursor.fetchone.return_value = (7, "Lab 7 test")

    response = client.get("/notes/7")

    assert response.status_code == 200
    assert response.json() == {"id": 7, "text": "Lab 7 test"}

def test_read_missing_note(connection):
    connection.cursor.return_value.fetchone.return_value = None

    response = client.get("/notes/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Note not found"}
