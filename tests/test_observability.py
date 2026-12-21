import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, Metrics, metrics, observe_requests

REQUEST_FIELDS = {"ts", "level", "event", "request_id", "method", "path", "status", "duration_ms"}


class ListHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        self.lines.append(json.loads(self.format(record)))


@pytest.fixture()
def lines():
    handler = ListHandler()
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger("app")
    logger.addHandler(handler)
    yield handler.lines
    logger.removeHandler(handler)


@pytest.fixture()
def client():
    return TestClient(app)


def request_lines(lines):
    return [line for line in lines if line["event"] == "request"]


def test_request_line_has_all_fields(client, lines):
    response = client.get("/health")

    (line,) = request_lines(lines)
    assert REQUEST_FIELDS <= set(line)
    assert line["status"] == 200
    assert line["level"] == "info"
    assert line["request_id"] == response.headers["X-Request-ID"]


def test_request_ids_differ_between_requests(client):
    first = client.get("/health").headers["X-Request-ID"]
    second = client.get("/health").headers["X-Request-ID"]

    assert first != second


def test_client_error_is_logged_as_warning(client, lines):
    client.get("/items/999999")

    (line,) = request_lines(lines)
    assert line["status"] == 404
    assert line["level"] == "warning"


def test_unhandled_exception_is_logged_and_counted(lines):
    broken = FastAPI()
    broken.middleware("http")(observe_requests)

    @broken.get("/boom")
    def boom():
        raise RuntimeError("boom")

    errors_before = metrics.snapshot()["errors_total"]

    response = TestClient(broken, raise_server_exceptions=False).get("/boom")

    (line,) = request_lines(lines)
    assert response.status_code == 500
    assert line["status"] == 500
    assert line["level"] == "error"
    assert line["exception"] == "RuntimeError"
    assert metrics.snapshot()["errors_total"] == errors_before + 1


def test_counters_move_on_every_request(client):
    before = metrics.snapshot()

    client.get("/health")
    client.get("/health")
    client.get("/items/999999")

    after = metrics.snapshot()
    assert after["requests_total"] == before["requests_total"] + 3
    assert after["errors_total"] == before["errors_total"]
    assert after["status_codes"]["200"] == before["status_codes"].get("200", 0) + 2
    assert after["status_codes"]["404"] == before["status_codes"].get("404", 0) + 1


def test_metrics_endpoint_returns_required_keys(client):
    body = client.get("/metrics").json()

    assert {"requests_total", "errors_total", "status_codes", "duration_ms_p95"} <= set(body)


def test_p95_is_taken_from_recorded_durations():
    sample = Metrics()
    for value in range(1, 21):
        sample.record(200, float(value))

    assert sample.p95() == 19.0
