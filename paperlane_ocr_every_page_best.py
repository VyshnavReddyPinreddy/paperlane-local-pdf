"""Paperlane v1.7: OCR every PDF page with Tesseract tessdata_best (English).
Run in Paperlane project root on feature/pdf-tools-v1.7, after PDF to Text v3.
Works with either the original v3 UI or the subsequent UI-cleanup update.
"""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import urllib.request

MODEL_URL = 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/4.1.0/eng.traineddata'
MODEL_SHA = '8280aed0782fe27257a68ea10fe7ef324ca0f8d85bd2fd145d1c2b560bcb66ba'
MODEL_SIZE = 15400601
model_path = Path('tessdata/eng.traineddata')
js_path = Path('static/app.js')
engine_path = Path('engine.py')

if not js_path.is_file() or not engine_path.is_file():
    raise SystemExit('Run this updater from the Paperlane project root.')
b = subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True)
if b.returncode == 0 and b.stdout.strip() != 'feature/pdf-tools-v1.7':
    raise SystemExit('Please switch to feature/pdf-tools-v1.7 first.')

js = js_path.read_text(encoding='utf-8')
engine = engine_path.read_text(encoding='utf-8')
if "case 'pdf-text':" not in js or "elif tool == 'pdf-text':" not in engine:
    raise SystemExit('PDF to Text must already be installed (run the v3 updater first).')

# Replace only the PDF-to-Text settings. Supports the v3 UI, the UI-cleanup
# version, and the already-applied OCR-every-page version.
start = js.index("    case 'pdf-text':")
end = js.index("    case 'pdf-jpg':", start)
old_block = js[start:end]

if not any(marker in old_block for marker in (
    "name=\"text_mode\"", "selection('Extraction method','text_mode'",
    "selection('Text extraction','text_mode'",
)):
    raise RuntimeError('Unexpected PDF to Text settings. No files were changed.')

new_block = """    case 'pdf-text':
      s=selection('Text extraction','text_mode',[
        ['ocr','Read all text, including text in images'],
        ['direct','Selectable PDF text only (faster)']
      ],'ocr')+
      selection('Save extracted text as','text_output',[
        ['clipboard','Copy to clipboard'],
        ['download','Download TXT file']
      ],'clipboard')+
      '<div class="setting-note">The first option recognizes visible English text on every page using OCR. The faster option extracts existing selectable text only; text inside images is not detected. Processing stays on your device.</div>';
      break;
"""
js = js[:start] + new_block + js[end:]

# Confirm the existing processing engine supports both settings.
if "mode not in ('auto', 'direct', 'ocr')" not in engine:
    raise RuntimeError('The PDF-to-Text backend does not support direct and OCR modes.')
if "need_ocr = mode == 'ocr'" not in engine:
    raise RuntimeError('The PDF-to-Text OCR/direct mode dispatch was not found.')

# OCR quality: 300dpi helps recognition of small printed text.
needle = "flags=3, language='eng', dpi=200,"
if engine.count(needle) == 1:
    engine = engine.replace(needle, "flags=3, language='eng', dpi=300,", 1)
elif engine.count("flags=3, language='eng', dpi=300,") != 1:
    raise RuntimeError('Could not find the OCR DPI setting. No files were changed.')

# Clarify backend error message since the UI no longer offers 'Text only'.
engine = engine.replace(
    "'choose Text only.'",
    "'restore the English OCR model.'"
)
compile(engine, str(engine_path), 'exec')

# Download only after source checks pass, and verify exact pinned bytes.
if model_path.is_file() and hashlib.sha256(model_path.read_bytes()).hexdigest() == MODEL_SHA:
    print('Verified tessdata_best English model already installed.')
    payload = None
else:
    print('Fetching verified English tessdata_best model (14.7 MiB)...')
    try:
        request = urllib.request.Request(MODEL_URL, headers={'User-Agent': 'Paperlane/1.7'})
        with urllib.request.urlopen(request, timeout=90) as resp:
            payload = resp.read(MODEL_SIZE + 1)
    except Exception as e:
        raise SystemExit('Unable to download English model; no source files changed: ' + str(e))
    digest = hashlib.sha256(payload).hexdigest()
    if len(payload) != MODEL_SIZE or digest != MODEL_SHA:
        raise SystemExit('Downloaded model failed size/SHA-256 verification; nothing changed.')

# Write model, then source files. Running again is safe.
if payload is not None:
    model_path.parent.mkdir(parents=True, exist_ok=True)
    staging = model_path.with_name('eng.traineddata.tmp')
    staging.write_bytes(payload)
    os.replace(staging, model_path)
js_path.write_text(js, encoding='utf-8')
engine_path.write_text(engine, encoding='utf-8')
print('SUCCESS: OCR (default) + selectable text mode, English tessdata_best, 300 DPI for OCR.')
print('Updated: static/app.js, engine.py, tessdata/eng.traineddata')
print('Selectable text mode uses PyMuPDF directly without OCR.')
print('No additional Python OCR package is needed.')
print('Run: node --check static/app.js')
print('Run: python -m pytest tests -v')
print('Ensure tessdata is included when packaging the Windows installer.')
