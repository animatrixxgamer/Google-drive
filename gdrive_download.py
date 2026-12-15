#!/usr/bin/env python3
"""Download a whole Google Drive folder (with its subfolders) in one command.

Usage:
    python gdrive_download.py "https://drive.google.com/drive/folders/<FOLDER_ID>"
    python gdrive_download.py "<FOLDER_ID>" -o "D:\\Courses"
    python gdrive_download.py "<FOLDER_LINK>" --browser chrome   # private folder

The download uses gdown. The first run installs it into a private virtual
environment in your home folder (one time, needs internet).
"""

import argparse
import os
import subprocess
import sys

from drive import folder_url, gdown_python

BROWSERS = ["brave", "chrome", "chromium", "edge", "firefox", "opera", "safari", "vivaldi", "whale"]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download an entire Google Drive folder, including all subfolders, in one command.",
        epilog=(
            "Examples:\n"
            '  python gdrive_download.py "https://drive.google.com/drive/folders/ABC123"\n'
            '  python gdrive_download.py "ABC123" -o "D:\\Courses"\n'
            '  python gdrive_download.py "https://drive.google.com/drive/folders/ABC123" --browser chrome\n'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("link", help="Folder link from Google Drive, or the folder ID")
    parser.add_argument(
        "-o",
        "--output",
        default=".",
        help="Folder to save into (default: current folder). The Drive folder is recreated inside it.",
    )
    parser.add_argument(
        "--browser",
        choices=BROWSERS,
        help="Use your signed-in Google account by reading cookies from this browser (for private folders).",
    )
    args = parser.parse_args()

    url = folder_url(args.link)
    if url is None:
        sys.exit(
            "That does not look like a Google Drive folder link.\n"
            "Open the folder in your browser and copy the address. It looks like:\n"
            "  https://drive.google.com/drive/folders/XXXXXXXXXXXX\n"
            "Tip: a link with /file/d/ is a file link, not a folder link."
        )

    out_dir = os.path.abspath(args.output)
    os.makedirs(out_dir, exist_ok=True)

    try:
        py = gdown_python()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit("Could not install gdown (%s).\nInstall it with:  pip install -U gdown" % exc)

    # A trailing separator tells gdown to create a subfolder named after the Drive folder.
    cmd = [py, "-m", "gdown", url, "-O", out_dir + os.sep, "--continue", "--retries", "5"]
    if args.browser:
        cmd += ["--cookies-from-browser", args.browser]

    print(f"Downloading:\n  {url}\ninto:\n  {out_dir}{os.sep}\n")
    print("You can stop and run the same command again. Finished files are skipped and partial files resume.\n")

    try:
        code = subprocess.run(cmd).returncode
    except KeyboardInterrupt:
        print("\nStopped. Run the same command again to continue.")
        return 130

    if code != 0:
        print(
            "\nDownload failed or some files were skipped.\n"
            "Common fixes:\n"
            "  - 'Permission denied': ask the owner to share the folder with 'Anyone with the link',\n"
            "    or run again with  --browser chrome  (use your own browser name) if you have access.\n"
            "  - 'Too many users have viewed or downloaded this file': Google quota limit. Wait and retry.\n"
            "  - Interrupted: run the same command again to resume.\n"
        )
    return code


if __name__ == "__main__":
    sys.exit(main())
