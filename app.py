
"""Paperlane: offline PDF tools with a silent Windows browser launcher."""
from __future__ import annotations

import argparse
import atexit
import base64
import ctypes
import hashlib
import io
import json
import logging
import os
import re
import secrets
import shutil
import socket
import sys
import tempfile
import threading
import time
import webbrowser
from pathlib import Path
from urllib.request import urlopen

import pymupdf as fitz
import uvicorn
from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile as StarletteUploadFile

from engine import (
    ALL_TOOLS, IMAGE_TOOLS, IMAGE_EXTS, OFFICE_TOOLS,
    ToolError, find_libreoffice, get_pdf, process, safe_name
)

BASE = Path(__file__).resolve().parent
VERSION = '1.7.0-dev'
APP_ID = 'paperlane'
HOST = '127.0.0.1'
DEFAULT_PORT = 8765
INACTIVITY_SECONDS = 120

DATA_DIR = Path(
    os.environ.get('LOCALAPPDATA') or
    (Path.home() / 'AppData' / 'Local')
) / 'Paperlane'

RUNTIME_FILE = DATA_DIR / 'runtime.json'
LOCK_FILE = DATA_DIR / 'instance.lock'
LOG_FILE = DATA_DIR / 'paperlane.log'

app = FastAPI(
    title='Paperlane Local PDF',
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

app.mount(
    '/static',
    StaticFiles(directory=BASE / 'static'),
    name='static'
)

_jobs: dict[str,tuple[Path,Path,str,float]] = {}
_lock = threading.Lock()
_progress: dict[str,dict] = {}
_cancelled: dict[str,float] = {}
TTL = 3600

_last_heartbeat = time.monotonic()
_active_operations = 0
_activity_lock = threading.Lock()


def setup_logging():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=str(LOG_FILE),
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s',
        force=True
    )

    # PyInstaller --windowed has no console streams.
    # Ensure third-party libraries can still write safely.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, 'w')
    if sys.stderr is None:
        sys.stderr = open(os.devnull, 'w')


def cleanup_jobs(force=False):
    now = time.time()
    old = []

    with _lock:
        for token, (_, folder, _, created) in list(_jobs.items()):
            if force or now-created > TTL:
                old.append(folder)
                del _jobs[token]

    for folder in old:
        shutil.rmtree(folder, ignore_errors=True)


atexit.register(lambda: cleanup_jobs(force=True))


def activity_start():
    global _active_operations
    with _activity_lock:
        _active_operations += 1


def activity_end():
    global _active_operations
    with _activity_lock:
        _active_operations = max(0, _active_operations-1)


@app.middleware('http')
async def same_machine_only(request: Request, call_next):
    host = (request.url.hostname or '').lower()

    if host not in ('127.0.0.1', 'localhost'):
        return JSONResponse(
            {'error':'Only local connections are allowed.'},
            status_code=403
        )

    if request.url.path.startswith('/api/') and request.method == 'POST':
        if request.headers.get('X-Paperlane-Local') != '1':
            return JSONResponse(
                {'error':'This operation must originate from the local app.'},
                status_code=403
            )

        origin = request.headers.get('origin','').rstrip('/')
        port = request.url.port or 80

        if origin and origin not in (
            f'http://127.0.0.1:{port}',
            f'http://localhost:{port}'
        ):
            return JSONResponse(
                {'error':'Cross-origin requests are blocked.'},
                status_code=403
            )

    processing = (
        request.url.path.startswith('/api/run/') or
        request.url.path.startswith('/api/inspect') or
        request.url.path.startswith('/api/download/')
    )

    if processing:
        activity_start()

    try:
        response = await call_next(request)
    finally:
        if processing:
            activity_end()

    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data: blob:; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'none'; "
        "frame-ancestors 'none'; "
        "form-action 'self'"
    )

    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Permissions-Policy'] = (
        'camera=(self), microphone=()'
    )

    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'

    return response


@app.get('/')
async def index():
    # Inject an external, same-origin session script without
    # modifying the frontend project files.
    html = (BASE / 'static' / 'index.html').read_text(
        encoding='utf-8'
    )

    tag = '<script src="/paperlane-session.js" defer></script>'

    if tag not in html:
        html = html.replace('</body>', f'{tag}\n</body>')

    return Response(
        html,
        media_type='text/html',
        headers={'Cache-Control':'no-store'}
    )


@app.get('/paperlane-session.js')
async def session_script():
    script = r"""
(() => {
    if(window.__paperlaneHeartbeat)return;
    window.__paperlaneHeartbeat = true;

    const ping = () => {
        fetch('/api/heartbeat', {
            method:'POST',
            headers:{'X-Paperlane-Local':'1'},
            cache:'no-store',
            keepalive:true
        }).catch(() => {});
    };

    ping();
    setInterval(ping, 10000);

    document.addEventListener('visibilitychange', () => {
        if(!document.hidden)ping();
    });

    window.addEventListener('pageshow', ping);
})();
"""
    return Response(
        script,
        media_type='application/javascript',
        headers={'Cache-Control':'no-store'}
    )


@app.post('/api/heartbeat')
async def heartbeat():
    global _last_heartbeat

    with _activity_lock:
        _last_heartbeat = time.monotonic()

    return {'ok':True}


@app.get('/api/health')
async def health():
    cleanup_jobs()
    soffice = find_libreoffice()

    return {
        'ok':True,
        'app':APP_ID,
        'offline':True,
        'office':bool(soffice),
        'version':VERSION,
        'engine':f'PyMuPDF {fitz.VersionBind}',
        'tools':len(ALL_TOOLS)
    }


def check_inputs(tool, uploads):
    exts = IMAGE_EXTS if tool in IMAGE_TOOLS else (
        OFFICE_TOOLS.get(tool,set()) if tool in OFFICE_TOOLS else {'.pdf'})
    for f in uploads:
        suffix=Path(f.filename or '').suffix.lower()
        if suffix not in exts:
            raise ToolError(f'{f.filename or "Unnamed file"} is not supported. Allowed: {", ".join(sorted(exts))}')
    if tool == 'merge' and len(uploads) < 2:
        raise ToolError('Select at least two PDF files to merge.')
    if tool in ('split','remove','extract','crop','pdf-text','remove-metadata','redact') and len(uploads) != 1:
        raise ToolError(f'{tool.title()} PDF accepts exactly one PDF. Select one file.')


async def store_files(uploads: list[UploadFile], tmp: Path):
    paths, names = [], []

    for j, upload in enumerate(uploads,1):
        name = safe_name(
            upload.filename or f'file_{j}'
        )
        target = tmp / f'{j:04d}_{name}'

        with target.open('wb') as out:
            while chunk := await upload.read(1024*1024):
                out.write(chunk)

        if target.stat().st_size == 0:
            raise ToolError(f'{name} is empty.')

        paths.append(target)
        names.append(name)

    return paths, names


async def uploaded_parts(request):
    form = await request.form(
        max_files=2**31-1,
        max_fields=2**31-1,
        max_part_size=2**31-1
    )

    files = [
        value
        for key, value in form.multi_items()
        if key == 'files'
        and isinstance(value,StarletteUploadFile)
        and value.filename
    ]

    return form, files


@app.post('/api/run/{tool}')
async def run_tool(tool: str, request: Request):
    if tool not in ALL_TOOLS:
        raise HTTPException(status_code=404,detail='Unknown tool.')
    temp=Path(tempfile.mkdtemp(prefix='paperlane_'))
    progress_id=request.headers.get('X-Paperlane-Job', '')
    if not re.fullmatch(r'[a-f0-9]{32}',progress_id):
        progress_id=''
    def progress(pct, message, check_cancel=True):
        if progress_id:
            with _lock:
                cancelled = progress_id in _cancelled
                if not cancelled or not check_cancel:
                    _progress[progress_id] = {
                        'percent':int(pct), 'message':message, 'updated':time.time()
                    }
            if cancelled and check_cancel:
                raise ToolError('Operation cancelled.')
    # Put the first report inside try; pre-registered cancellations are
    # checked after receiving input, so the temporary folder is cleaned.
    try:
        progress(1,'Receiving local files',check_cancel=False)
        form,uploads=await uploaded_parts(request)
        if not uploads:
            raise ToolError('Choose your files first.')
        check_inputs(tool,uploads)
        try:
            opts=json.loads(form.get('options','{}'))
        except (ValueError,TypeError):
            raise ToolError('Invalid processing options.')
        if not isinstance(opts,dict):
            raise ToolError('Invalid processing options.')
        paths,names=await store_files(uploads,temp)
        progress(5,'Files received; starting processing')
        output,filename=await run_in_threadpool(process,tool,paths,names,opts,temp,progress)
        token=secrets.token_urlsafe(24)
        with _lock:
            _jobs[token]=(output,temp,filename,time.time())
        progress(100,'Ready to download')
        cleanup_jobs()
        return {'ok':True,'filename':filename,'download_url':f'/api/download/{token}',
                'bytes':output.stat().st_size}
    except ToolError as ex:
        progress(0,'Processing cancelled' if str(ex)=='Operation cancelled.' else 'Processing failed',check_cancel=False)
        shutil.rmtree(temp,ignore_errors=True)
        return JSONResponse({'error':str(ex)},status_code=400)
    except Exception as ex:
        progress(0,'Processing failed',check_cancel=False)
        shutil.rmtree(temp,ignore_errors=True)
        logging.exception('Processing error')
        return JSONResponse({'error':f'Processing failed: {ex}'},status_code=500)
    finally:
        if progress_id:
            with _lock:
                _cancelled.pop(progress_id,None)


@app.post('/api/cancel/{job_id}')
async def cancel_job(job_id: str):
    if not re.fullmatch(r'[a-f0-9]{32}',job_id):
        raise HTTPException(status_code=404,detail='Invalid job.')
    with _lock:
        now=time.time()
        for key,created in list(_cancelled.items()):
            if now-created>TTL:
                del _cancelled[key]
        _cancelled[job_id]=now
        _progress[job_id]={
            'percent':0,'message':'Cancelling operation...', 'updated':now
        }
    return {'ok':True,'message':'Cancellation requested'}


@app.get('/api/progress/{job_id}')
async def job_progress(job_id: str):
    if not re.fullmatch(r'[a-f0-9]{32}',job_id):
        raise HTTPException(status_code=404,detail='Invalid job.')
    with _lock:
        old=[key for key,value in _progress.items() if time.time()-value['updated']>TTL]
        for key in old:
            _progress.pop(key,None)
        status=_progress.get(job_id)
    return {'percent':status['percent'],'message':status['message']} if status else {'percent':0,'message':'Preparing upload'}


@app.get('/api/download/{token}')
async def download(token: str):
    cleanup_jobs()
    with _lock:
        data=_jobs.get(token)
    if not data or not data[0].is_file():
        raise HTTPException(status_code=404,detail='Download expired. Process the files again.')
    path,_,filename,_=data
    return FileResponse(path,filename=filename,media_type=(
        'text/plain; charset=utf-8' if filename.lower().endswith('.txt') else 'application/zip' if filename.lower().endswith('.zip') else 'application/pdf'
        if filename.lower().endswith('.pdf') else 'application/octet-stream'))


@app.post('/api/metadata')
async def inspect_metadata(request: Request):
    temp=Path(tempfile.mkdtemp(prefix='paperlane_metadata_'))
    try:
        form,uploads=await uploaded_parts(request)
        if len(uploads)!=1 or Path(uploads[0].filename or '').suffix.lower()!='.pdf':
            raise ToolError('Choose exactly one PDF.')
        paths,_=await store_files(uploads,temp)
        with get_pdf(paths[0],str(form.get('password',''))) as doc:
            metadata=doc.metadata or {}
            labels=(
                ('title','Title'), ('author','Author'),
                ('subject','Subject'), ('keywords','Keywords'),
                ('creator','Created with'), ('producer','PDF producer'),
                ('creationDate','Creation date'),
                ('modDate','Modified date'), ('trapped','Trapped')
            )
            fields=[{'label':label,'value':str(metadata.get(key,''))[:2000]}
                    for key,label in labels if metadata.get(key)]
            xmp=bool(doc.get_xml_metadata())
        return {'ok':True,'fields':fields,'xmp':xmp}
    except ToolError as ex:
        return JSONResponse({'error':str(ex)},status_code=400)
    except Exception as ex:
        return JSONResponse({'error':f'Could not read PDF properties: {ex}'},status_code=500)
    finally:
        shutil.rmtree(temp,ignore_errors=True)


@app.post('/api/inspect')
async def inspect_pdf(request: Request):
    tmp=Path(tempfile.mkdtemp(prefix='paperlane_preview_'))
    try:
        form,uploads=await uploaded_parts(request)
        if not uploads or Path(uploads[0].filename or '').suffix.lower()!='.pdf':
            raise ToolError('Choose a valid PDF.')
        paths,_=await store_files(uploads[:1],tmp)
        start=max(0,int(form.get('start','0')))
        count=min(48,max(1,int(form.get('count','36'))))
        max_size=min(
            1100,
            max(220,int(form.get('max_size','220')))
        )
        pwd=str(form.get('password',''))
        with get_pdf(paths[0],pwd) as doc:
            total=doc.page_count
            imgs=[]
            for i in range(start,min(start+count,total)):
                page=doc[i]
                scale=min(
                    2.0 if max_size>220 else .4,
                    max_size/max(
                        page.rect.width,
                        page.rect.height
                    )
                )
                pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,colorspace=fitz.csRGB)
                with Image.frombytes('RGB',(pix.width,pix.height),pix.samples) as img:
                    b=io.BytesIO()
                    img.save(b,'JPEG',quality=67,optimize=True)
                imgs.append({'i':i,'src':'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode('ascii')})
        return {'ok':True,'total':total,'start':start,'images':imgs}
    except (ToolError,ValueError) as ex:
        return JSONResponse({'error':str(ex)},status_code=400)
    except Exception as ex:
        logging.exception('PDF preview failed')
        return JSONResponse({'error':f'Could not preview PDF: {ex}'},status_code=500)
    finally:
        shutil.rmtree(tmp,ignore_errors=True)


# ------------------------------------------------
# SILENT WINDOWS APPLICATION STARTUP
# ------------------------------------------------

def choose_port(preferred=DEFAULT_PORT):
    """Use the preferred localhost port, or a free alternative."""
    for port in (preferred,0):
        with socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        ) as sock:
            try:
                sock.bind((HOST,port))
                return sock.getsockname()[1]
            except OSError:
                continue

    raise RuntimeError(
        'No available localhost port was found.'
    )


def write_runtime(port):
    """Publish the active port for subsequent launches."""
    DATA_DIR.mkdir(parents=True,exist_ok=True)

    temp = DATA_DIR / 'runtime.new'

    temp.write_text(
        json.dumps({
            'app':APP_ID,
            'port':port,
            'pid':os.getpid()
        }),
        encoding='utf-8'
    )

    os.replace(temp,RUNTIME_FILE)


def read_existing_url():
    """Connect only to a process reporting itself as Paperlane."""
    try:
        data = json.loads(
            RUNTIME_FILE.read_text(encoding='utf-8')
        )

        if data.get('app') != APP_ID:
            return None

        port = int(data.get('port',0))

        if not 1 <= port <= 65535:
            return None

        url = f'http://{HOST}:{port}'

        with urlopen(
            url + '/api/health',
            timeout=1
        ) as response:
            health_data = json.load(response)

        if health_data.get('app') == APP_ID:
            return url

    except Exception:
        return None

    return None


def acquire_instance():
    """
    Windows named mutex prevents multiple hidden servers
    from launching for the same user.
    """
    if os.name != 'nt':
        return None,False

    DATA_DIR.mkdir(parents=True,exist_ok=True)

    identity = hashlib.sha256(
        str(DATA_DIR).lower().encode('utf-8')
    ).hexdigest()[:20]

    mutex_name = f'Local\\Paperlane_{identity}'

    kernel32 = ctypes.WinDLL(
        'kernel32',
        use_last_error=True
    )

    kernel32.CreateMutexW.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_wchar_p
    ]
    kernel32.CreateMutexW.restype = ctypes.c_void_p

    handle = kernel32.CreateMutexW(
        None,
        False,
        mutex_name
    )

    if not handle:
        raise OSError(
            ctypes.get_last_error(),
            'Unable to create Paperlane instance mutex'
        )

    already_running = ctypes.get_last_error() == 183

    return handle, already_running


def release_instance(handle):
    if handle and os.name == 'nt':
        ctypes.windll.kernel32.CloseHandle(
            ctypes.c_void_p(handle)
        )


def open_running_instance():
    """A second double-click simply opens the existing tab."""
    for _ in range(30):
        url = read_existing_url()

        if url:
            webbrowser.open(url,new=2)
            return True

        time.sleep(.5)

    logging.error(
        'An instance exists but its local server is unreachable.'
    )
    return False


def monitor_server(server,port,open_browser=True):
    """
    Browser heartbeat controls shutdown.
    Active PDF requests prevent shutdown.
    """
    global _last_heartbeat

    while not server.started and not server.should_exit:
        time.sleep(.1)

    if not server.started:
        return

    write_runtime(port)

    with _activity_lock:
        _last_heartbeat = time.monotonic()

    logging.info(
        'Paperlane server ready at http://%s:%d',
        HOST,port
    )

    if open_browser:
        webbrowser.open(
            f'http://{HOST}:{port}',
            new=2
        )

    while not server.should_exit:
        time.sleep(5)

        if not open_browser:
            continue

        with _activity_lock:
            elapsed = (
                time.monotonic()-_last_heartbeat
            )
            busy = _active_operations > 0

        if (
            elapsed >= INACTIVITY_SECONDS
            and not busy
        ):
            logging.info(
                'Shutting down after browser inactivity.'
            )
            server.should_exit = True
            break


def main():
    parser = argparse.ArgumentParser(
        description='Paperlane local PDF application'
    )

    parser.add_argument(
        '--port',
        type=int,
        default=DEFAULT_PORT
    )

    parser.add_argument(
        '--no-browser',
        action='store_true'
    )

    args = parser.parse_args()
    setup_logging()

    handle = None
    monitor = None
    server = None
    owns_instance = False

    try:
        handle,already_running = acquire_instance()

        if already_running:
            open_running_instance()
            return

        owns_instance = True
        port = choose_port(args.port)

        config = uvicorn.Config(
            app,
            host=HOST,
            port=port,
            log_level='warning',
            access_log=False
        )

        server = uvicorn.Server(config)

        monitor = threading.Thread(
            target=monitor_server,
            args=(
                server,
                port,
                not args.no_browser
            ),
            daemon=True
        )
        monitor.start()

        # Runs in the background when packaged with --windowed.
        server.run()

    except Exception:
        logging.exception(
            'Paperlane failed to start'
        )

    finally:
        if server:
            server.should_exit = True

        if monitor and monitor.is_alive():
            monitor.join(timeout=2)

        if owns_instance:
            try:
                RUNTIME_FILE.unlink(missing_ok=True)
            except OSError:
                pass

        cleanup_jobs(force=True)
        release_instance(handle)


if __name__ == '__main__':
    main()
