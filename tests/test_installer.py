"""install.sh: one-command install and update of Medskill Panda Studio (macOS, Linux)."""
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


if __name__ == "__main__":
    unittest.main()
