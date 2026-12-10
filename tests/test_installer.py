"""install.sh and install.ps1: one-command install and update of Medskill Panda Studio
(macOS and Linux; Windows, tested with PowerShell 7 wherever it is installed)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from helpers import ROOT

INSTALLER = ROOT / "install.sh"
PS_INSTALLER = ROOT / "install.ps1"


def archive(path: Path, version="9.9.9", extra=None):
    top = "medskill-panda-main/"
    files = {".claude-plugin/plugin.json": json.dumps({"name": "medskill-panda", "version": version}),
             "studio/server.py": "print('studio')\n", "start-studio.sh": "#!/bin/sh\necho start\n",
             "Start Medskill Panda.command": "#!/bin/bash\necho start\n"}
    files.update(extra or {})
    with zipfile.ZipFile(path, "w") as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(name if name.startswith("../") else top + name)
            info.external_attr = (0o755 if name.endswith((".sh", ".command")) else 0o644) << 16
            z.writestr(info, text)


@unittest.skipIf(os.name == "nt" or not shutil.which("curl"), "needs a POSIX shell and curl")
class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_installer(self, zip_path: Path):
        env = dict(os.environ, HOME=str(self.home), MEDSKILL_PANDA_ZIP_URL=zip_path.resolve().as_uri(),
                   MEDSKILL_PANDA_NO_START="1")
        return subprocess.run(["sh", str(INSTALLER)], env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60)

    def test_installs_then_updates_in_place(self):
        z = Path(self.tmp.name) / "a.zip"
        archive(z, "1.0.0")
        r = self.run_installer(z)
        self.assertEqual(r.returncode, 0, r.stderr)
        dest = self.home / "medskill-panda"
        self.assertTrue((dest / "studio" / "server.py").is_file())
        self.assertTrue(os.access(dest / "Start Medskill Panda.command", os.X_OK))
        self.assertIn("Installed Medskill Panda 1.0.0", r.stdout)
        (dest / "stale.txt").write_text("old", encoding="utf-8")
        archive(z, "1.1.0")
        r = self.run_installer(z)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("1.1.0", (dest / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertFalse((dest / "stale.txt").exists())
        self.assertFalse((self.home / "medskill-panda.previous").exists())

    def test_refuses_a_folder_that_is_not_medskill_panda(self):
        (self.home / "medskill-panda").mkdir()
        (self.home / "medskill-panda" / "notes.txt").write_text("mine", encoding="utf-8")
        z = Path(self.tmp.name) / "a.zip"
        archive(z)
        r = self.run_installer(z)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not a Medskill Panda folder", r.stderr)
        self.assertTrue((self.home / "medskill-panda" / "notes.txt").is_file())

    def test_refuses_an_archive_that_escapes_its_folder(self):
        z = Path(self.tmp.name) / "bad.zip"
        archive(z, extra={"../evil.txt": "x"})
        r = self.run_installer(z)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((Path(self.tmp.name) / "evil.txt").exists())
        self.assertFalse((self.home / "medskill-panda").exists())


@unittest.skipUnless(shutil.which("pwsh"), "needs PowerShell 7 (pwsh)")
class PowerShellInstallerTest(unittest.TestCase):
    """The Windows installer runs as `irm ... | iex`: errors are printed, never thrown."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_installer(self, zip_path: Path):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), MEDSKILL_PANDA_NO_START="1",
                   MEDSKILL_PANDA_ZIP_URL=zip_path.resolve().as_uri())
        script = f"Get-Content -Raw -LiteralPath '{PS_INSTALLER}' | Invoke-Expression"
        r = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", script], env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
        return r.stdout + r.stderr

    def test_installs_then_updates_in_place(self):
        z = Path(self.tmp.name) / "a.zip"
        archive(z, "1.0.0")
        out = self.run_installer(z)
        self.assertIn("Installed Medskill Panda 1.0.0", out)
        dest = self.home / "medskill-panda"
        (dest / "stale.txt").write_text("old", encoding="utf-8")
        archive(z, "1.1.0")
        self.assertIn("Installed Medskill Panda 1.1.0", self.run_installer(z))
        self.assertFalse((dest / "stale.txt").exists())
        self.assertTrue((dest / "studio" / "server.py").is_file())

    def test_refuses_foreign_folders_and_unsafe_archives(self):
        (self.home / "medskill-panda").mkdir()
        z = Path(self.tmp.name) / "a.zip"
        archive(z)
        self.assertIn("not a Medskill Panda folder", self.run_installer(z))
        (self.home / "medskill-panda").rmdir()
        bad = Path(self.tmp.name) / "bad.zip"
        archive(bad, extra={"../evil.txt": "x"})
        self.assertIn("unsafe path in archive", self.run_installer(bad))
        self.assertFalse((self.home / "medskill-panda").exists())
        self.assertFalse((Path(self.tmp.name) / "evil.txt").exists())


if __name__ == "__main__":
    unittest.main()
