# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Tuple

from backend.api import ApiApp
from backend.version_info import validate_backend_version, current_branch, expected_backend, actual_python


APP = ApiApp()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send(200, {"ok": True})

    def do_GET(self) -> None:  # noqa: N802
        code, payload = APP.handle("GET", self.path)
        self._send(code, payload)

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length) if length else b""
        code, payload = APP.handle("POST", self.path, body)
        self._send(code, payload)

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[backend] " + (fmt % args) + "\n")


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    host = "127.0.0.1"
    port = 8765
    if len(argv) >= 1:
        host = argv[0]
    if len(argv) >= 2:
        port = int(argv[1])

    expected, actual, ok = validate_backend_version()
    print("=================================================")
    print(" Data Engineering / ETL Pipeline — Backend")
    print("=================================================")
    print("Branch:", current_branch())
    print("Expected Backend: Python", expected)
    print("Actual Backend:   Python", actual)
    print("Version Validation:", "PASS" if ok else "FAIL")
    if not ok:
        print("FAIL FAST: backend Python version mismatch")
        return 2

    server = ThreadingHTTPServer((host, port), Handler)
    print("Backend API: http://%s:%s" % (host, port))
    print("Health:      http://%s:%s/health" % (host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
