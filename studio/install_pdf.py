"""Install PyMuPDF (crops figures and tables out of source PDFs) into the Python that runs this file.

Used by install.sh / install.ps1 right after unpacking, and by the "Cài" button on Studio's Setup page.
Standard library only. It installs into the user's own site-packages (never the system Python):
`pip install --user pymupdf`, or a plain install inside a virtual environment. A Python marked
"externally managed" (Homebrew, Debian) refuses even --user installs, so the second try adds
--break-system-packages, which with --user still writes only to the user's folder.

    python3 studio/install_pdf.py        # prints what happened; exit code 0 when PyMuPDF is there
"""
from __future__ import annotations
import importlib, os, site, subprocess, sys

PACKAGE = 'pymupdf'


def version():
    """The installed PyMuPDF version, or None."""
    from importlib import metadata
    importlib.invalidate_caches()
    try:
        return metadata.version('PyMuPDF')
    except metadata.PackageNotFoundError:
        return None


def in_venv():
    return sys.prefix != getattr(sys, 'base_prefix', sys.prefix)


def pip_command(extra=(), packages=(PACKAGE,)):
    cmd = [sys.executable or 'python', '-m', 'pip', 'install', '--disable-pip-version-check', '--no-input', '--progress-bar', 'off']
    if not in_venv():
        cmd.append('--user')
    return cmd + list(extra) + list(packages)


def _run(cmd, timeout):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
        return p.returncode, (p.stdout or '') + (p.stderr or '')
    except subprocess.TimeoutExpired:
        return 1, 'pip took longer than %d seconds' % timeout
    except OSError as e:
        return 1, str(e)


def _tail(text, lines=12):
    return '\n'.join([l for l in text.strip().splitlines() if l.strip()][-lines:])


def pip_install(packages, timeout=900, run=None):
    """pip install into the user site (or the active virtual environment), with the fallbacks for a
    missing pip and an "externally managed" Python. Returns (returncode, command, output)."""
    run = run or _run
    cmd = pip_command(packages=packages)
    rc, out = run(cmd, timeout)
    if rc != 0 and 'No module named pip' in out:
        run([sys.executable, '-m', 'ensurepip', '--upgrade'] + ([] if in_venv() else ['--user']), timeout)
        rc, out = run(cmd, timeout)
    if rc != 0 and 'externally-managed' in out:
        cmd = pip_command(['--break-system-packages'], packages)
        rc, out = run(cmd, timeout)
    if rc == 0:
        add_user_site()
    return rc, cmd, out


def add_user_site():
    """A user site folder made just now is not on sys.path yet; add it so Studio sees new packages."""
    try:
        user_site = site.getusersitepackages()
        if os.path.isdir(user_site) and user_site not in sys.path:
            site.addsitedir(user_site)
    except Exception:
        pass


def install(timeout=900, run=None):
    """Install PyMuPDF if it is missing. Returns {ok, version, already, command, log}."""
    have = version()
    if have:
        return {'ok': True, 'version': have, 'already': True, 'command': '', 'log': ''}
    rc, cmd, out = pip_install([PACKAGE], timeout, run)
    now = version()
    return {'ok': bool(now), 'version': now, 'already': False, 'command': ' '.join(cmd), 'log': _tail(out)}


def main():
    if os.environ.get('MEDSKILL_PANDA_NO_PDF') == '1':
        print('Skipping PyMuPDF (MEDSKILL_PANDA_NO_PDF=1).')
        return 0
    if version():
        print('PyMuPDF %s is already installed.' % version())
        return 0
    print('Installing PyMuPDF (crops figures and tables from PDFs)...')
    r = install()
    if r['ok']:
        print('PyMuPDF %s installed.' % r['version'])
        return 0
    print('Could not install PyMuPDF. Studio still works; install it later from the Setup page.')
    if r['log']:
        print(r['log'])
    return 1


if __name__ == '__main__':
    sys.exit(main())
