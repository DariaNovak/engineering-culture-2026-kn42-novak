"""Власні тести списку поверх тестів виклику: те, чого ті не покривають."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_unknown_status_gives_422_not_empty_list():
    storage.clear()
    client.post("/items", json={"title": "Нова", "status": "new"})

    assert client.get("/items?status=lost").status_code == 422


def test_filter_and_sort_work_together():
    storage.clear()
    client.post("/items", json={"title": "Перша готова", "status": "done"})
    client.post("/items", json={"title": "Нова", "status": "new"})
    client.post("/items", json={"title": "Друга готова", "status": "done"})

    titles = [item["title"] for item in client.get("/items?status=done&sort=-created_at").json()]

    assert titles == ["Друга готова", "Перша готова"]
