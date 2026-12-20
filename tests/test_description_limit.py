import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

LIMIT = 2000


@pytest.fixture()
def client():
    storage.clear()
    yield TestClient(app)
    storage.clear()


def test_description_at_the_limit_is_accepted(client):
    response = client.post("/items", json={"title": "Проєктор", "description": "а" * LIMIT})

    assert response.status_code == 201


def test_description_over_the_limit_is_rejected(client):
    response = client.post("/items", json={"title": "Проєктор", "description": "а" * (LIMIT + 1)})

    assert response.status_code == 422


def test_patch_description_over_the_limit_is_rejected(client):
    created = client.post("/items", json={"title": "Проєктор"}).json()

    response = client.patch(f"/items/{created['id']}", json={"description": "а" * (LIMIT + 1)})

    assert response.status_code == 422
