"""Helper programs the skills use, checked and installed from Studio's Setup page.

Claude Code or Codex is enough to plan and write. Some steps need more on the computer:
Node.js and pptxgenjs (Bamboo frames, PowerPoint drafts), LibreOffice (renders PPTX and DOCX to
PDF and images for the checks), Pandoc (Markdown and Word), LaTeX (Beamer, LaTeX posters), Tesseract
(reads text burned into clinical images, to cover patient identifiers), Git
(Claude Code's Bash tool on Windows) and a few Python packages (python-pptx, python-docx, pypdf…).

Every install command is fixed in TOOLS: the browser only names a tool. Studio runs it when the
computer has a package manager that needs no administrator password (winget on Windows, Homebrew
on macOS, pip and npm for the user); otherwise the page shows the command to copy and a download
link. Programs installed while Studio runs are often not on its PATH yet, so `find` also looks in
the folders the installers use, and `child_env` adds those folders for the agent.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, threading, time
from pathlib import Path

import install_pdf

PIP = ('python-pptx', 'python-docx', 'pypdf', 'openpyxl', 'requests', 'markitdown', 'matplotlib', 'pillow')

# bins: names on PATH; places: where the installers put them (%VAR% expanded); winget id, Homebrew
# formula (brew) or cask, apt packages for the copied Linux command, and the vendor's download page.
TOOLS = {
    'python': {'pip': PIP},
    # Crops the figures and tables of source PDFs onto slides (also offered on the welcome page).
    'pymupdf': {'pip': ('PyMuPDF',)},
    'node': {'bins': ('node',), 'nt': [r'%ProgramFiles%\nodejs\node.exe'],
             'winget': 'OpenJS.NodeJS.LTS', 'brew': 'node', 'apt': 'nodejs npm', 'url': 'https://nodejs.org/en/download'},
    'pptxgenjs': {'npm': 'pptxgenjs', 'needs': 'node', 'url': 'https://www.npmjs.com/package/pptxgenjs'},
    'libreoffice': {'bins': ('soffice', 'libreoffice'), 'nt': [r'%ProgramFiles%\LibreOffice\program\soffice.exe'],
                    'mac': ['/Applications/LibreOffice.app/Contents/MacOS/soffice'],
                    'winget': 'TheDocumentFoundation.LibreOffice', 'cask': 'libreoffice',
                    'apt': 'libreoffice-impress libreoffice-writer', 'url': 'https://www.libreoffice.org/download/download/'},
    'pandoc': {'bins': ('pandoc',), 'nt': [r'%LOCALAPPDATA%\Pandoc\pandoc.exe', r'%ProgramFiles%\Pandoc\pandoc.exe'],
               'winget': 'JohnMacFarlane.Pandoc', 'brew': 'pandoc', 'apt': 'pandoc', 'url': 'https://pandoc.org/installing.html'},
    # BasicTeX's installer asks for an administrator password, so on macOS it is copy-and-run only.
    'latex': {'bins': ('xelatex', 'pdflatex'),
              'nt': [r'%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\xelatex.exe', r'%ProgramFiles%\MiKTeX\miktex\bin\x64\xelatex.exe'],
              'mac': ['/Library/TeX/texbin/xelatex'], 'winget': 'MiKTeX.MiKTeX', 'cask_admin': 'basictex',
              'apt': 'texlive-xetex texlive-latex-extra latexmk', 'url': 'https://www.latex-project.org/get/'},
    # OCR for image-deidentify. tesseract-lang (macOS) and tesseract-ocr-vie (Linux) add Vietnamese;
    # on Windows the UB Mannheim build includes English, and Vietnamese is chosen in its installer.
    'tesseract': {'bins': ('tesseract',), 'nt': [r'%ProgramFiles%\Tesseract-OCR\tesseract.exe',
                                                 r'%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe'],
                  'mac': ['/opt/homebrew/bin/tesseract', '/usr/local/bin/tesseract'],
                  'winget': 'UB-Mannheim.TesseractOCR', 'brew': 'tesseract tesseract-lang',
                  'apt': 'tesseract-ocr tesseract-ocr-vie', 'url': 'https://tesseract-ocr.github.io/tessdoc/Installation.html'},
    'git': {'bins': ('git',), 'nt': [r'%ProgramFiles%\Git\cmd\git.exe'], 'winget': 'Git.Git', 'xcode': True,
            'apt': 'git', 'url': 'https://git-scm.com/downloads'},
}
PREFIX = None          # Studio sets this to the folder that holds pptxgenjs (npm --prefix)
JOBS = {}
_LOCK = threading.Lock()


def system():
    return 'nt' if os.name == 'nt' else 'mac' if sys.platform == 'darwin' else 'linux'


def _quote(args):
    return ' '.join('"%s"' % a if (' ' in a or not a) else a for a in args)


def _prefix():
    return Path(PREFIX or Path.home() / '.medskill-panda' / 'tools')


def _dist(name):
    from importlib import metadata
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def brew(which=shutil.which):
    return which('brew') or next((p for p in ('/opt/homebrew/bin/brew', '/usr/local/bin/brew') if os.path.isfile(p)), None)


def find(tool, which=shutil.which, plat=None):
    """Where the tool is (a path, or the version of a package), or None."""
    spec, plat = TOOLS[tool], plat or system()
    if 'pip' in spec:
        missing = [p for p in spec['pip'] if not _dist(p)]
        if missing:
            return None
        return spec['pip'][0] + ' ' + _dist(spec['pip'][0]) if len(spec['pip']) == 1 else 'Python ' + sys.version.split()[0]
    if 'npm' in spec:
        pkg = _prefix() / 'node_modules' / spec['npm'] / 'package.json'
        dirs = [pkg.parent] + [Path(d) / spec['npm'] for d in os.environ.get('NODE_PATH', '').split(os.pathsep) if d]
        for d in dirs:
            try:
                return spec['npm'] + ' ' + json.loads((d / 'package.json').read_text(encoding='utf-8'))['version']
            except (OSError, ValueError, KeyError):
                continue
        return None
    for b in spec['bins']:
        hit = which(b)
        if hit:
            return hit
    for p in spec.get(plat, []):
        p = os.path.expandvars(p)
        if os.path.isfile(p):
            return p
    return None


def missing_packages(tool='python'):
    return [p for p in TOOLS[tool].get('pip', ()) if not _dist(p)]


def plan(tool, which=shutil.which, plat=None):
    """How to install the tool here: {auto, argv, command, url}. auto means Studio can run argv itself."""
    spec, plat = TOOLS[tool], plat or system()
    url = spec.get('url', '')
    if 'pip' in spec:
        argv = install_pdf.pip_command(packages=missing_packages(tool) or list(spec['pip']))
        return {'auto': True, 'argv': argv, 'command': _quote(argv), 'url': ''}
    if 'npm' in spec:
        node = find(spec['needs'], which, plat)
        npm = which('npm') or (node and next((str(Path(node).parent / n) for n in ('npm.cmd', 'npm')
                                              if (Path(node).parent / n).is_file()), None))
        argv = [npm or 'npm', 'install', '--prefix', str(_prefix()), '--no-audit', '--no-fund', spec['npm']]
        return {'auto': bool(npm), 'argv': argv if npm else None, 'command': _quote(argv), 'url': url, 'needs': None if npm else spec['needs']}
    if plat == 'nt' and spec.get('winget'):
        wg = which('winget')
        argv = [wg or 'winget', 'install', '-e', '--id', spec['winget'], '--accept-package-agreements',
                '--accept-source-agreements', '--disable-interactivity']
        return {'auto': bool(wg), 'argv': argv if wg else None, 'command': _quote(['winget'] + argv[1:]), 'url': url}
    if plat == 'mac':
        if spec.get('xcode'):
            return {'auto': True, 'argv': ['xcode-select', '--install'], 'command': 'xcode-select --install', 'url': url}
        b = brew(which)
        if spec.get('cask_admin'):
            return {'auto': False, 'argv': None, 'command': 'brew install --cask ' + spec['cask_admin'], 'url': url}
        rest = ['install', '--cask', spec['cask']] if spec.get('cask') else ['install'] + spec['brew'].split() if spec.get('brew') else None
        if rest:
            return {'auto': bool(b), 'argv': [b] + rest if b else None, 'command': _quote(['brew'] + rest), 'url': url}
    if plat == 'linux' and spec.get('apt'):
        return {'auto': False, 'argv': None, 'command': 'sudo apt install -y ' + spec['apt'], 'url': url}
    return {'auto': False, 'argv': None, 'command': '', 'url': url}


def _job_state(tool):
    job = JOBS.get(tool)
    if not job:
        return {'running': False, 'ok': None, 'log': ''}
    return {'running': job['running'], 'ok': job['ok'], 'log': '\n'.join(l for l in job['log'] if l.strip())[-3000:]}


def status(which=shutil.which, plat=None):
    """Every tool with where it is, how to install it and the state of a running install."""
    out = []
    for tool in TOOLS:
        where = find(tool, which, plat)
        row = {'id': tool, 'installed': bool(where), 'where': where or ''}
        if 'pip' in TOOLS[tool]:
            row['missing'] = missing_packages(tool)
        if not where:
            p = plan(tool, which, plat)
            row.update({k: p.get(k) for k in ('auto', 'command', 'url', 'needs')})
        row.update(_job_state(tool))
        out.append(row)
    return {'system': plat or system(), 'tools': out}


def start(tool, popen=None):
    """Run the tool's fixed install command in the background; status() reports on it."""
    if tool not in TOOLS:
        raise ValueError('Unknown tool')
    with _LOCK:
        old = JOBS.get(tool)
        if old and old['running']:
            return _job_state(tool)
        if find(tool):
            return {'running': False, 'ok': True, 'log': ''}
        p = plan(tool)
        if not p['auto']:
            raise ValueError('Studio cannot install this here; copy the command or use the download page.')
        job = {'running': True, 'ok': None, 'log': [], 'started': time.time()}
        JOBS[tool] = job

    def work():
        try:
            if 'pip' in TOOLS[tool]:
                rc, cmd, text = install_pdf.pip_install(missing_packages(tool))
                job['log'] = text.splitlines()[-40:]
            else:
                if 'npm' in TOOLS[tool]:
                    _prefix().mkdir(parents=True, exist_ok=True)
                proc = (popen or subprocess.Popen)(p['argv'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                                    stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace',
                                                    env=child_env(os.environ.copy()))
                for line in proc.stdout:
                    job['log'] = (job['log'] + [line.rstrip()])[-40:]
                rc = proc.wait()
            # xcode-select only opens Apple's installer window; it finishes on its own later.
            job['ok'] = bool(find(tool)) or (rc == 0 and TOOLS[tool].get('xcode') and system() == 'mac')
        except Exception as e:      # never leave the page waiting on a job that died
            job['log'] = job['log'] + [str(e)]
            job['ok'] = False
        job['running'] = False

    threading.Thread(target=work, daemon=True).start()
    return _job_state(tool)


def child_env(env):
    """The agent's environment: folders of tools found off PATH are added, and NODE_PATH reaches pptxgenjs."""
    paths = env.get('PATH', '').split(os.pathsep)
    seen = {os.path.normcase(p) for p in paths if p}
    extra = []
    for tool, spec in TOOLS.items():
        if 'bins' not in spec:
            continue
        where = find(tool)
        if where and os.path.isfile(where):
            d = os.path.dirname(where)
            if os.path.normcase(d) not in seen:
                extra.append(d)
                seen.add(os.path.normcase(d))
    if system() == 'mac':
        b = brew()
        if b and os.path.normcase(os.path.dirname(b)) not in seen:
            extra.append(os.path.dirname(b))
    if extra:
        env['PATH'] = os.pathsep.join([p for p in paths if p] + extra)
    modules = _prefix() / 'node_modules'
    if modules.is_dir():
        env['NODE_PATH'] = os.pathsep.join([str(modules)] + [p for p in env.get('NODE_PATH', '').split(os.pathsep) if p])
    return env
