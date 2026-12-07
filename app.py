"""Small HTTP arithmetic service for the CI/CD laboratory."""

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


def parse_integer(query, name):
    values = query.get(name, [])
    if len(values) != 1 or not re.fullmatch(r"[+-]?[0-9]{1,12}", values[0]):
        raise ValueError(f"{name} must be one integer with up to 12 digits")
    return int(values[0])


def add(a, b):
    return a + b


def multiply(a, b):
    return a * b


def subtract(a, b):
    return a - b


def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


OPERATIONS = {"/add": add, "/multiply": multiply, "/subtract": subtract, "/divide": divide}


def response_for(target):
    url = urlsplit(target)
    if url.path == "/health":
        payload = {"status": "ok"}
        if os.getenv("DEPLOY_ENV"):
            payload.update(environment=os.environ["DEPLOY_ENV"], release=os.getenv("RELEASE_SHA", "local"), configured=bool(os.getenv("LAB_MESSAGE")))
        return 200, payload
    if url.path == "/":
        return 200, {"service": "Math API", "routes": ["/health", *OPERATIONS]}
    operation = OPERATIONS.get(url.path)
    if operation is None:
        return 404, {"error": "Route not found"}
    try:
        query = parse_qs(url.query, keep_blank_values=True, max_num_fields=8)
        return 200, {"result": operation(parse_integer(query, "a"), parse_integer(query, "b"))}
    except ValueError as error:
        return 400, {"error": str(error)}


class MathHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def do_GET(self):
        status, payload = response_for(self.path)
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        if os.getenv("HTTP_ACCESS_LOG") == "1":
            super().log_message(format, *args)


class MathServer(ThreadingHTTPServer):
    request_queue_size = 128


def main():
    bind = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8080"))
    with MathServer((bind, port), MathHandler) as server:
        print(f"Math API listening on {bind}:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":  # pragma: no cover
    main()
