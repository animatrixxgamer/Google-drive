"""Shared helpers for the Drive downloader scripts."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

VENV_DIR = Path.home() / ".gdrive_downloader_venv"
FOLDER_ID_RE = re.compile(r"^[A-Za-z0-9_-]{10,}$")


def folder_url(value: str) -> str | None:
    """Return a folder URL from a link or a bare folder ID, or None if not a folder."""
    value = value.strip()
    if FOLDER_ID_RE.fullmatch(value):
        return f"https://drive.google.com/drive/folders/{value}"
    if "drive.google.com" not in value:
        return None
    match = re.search(r"/folders/([A-Za-z0-9_-]+)", value) or re.search(r"[?&]id=([A-Za-z0-9_-]+)", value)
    if match:
        return f"https://drive.google.com/drive/folders/{match.group(1)}"
    return None


def gdown_python() -> str:
    """Return a Python that has gdown, installing it into a private venv if needed."""
    py = str(VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    if not Path(py).exists():
        subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)
    if subprocess.run([py, "-c", "import gdown"], capture_output=True).returncode != 0:
        subprocess.run([py, "-m", "pip", "install", "--quiet", "--upgrade", "gdown"], check=True)
    return py


def list_files(url: str) -> list[dict]:
    """Return [{"id": ..., "path": ...}] for every file in the folder, subfolders included."""
    proc = subprocess.run(
        [gdown_python(), "-m", "gdown", url, "--json"],
        capture_output=True,
        text=True,
        timeout=600,
    )
    if proc.returncode != 0:
        lines = (proc.stderr or proc.stdout).strip().splitlines()
        raise RuntimeError(lines[-1] if lines else "Could not read the folder.")
    files = []
    for item in json.loads(proc.stdout):
        match = re.search(r"id=([A-Za-z0-9_-]+)", item["url"])
        if match:
            files.append({"id": match.group(1), "path": item["path"]})
    return files
