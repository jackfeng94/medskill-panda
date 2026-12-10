"""Update Medskill Panda from Studio's Setup page: the "Update" button.

Checks the latest GitHub release (falling back to the version on main) and, when it is newer, replaces
this folder with it: `git pull --ff-only` for a git clone, otherwise the release's update bundle (made by
tools/release.py: the plugin without the worked example, artwork and tests), or the archive of main when
a release has none, unpacked with a zip-slip check and copied over this folder. Every file is written to a temporary
name and renamed into place, so a launcher script that is still running keeps reading its old copy.
On Windows the running "Start Medskill Panda.bat" is left alone (cmd.exe rereads it by offset);
running the install command again updates it. Files that are not in the new release are removed,
as the installers do; the projects folder lives elsewhere and is never touched.
Standard library only; nothing from the browser reaches a command line or a URL.
"""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys, tempfile, threading, time, urllib.request, zipfile
from pathlib import Path

REPO = 'jackfeng94/medskill-panda'
# The same overrides as the install commands (set by whoever starts Studio, never by the page).
VERSION_URL = os.environ.get('MEDSKILL_PANDA_VERSION_URL') or 'https://raw.githubusercontent.com/%s/main/.claude-plugin/plugin.json' % REPO
ZIP_URL = os.environ.get('MEDSKILL_PANDA_ZIP_URL') or 'https://codeload.github.com/%s/zip/refs/heads/main' % REPO
RELEASE_URL = os.environ.get('MEDSKILL_PANDA_RELEASE_URL') or 'https://api.github.com/repos/%s/releases/latest' % REPO
RELEASES = 'https://github.com/%s/releases/' % REPO   # release pages and their downloads start with this
# Made by the installers next to the files of the release; an update must not delete them.
LOCAL_FILES = {'assets/panda.ico'}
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


def _release(fetch):
    """The latest GitHub release: {latest, notes, page, zip}. zip is its update bundle, if it has one."""
    data = json.loads(fetch(RELEASE_URL, 10).decode('utf-8'))
    m = re.search(r'\d+(?:\.\d+)+', str(data.get('tag_name') or '') + ' ' + str(data.get('name') or ''))
    if not m:
        raise ValueError('the latest release has no version number')
    zips = [str(a.get('browser_download_url') or '') for a in data.get('assets') or []
            if str(a.get('name') or '').endswith('.zip')]
    page = str(data.get('html_url') or '')
    return {'latest': m.group(0), 'notes': str(data.get('body') or '')[:8000],
            'page': page if page.startswith(RELEASES) else None,
            'zip': next((u for u in zips if u.startswith(RELEASES + 'download/')), None)}


def check(root, current, fetch=None, max_age=900, fresh=False):
    """{current, latest, available, method, error, notes, page}.

    Asks GitHub for the latest release (its notes are shown on the Setup page); when that fails, or the
    version URL is overridden, reads plugin.json on main. The answer is kept for 15 minutes (a failed
    check for one minute); fresh=True, sent by the Check again button, asks straight away.
    raw.githubusercontent.com caches a file for five minutes, so that request carries a changing query."""
    root = Path(root)
    method = 'git' if (root / '.git').exists() else 'download'
    now = time.time()
    if fetch is None and not fresh and _CACHE.get('at', 0) > now - (60 if _CACHE.get('error') else max_age):
        info = dict(_CACHE['info'])
    else:
        get = fetch or _get
        info = None
        if not os.environ.get('MEDSKILL_PANDA_VERSION_URL'):
            try:
                info = _release(get)
            except Exception:
                info = None   # no release yet, rate-limited: fall back to main
        if info is None:
            url = VERSION_URL
            if url.startswith('https://raw.githubusercontent.com/'):
                url += ('&' if '?' in url else '?') + 't=%d' % now
            try:
                info = {'latest': json.loads(get(url, 10).decode('utf-8'))['version'], 'notes': '', 'page': None, 'zip': None}
            except Exception as e:   # offline, rate-limited, proxy: the button just stays hidden
                info = {'latest': None, 'notes': '', 'page': None, 'zip': None, 'error': str(e)[:200]}
        if fetch is None:
            _CACHE.update(at=now, info=info, error=info.get('error'))
    latest = info.get('latest')
    return {'current': current, 'latest': latest, 'method': method, 'error': info.get('error'),
            'notes': info.get('notes') or '', 'page': info.get('page'),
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


def apply(root, url=None, fetch=None, git=None, report=None):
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
            if not url:   # the release bundle found by check(), unless the archive URL is overridden
                url = (None if os.environ.get('MEDSKILL_PANDA_ZIP_URL') else (_CACHE.get('info') or {}).get('zip')) or ZIP_URL
            zip_path = Path(tmp) / 'panda.zip'
            report('download', 0, None)
            zip_path.write_bytes(fetch(url, 300) if fetch else _get(url, 300, report))
            report('install', 0, None)
            new = _unpack(zip_path, Path(tmp) / 'x')
            keep = set(LOCAL_FILES) | ({WINDOWS_LAUNCHER} if os.name == 'nt' else set())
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
