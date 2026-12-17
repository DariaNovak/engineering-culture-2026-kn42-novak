from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_only_and_combines_with_status():
    storage.clear()
    for title, status in [("Новий Проєктор", "new"), ("ПРОЄКТОР", "done"), ("Екран", "new")]:
        response = client.post(
            "/items", json={"title": title, "status": status, "description": "проєктор"}
        )
        assert response.status_code == 201

    matches = client.get("/items", params={"q": "проєктор"}).json()
    assert [item["title"] for item in matches] == ["Новий Проєктор", "ПРОЄКТОР"]
    filtered = client.get("/items", params={"q": "проєктор", "status": "new"}).json()
    assert filtered == matches[:1]
    assert client.get("/items?q=").json() == client.get("/items").json()
