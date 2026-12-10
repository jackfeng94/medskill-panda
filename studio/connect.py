"""One-click checks and sign-in for Studio's Setup page.

Every command here is a fixed argument list (no shell, nothing from the browser is passed on),
so the buttons can run them directly. Sign-in starts the CLI's own browser login and reports
the sign-in link it prints; Studio never sees a password or token.
"""
from __future__ import annotations
import json, os, re, subprocess, sys, threading, time
from pathlib import Path

CLAUDE_ALIASES = ('fable', 'opus', 'sonnet', 'haiku')
CLAUDE_MODEL_RE = re.compile(r'claude-[a-z0-9][a-z0-9.-]{2,60}(\[1m\])?')
URL_RE = re.compile(r'https://[^\s"\'<>]+')
LOGINS = {}
LOGIN_LOCK = threading.Lock()


def cli_places(name):
    """Where the official installers put a CLI, for when it is installed but not on PATH.

    On Windows the Claude Code installer writes %USERPROFILE%\\.local\\bin\\claude.exe and asks the
    user to add that folder to PATH by hand; many people skip it, so look there directly.
    """
    home = Path.home()
    if os.name == 'nt':
        appdata = Path(os.environ.get('APPDATA') or home / 'AppData/Roaming')
        local = Path(os.environ.get('LOCALAPPDATA') or home / 'AppData/Local')
        return [home / '.local/bin' / (name + '.exe'), appdata / 'npm' / (name + '.cmd'),
                local / 'Programs' / name / (name + '.exe'), home / '.local/bin' / (name + '.cmd')]
    return [home / '.local/bin' / name, Path('/opt/homebrew/bin') / name, Path('/usr/local/bin') / name,
            home / '.npm-global/bin' / name]


def first_program(paths):
    for p in paths:
        if p.is_file() and (os.name == 'nt' or os.access(p, os.X_OK)):
            return str(p)
    return None


def on_path(cli):
    """True when the folder holding the CLI is on PATH, so a terminal can find it by name."""
    if not cli:
        return False
    folder = os.path.normcase(os.path.dirname(os.path.abspath(cli)))
    return any(os.path.normcase(os.path.abspath(d)) == folder
               for d in os.environ.get('PATH', '').split(os.pathsep) if d)


def add_to_user_path(cli):
    """Windows only: add the CLI's folder to the user PATH (HKCU\\Environment), as the installer asks."""
    if os.name != 'nt':
        raise ValueError('Only needed on Windows')
    if not cli:
        raise ValueError('CLI not found')
    import ctypes
    import winreg
    folder = os.path.dirname(os.path.abspath(cli))
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0,
                        winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
        try:
            value, kind = winreg.QueryValueEx(key, 'Path')
        except FileNotFoundError:
            value, kind = '', winreg.REG_EXPAND_SZ
        parts = [p for p in value.split(';') if p]
        if not any(os.path.normcase(os.path.expandvars(p)) == os.path.normcase(folder) for p in parts):
            winreg.SetValueEx(key, 'Path', 0, kind, ';'.join(parts + [folder]))
    # Tell open programs (Explorer, new terminals) that the environment changed.
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, 'Environment', 0x0002, 5000, None)
    os.environ['PATH'] = os.environ.get('PATH', '') + os.pathsep + folder
    return {'added': folder}


def claude_model(value):
    """Return the --model value for Claude Code, or None for the user's own default."""
    v = str(value or 'default').strip()
    if v in ('', 'default'):
        return None
    if v in CLAUDE_ALIASES or CLAUDE_MODEL_RE.fullmatch(v):
        return v
    raise ValueError('Unknown Claude model. Use fable, opus, sonnet, haiku or a full name such as claude-opus-5-5.')


def _env():
    env = os.environ.copy()
    env.pop('CLAUDECODE', None)
    return env


def _run(args, timeout=20):
    try:
        p = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=timeout, env=_env())
        return p.returncode, (p.stdout or '').strip(), (p.stderr or '').strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, '', type(e).__name__


def _first_line(s):
    return (s.splitlines() or [''])[0][:200]


def pdf_tools():
    """Which PDF libraries the Python running Studio has (PyMuPDF crops source figures; pypdf only
    lists captions), and the command the "Install now" button runs (see install_pdf.py)."""
    from importlib import metadata
    import install_pdf
    out = {'pymupdf': install_pdf.version()}
    try:
        out['pypdf'] = metadata.version('pypdf')
    except metadata.PackageNotFoundError:
        out['pypdf'] = None
    cmd = [sys.executable or 'python', '-m', 'pip', 'install'] + ([] if install_pdf.in_venv() else ['--user']) + ['pymupdf']
    out['install'] = ' '.join(('"%s"' % a if ' ' in a else a) for a in cmd)
    return out


def check_claude(cli):
    out = {'target': 'claude', 'installed': bool(cli), 'version': None, 'signed_in': False, 'method': None,
           'on_path': on_path(cli), 'windows': os.name == 'nt'}
    if not cli:
        return out
    rc, so, se = _run([cli, '--version'])
    out['version'] = _first_line(so) if rc == 0 else None
    rc, so, se = _run([cli, 'auth', 'status', '--json'])
    try:
        st = json.loads(so)
        out['signed_in'] = bool(st.get('loggedIn'))
        # Only the kind of sign-in; never an e-mail address or token.
        out['method'] = str(st.get('authMethod') or '')[:40] or None
        out['provider'] = str(st.get('apiProvider') or '')[:40] or None
    except (ValueError, AttributeError):
        out['signed_in'] = False
    return out


def check_codex(cli):
    out = {'target': 'codex', 'installed': bool(cli), 'version': None, 'signed_in': False, 'method': None,
           'on_path': on_path(cli), 'windows': os.name == 'nt'}
    if not cli:
        return out
    rc, so, se = _run([cli, '--version'])
    out['version'] = _first_line(so) if rc == 0 else None
    rc, so, se = _run([cli, 'login', 'status'])
    text = (so + '\n' + se).lower()
    out['signed_in'] = rc == 0 and 'not logged in' not in text
    if out['signed_in']:
        out['method'] = 'ChatGPT' if 'chatgpt' in text else 'API key' if 'api key' in text else None
    return out


def start_login(target, cli):
    """Start `claude auth login` or `codex login` and return the sign-in link it prints."""
    if target not in ('claude', 'codex'):
        raise ValueError('Unknown sign-in target')
    if not cli:
        raise ValueError('CLI not found. Install it first.')
    with LOGIN_LOCK:
        old = LOGINS.get(target)
        if old and old['proc'].poll() is None:
            return {'started': True, 'url': old.get('url'), 'running': True}
        args = [cli, 'auth', 'login'] if target == 'claude' else [cli, 'login']
        proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding='utf-8', errors='replace', env=_env())
        entry = {'proc': proc, 'url': None, 'started': time.time()}
        LOGINS[target] = entry
    found = threading.Event()

    def reader():
        for line in proc.stdout:
            m = URL_RE.search(line)
            if m and not entry['url']:
                entry['url'] = m.group(0)
                found.set()
        proc.stdout.close()
        found.set()

    def reaper():
        # The CLI waits for the browser callback; give up after ten minutes.
        try:
            proc.wait(timeout=600)
        except subprocess.TimeoutExpired:
            proc.terminate()

    threading.Thread(target=reader, daemon=True).start()
    threading.Thread(target=reaper, daemon=True).start()
    found.wait(timeout=15)
    return {'started': True, 'url': entry['url'], 'running': proc.poll() is None}


def codex_models(home=None):
    """Models named in the user's own Codex setup: config.toml and the CLI's model cache, if any."""
    base = home or os.environ.get('CODEX_HOME') or os.path.join(os.path.expanduser('~'), '.codex')
    default, found = None, []
    try:
        with open(os.path.join(base, 'config.toml'), encoding='utf-8') as f:
            section = ''
            for line in f:
                s = line.strip()
                if s.startswith('['):
                    section = s
                m = re.match(r'model\s*=\s*"([^"]+)"', s)
                if m:
                    found.append(m.group(1))
                    if not section and not default:
                        default = m.group(1)
    except OSError:
        pass
    try:
        with open(os.path.join(base, 'models_cache.json'), encoding='utf-8') as f:
            cache = json.load(f)
        items = cache.get('models', cache) if isinstance(cache, dict) else cache
        for it in items if isinstance(items, list) else []:
            slug = it.get('slug') or it.get('id') if isinstance(it, dict) else it
            if isinstance(slug, str):
                found.append(slug)
    except (OSError, ValueError, AttributeError):
        pass
    seen, models = set(), []
    for m in found:
        if re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,79}', m) and m not in seen:
            seen.add(m)
            models.append(m)
    return {'default': default, 'models': models[:40]}
