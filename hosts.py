"""Link helpers for Google Drive, MediaFire, and MEGA links."""

import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VENV_DIR = Path.home() / ".gdrive_downloader_venv"
ID_RE = re.compile(r"^[A-Za-z0-9_-]{10,}$")
DRIVE_DOWNLOAD = "https://drive.usercontent.google.com/download?id={id}&export=download&confirm=t"
MEDIAFIRE_RE = re.compile(r"^https?://(?:www\.)?mediafire\.com/(?:file|download)/[A-Za-z0-9]+")
MEGA_RE = re.compile(r"^https?://mega\.nz/(file|folder)/([A-Za-z0-9_-]+)")
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
HELP = (
    "That is not a Google Drive, MediaFire, or MEGA link.\n"
    "Copy the link from your browser address bar. It looks like:\n"
    "  https://drive.google.com/drive/folders/XXXXXXXXXXXX\n"
    "  https://drive.google.com/file/d/XXXXXXXXXXXX/view\n"
    "  https://www.mediafire.com/file/XXXXXXXX/name.zip/file\n"
    "  https://mega.nz/file/XXXXXXXX#YYYYYYYY"
)


class LinkError(Exception):
    """A problem with the link or the site. The text can be shown to the user."""


def drive_target(value: str) -> tuple[str, str, str] | None:
    """Return (kind, url, id) for a Drive folder or file link, or None.

    kind is "folder" or "file". A bare ID is treated as a folder ID.
    """
    value = value.strip()
    if ID_RE.fullmatch(value):
        return "folder", f"https://drive.google.com/drive/folders/{value}", value
    if "drive.google.com" not in value:
        return None
    match = re.search(r"/folders/([A-Za-z0-9_-]+)", value)
    if match:
        return "folder", f"https://drive.google.com/drive/folders/{match.group(1)}", match.group(1)
    match = re.search(r"/file/d/([A-Za-z0-9_-]+)", value) or re.search(r"[?&]id=([A-Za-z0-9_-]+)", value)
    if match:
        return "file", f"https://drive.google.com/file/d/{match.group(1)}/view", match.group(1)
    return None


def drive_row(file_id: str, name: str, folder: str = "") -> dict:
    return {
        "name": name,
        "folder": folder,
        "view": f"https://drive.google.com/file/d/{file_id}/view",
        "download": DRIVE_DOWNLOAD.format(id=file_id),
        "host": "drive",
    }


def file_name(file_id: str) -> str:
    """Return the Drive file name from Google, or "file" if Google does not say it."""
    request = urllib.request.Request(DRIVE_DOWNLOAD.format(id=file_id), method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            disposition = response.headers.get("Content-Disposition", "")
    except OSError:
        return "file"
    match = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', disposition)
    return urllib.parse.unquote(match.group(1)) if match else "file"


def gdown_python() -> str:
    """Return a Python that has gdown, installing it into a private venv if needed."""
    # Hosts like Render install gdown with requirements.txt. Use it if it is there.
    if subprocess.run([sys.executable, "-c", "import gdown"], capture_output=True).returncode == 0:
        return sys.executable
    py = str(VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    if not Path(py).exists():
        subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)
    if subprocess.run([py, "-c", "import gdown"], capture_output=True).returncode != 0:
        subprocess.run([py, "-m", "pip", "install", "--quiet", "--upgrade", "gdown"], check=True)
    return py


def list_files(url: str) -> list[dict]:
    """Return [{"id": ..., "path": ...}] for every file in a Drive folder, subfolders included."""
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


def resolve(value: str) -> list[dict]:
    """Return [{name, folder, view, download, host}] for a Drive, MediaFire, or MEGA link."""
    value = value.strip()

    target = drive_target(value)
    if target is not None:
        kind, url, file_id = target
        if kind == "file":
            return [drive_row(file_id, file_name(file_id))]
        try:
            items = list_files(url)
        except subprocess.TimeoutExpired:
            raise LinkError("Google Drive took too long to answer. Try again.") from None
        except RuntimeError as exc:
            message = str(exc)
            if "permission" in message.lower():
                message = "Google Drive refused access. The folder must be shared as 'Anyone with the link'."
            raise LinkError(message) from None
        rows = []
        for item in items:
            folder, _, name = item["path"].replace("\\", "/").rpartition("/")
            rows.append(drive_row(item["id"], name, folder))
        return rows

    if MEDIAFIRE_RE.match(value):
        return resolve_mediafire(value)

    match = MEGA_RE.match(value)
    if match:
        kind, node = match.groups()
        return [{
            "name": f"MEGA {kind} {node}",
            "folder": "",
            "view": value,
            "download": value,
            "host": "mega",
        }]

    raise LinkError(HELP)


def resolve_mediafire(url: str) -> list[dict]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            page = response.read().decode("utf-8", "replace")
    except OSError:
        raise LinkError("MediaFire did not answer. Try again.") from None

    tag = re.search(r'<a[^>]*id="downloadButton"[^>]*>', page)
    href = re.search(r'href="([^"]+)"', tag.group(0)) if tag else None
    if not href:
        raise LinkError("MediaFire did not give a download link. Check that the file link is public and correct.")
    direct = html.unescape(href.group(1))
    name = urllib.parse.unquote_plus(direct.rsplit("/", 1)[-1]) or "file"
    return [{"name": name, "folder": "", "view": url, "download": direct, "host": "mediafire"}]
