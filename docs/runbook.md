# Runbook

Кожна дія тут це команда, яку можна скопіювати.

## Як запустити

Локально з коду:

```bash
APP_ENV=local make run
```

З образу релізу:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/ostrohcoder/engineering-culture:v0.1.1
```

Щоб працювало зведення `/summary`, додайте до `docker run` параметр `-e INTERNAL_API_KEY=<ключ>`. Без нього `/summary` відповідає 503, решта сервісу працює.

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікується `{"status":"ok","version":"0.1.1"}`. Якщо відповіді немає:

```bash
docker ps
ss -ltnp | grep 8000
```

Перша команда показує, чи працює контейнер, друга, чи зайнятий порт 8000. Звільнити порт від чужих контейнерів:

```bash
docker stop $(docker ps -q)
```

### Сервіс віддає 500

Ознаки: у відповідях код 500, у `/metrics` росте `errors_total`, у логу рядки з `"level": "error"`.

```bash
curl -s http://127.0.0.1:8000/metrics
grep -m3 '"level": "error"' service.log
grep -c '"status": 500' service.log
```

Перший рядок помилки називає час (`ts`), шлях (`path`) і клас винятку (`exception`). Спершу повернути робочу версію, потім шукати причину: останній відомий добрий реліз запускається командою з [docs/rollback.md](rollback.md), а зміну, що викликала помилку, відкочують через `git revert` у гілці і pull request. Після відновлення:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000; echo $?
python3 tools/load.py --seconds 120
```

Нуль від `healthcheck.py` і звіт без рядка `500` означають, що аварію закрито. Проблеми, що проявляються лише з часом (як в [інциденті 2026-12-21](postmortems/2026-12-21-archive-window-zero-division.md)), короткі тести не ловлять: навантаження має тривати довше за 90 секунд.

## Де логи

Сервіс пише в стандартний вивід. Під час `make run` і `docker run` без `-d` логи видно в тому самому терміналі. Для контейнера, запущеного без `--rm`:

```bash
docker ps -a
docker logs <ID контейнера>
```

Помилка старту видна в кінці логу рядком `RuntimeError`, наприклад про відсутню `APP_ENV`. З `--rm` контейнер зникає після зупинки разом із логами, тому читайте їх у терміналі.

### Структуровані логи

Кожен запит це один рядок JSON у стандартному виводі: поля `ts`, `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`. Помилки клієнтів мають рівень `warning`, збої сервісу `error`. Відповідь містить заголовок `X-Request-ID`, за ним знаходять потрібний рядок.

```bash
make run > service.log 2>&1
grep '"level": "error"' service.log
grep '"request_id": "<request_id>"' service.log
```

### Стан сервісу

```bash
curl http://127.0.0.1:8000/metrics
```

Віддає лічильники `requests_total`, `errors_total`, розбивку за кодами відповіді і `duration_ms_p95`. Лічильники живуть у пам'яті процесу і після перезапуску починаються з нуля.

## Як відкотити реліз

Повна історія відкату з часом і логом: [docs/rollback.md](rollback.md). Відкат починається з команди, що запускає попередню версію:

```bash
docker run --rm -p 8000:8000 ghcr.io/ostrohcoder/engineering-culture:v0.1.0
curl http://127.0.0.1:8000/health
```

У відповіді має бути `"version":"0.1.0"`. Список наявних версій:

```bash
git tag -l 'v*' --sort=-v:refname
```
