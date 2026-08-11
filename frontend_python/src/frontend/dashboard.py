# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from frontend.version_info import (
    actual_python,
    current_branch,
    load_versions,
    validate_frontend_version,
)


WEB_DIR = Path(__file__).resolve().parent / "web"


class DashboardHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, backend_url: str = "http://127.0.0.1:8765", **kwargs):
        self.backend_url = backend_url
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/index.html"):
            versions = load_versions()
            html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
            html = html.replace("__FE_VERSION__", actual_python())
            html = html.replace("__BRANCH__", current_branch())
            html = html.replace("http://127.0.0.1:8765", self.backend_url)
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/version.json":
            payload = {
                "branch": current_branch(),
                "frontend_python": actual_python(),
                "expected_frontend_python": load_versions().get("frontend_python"),
                "backend_url": self.backend_url,
            }
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return SimpleHTTPRequestHandler.do_GET(self)

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[frontend] " + (fmt % args) + "\n")


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    host = "127.0.0.1"
    port = 8766
    backend_url = "http://127.0.0.1:8765"
    if len(argv) >= 1:
        host = argv[0]
    if len(argv) >= 2:
        port = int(argv[1])
    if len(argv) >= 3:
        backend_url = argv[2]

    expected, actual, ok = validate_frontend_version()
    print("=================================================")
    print(" Data Engineering / ETL Pipeline — Frontend")
    print("=================================================")
    print("Branch:", current_branch())
    print("Expected Frontend: Python", expected)
    print("Actual Frontend:   Python", actual)
    print("Version Validation:", "PASS" if ok else "FAIL")
    if not ok:
        print("FAIL FAST: frontend Python version mismatch")
        return 2

    handler = partial(DashboardHandler, backend_url=backend_url)
    server = ThreadingHTTPServer((host, port), handler)
    print("Dashboard: http://%s:%s" % (host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
