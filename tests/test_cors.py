from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from g1p import Guardrail
from g1p.server import create_handler


class TestCorsPolicy(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        guard = Guardrail.defaults(audit_enabled=True, audit_path=Path(self._tmp.name) / "audit.jsonl")
        self.httpd = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            create_handler(guard, audit_token="cors-test-token", cors_origins=["https://console.example.org"]),
        )
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self._tmp.cleanup()

    def test_allowed_origin_receives_cors_headers(self) -> None:
        request = urllib.request.Request(
            f"{self.base}/health",
            headers={"Origin": "https://console.example.org"},
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), "https://console.example.org")
            self.assertEqual(response.headers.get("Vary"), "Origin")

    def test_disallowed_origin_does_not_receive_cors_permission(self) -> None:
        request = urllib.request.Request(
            f"{self.base}/health",
            headers={"Origin": "https://attacker.example"},
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            self.assertIsNone(response.headers.get("Access-Control-Allow-Origin"))

    def test_preflight_allows_only_configured_origin(self) -> None:
        request = urllib.request.Request(
            f"{self.base}/g1p/check",
            method="OPTIONS",
            headers={
                "Origin": "https://console.example.org",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization,content-type",
            },
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            self.assertEqual(response.status, 204)
            self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), "https://console.example.org")
            self.assertIn("POST", response.headers.get("Access-Control-Allow-Methods", ""))
            self.assertIn("content-type", response.headers.get("Access-Control-Allow-Headers", "").lower())

    def test_preflight_rejects_unconfigured_origin(self) -> None:
        request = urllib.request.Request(
            f"{self.base}/g1p/check",
            method="OPTIONS",
            headers={
                "Origin": "https://attacker.example",
                "Access-Control-Request-Method": "POST",
            },
        )
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request, timeout=5)
        self.assertEqual(error.exception.code, 403)


if __name__ == "__main__":
    unittest.main()
