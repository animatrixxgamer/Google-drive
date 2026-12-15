# Google Drive folder downloader

Download a full Google Drive folder, including all subfolders, or one file, with one command.
No clicking each file by hand.

## Public link

The site is live on Railway: <https://animx-downloader.up.railway.app/>

The QR code on the site uses this address. It does not change between visits.

## Deploy your own copy

### Railway

1. Push this folder to GitHub.
2. Open <https://railway.app/new> and pick **Deploy from GitHub repo**.
3. Choose the repo. Railway reads `Procfile` and runs `python server.py`.
4. In **Settings → Networking**, press **Generate Domain**.
5. Open the new link and press **[ ▦ QR CODE ]** to check that the QR code shows it.

### Render

The file `render.yaml` (a Render blueprint) sets the build and start commands.
The free plan sleeps after 15 minutes with no visitors. The next visit takes about a minute to wake up.

1. Push this folder to GitHub, branch `main`.
2. Open <https://dashboard.render.com/blueprints> and press **New Blueprint Instance**.
3. Connect your GitHub account and choose the repo `Google-drive`.
4. Press **Apply**. Render reads `render.yaml`, installs `requirements.txt` and starts `python server.py`.
5. Wait for the green **Live** mark. The link looks like `https://animx-downloader.onrender.com`.
6. To use your own name, open the service → **Settings → Custom Domain**, add the domain, and copy the CNAME record to your DNS.

No secrets or API keys are needed. The site stores no files.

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
and a **Download** button. **Copy all links** copies the whole list. **Download all** saves one
text file (`animx-download-links.txt`) with the name, folder and link of every file.
**Download CSV** saves the list as a spreadsheet file.
A welcome popup shows the AnimX Tech WhatsApp and Telegram channels. The **[ QR CODE ]**
button in the chip row shows a QR code for the site link. The page uses `qrcode.min.js`
(qrcode-generator by Kazuhiko Arase, MIT License) to draw the QR code on your device.
On localhost the QR code shows the local address. On a public link it shows that public address.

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
If `gdown` is already installed (for example from `requirements.txt` on Render), the script and the server use it directly.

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
