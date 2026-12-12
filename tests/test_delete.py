import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


@pytest.fixture()
def client():
    storage.clear()
    yield TestClient(app)
    storage.clear()


def test_delete_removes_item_from_list(client):
    created = client.post("/items", json={"title": "Принтер не друкує"}).json()

    response = client.delete(f"/items/{created['id']}")

    assert response.status_code == 204
    assert client.get("/items").json() == []


def test_repeated_delete_returns_404(client):
    created = client.post("/items", json={"title": "Зламаний проєктор"}).json()
    client.delete(f"/items/{created['id']}")

    response = client.delete(f"/items/{created['id']}")

    assert response.status_code == 404
    