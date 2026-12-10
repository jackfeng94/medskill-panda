"""Release helper for the GitHub workflow in .github/workflows/release.yml.

    python3 tools/release.py notes  <version>          # the CHANGELOG section of that version, to stdout
    python3 tools/release.py bundle <version> <dir>    # <dir>/medskill-panda-<version>.zip

The bundle is what Studio's Update button downloads: the files under git without the worked example,
the README artwork, the tests and the CI files (about a quarter of the full archive). Everything sits
under one top folder, medskill-panda/, like the archive GitHub makes of a branch.
Standard library only.
"""
from __future__ import annotations
import re, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Left out of the update bundle. assets/ keeps the logo the launchers and Studio use.
SKIP_DIRS = ('examples/', 'tests/', '.github/', 'assets/src/')
KEEP_ASSETS = {'assets/logo.png', 'assets/logo.svg'}


def notes(version, changelog=None):
    """Text under '## <version>' in CHANGELOG.md, up to the next '## ' heading."""
    text = (changelog if changelog is not None else (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'))
    m = re.search(r'^## ' + re.escape(version) + r'[ \t]*$(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not m:
        raise SystemExit('CHANGELOG.md has no "## %s" section' % version)
    return m.group(1).strip() + '\n'


def wanted(rel):
    if rel.startswith(SKIP_DIRS) or rel == 'CLAUDE.md':
        return False
    if rel.startswith('assets/'):
        return rel in KEEP_ASSETS
    return True


def tracked(root=ROOT):
    out = subprocess.run(['git', '-C', str(root), 'ls-files', '-z'], capture_output=True, check=True).stdout
    return sorted(p for p in out.decode('utf-8').split('\0') if p)


def bundle(version, out_dir, root=ROOT, files=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / ('medskill-panda-%s.zip' % version)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for rel in (files if files is not None else tracked(root)):
            src = Path(root) / rel
            if wanted(rel) and src.is_file():
                info = zipfile.ZipInfo.from_file(src, 'medskill-panda/' + rel)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, src.read_bytes())
    return target


def main(argv):
    if len(argv) >= 2 and argv[0] == 'notes':
        sys.stdout.write(notes(argv[1]))
    elif len(argv) >= 3 and argv[0] == 'bundle':
        print(bundle(argv[1], argv[2]))
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
