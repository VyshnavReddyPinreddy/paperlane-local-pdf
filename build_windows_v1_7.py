#!/usr/bin/env python3
"""Paperlane v1.7.0: prepare and build the Windows desktop installer.

Usage from the application-creation branch on Windows:
  python build_windows_v1_7.py --prepare
  python build_windows_v1_7.py --build

Only --prepare updates tracked source files. --build includes --prepare,
executes tests, builds a PyInstaller onedir app, runs isolated API/OCR smoke
checks against the packaged EXE, and compiles installer-output/Paperlane-Setup.exe
using Inno Setup 6. The script never uploads/publishes a GitHub release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

VERSION = "1.7.0"
EXPECTED_TOOLS = 21
ROOT = Path(__file__).resolve().parent
REPO = "VyshnavReddyPinreddy/paperlane-local-pdf"
LATEST = f"https://github.com/{REPO}/releases/latest/download/Paperlane-Setup.exe"


def run(cmd: list[str], *, check=True, **kwargs):
    print("\n> " + subprocess.list2cmdline([str(x) for x in cmd]), flush=True)
    return subprocess.run(cmd, cwd=ROOT, check=check, **kwargs)


def require_branch():
    result = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT,
                            text=True, capture_output=True)
    if result.returncode != 0 or result.stdout.strip() != "application-creation":
        raise RuntimeError("Switch to the application-creation Git branch first.")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) == 1:
        return text.replace(old, new, 1)
    if new in text and old not in text:
        return text  # Already updated.
    raise RuntimeError(f"Unexpected {label}; no changes were written. Check current files.")


def prepare():
    require_branch()
    files = [ROOT / "app.py", ROOT / "Paperlane.iss",
             ROOT / "static" / "index.html", ROOT / "README.md"]
    originals = {f: f.read_text(encoding="utf-8-sig") for f in files}
    new = dict(originals)

    p = ROOT / "app.py"
    new[p] = replace_once(new[p], "VERSION = '1.7.0-dev'",
                          "VERSION = '1.7.0'", "desktop app version")
    for signature in ("def acquire_instance()", "def monitor_server(",
                      "@app.post('/api/cancel/{job_id}')", "@app.post('/api/metadata')"):
        if signature not in new[p]:
            raise RuntimeError(f"Missing desktop/API function: {signature}")

    p = ROOT / "Paperlane.iss"
    new[p] = replace_once(new[p], '#define MyAppVersion "1.6.0"',
                          '#define MyAppVersion "1.7.0"', "Inno Setup version")
    if 'OutputBaseFilename=Paperlane-Setup' not in new[p]:
        raise RuntimeError("Installer filename has changed unexpectedly.")

    p = ROOT / "static" / "index.html"
    new[p] = replace_once(new[p], 'class="footer-version">v1.7.0-dev</span>',
                          'class="footer-version">v1.7.0</span>', "frontend version")

    p = ROOT / "README.md"
    new[p] = replace_once(
        new[p],
        f"### [⬇ Download Paperlane-Setup.exe]({LATEST})",
        f"### [⬇ Download the latest Paperlane installer (Windows)]({LATEST})",
        "README latest download link",
    )
    sentence = "This link always targets the **latest published** GitHub release. Check the release version before installing."
    if sentence not in new[p]:
        anchor = f"### [⬇ Download the latest Paperlane installer (Windows)]({LATEST})\n"
        if new[p].count(anchor) != 1:
            raise RuntimeError("Cannot find README download heading.")
        new[p] = new[p].replace(anchor, anchor + "\n" + sentence + "\n", 1)

    build_note = """### Building the Windows installer (v1.7.0)

On Windows, install the packages from `requirements.txt` in a virtual environment
and install [Inno Setup 6](https://jrsoftware.org/isinfo.php). Run:

```powershell
python build_windows_v1_7.py --build
```

The script builds and smoke-tests the Windows application, including its
bundled English OCR model, then creates `installer-output/Paperlane-Setup.exe`.
This **local installer is not published automatically**. After installing and
validating it, create the `v1.7.0` GitHub release and upload the file with the
exact name `Paperlane-Setup.exe`. The stable download link above will then
resolve to the new installer. For normal Office/HTML conversion, a compatible
local Office suite or browser may still be required.

"""
    if "### Building the Windows installer (v1.7.0)" not in new[p]:
        needle = "## 📌 About\n"
        if new[p].count(needle) != 1:
            raise RuntimeError("Cannot find README About heading.")
        new[p] = new[p].replace(needle, build_note + needle, 1)

    for path, content in new.items():
        if "\x00" in content:
            raise RuntimeError(f"Invalid NUL character in {path}")
    # Validate all edits before writing any of the files.
    compile(new[ROOT / "app.py"], "app.py", "exec")
    model = ROOT / "tessdata" / "eng.traineddata"
    if not model.is_file() or model.stat().st_size < 1_000_000:
        raise RuntimeError("Missing tessdata/eng.traineddata (English OCR model).")
    for item in (ROOT / "static" / "app.js", ROOT / "engine.py", ROOT / "conversion.py"):
        if not item.is_file():
            raise RuntimeError(f"Missing required project file: {item}")

    for path, content in new.items():
        if content != originals[path]:
            path.write_text(content, encoding="utf-8", newline="\n")
            print("Updated:", path.relative_to(ROOT))
        else:
            print("Already prepared:", path.relative_to(ROOT))
    print("English OCR model:", model.stat().st_size, "bytes")
    print("Latest-download URL:", LATEST)
    print("Preparation complete; no release was published.")


def find_iscc() -> Path:
    program = shutil.which("ISCC.exe") or shutil.which("iscc")
    if program:
        return Path(program)
    for var in ("PROGRAMFILES(X86)", "PROGRAMFILES"):
        base = os.environ.get(var)
        if base:
            for name in ("Inno Setup 6", "Inno Setup 7"):
                exe = Path(base) / name / "ISCC.exe"
                if exe.is_file():
                    return exe
    raise RuntimeError("Inno Setup compiler ISCC.exe not found. Install Inno Setup 6 and retry.")


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def packaged_smoke(exe: Path):
    """Verify the compiled EXE and bundled OCR model without launching a browser."""
    import httpx
    import pymupdf as fitz

    with tempfile.TemporaryDirectory(prefix="paperlane_v17_smoke_") as td:
        port = free_port()
        env = os.environ.copy()
        env["LOCALAPPDATA"] = str(Path(td) / "appdata")
        (Path(env["LOCALAPPDATA"])).mkdir(parents=True, exist_ok=True)
        base = f"http://127.0.0.1:{port}"
        proc = subprocess.Popen([str(exe), "--no-browser", "--port", str(port)],
                                cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            with httpx.Client(timeout=90.0) as client:
                deadline = time.monotonic() + 60
                while True:
                    if proc.poll() is not None:
                        raise RuntimeError(f"Packaged EXE exited unexpectedly (code {proc.returncode}).")
                    try:
                        response = client.get(base + "/api/health", timeout=2)
                        if response.status_code == 200:
                            health = response.json()
                            break
                    except (httpx.RequestError, ValueError):
                        pass
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Packaged EXE did not respond to /api/health.")
                    time.sleep(.5)
                if health.get("app") != "paperlane" or health.get("version") != VERSION:
                    raise RuntimeError(f"Unexpected packaged app identity/version: {health}")
                if health.get("tools") != EXPECTED_TOOLS:
                    raise RuntimeError(f"Expected {EXPECTED_TOOLS} tools, got {health.get('tools')}.")
                print("Packaged health check PASSED:", health["version"], "tools:", health["tools"])

                src = fitz.open()
                page = src.new_page(width=600, height=300)
                page.insert_text((65, 130), "PAPERLANE OCR TEST", fontsize=34, fontname="helv")
                pdf_bytes = src.tobytes()
                src.close()
                form = {"options":json.dumps({"text_mode":"ocr", "text_output":"download"})}
                headers = {"X-Paperlane-Local":"1"}
                response = client.post(base + "/api/run/pdf-text", data=form, headers=headers,
                                       files={"files":("smoke.pdf",pdf_bytes,"application/pdf")})
                if response.status_code != 200:
                    raise RuntimeError("Packaged OCR failed: " + response.text[:1000])
                payload = response.json()
                text_res = client.get(base + payload["download_url"])
                text_res.raise_for_status()
                text = text_res.text.upper()
                if "PAPERLANE" not in text or "OCR" not in text:
                    raise RuntimeError("Packaged OCR output unexpected: " + repr(text[:700]))
                print("Packaged English OCR smoke test PASSED.")

                m = client.post(base+"/api/metadata", headers=headers,
                                files={"files":("smoke.pdf",pdf_bytes,"application/pdf")})
                if m.status_code != 200 or not m.json().get("ok"):
                    raise RuntimeError("Packaged metadata endpoint failed: " + m.text[:500])
                print("Packaged metadata endpoint PASSED.")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)


def build(*, skip_smoke=False):
    if os.name != "nt":
        raise RuntimeError("Windows build required. PyInstaller cannot cross-compile a Windows EXE on Linux/macOS.")
    require_branch()
    iscc = find_iscc()  # Check Inno Setup before starting the build.
    try:
        import PyInstaller  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("PyInstaller missing; run: python -m pip install -r requirements.txt") from exc
    try:
        import httpx  # noqa: F401
        import pymupdf  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("Install project dependencies: python -m pip install -r requirements.txt") from exc
    try:
        import pytest  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("Test runner missing; run: python -m pip install pytest") from exc

    prepare()
    run([sys.executable, "-m", "pytest", "tests", "-v"])
    node = shutil.which("node")
    if node:
        run([node,"--check",str(ROOT/"static"/"app.js")])
        run([node,"--check",str(ROOT/"static"/"workspace-ui.js")])
    else:
        print("NOTE: Node.js not found; skipping optional JS syntax check.")

    args = [sys.executable,"-m","PyInstaller","--noconfirm","--clean",
            "--onedir","--windowed","--name=Paperlane",
            "--add-data",f"{ROOT / 'static'}:static",
            "--add-data",f"{ROOT / 'tessdata'}:tessdata",
            "--collect-all=pymupdf",
            "--collect-all=playwright",
            "--collect-submodules=win32com",
            "--hidden-import=pythoncom","--hidden-import=pywintypes",
            str(ROOT/"app.py")]
    run(args)
    exe = ROOT / "dist" / "Paperlane" / "Paperlane.exe"
    if not exe.is_file():
        raise RuntimeError(f"PyInstaller did not create {exe}")
    support = ROOT / "dist" / "Paperlane"
    models = list(support.rglob("eng.traineddata"))
    if not models or not any("tessdata" in x.parts for x in models):
        raise RuntimeError("English OCR model is missing from the EXE bundle.")
    print("Bundled OCR:", *(str(m.relative_to(support)) for m in models))
    if not skip_smoke:
        packaged_smoke(exe)
    else:
        print("WARNING: Packaged smoke checks skipped on request. Verify before publishing!")

    run([str(iscc),str(ROOT/"Paperlane.iss")])
    result = ROOT / "installer-output" / "Paperlane-Setup.exe"
    if not result.is_file() or result.stat().st_size < 1_000_000:
        raise RuntimeError("Inno Setup did not create a usable installer.")
    digest = hashlib.sha256(result.read_bytes()).hexdigest()
    print("\nWINDOWS SETUP CREATED:", result)
    print("Size:", f"{result.stat().st_size / (1024*1024):.1f}", "MiB")
    print("SHA256:", digest)
    print("NEXT: install the setup locally; verify features; then publish GitHub release v1.7.0")
    print("Release asset filename must be exactly: Paperlane-Setup.exe")
    print("Stable latest-download link:", LATEST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--prepare", action="store_true", help="Update source version and README only")
    op.add_argument("--build", action="store_true", help="Prepare, test, package and compile Windows setup")
    parser.add_argument("--skip-smoke",action="store_true",help="Skip packaged smoke checks (not recommended)")
    args = parser.parse_args()
    try:
        if args.prepare:
            prepare()
        else:
            build(skip_smoke=args.skip_smoke)
    except (RuntimeError,subprocess.CalledProcessError, OSError) as exc:
        print("\nERROR:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
