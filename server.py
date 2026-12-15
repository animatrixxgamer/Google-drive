#!/usr/bin/env python3
"""Local website: paste a Google Drive folder link, get a download link for each file.

Start it with:  python server.py
Then open:      http://localhost:3000
"""

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from drive import ID_RE, drive_target, file_name, gdown_python, list_files

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "3000"))


def file_links(file_id: str) -> dict:
    return {
        "view": f"https://drive.google.com/file/d/{file_id}/view",
        "download": f"https://drive.usercontent.google.com/download?id={file_id}&export=download&confirm=t",
    }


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
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            body = (ROOT / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/download":
            file_id = parse_qs(parsed.query).get("id", [""])[0]
            if not ID_RE.fullmatch(file_id):
                self.send_json(400, {"error": "Bad file id."})
                return
            self.send_response(302)
            self.send_header("Location", file_links(file_id)["download"])
            self.end_headers()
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

        target = drive_target(str(data.get("link", "")))
        if target is None:
            self.send_json(
                400,
                {
                    "error": "That is not a Google Drive folder or file link. Open it in your browser "
                    "and copy the address. It looks like https://drive.google.com/drive/folders/XXXXXXXX "
                    "or https://drive.google.com/file/d/XXXXXXXX/view"
                },
            )
            return
        kind, url, file_id = target

        try:
            files = [{"id": file_id, "path": file_name(file_id)}] if kind == "file" else list_files(url)
        except subprocess.TimeoutExpired:
            self.send_json(504, {"error": "Google Drive took too long to answer. Try again."})
            return
        except Exception as exc:  # noqa: BLE001 - show the reason to the user
            message = str(exc)
            if "permission" in message.lower():
                message = (
                    "Google Drive refused access. The folder must be shared as "
                    "'Anyone with the link', or you must have access with your account."
                )
            self.send_json(502, {"error": message})
            return

        result = []
        for item in files:
            folder, _, name = item["path"].replace("\\", "/").rpartition("/")
            result.append({"name": name, "folder": folder, **file_links(item["id"])})
        self.send_json(200, {"files": result})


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
