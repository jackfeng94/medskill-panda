"""Update Medskill Panda from Studio's Setup page: the "Update" button.

Checks the version on GitHub (main) and, when it is newer, replaces this folder with the new release:
`git pull --ff-only` for a git clone, otherwise the same archive install.sh / install.ps1 download,
unpacked with a zip-slip check and copied over this folder. Every file is written to a temporary
name and renamed into place, so a launcher script that is still running keeps reading its old copy.
On Windows the running "Start Medskill Panda.bat" is left alone (cmd.exe rereads it by offset);
running the install command again updates it. Files that are not in the new release are removed,
as the installers do; the projects folder lives elsewhere and is never touched.
Standard library only; nothing from the browser reaches a command line or a URL.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile, threading, time, urllib.request, zipfile
from pathlib import Path

REPO = 'jackfeng94/medskill-panda'
# The same overrides as the install commands (set by whoever starts Studio, never by the page).
VERSION_URL = os.environ.get('MEDSKILL_PANDA_VERSION_URL') or 'https://raw.githubusercontent.com/%s/main/.claude-plugin/plugin.json' % REPO
ZIP_URL = os.environ.get('MEDSKILL_PANDA_ZIP_URL') or 'https://codeload.github.com/%s/zip/refs/heads/main' % REPO
WINDOWS_LAUNCHER = 'Start Medskill Panda.bat'
NEVER = {'.git', '__pycache__'}
_CACHE = {}
_LOCK = threading.Lock()


def parse(version):
    out = []
    for part in str(version or '').split('.'):
        digits = ''.join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def _get(url, timeout, report=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'medskill-panda-studio'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if report is None:
            return r.read()
        total = int(r.headers.get('Content-Length') or 0) or None
        chunks, got = [], 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
            got += len(chunk)
            report('download', got, total)
        return b''.join(chunks)


def check(root, current, fetch=None, max_age=900, fresh=False):
    """{current, latest, available, method, error}.

    The GitHub answer is kept for 15 minutes (a failed check for one minute); fresh=True, sent by the
    Check again button, asks GitHub straight away. raw.githubusercontent.com caches a file for five
    minutes, so the request carries a changing query string to get the file as it is on main now."""
    root = Path(root)
    method = 'git' if (root / '.git').exists() else 'download'
    now = time.time()
    if fetch is None and not fresh and _CACHE.get('at', 0) > now - (60 if _CACHE.get('error') else max_age):
        latest, error = _CACHE['latest'], _CACHE['error']
    else:
        url = VERSION_URL
        if url.startswith('https://raw.githubusercontent.com/'):
            url += ('&' if '?' in url else '?') + 't=%d' % now
        try:
            latest, error = json.loads((fetch or _get)(url, 10).decode('utf-8'))['version'], None
        except Exception as e:   # offline, rate-limited, proxy: the button just stays hidden
            latest, error = None, str(e)[:200]
        if fetch is None:
            _CACHE.update(at=now, latest=latest, error=error)
    return {'current': current, 'latest': latest, 'method': method, 'error': error,
            'available': bool(latest) and parse(latest) > parse(current)}


def _unpack(zip_path, out):
    out = os.path.realpath(out)
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            target = os.path.realpath(os.path.join(out, info.filename))
            if not target.startswith(out + os.sep):
                raise ValueError('unsafe path in archive: ' + info.filename)
            z.extract(info, out)
            mode = (info.external_attr >> 16) & 0o777
            if mode and not info.is_dir() and os.name != 'nt':
                os.chmod(target, mode)
    tops = [p for p in Path(out).iterdir() if p.is_dir()]
    if len(tops) != 1 or not (tops[0] / 'studio' / 'server.py').is_file() \
            or not (tops[0] / '.claude-plugin' / 'plugin.json').is_file():
        raise ValueError('the download does not contain Medskill Panda Studio')
    return tops[0]


def _files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in NEVER]
        for name in filenames:
            yield Path(dirpath, name).relative_to(root).as_posix()


def sync(src, dst, keep=()):
    """Make dst hold exactly the files of src (except those in keep). Returns the paths kept as they were."""
    src, dst = Path(src), Path(dst)
    kept = []
    new = set(_files(src))
    for rel in sorted(new):
        target = dst / rel
        if rel in keep and target.exists():
            if target.read_bytes() != (src / rel).read_bytes():
                kept.append(rel)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name('.' + target.name + '.panda-update')
        shutil.copy2(src / rel, tmp)
        os.replace(tmp, target)
    for rel in sorted(set(_files(dst)) - new):
        if rel in keep:
            continue
        try:
            (dst / rel).unlink()
        except OSError:
            pass
    for dirpath, dirnames, filenames in sorted(os.walk(dst), key=lambda x: -len(x[0])):
        if Path(dirpath) != dst and not any(part in NEVER for part in Path(dirpath).relative_to(dst).parts):
            try:
                os.rmdir(dirpath)   # only succeeds when empty
            except OSError:
                pass
    return kept


def apply(root, url=ZIP_URL, fetch=None, git=None, report=None):
    """Update root in place. Returns {ok, version, method, kept, log}. report(phase, done, total)
    is told about the download and the copy, for the progress line on the Setup page."""
    root = Path(root)
    report = report or (lambda *a: None)
    with _LOCK:
        if (root / '.git').exists():
            cmd = [git or shutil.which('git') or 'git', '-C', str(root), 'pull', '--ff-only']
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
                ok, log = p.returncode == 0, ((p.stdout or '') + (p.stderr or '')).strip()[-1500:]
            except (OSError, subprocess.TimeoutExpired) as e:
                ok, log = False, str(e)
            return {'ok': ok, 'version': _version(root), 'method': 'git', 'kept': [], 'log': log}
        with tempfile.TemporaryDirectory(prefix='medskill-panda-update-') as tmp:
            zip_path = Path(tmp) / 'panda.zip'
            report('download', 0, None)
            zip_path.write_bytes(fetch(url, 300) if fetch else _get(url, 300, report))
            report('install', 0, None)
            new = _unpack(zip_path, Path(tmp) / 'x')
            keep = {WINDOWS_LAUNCHER} if os.name == 'nt' else set()
            kept = sync(new, root, keep)
        _CACHE.clear()
        return {'ok': True, 'version': _version(root), 'method': 'download', 'kept': kept, 'log': ''}


JOB = {'phase': None}


def start(root, on_done, fetch=None):
    """Run apply() in the background; job() says where it is. on_done(result) runs when it ends."""
    with _LOCK:
        if JOB.get('phase') in ('start', 'download', 'install'):
            return job()
        JOB.clear()
        JOB.update(phase='start', done=0, total=None, result=None, error=None, at=time.time())

    def report(phase, done, total):
        JOB.update(phase=phase, done=done, total=total)

    def work():
        try:
            r = apply(root, fetch=fetch, report=report)
        except Exception as e:
            r = {'ok': False, 'version': None, 'method': 'download', 'kept': [], 'log': str(e)[:500]}
        JOB.update(phase='done' if r['ok'] else 'failed', result=r)
        on_done(r)

    threading.Thread(target=work, daemon=True).start()
    return job()


def job():
    return {k: JOB.get(k) for k in ('phase', 'done', 'total', 'result')}


def _version(root):
    try:
        return json.loads((Path(root) / '.claude-plugin' / 'plugin.json').read_text(encoding='utf-8'))['version']
    except Exception:
        return None


def restart(argv):
    """Start the updated server in this process's place, on the same port and with the same token.

    POSIX: exec, so the Terminal window and its launcher keep waiting on the same process.
    Windows: exec would end this process and let the .bat move on, so run the new server as a child
    and wait for it."""
    if os.name == 'nt':
        sys.exit(subprocess.call(argv))
    os.execv(argv[0], argv)
