# Paperlane — Local PDF Workspace

A clean, private PDF website that runs **entirely on your computer** through `http://127.0.0.1:8765`. Includes 18 PDF tools from the provided reference, excluding the crossed-out tools. No accounts, external API, telemetry, trial limits, file-count restrictions, or cloud uploads.

## Quick start on Windows

1. Extract this ZIP to a permanent folder. **Do not run it inside the ZIP.**
2. Install [Python 3.10 or newer](https://www.python.org/downloads/) if you do not already have it. During installation, enable **Add Python to PATH**.
3. Double-click **`START_WINDOWS.bat`**. The first launch creates a `.venv` folder and installs Python packages. Internet access is needed **only to download those packages on initial setup**.
4. Your browser opens at `http://127.0.0.1:8765`.
5. To close the application, close the command prompt window or press **Ctrl+C** in it.

### Local Office and HTML conversion (v1.4)

- **Word, PowerPoint, Excel:** Paperlane first tries locally installed LibreOffice. If missing or conversion fails, it uses the matching **installed desktop Microsoft Office application on Windows** through `pywin32` COM. Microsoft 365 web apps do not count as installed desktop applications.
- **HTML:** Paperlane tries LibreOffice first, then a locally installed Microsoft Edge/Chromium engine through Playwright. Playwright Python is installed by `requirements.txt`; Windows Edge usually needs no separate browser installation. If no Chromium-based engine is found, run `.venv\Scripts\python.exe -m playwright install chromium` once (downloads browser binaries).
- Both engines are **local**, without cloud-based conversion. Remote network resources are blocked in Chromium, and Paperlane strips common external HTML links/scripts before handing the HTML to the engine. For trusted documents only.
- **After updating an existing v1.2 installation**, run `.venv\Scripts\python.exe -m pip install -r requirements.txt` once, or use the updated Windows launcher which checks and installs missing dependencies.
- You can set `LIBREOFFICE_PATH` to the full path to `soffice.exe` if auto-detection fails.
- If neither local engine is available, the tool reports that it cannot convert the file. Conversion is not guaranteed to preserve every advanced formatting feature.


## Mac and Linux

Run `./START_MAC_LINUX.sh` in Terminal (or `bash START_MAC_LINUX.sh`). This creates a local Python virtual environment on first launch, then opens Paperlane. Install LibreOffice separately for Office/HTML conversions.

If Python venv support is missing on Ubuntu, install `python3-venv` through your package manager. If your browser does not open automatically, browse to `http://127.0.0.1:8765` yourself.

## Page editing changes in v1.2

- **Split, Remove, Extract:** accept one PDF only.
- **Remove:** click thumbnails to toggle red crossed-out pages, or type ranges; both stay synchronized.
- **Extract:** leave page ranges empty, or click **Extract all pages**, to export all pages.
- **Organize:** select multiple PDFs, drag pages from any file to any position, rotate or delete individual pages. All thumbnails load automatically before saving. The result is one combined PDF.
- Home page: compact privacy / no file-count limit messaging, with the tools directly underneath.

## The included tools

| Group | Tools |
| --- | --- |
| Organize PDF | Merge PDF, Split PDF, Remove pages, Extract pages, Organize PDF, Scan to PDF |
| Optimize PDF | Compress PDF |
| Convert to PDF | JPG to PDF, Word to PDF, PowerPoint to PDF, Excel to PDF, HTML to PDF |
| Convert from PDF | PDF to JPG |
| Edit PDF | Rotate PDF, Add page numbers, Add watermark, Crop PDF |
| PDF Security | Unlock PDF, Protect PDF |

**Batch processing:** Most remaining tools accept multiple files. Merge combines PDFs; Organize combines selected pages from multiple sources. Split, Remove, and Extract intentionally accept just one PDF. The organizer downloads page thumbnails in small batches automatically; large documents may take longer to preview.

### Important accuracy/format notes

- **Compress PDF:** Lossless mode rearranges/compresses PDF structures; balanced/strong additionally downsample and recompress compatible embedded photographic images. Text and vector objects remain searchable and selectable. Sometimes output cannot be made smaller; compression is not a guarantee.
- **Scan to PDF:** Combines images/camera photos into PDF. Does **not** communicate directly with a USB flatbed scanner or perform OCR.
- **Convert Word/PowerPoint/Excel:** Uses LibreOffice first, then installed Microsoft Office on Windows. Fonts and complex layouts can vary between engines.
- **HTML to PDF:** Uses LibreOffice first, then local Edge/Chromium print-to-PDF. Scripts/iframes and common external references are stripped. Chromium requests to non-local URLs are blocked. For trusted HTML only.
- **Unlock PDF:** Requires the correct document password. This is **not** a password-cracking tool.
- **Protect PDF:** Uses AES-256 encryption. Use separate opening and owner passwords for meaningful permission restrictions. PDF permissions depend on the viewer respecting them; encryption is the important confidentiality control.
- **Watermarks/page numbers:** These overlay the existing pages. Existing digital signatures may be invalidated by modifications.

## Privacy and local processing

- The webserver binds **only to `127.0.0.1`** (loopback), not to your network interface or the Internet.
- No cloud endpoints, advertisements, telemetry, cookies, CDN fonts, or analytics appear in the source code.
- PDFs/documents and outputs are handled through a per-job folder in your **operating system's temporary directory**, using the local Python process. Preview uploads are deleted after rendering. Finished outputs remain in the temporary directory for up to **one hour** to allow re-downloading, and are removed when the server exits normally. A forced crash may leave temporary files until the OS clears them. For extremely sensitive documents, you may manually clear your OS temp folder once finished.
- The **first installation** downloads Python packages from PyPI when you run the startup script. Installing LibreOffice may also require downloading its installer. After setup, the PDF operations themselves need no network connection.
- No artificial quotas exist for files, pages, job count or daily operations. Actual processing is limited by your system's memory, disk space, and performance. Particularly large image/PDF conversions can take significant CPU and disk resources.

## Command line / development

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py --no-browser
```

Use `python app.py --port 8888` if the default port is busy. No `.env`, keys, database, or Node installation is needed.

### Files

```
Paperlane_Local_PDF/
├── app.py                 # localhost-only FastAPI HTTP application
├── engine.py              # PDF and image operations
├── conversion.py          # LibreOffice / Microsoft Office / Chromium fallback
├── static/
│   ├── index.html         # website
│   ├── style.css          # responsive design
│   ├── app.js             # tools, previews and download behavior
│   └── favicon.svg
├── requirements.txt       # local Python dependencies
├── START_WINDOWS.bat
├── START_MAC_LINUX.sh
├── tests/
│   └── test_engine.py
└── README.md
```

## Troubleshooting

**The browser says site cannot be reached** — Keep the command prompt open. Check startup errors. Only browse to `127.0.0.1:8765`, not some online address.

**Python not found** — Install Python 3.10+ and check Add Python to PATH. Restart your terminal.

**LibreOffice not detected** — On Windows, a matching installed Microsoft Office desktop application is used as a fallback. For HTML, local Edge/Chromium is used. Check that `pywin32` and `playwright` were installed via the updated requirements. Set `LIBREOFFICE_PATH` to a custom `soffice.exe` location if needed.

**Windows Defender/SmartScreen displays a warning** — The ZIP contains readable Python and JavaScript source code, not a signed `.exe`. You can inspect the files yourself before running. Do not disable your antivirus.

**PDF has a password** — Enter the known password in Tool settings. For files with different passwords, process them separately.

**Output isn't smaller / lossless compression grows** — Compression depends on the images, fonts and object structure of the original document; files may be minimally compressible.

**Browser tab closed** — Keep the command prompt open and visit `http://127.0.0.1:8765` again. The browser is the interface, the Python process is the engine.

## Release notes (v1.0)

This first version is a fully local web application, **not yet a bundled native Windows `.exe`**. A native desktop package can be built after you test the tool behavior and UI. No changes are needed to your sensitive documents or the network settings for normal use.

## Keeping the GitHub repository clean

Use the included `.gitignore`. If you accidentally committed your local Python environment and cache, remove them from Git tracking **without deleting local files**:

```bash
git rm -r --cached .venv __pycache__
git add .gitignore
git commit -m "Stop tracking local Python environment and cache"
git push origin main
```

These entries are no longer in the latest checkout but remain in historical commits unless history is separately rewritten.

## v1.4 changes

- Removed Crop PDF (18 remaining tools).
- Replaced the deprecated `import fitz` API with `import pymupdf as fitz` in the application and tests. The alias preserves the existing internal calls.
- Rotate PDF now supports clockwise and anticlockwise per-page controls, with a bulk mode retained.
- File selection confirmation appears inside the file drop zone immediately.
- Processing shows a spinner, upload percentage, and progress milestones from the local processing engine. For some conversions, intermediate percentages cannot be measured reliably, so progress can pause during rendering rather than inventing continuous updates.

Run tests with `python -m pytest tests -v`. Restart the Windows launcher and hard-refresh the page after replacing files.
