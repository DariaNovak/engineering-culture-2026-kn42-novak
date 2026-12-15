from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_description_limit_on_create():
    storage.clear()
    description = "я" * 2000
    payload = {"title": "Екран блимає", "description": description}
    created = client.post("/items", json=payload)
    assert created.status_code == 201
    assert created.json()["description"] == description

    rejected = client.post("/items", json={**payload, "description": description + "!"})
    assert rejected.status_code == 422
    assert client.get("/items").json() == [created.json()]


def test_description_limit_on_update():
    storage.clear()
    item = client.post("/items", json={"title": "Екран блимає"}).json()
    url = f"/items/{item['id']}"
    description = "я" * 2000
    updated = client.patch(url, json={"description": description})
    assert updated.status_code == 200
    assert updated.json()["description"] == description

    rejected = client.patch(url, json={"description": description + "!"})
    assert rejected.status_code == 422
    assert client.get(url).json() == updated.json()
