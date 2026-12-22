import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from tools.healthcheck import check


def start_server(status: int) -> HTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(status)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_live_service_is_healthy():
    server = start_server(200)
    try:
        assert check(f"http://127.0.0.1:{server.server_address[1]}") is True
    finally:
        server.shutdown()
        server.server_close()


def test_server_error_is_not_healthy():
    server = start_server(500)
    try:
        assert check(f"http://127.0.0.1:{server.server_address[1]}") is False
    finally:
        server.shutdown()
        server.server_close()


def test_dead_port_is_not_healthy():
    server = HTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    port = server.server_address[1]
    server.server_close()

    assert check(f"http://127.0.0.1:{port}") is False
