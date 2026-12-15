# Google Drive folder downloader

Download a full Google Drive folder, including all subfolders, or one file, with one command.
No clicking each file by hand.

## Website (easiest)

1. Start the local website:

   ```
   python server.py
   ```

2. Open `http://localhost:3000` in your browser.
3. Paste a link and click **Run**:
   - a Google Drive folder link (all files, subfolders included),
   - a Google Drive file link,
   - a MediaFire file link (the site gets the direct link for you),
   - a MEGA link (opens on the MEGA page; MEGA has no direct link).

You get a table of every file with its folder, a **Copy link** button, an **Open** button
and a **Download** button. **Copy all links** and **Download CSV** export the whole list.
A welcome popup shows the AnimX Tech WhatsApp and Telegram channels. The **[ QR CODE ]**
button in the chip row shows a QR code for the site link. The page uses `qrcode.min.js`
(qrcode-generator by Kazuhiko Arase, MIT License) to draw the QR code on your device.

## Script

1. In Google Drive, open the course folder or the file. Copy the address from the browser. It looks like:
   `https://drive.google.com/drive/folders/XXXXXXXXXXXX` or
   `https://drive.google.com/file/d/XXXXXXXXXXXX/view`
2. Run the script with that link (Python 3.10 or newer):

   ```
   python gdrive_download.py "https://drive.google.com/drive/folders/XXXXXXXXXXXX"
   ```

   The whole folder goes into the current directory, with the same folder names as on Drive.
   A file link saves that one file.
3. To choose where it goes:

   ```
   python gdrive_download.py "https://drive.google.com/drive/folders/XXXXXXXXXXXX" -o "D:\Courses"
   ```

The first run installs `gdown` (the download library) into a small private folder
`~/.gdrive_downloader_venv` in your home folder. It needs internet for that.

## Good to know

- **Stop and continue:** stop the download at any time. Run the same command again.
  Finished files are skipped and partial files resume.
- **Folder shared with a link:** the folder must be shared as "Anyone with the link"
  (Viewer is enough).
- **Private folder or file (your own account has access):** add your browser name, for example
  `--browser chrome` (or `edge`, `firefox`, `brave`...). This reads your Google login
  cookie from that browser. Log in to Google in that browser first.
- **Big courses:** Google may say "Too many users have viewed or downloaded this file".
  That is a Google quota limit. Wait and run the same command again.
- **Very large folders (many GB) with quota problems:** rclone or Google Drive for
  Desktop (sync) can be steadier. See below.

## No-code alternative

Install **Google Drive for Desktop**, open the shared folder link, click
"Add shortcut to Drive", then let Drive sync the folder to your computer.

## Run help

```
python gdrive_download.py --help
```
