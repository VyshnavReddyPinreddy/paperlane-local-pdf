"""Local-only Office/HTML to PDF conversion with ordered engine fallbacks."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


class ConversionError(Exception):
    """Conversion error safe to display in the application."""


def find_libreoffice() -> str | None:
    configured = os.environ.get('LIBREOFFICE_PATH', '').strip().strip('"')
    if configured and Path(configured).is_file():
        return configured
    for cmd in ('soffice', 'libreoffice'):
        executable = shutil.which(cmd)
        if executable:
            return executable
    if os.name == 'nt':
        for root in (os.environ.get('PROGRAMFILES', r'C:\Program Files'),
                     os.environ.get('PROGRAMFILES(X86)', r'C:\Program Files (x86)')):
            candidate = Path(root) / 'LibreOffice' / 'program' / 'soffice.exe'
            if candidate.is_file():
                return str(candidate)
    return None


def _libreoffice_pdf(src: Path, dest: Path, temp: Path, executable: str) -> None:
    directory = temp / ('lo-out-' + src.stem)
    directory.mkdir(parents=True, exist_ok=True)
    profile = temp / ('lo-profile-' + src.stem)
    command = [executable, '-env:UserInstallation=' + profile.resolve().as_uri(),
               '--headless', '--convert-to', 'pdf', '--outdir', str(directory), str(src.resolve())]
    environment = os.environ.copy()
    if os.name != 'nt':
        environment.pop('DISPLAY', None)
        environment['SAL_USE_VCLPLUGIN'] = 'svp'
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=600, env=environment)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ConversionError(f'LibreOffice could not run: {exc}') from exc
    produced = directory / (src.stem + '.pdf')
    if result.returncode != 0 or not produced.is_file() or produced.stat().st_size == 0:
        info = (result.stderr or result.stdout or 'No PDF was produced').strip()[-350:]
        raise ConversionError(f'LibreOffice failed: {info}')
    shutil.move(str(produced), str(dest))


def _microsoft_pdf(src: Path, dest: Path, kind: str) -> None:
    """Run Word/PowerPoint/Excel through a separately created Windows COM instance.

    COM is initialized on the calling thread, which also works within FastAPI's
    worker thread pool. DispatchEx avoids attaching to an open user document.
    """
    if os.name != 'nt':
        raise ConversionError('Microsoft Office automation is only available on Windows.')
    try:
        import pythoncom
        from win32com.client import DispatchEx
    except ImportError as exc:
        raise ConversionError('Install the Windows package: python -m pip install pywin32') from exc

    pythoncom.CoInitialize()
    application = None
    document = None
    try:
        prog_id = {'word-pdf': 'Word.Application',
                   'powerpoint-pdf': 'PowerPoint.Application',
                   'excel-pdf': 'Excel.Application'}[kind]
        application = DispatchEx(prog_id)
        # msoAutomationSecurityForceDisable = 3. Never run embedded macros.
        application.AutomationSecurity = 3
        if kind != 'powerpoint-pdf':
            application.Visible = False
            application.DisplayAlerts = 0
        source = str(src.resolve())
        output = str(dest.resolve())
        if kind == 'word-pdf':
            document = application.Documents.Open(source, ConfirmConversions=False,
                                                  ReadOnly=True, AddToRecentFiles=False,
                                                  NoEncodingDialog=True)
            document.ExportAsFixedFormat(output, 17)  # wdExportFormatPDF
        elif kind == 'powerpoint-pdf':
            document = application.Presentations.Open(source, ReadOnly=True,
                                                       Untitled=False, WithWindow=False)
            document.SaveAs(output, 32)  # ppSaveAsPDF
        else:
            application.AskToUpdateLinks = False
            application.EnableEvents = False
            document = application.Workbooks.Open(source, UpdateLinks=0,
                                                   ReadOnly=True, IgnoreReadOnlyRecommended=True)
            document.ExportAsFixedFormat(0, output)  # xlTypePDF
    except Exception as exc:
        raise ConversionError(f'Microsoft Office failed to convert {src.name}: {exc}') from exc
    finally:
        if document is not None:
            try:
                if kind == 'word-pdf':
                    document.Close(False)
                elif kind == 'powerpoint-pdf':
                    document.Close()
                else:
                    document.Close(SaveChanges=False)
            except Exception:
                pass
        if application is not None:
            try:
                application.Quit()
            except Exception:
                pass
        pythoncom.CoUninitialize()
    if not dest.is_file() or dest.stat().st_size == 0:
        raise ConversionError('Microsoft Office did not generate a PDF.')


def _chromium_html_pdf(src: Path, dest: Path) -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise ConversionError('HTML fallback needs Playwright. Run: python -m pip install playwright') from exc
    try:
        with sync_playwright() as pw:
            browser = None
            problems = []
            # Edge is normally preinstalled on Windows; bundled Chromium is optional.
            for choice in ({'channel': 'msedge'}, {}):
                try:
                    browser = pw.chromium.launch(headless=True, **choice)
                    break
                except Exception as exc:
                    problems.append(str(exc))
            if browser is None:
                raise ConversionError('No local Chromium engine found. Install Microsoft Edge or run: python -m playwright install chromium')
            try:
                context = browser.new_context(java_script_enabled=False,
                                              service_workers='block')
                page = context.new_page()
                # HTML must never make external network requests.
                def offline_only(route):
                    if route.request.url.startswith(('file:', 'data:', 'about:')):
                        route.continue_()
                    else:
                        route.abort()
                page.route('**/*', offline_only)
                page.goto(src.resolve().as_uri(), wait_until='load', timeout=30000)
                page.pdf(path=str(dest.resolve()), print_background=True, format='A4')
                context.close()
            finally:
                browser.close()
    except ConversionError:
        raise
    except Exception as exc:
        raise ConversionError(f'Local Chromium HTML conversion failed: {exc}') from exc
    if not dest.is_file() or dest.stat().st_size == 0:
        raise ConversionError('Chromium did not generate a PDF.')


def convert_to_pdf(src: Path, dest: Path, temp: Path, kind: str) -> str:
    """Try LibreOffice first; on failure try Windows Office or Chromium locally.

    Return the successful engine name; never send files to a remote service.
    """
    errors = []
    soffice = find_libreoffice()
    if soffice:
        try:
            _libreoffice_pdf(src, dest, temp, soffice)
            return 'LibreOffice'
        except ConversionError as exc:
            errors.append(str(exc))
            dest.unlink(missing_ok=True)
    else:
        errors.append('LibreOffice is unavailable')
    try:
        if kind == 'html-pdf':
            _chromium_html_pdf(src, dest)
            return 'Chromium'
        _microsoft_pdf(src, dest, kind)
        return 'Microsoft Office'
    except ConversionError as exc:
        errors.append(str(exc))
        dest.unlink(missing_ok=True)
    raise ConversionError(f'Could not convert {src.name} locally. ' + ' | '.join(errors))
