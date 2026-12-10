from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def create(title: str, description: str = "") -> dict:
    return client.post("/items", json={"title": title, "description": description}).json()


def test_patch_status_only_keeps_title_and_description():
    storage.clear()
    item = create("Не працює проєктор", "Аудиторія 214")

    response = client.patch(f"/items/{item['id']}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Не працює проєктор"
    assert body["description"] == "Аудиторія 214"
    assert body["created_at"] == item["created_at"]
    assert client.get(f"/items/{item['id']}").json()["status"] == "in_progress"


def test_patch_changes_title_and_description():
    storage.clear()
    item = create("Клавіатура", "")

    body = client.patch(
        f"/items/{item['id']}",
        json={"title": "Зламана клавіатура", "description": "Комп'ютерний клас, місце 7"},
    ).json()

    assert body["title"] == "Зламана клавіатура"
    assert body["description"] == "Комп'ютерний клас, місце 7"
    assert body["status"] == "new"


def test_patch_missing_item_gives_404():
    storage.clear()

    assert client.patch("/items/999", json={"status": "done"}).status_code == 404


def test_patch_with_unknown_status_gives_422():
    storage.clear()
    item = create("Доступ до сервера")

    assert client.patch(f"/items/{item['id']}", json={"status": "lost"}).status_code == 422
