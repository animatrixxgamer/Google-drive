#!/usr/bin/env python3
"""Local website: paste a Google Drive, MediaFire, or MEGA link and get download links.

Start it with:  python server.py
Then open:      http://localhost:3000
"""

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from hosts import LinkError, gdown_python, resolve

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "3000"))


class Handler(BaseHTTPRequestHandler):
    server_version = "DriveLinker/1.0"

    def log_message(self, fmt, *args):  # keep the console quiet
        pass

    def send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html", "/qrcode.min.js"):
            name = "index.html" if path != "/qrcode.min.js" else "qrcode.min.js"
            ctype = "text/html" if name == "index.html" else "text/javascript"
            body = (ROOT / name).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_json(404, {"error": "Not found."})

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/list":
            self.send_json(404, {"error": "Not found."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(min(length, 10_000)) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Bad request."})
            return

        try:
            files = resolve(str(data.get("link", "")))
        except LinkError as exc:
            self.send_json(400, {"error": str(exc)})
            return
        self.send_json(200, {"files": files})


def main() -> None:
    try:
        gdown_python()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Could not prepare the download library: {exc}")
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Open http://localhost:{PORT} in your browser. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
