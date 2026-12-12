from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_read_missing_item_returns_404():
    storage.clear()
    response = client.get("/items/999")
    assert response.status_code == 404


def test_empty_title_is_rejected_without_creating_item():
    storage.clear()
    response = client.post("/items", json={"title": ""})
    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_longest_valid_title_survives_round_trip():
    storage.clear()
    title = "я" * 200
    created = client.post("/items", json={"title": title})
    assert created.status_code == 201
    response = client.get(f"/items/{created.json()['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == title


def test_title_over_limit_is_rejected():
    storage.clear()
    response = client.post("/items", json={"title": "я" * 201})
    assert response.status_code == 422
