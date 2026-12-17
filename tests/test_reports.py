import csv
from io import StringIO

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item():
    storage.clear()
    titles = ['Кабінет, "А"', "Проєктор"]
    for title in titles:
        assert client.post("/items", json={"title": title}).status_code == 201

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = csv.DictReader(StringIO(response.text))
    assert rows.fieldnames == ["id", "title", "status", "created_at"]
    assert [row["title"] for row in rows] == titles


def test_export_does_not_write_files(tmp_path, monkeypatch):
    storage.clear()
    monkeypatch.chdir(tmp_path)
    response = client.get("/reports/export.csv", params={"filename": "../probe.csv"})
    assert response.status_code == 200
    assert not list(tmp_path.iterdir())
