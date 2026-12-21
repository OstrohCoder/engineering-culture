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

## Де логи

Сервіс пише в стандартний вивід. Під час `make run` і `docker run` без `-d` логи видно в тому самому терміналі. Для контейнера, запущеного без `--rm`:

```bash
docker ps -a
docker logs <ID контейнера>
```

Помилка старту видна в кінці логу рядком `RuntimeError`, наприклад про відсутню `APP_ENV`. З `--rm` контейнер зникає після зупинки разом із логами, тому читайте їх у терміналі.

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
