"""Структуровані логи і лічильники для /metrics.

Кожен запит дає один рядок JSON у stdout. Лічильники живуть у пам'яті процесу
і після перезапуску починаються з нуля.
"""

import json
import logging
import math
import sys
import time
import uuid
from collections import Counter, deque
from contextvars import ContextVar
from datetime import datetime, timezone

from fastapi import APIRouter, Request

# Для p95 тримаємо лише останні запити: список тривалостей не росте безмежно.
DURATION_WINDOW = 1000

request_id_var: ContextVar[str] = ContextVar("request_id", default="")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        payload.update(getattr(record, "fields", {}))
        return json.dumps(payload, ensure_ascii=False)


def _setup_logger() -> logging.Logger:
    logger = logging.getLogger("app")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


logger = _setup_logger()


def log_event(level: int, event: str, **fields) -> None:
    """Пише одну подію одним рядком JSON. request_id береться з поточного запиту."""
    request_id = request_id_var.get()
    if request_id and "request_id" not in fields:
        fields = {"request_id": request_id, **fields}
    logger.log(level, event, extra={"fields": fields})


class Metrics:
    def __init__(self, window: int = DURATION_WINDOW) -> None:
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: Counter[str] = Counter()
        self._durations: deque[float] = deque(maxlen=window)

    def record(self, status: int, duration_ms: float) -> None:
        self.requests_total += 1
        if status >= 500:
            self.errors_total += 1
        self.status_codes[str(status)] += 1
        self._durations.append(duration_ms)

    def p95(self) -> float:
        if not self._durations:
            return 0.0
        ordered = sorted(self._durations)
        rank = math.ceil(len(ordered) * 95 / 100)
        return round(ordered[rank - 1], 2)

    def snapshot(self) -> dict:
        return {
            "requests_total": self.requests_total,
            "errors_total": self.errors_total,
            "status_codes": dict(sorted(self.status_codes.items())),
            "duration_ms_p95": self.p95(),
        }


metrics = Metrics()


def _level_for(status: int) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


def _elapsed_ms(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 2)


async def observe_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    request_id_var.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = _elapsed_ms(started)
        metrics.record(500, duration_ms)
        log_event(
            logging.ERROR,
            "request",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=duration_ms,
            exception=type(exc).__name__,
        )
        raise
    duration_ms = _elapsed_ms(started)
    metrics.record(response.status_code, duration_ms)
    log_event(
        _level_for(response.status_code),
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


metrics_router = APIRouter()


@metrics_router.get("/metrics")
async def read_metrics() -> dict:
    return metrics.snapshot()
