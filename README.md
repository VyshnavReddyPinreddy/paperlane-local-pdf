# 📄 Paperlane

**Simple, private PDF tools that run on your computer.**

Paperlane is a free, local PDF toolkit to merge, split, organize, convert, compress, edit, and protect your PDFs.

No accounts, subscriptions, cloud uploads, or daily usage limits.

<img width="1896" height="3569" alt="image" src="https://github.com/user-attachments/assets/e9c1281c-b071-44fe-9c8c-3f72368d7020" />

## 📥 Download Paperlane

**Windows 10/11 (64-bit)**

### [⬇ Download Paperlane for Windows](https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf/releases/latest/download/Paperlane-Setup.exe)

1. Download **Paperlane-Setup.exe** using the link above.
2. Run the installer and follow the instructions.
3. Launch Paperlane from the Start Menu or desktop shortcut.

Paperlane automatically opens in your default browser and processes files locally in the background.

**No Python or development tools required.**

For version details and previous downloads, visit [GitHub Releases](https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf/releases).

## 🛠️ Available Tools

Paperlane offers **21 PDF tools**.

| Category | Tools |
|---|---|
| Organize PDF | Merge PDF, Split PDF, Remove Pages, Extract Pages, Organize PDF |
| Optimize PDF | Compress PDF |
| Convert to PDF | JPG to PDF, Word to PDF, PowerPoint to PDF, Excel to PDF, HTML to PDF |
| Convert from PDF | PDF to JPG, PDF to Text (English OCR) |
| Edit PDF | Rotate PDF, Crop PDF, Redact PDF, Add Page Numbers, Add Watermark |
| PDF Security | Unlock PDF, Protect PDF, Remove PDF Metadata |

### Highlights

- **English OCR:** Extract text from scanned PDFs entirely on your device.
- **Redact PDF:** Permanently remove selected content from a new PDF output.
- **Remove metadata:** Clear standard PDF properties and XMP metadata.
- **Drag and drop** files to upload them.
- **Preview PDFs and images** before processing.
- **Reorder files** before merging PDFs or converting images to PDF.
- **Organize individual pages** by rearranging, rotating, or removing them.
- **Batch processing** for supported tools.
- **No artificial file-count or daily limits.**

## 🔒 Privacy

Paperlane processes documents locally on your computer.

- No cloud uploads.
- No account or sign-in required.
- No internet connection needed for normal PDF operations.
- Temporary processing files are cleaned up during normal operation.

**Note:** Office and HTML conversions may require locally installed software such as LibreOffice, Microsoft Office, or a supported browser.

## 💻 Run from Source

This `main` branch contains the source-based local web application.

To run it manually, install Python 3.10 or newer, then:

```bash
git clone https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf.git
cd paperlane-local-pdf
python -m venv .venv
```

Activate the environment on Windows:

```cmd
.venv\Scripts\activate
```

Install dependencies and launch:

```bash
pip install -r requirements.txt
python app.py
```

Paperlane opens at `http://127.0.0.1:8765` in your browser. Keep the terminal running while using the source version.

For the packaged Windows application and installer source, see the [application-creation branch](https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf/tree/application-creation).

## 📌 About

Built with ChatGPT, maintained by [Vyshnav Reddy Pinreddy](https://github.com/VyshnavReddyPinreddy).

Feedback and bug reports are welcome through [GitHub Issues](https://github.com/VyshnavReddyPinreddy/paperlane-local-pdf/issues).
