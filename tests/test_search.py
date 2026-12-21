from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _titles(params: dict[str, str]) -> list[str]:
    return [item["title"] for item in client.get("/items", params=params).json()]


def _seed() -> None:
    storage.clear()
    client.post("/items", json={"title": "Принтер не друкує", "status": "new"})
    client.post("/items", json={"title": "Заміна ПРИНТЕРА", "status": "done"})
    client.post("/items", json={"title": "Немає мережі", "status": "done"})


def test_search_ignores_case():
    _seed()

    assert _titles({"q": "пРиНтЕр"}) == ["Принтер не друкує", "Заміна ПРИНТЕРА"]


def test_search_works_with_status_and_sort():
    _seed()

    assert _titles({"q": "принтер", "status": "done"}) == ["Заміна ПРИНТЕРА"]
    assert _titles({"q": "принтер", "sort": "-created_at"}) == [
        "Заміна ПРИНТЕРА",
        "Принтер не друкує",
    ]


def test_empty_search_returns_everything():
    _seed()

    assert len(_titles({"q": ""})) == 3
