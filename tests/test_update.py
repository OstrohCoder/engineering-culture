import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


@pytest.fixture()
def client():
    storage.clear()
    yield TestClient(app)
    storage.clear()


def _create(client):
    return client.post(
        "/items",
        json={"title": "Не працює Wi-Fi", "description": "Аудиторія без мережі"},
    ).json()


def test_patch_changes_only_passed_fields(client):
    created = _create(client)

    response = client.patch(f"/items/{created['id']}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == created["title"]
    assert body["description"] == created["description"]


def test_patch_changes_title_and_description(client):
    created = _create(client)

    response = client.patch(
        f"/items/{created['id']}",
        json={"title": "Wi-Fi відновлено", "description": "Перевірено"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Wi-Fi відновлено"
    assert response.json()["description"] == "Перевірено"


def test_patch_unknown_id_returns_404(client):
    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404
    