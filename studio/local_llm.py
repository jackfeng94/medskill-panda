"""Local model servers for Medskill Panda Studio.

Studio still runs Claude Code, so the plugin's hooks, skills and the browser permission bridge
work unchanged; only the model behind it moves to your own computer. This needs a server that
speaks the Anthropic Messages API (POST /v1/messages):

- Ollama 0.14 or later          http://127.0.0.1:11434
- LM Studio 0.4.1 or later      http://127.0.0.1:1234
- llama.cpp server (llama-server) http://127.0.0.1:8080
- anything else with /v1/messages (for example vLLM or a LiteLLM proxy): "custom"

Only loopback addresses are accepted unless PANDA_LOCAL_LLM_ALLOW_REMOTE=1 is set, so the
Studio page cannot be used to make requests to other machines. PANDA_LOCAL_LLM_TOKEN overrides
the placeholder key for servers that check one. Standard library only.
"""
from __future__ import annotations

import ipaddress
import json
import os
import re
import urllib.parse
import urllib.request

PRESETS = {
    'ollama': {'label': 'Ollama', 'url': 'http://127.0.0.1:11434', 'token': 'ollama'},
    'lmstudio': {'label': 'LM Studio', 'url': 'http://127.0.0.1:1234', 'token': 'lmstudio'},
    'llamacpp': {'label': 'llama.cpp server', 'url': 'http://127.0.0.1:8080', 'token': 'llamacpp'},
    'custom': {'label': 'Custom URL', 'url': '', 'token': 'local'},
}
MODEL_RE = re.compile(r'[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,199}')
LOOPBACK = {'localhost'}
STRIP = {'ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN', 'ANTHROPIC_CUSTOM_HEADERS', 'ANTHROPIC_BASE_URL',
         'CLAUDE_CODE_OAUTH_TOKEN', 'CLAUDE_CODE_OAUTH_REFRESH_TOKEN', 'CLAUDE_SESSION_INGRESS_TOKEN_FILE',
         'CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST', 'CLAUDE_CODE_API_KEY_HELPER_TTL_MS', 'AWS_BEARER_TOKEN_BEDROCK'}
STRIP_PREFIX = ('CLAUDE_CODE_USE_', 'CLAUDE_CODE_REMOTE', 'ANTHROPIC_VERTEX_', 'ANTHROPIC_BEDROCK_', 'ANTHROPIC_FOUNDRY_')
# Requests to the local server must not go through a corporate or sandbox proxy.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def check_url(url: str) -> str:
    """Return the normalised base URL or raise ValueError."""
    u = urllib.parse.urlsplit(str(url or '').strip())
    if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password or u.query or u.fragment:
        raise ValueError('Enter a server address such as http://127.0.0.1:11434')
    host = u.hostname.lower()
    if os.environ.get('PANDA_LOCAL_LLM_ALLOW_REMOTE') != '1':
        try:
            local = ipaddress.ip_address(host).is_loopback
        except ValueError:
            local = host in LOOPBACK
        if not local:
            raise ValueError('Only a server on this computer (127.0.0.1 or localhost) is allowed. '
                             'Set PANDA_LOCAL_LLM_ALLOW_REMOTE=1 to use another machine.')
    return urllib.parse.urlunsplit((u.scheme, u.netloc, u.path.rstrip('/'), '', ''))


def resolve(server: str, url: str = '') -> dict:
    """The preset for `server`, with the URL checked. A custom server needs its own URL."""
    if server not in PRESETS:
        raise ValueError('Unknown local model server')
    p = dict(PRESETS[server], id=server)
    p['url'] = check_url(url or p['url'])
    p['token'] = os.environ.get('PANDA_LOCAL_LLM_TOKEN') or p['token']
    return p


def check_model(name: str) -> str:
    name = str(name or '').strip()
    if not MODEL_RE.fullmatch(name):
        raise ValueError('Choose a model from the list, or type its exact name')
    return name


def _get(url: str, token: str, timeout: float = 3.0):
    req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token, 'x-api-key': token})
    with _OPENER.open(req, timeout=timeout) as r:
        return json.loads(r.read(2_000_000) or b'{}')


def list_models(server: str, url: str = '') -> dict:
    """Ask the server which models it has. Never raises for a server that is simply off."""
    p = resolve(server, url)
    names, reachable, error = [], False, ''
    for path, pick in (('/v1/models', lambda d: [m.get('id') for m in d.get('data', [])]),
                       ('/api/tags', lambda d: [m.get('name') for m in d.get('models', [])])):
        try:
            got = pick(_get(p['url'] + path, p['token']))
            reachable = True
            names = sorted({n for n in got if isinstance(n, str) and MODEL_RE.fullmatch(n)})
            if names:
                break
        except Exception as e:  # off, wrong port, or not this kind of server
            error = error or str(getattr(e, 'reason', e))
    return {'server': p['id'], 'label': p['label'], 'url': p['url'], 'reachable': reachable,
            'models': names, 'error': '' if reachable else error}


def child_env(base: dict, p: dict, model: str) -> dict:
    """Environment for a Claude Code run against the local server: every model slot, including
    the small background model and subagents, points at the chosen local model, and nothing
    is sent to Anthropic."""
    # Drop every variable that could carry an Anthropic or cloud credential or route requests
    # elsewhere, so the local server never receives your real sign-in token.
    env = {k: v for k, v in base.items() if k not in STRIP and not k.startswith(STRIP_PREFIX)}
    env.update({
        'ANTHROPIC_BASE_URL': p['url'],
        'ANTHROPIC_AUTH_TOKEN': p['token'],
        'ANTHROPIC_API_KEY': '',
        'ANTHROPIC_MODEL': model,
        'ANTHROPIC_DEFAULT_OPUS_MODEL': model,
        'ANTHROPIC_DEFAULT_SONNET_MODEL': model,
        'ANTHROPIC_DEFAULT_HAIKU_MODEL': model,
        'ANTHROPIC_SMALL_FAST_MODEL': model,
        'CLAUDE_CODE_SUBAGENT_MODEL': model,
        'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC': '1',
    })
    extra = 'localhost,127.0.0.1,::1'
    for k in ('NO_PROXY', 'no_proxy'):
        env[k] = (env.get(k, '') + ',' + extra).strip(',')
    return env


def shell_prefix(p: dict, model: str) -> list:
    """Assignments to put before `claude` in the copy-to-terminal command."""
    return ['ANTHROPIC_BASE_URL=' + p['url'], 'ANTHROPIC_AUTH_TOKEN=' + p['token'], 'ANTHROPIC_API_KEY=',
            'ANTHROPIC_MODEL=' + model, 'ANTHROPIC_SMALL_FAST_MODEL=' + model,
            'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1']
