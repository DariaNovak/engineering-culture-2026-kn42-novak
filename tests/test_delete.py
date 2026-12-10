from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_deleted_item_disappears_from_list():
    storage.clear()
    item_id = client.post("/items", json={"title": "Двічі натиснули кнопку"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert all(item["id"] != item_id for item in client.get("/items").json())
    assert client.get(f"/items/{item_id}").status_code == 404


def test_second_delete_of_same_item_gives_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Не той helpdesk"}).json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404


def test_delete_of_missing_item_gives_404():
    storage.clear()

    assert client.delete("/items/999").status_code == 404
