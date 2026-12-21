from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    storage.clear()
    monkeypatch.setattr(reports, "EXPORT_DIR", str(tmp_path / "exports"))
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert "Перший" in response.text
    assert "Другий" in response.text


def test_export_rejects_path_outside_export_dir(tmp_path, monkeypatch):
    storage.clear()
    monkeypatch.setattr(reports, "EXPORT_DIR", str(tmp_path / "exports"))

    response = client.get("/reports/export.csv", params={"filename": "../outside.csv"})

    assert response.status_code == 422
    assert not (tmp_path / "outside.csv").exists()
