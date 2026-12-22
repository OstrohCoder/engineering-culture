"""Перевірка доступності: python3 tools/healthcheck.py http://127.0.0.1:8000

Стукає в /health сервісу. Код виходу 0, якщо відповідь 200, і 1 в усіх інших
випадках: сервіс не відповідає, відповів помилкою або завис довше за таймаут.
"""

import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 3


def check(base_url: str) -> bool:
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            return response.status == 200
    except (urllib.error.URLError, OSError, ValueError):
        return False


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Використання: healthcheck.py <адреса сервісу>", file=sys.stderr)
        return 2
    ok = check(argv[1])
    print(f"{argv[1]}: {'живий' if ok else 'не відповідає'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
