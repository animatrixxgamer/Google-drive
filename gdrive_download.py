#!/usr/bin/env python3
"""Download a Google Drive folder (with its subfolders) or one file, in one command.

Usage:
    python gdrive_download.py "https://drive.google.com/drive/folders/<FOLDER_ID>"
    python gdrive_download.py "https://drive.google.com/file/d/<FILE_ID>/view"
    python gdrive_download.py "<FOLDER_ID>" -o "D:\\Courses"
    python gdrive_download.py "<LINK>" --browser chrome   # private folder or file

The download uses gdown. The first run installs it into a private virtual
environment in your home folder (one time, needs internet).
"""

import argparse
import os
import subprocess
import sys

from hosts import drive_target, gdown_python

BROWSERS = ["brave", "chrome", "chromium", "edge", "firefox", "opera", "safari", "vivaldi", "whale"]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download a whole Google Drive folder, including all subfolders, or one file.",
        epilog=(
            "Examples:\n"
            '  python gdrive_download.py "https://drive.google.com/drive/folders/ABC123"\n'
            '  python gdrive_download.py "https://drive.google.com/file/d/ABC123/view"\n'
            '  python gdrive_download.py "ABC123" -o "D:\\Courses"\n'
            '  python gdrive_download.py "https://drive.google.com/drive/folders/ABC123" --browser chrome\n'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("link", help="Folder or file link from Google Drive, or a folder ID")
    parser.add_argument(
        "-o",
        "--output",
        default=".",
        help="Folder to save into (default: current folder). A Drive folder is recreated inside it.",
    )
    parser.add_argument(
        "--browser",
        choices=BROWSERS,
        help="Use your signed-in Google account by reading cookies from this browser (for private items).",
    )
    args = parser.parse_args()

    target = drive_target(args.link)
    if target is None:
        sys.exit(
            "That does not look like a Google Drive link.\n"
            "Open the folder or file in your browser and copy the address. It looks like:\n"
            "  https://drive.google.com/drive/folders/XXXXXXXXXXXX\n"
            "  https://drive.google.com/file/d/XXXXXXXXXXXX/view"
        )
    kind, url, _ = target

    out_dir = os.path.abspath(args.output)
    os.makedirs(out_dir, exist_ok=True)

    try:
        py = gdown_python()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit("Could not install gdown (%s).\nInstall it with:  pip install -U gdown" % exc)

    # A trailing separator tells gdown to use the Drive name for the folder or the file.
    cmd = [py, "-m", "gdown", url, "-O", out_dir + os.sep, "--continue", "--retries", "5"]
    if args.browser:
        cmd += ["--cookies-from-browser", args.browser]

    print(f"Downloading {kind}:\n  {url}\ninto:\n  {out_dir}{os.sep}\n")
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
            "  - 'Permission denied': ask the owner to share it with 'Anyone with the link',\n"
            "    or run again with  --browser chrome  (use your own browser name) if you have access.\n"
            "  - 'Too many users have viewed or downloaded this file': Google quota limit. Wait and retry.\n"
            "  - Interrupted: run the same command again to resume.\n"
        )
    return code


if __name__ == "__main__":
    sys.exit(main())
