"""One-click checks and sign-in for Studio's Setup page.

Every command here is a fixed argument list (no shell, nothing from the browser is passed on),
so the buttons can run them directly. Sign-in starts the CLI's own browser login and reports
the sign-in link it prints; Studio never sees a password or token.
"""
from __future__ import annotations
import json, os, re, subprocess, threading, time

CLAUDE_ALIASES = ('fable', 'opus', 'sonnet', 'haiku')
CLAUDE_MODEL_RE = re.compile(r'claude-[a-z0-9][a-z0-9.-]{2,60}(\[1m\])?')
URL_RE = re.compile(r'https://[^\s"\'<>]+')
LOGINS = {}
LOGIN_LOCK = threading.Lock()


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


def check_claude(cli):
    out = {'target': 'claude', 'installed': bool(cli), 'version': None, 'signed_in': False, 'method': None}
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
    out = {'target': 'codex', 'installed': bool(cli), 'version': None, 'signed_in': False, 'method': None}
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
