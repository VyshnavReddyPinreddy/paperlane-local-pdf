# 📄 Paperlane

**Simple, private PDF tools that work on your computer.**

Paperlane helps you organize, convert, edit, compress, and protect PDF files — all in one place.

No accounts, subscriptions, cloud uploads, or daily limits.

## 📥 Download & Install

**Windows 10 / 11**

1. Go to the [Paperlane Releases](https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf/releases) page.
2. Download **`Paperlane-Setup.exe`** from the latest available application release.
3. Run the installer and follow the installation steps.
4. Open **Paperlane** from your desktop or Start Menu.

Paperlane will automatically open in your default browser and run locally in the background.

**You don't need to install Python, VS Code, or any other development tools.**

> **Note:** The Windows installer will be available once the desktop application is built, tested, and published as a GitHub Release.

## 🛠️ Available Tools

Paperlane currently offers **17 PDF tools**.

| Category | Tools |
|---|---|
| Organize PDF | Merge PDF, Split PDF, Remove Pages, Extract Pages, Organize PDF |
| Optimize PDF | Compress PDF |
| Convert to PDF | JPG to PDF, Word to PDF, PowerPoint to PDF, Excel to PDF, HTML to PDF |
| Convert from PDF | PDF to JPG |
| Edit PDF | Rotate PDF, Add Page Numbers, Add Watermark |
| PDF Security | Unlock PDF, Protect PDF |

### Additional Features

- **Drag and drop:** Easily add files to Paperlane.
- **File previews:** View PDF pages and selected images before processing.
- **Reordering:** Drag PDFs to change their merge order, or images to change their order in the resulting PDF.
- **Page organization:** Rearrange, rotate, and remove individual PDF pages.
- **Batch processing:** Process multiple files with supported tools.
- **Local processing:** Documents remain on your computer.
- **No artificial limits:** No daily usage limits or file-count quotas.

## 🔒 Privacy

Your files are processed locally using Paperlane's PDF engine.

- No account or sign-in required.
- No files uploaded to cloud servers.
- No internet connection required for normal PDF operations.
- Temporary processing files are cleaned up automatically during normal operation.

**Note:** Word, Excel, PowerPoint, and HTML conversions may require compatible software such as LibreOffice, Microsoft Office, or a supported browser installed on your computer.

## 💻 For Developers

Paperlane is built using:

- **Backend:** Python, FastAPI, PyMuPDF, Pillow
- **Frontend:** HTML, CSS, JavaScript
- **Windows packaging:** PyInstaller
- **Installer:** Inno Setup

To run Paperlane from source:

```bash
git clone https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf.git
cd paperlane-local-pdf
git switch application-creation
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies and launch:

```bash
pip install -r requirements.txt
python app.py
```

## 📌 Project

Built with ChatGPT, maintained by [Vyshnav Reddy Pinreddy](https://github.com/VyshnavReddyPinreddy).

Feedback, bug reports, and contributions are welcome through [GitHub Issues](https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf/issues).