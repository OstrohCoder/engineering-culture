# Пошук заявки за темою (issue #6)

## Завдання і промпт

Асистент: Claude (чат). Перед промптом я надіслав йому вивід `cat AGENTS.md src/app/main.py src/app/storage.py tests/test_filter.py`.

> Додай у GET /items пошук за текстом за issue #6: параметр q шукає підрядок у title без урахування регістру, працює разом із фільтром за статусом і сортуванням, порожній q не ламає відповідь. Пошук по опису не потрібен. Додай тести, зокрема на збіг у різних регістрах. Дотримуйся AGENTS.md: спершу план, потім малий diff, наявні тести не чіпай.

## Що видав асистент

План дослівно:

> **План:** у `src/app/main.py` додати в `list_items` необов'язковий параметр `q` і фільтрувати `title` через `casefold()` після фільтра за статусом і перед сортуванням. Тести винести в новий файл `tests/test_search.py`. `storage.py` та наявні тести не змінюються.

Код:

```diff
diff --git a/src/app/main.py b/src/app/main.py
index b4ea428..a2a9b93 100644
--- a/src/app/main.py
+++ b/src/app/main.py
@@ -35,10 +35,17 @@ def health() -> dict[str, str]:
 
 
 @app.get("/items", response_model=list[Item])
-def list_items(status: ItemStatus | None = None, sort: str = "created_at") -> list[Item]:
+def list_items(
+    status: ItemStatus | None = None,
+    sort: str = "created_at",
+    q: str | None = None,
+) -> list[Item]:
     items = storage.list_all()
     if status is not None:
         items = [item for item in items if item.status == status]
+    if q:
+        needle = q.casefold()
+        items = [item for item in items if needle in item.title.casefold()]
     newest_first = sort.startswith("-")
     field = sort.lstrip("-")
     if field != "created_at":
```

```python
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
```

## Що виправили руками

Код руками не правив. Застосував зміну, прогнав `make lint` і `make test`, перевірив на живому сервісі пошук `ПРИНТЕР` для заявки «Принтер не друкує».

## Де інструмент помилився

У цій фічі помилок я не знайшов. Помилка асистента була в патчі з кроку 4: `writer.write_row` замість `writer.writerow`. Вона виглядала переконливо, бо коментар поруч пояснював, що `write_row` сам екранує значення. `make lint` і `make test` були зелені, а експорт із записами віддавав 500.
