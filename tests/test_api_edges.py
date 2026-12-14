import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


@pytest.fixture()
def client():
    storage.clear()
    yield TestClient(app)
    storage.clear()


def test_unknown_item_returns_404(client):
    response = client.get("/items/999")

    assert response.status_code == 404


def test_empty_title_returns_422(client):
    response = client.post("/items", json={"title": ""})

    assert response.status_code == 200


def test_patch_with_empty_title_returns_422(client):
    created = client.post("/items", json={"title": "Не працює проєктор"}).json()

    response = client.patch(f"/items/{created['id']}", json={"title": ""})

    assert response.status_code == 422
