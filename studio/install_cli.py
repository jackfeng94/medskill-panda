"""Install Claude Code or the Codex CLI with the vendors' own install commands.

Used by install.sh / install.ps1 (Claude Code, when neither CLI is on the computer) and by the
"Install" buttons on Studio's welcome and Setup pages. The commands are fixed: Anthropic's and
OpenAI's official installers, the same lines the README gives. Nothing from the browser reaches them.
Signing in stays a separate step (`claude auth login`, `codex login`), done in the browser.

    python3 studio/install_cli.py            # installs Claude Code if no AI CLI is found
"""
from __future__ import annotations
import os, shutil, subprocess, sys, threading, time

COMMANDS = {
    'claude': {'posix': 'curl -fsSL https://claude.ai/install.sh | bash',
               'nt': 'irm https://claude.ai/install.ps1 | iex'},
    'codex': {'posix': 'curl -fsSL https://chatgpt.com/codex/install.sh | sh',
              'nt': 'irm https://chatgpt.com/codex/install.ps1 | iex'},
}
JOBS = {}
_LOCK = threading.Lock()


def argv(target, nt=None):
    nt = os.name == 'nt' if nt is None else nt
    line = COMMANDS[target]['nt' if nt else 'posix']
    if nt:
        return ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', line]
    return ['bash' if shutil.which('bash') else 'sh', '-c', line]


def find(target):
    """The installed CLI, looking where the official installers put it even if PATH misses it."""
    import connect
    return shutil.which(target) or connect.first_program(connect.cli_places(target))


def start(target, popen=None):
    """Run the installer in the background; job() reports on it."""
    if target not in COMMANDS:
        raise ValueError('Unknown program')
    with _LOCK:
        old = JOBS.get(target)
        if old and old['running']:
            return status(target)
        proc = (popen or subprocess.Popen)(argv(target), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
        job = {'running': True, 'ok': None, 'log': [], 'started': time.time()}
        JOBS[target] = job

    def reader():
        for line in proc.stdout:
            job['log'] = (job['log'] + [line.rstrip()])[-40:]
        rc = proc.wait()
        job['ok'] = rc == 0 and bool(find(target))
        job['running'] = False

    threading.Thread(target=reader, daemon=True).start()
    return status(target)


def status(target):
    job = JOBS.get(target)
    if not job:
        return {'target': target, 'running': False, 'ok': None, 'log': ''}
    return {'target': target, 'running': job['running'], 'ok': job['ok'],
            'log': '\n'.join(l for l in job['log'] if l.strip())[-3000:]}


def main():
    if os.environ.get('MEDSKILL_PANDA_NO_CLAUDE') == '1':
        print('Skipping Claude Code (MEDSKILL_PANDA_NO_CLAUDE=1).')
        return 0
    have = [t for t in ('claude', 'codex') if find(t)]
    if have:
        print('Found %s; sign in from Studio if you have not yet.' % ' and '.join(
            {'claude': 'Claude Code', 'codex': 'Codex'}[t] for t in have))
        return 0
    print('Installing Claude Code (official installer from claude.ai)...')
    try:
        rc = subprocess.call(argv('claude'))
    except OSError as e:
        print('Could not run the installer: %s' % e)
        rc = 1
    if rc == 0 and find('claude'):
        print('Claude Code installed. Studio will ask you to sign in.')
        return 0
    print('Claude Code was not installed. Studio can install it, or Codex, from its welcome page.')
    return 1


if __name__ == '__main__':
    sys.exit(main())
