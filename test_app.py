import io
import json
import os
import unittest
from unittest.mock import patch

from app import MathHandler, add, multiply, response_for, subtract


def request(target):
    class MemoryConnection:
        def makefile(self, mode, *_):
            assert mode == "rb"
            return io.BytesIO(f"GET {target} HTTP/1.0\r\n\r\n".encode("ascii"))

        def setsockopt(self, *_):
            pass

        def sendall(self, data):
            output.write(data)

    output = io.BytesIO()
    MathHandler(MemoryConnection(), ("127.0.0.1", 0), None)
    headers, body = output.getvalue().split(b"\r\n\r\n", 1)
    return int(headers.split()[1]), json.loads(body)


class MathTests(unittest.TestCase):
    def test_core_functions(self):
        self.assertEqual(add(20, 22), 42)
        self.assertEqual(multiply(-7, 6), -42)
        self.assertEqual(subtract(2, 9), -7)

    def test_every_endpoint(self):
        self.assertEqual(request("/health"), (200, {"status": "ok"}))
        self.assertIn("/subtract", request("/")[1]["routes"])
        self.assertEqual(request("/add?a=5&b=7"), (200, {"result": 12}))
        self.assertEqual(request("/multiply?a=6&b=7"), (200, {"result": 42}))
        self.assertEqual(request("/subtract?a=9&b=5"), (200, {"result": 4}))

    def test_boundaries(self):
        self.assertEqual(request("/multiply?a=999999999999&b=0"), (200, {"result": 0}))
        self.assertEqual(request("/add?a=%2B4&b=-7"), (200, {"result": -3}))

    def test_invalid_inputs(self):
        for query in ("a=&b=2", "a=1", "a=1&a=2&b=3", "a=%26&b=2", "a=1000000000000&b=1", "a=1&b=2&c=3&d=4&e=5&f=6&g=7&h=8&i=9"):
            with self.subTest(query=query):
                code, payload = request("/add?" + query)
                self.assertEqual(code, 400)
                self.assertIn("error", payload)

    def test_unknown_route_and_logging(self):
        self.assertEqual(response_for("/missing"), (404, {"error": "Route not found"}))
        with patch.dict(os.environ, {"HTTP_ACCESS_LOG": "1"}):
            with patch("http.server.BaseHTTPRequestHandler.log_message") as logger:
                request("/health")
                logger.assert_called_once()

    def test_health_configuration(self):
        with patch.dict(os.environ, {"DEPLOY_ENV": "staging", "RELEASE_SHA": "local-example", "LAB_MESSAGE": "test-fixture"}):
            status, data = request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"status": "ok", "environment": "staging", "release": "local-example", "configured": True})

    def test_divide_and_zero_divisor(self):
        self.assertEqual(request("/divide?a=7&b=2"), (200, {"result": 3.5}))
        self.assertEqual(request("/divide?a=7&b=0"), (400, {"error": "Cannot divide by zero"}))
