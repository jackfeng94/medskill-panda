"""install.sh and install.ps1: one-command install and update of Medskill Panda Studio
(macOS and Linux; Windows, tested with PowerShell 7 wherever it is installed)."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from helpers import ROOT
from unittest import mock

INSTALLER = ROOT / "install.sh"
PS_INSTALLER = ROOT / "install.ps1"


def archive(path: Path, version="9.9.9", extra=None):
    top = "medskill-panda-main/"
    files = {".claude-plugin/plugin.json": json.dumps({"name": "medskill-panda", "version": version}),
             "studio/server.py": "print('studio')\n", "start-studio.sh": "#!/bin/sh\necho start\n",
             "Start Medskill Panda.command": "#!/bin/bash\necho start\n",
             "studio/install_pdf.py": (ROOT / "studio" / "install_pdf.py").read_text(encoding="utf-8"),
             "studio/install_cli.py": (ROOT / "studio" / "install_cli.py").read_text(encoding="utf-8")}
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
                   MEDSKILL_PANDA_NO_START="1", MEDSKILL_PANDA_NO_PDF="1",
                   MEDSKILL_PANDA_NO_CLAUDE="1")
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
        self.assertIn("Skipping PyMuPDF", r.stdout)   # the installer hands over to studio/install_pdf.py
        self.assertIn("Skipping Claude Code", r.stdout)   # and to studio/install_cli.py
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
                   MEDSKILL_PANDA_NO_PDF="1", MEDSKILL_PANDA_NO_CLAUDE="1", MEDSKILL_PANDA_ZIP_URL=zip_path.resolve().as_uri())
        script = f"Get-Content -Raw -LiteralPath '{PS_INSTALLER}' | Invoke-Expression"
        r = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", script], env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
        return r.stdout + r.stderr

    def test_installs_then_updates_in_place(self):
        z = Path(self.tmp.name) / "a.zip"
        archive(z, "1.0.0")
        out = self.run_installer(z)
        self.assertIn("Installed Medskill Panda 1.0.0", out)
        self.assertIn("Skipping PyMuPDF", out)
        self.assertIn("Skipping Claude Code", out)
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


class InstallPdfTest(unittest.TestCase):
    """studio/install_pdf.py: what install.sh, install.ps1 and Studio's "Install now" button run."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("install_pdf", ROOT / "studio" / "install_pdf.py")
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def test_nothing_runs_when_pymupdf_is_already_there(self):
        calls = []
        with mock.patch.object(self.mod, "version", return_value="1.24.0"):
            r = self.mod.install(run=lambda cmd, t: calls.append(cmd) or (0, ""))
        self.assertEqual(calls, [])
        self.assertTrue(r["ok"] and r["already"])

    def test_externally_managed_python_gets_a_user_install(self):
        calls = []
        def run(cmd, timeout):
            calls.append(cmd)
            return (1, "error: externally-managed-environment") if len(calls) == 1 else (0, "Successfully installed")
        versions = iter([None, "1.24.0"])
        with mock.patch.object(self.mod, "version", side_effect=lambda: next(versions)), \
                mock.patch.object(self.mod, "in_venv", return_value=False):
            r = self.mod.install(run=run)
        self.assertTrue(r["ok"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][1:4], ["-m", "pip", "install"])
        self.assertIn("--user", calls[0])
        self.assertNotIn("--break-system-packages", calls[0])
        self.assertIn("--user", calls[1])            # still only the user's own folder
        self.assertIn("--break-system-packages", calls[1])
        self.assertEqual(calls[1][-1], "pymupdf")

    def test_a_failed_install_reports_the_end_of_the_pip_output(self):
        with mock.patch.object(self.mod, "version", return_value=None), \
                mock.patch.object(self.mod, "in_venv", return_value=True):
            r = self.mod.install(run=lambda cmd, t: (1, "line\nERROR: no network"))
        self.assertFalse(r["ok"])
        self.assertNotIn("--user", r["command"])     # a virtual environment installs into itself
        self.assertTrue(r["log"].endswith("ERROR: no network"))


class UpdaterTest(unittest.TestCase):
    """studio/updater.py: the "Update" button on Studio's Setup page."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("updater", ROOT / "studio" / "updater.py")
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_newer_version_on_github_is_offered(self):
        answer = lambda v: (lambda url, timeout: json.dumps({"version": v}).encode())
        self.assertTrue(self.mod.check(self.dir, "2.1.1", fetch=answer("2.1.10"))["available"])
        self.assertFalse(self.mod.check(self.dir, "2.1.1", fetch=answer("2.1.1"))["available"])
        def offline(url, timeout):
            raise OSError("no network")
        r = self.mod.check(self.dir, "2.1.1", fetch=offline)
        self.assertFalse(r["available"])
        self.assertIn("no network", r["error"])

    def test_the_version_check_is_cached_but_check_again_asks_github(self):
        calls = []
        def get(url, timeout):
            calls.append(url)
            if url == self.mod.RELEASE_URL:
                raise OSError("HTTP 404: no release yet")
            return json.dumps({"version": "9.0.0"}).encode()
        old_get, old_url = self.mod._get, self.mod.VERSION_URL
        self.mod._get, self.mod.VERSION_URL = get, "https://raw.githubusercontent.com/o/r/main/plugin.json"
        self.mod._CACHE.clear()
        try:
            self.assertTrue(self.mod.check(self.dir, "2.0.0")["available"])
            self.mod.check(self.dir, "2.0.0")
            self.assertEqual(len(calls), 2)   # release, then main; the second check is answered from memory
            self.assertTrue(self.mod.check(self.dir, "2.0.0", fresh=True)["available"])
            self.assertEqual(len(calls), 4)
            self.assertIn("?t=", calls[1])   # past the five-minute cache of raw.githubusercontent.com
        finally:
            self.mod._get, self.mod.VERSION_URL = old_get, old_url
            self.mod._CACHE.clear()

    def test_the_latest_release_gives_version_notes_and_bundle(self):
        base = "https://github.com/jackfeng94/medskill-panda/releases/"
        release = {"tag_name": "v.2.4.0", "name": "v2.4.0", "body": "- **New:** things", "html_url": base + "tag/v2.4.0",
                   "assets": [{"name": "medskill-panda-2.4.0.zip", "browser_download_url": base + "download/v2.4.0/medskill-panda-2.4.0.zip"},
                              {"name": "other.zip", "browser_download_url": "https://example.org/x.zip"}]}
        self.mod._CACHE.clear()
        old_get = self.mod._get
        self.mod._get = lambda url, timeout: json.dumps(release).encode()
        try:
            r = self.mod.check(self.dir, "2.3.2")
            self.assertEqual((r["latest"], r["available"], r["notes"], r["page"]), ("2.4.0", True, "- **New:** things", base + "tag/v2.4.0"))
            self.assertEqual(self.mod._CACHE["info"]["zip"], base + "download/v2.4.0/medskill-panda-2.4.0.zip")
            release["assets"] = [{"name": "evil.zip", "browser_download_url": "https://example.org/evil.zip"}]
            release["html_url"] = "https://example.org/"
            self.mod.check(self.dir, "2.3.2", fresh=True)
            self.assertIsNone(self.mod._CACHE["info"]["zip"])   # only downloads from this repository's releases
            self.assertIsNone(self.mod._CACHE["info"]["page"])
        finally:
            self.mod._get = old_get
            self.mod._CACHE.clear()

    def test_the_release_bundle_leaves_out_the_example_and_artwork(self):
        spec = importlib.util.spec_from_file_location("release_tool", ROOT / "tools" / "release.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        files = ["studio/server.py", ".claude-plugin/plugin.json", "examples/demo-crs/check.sh", "assets/logo.png",
                 "assets/bamboo.ea5601b4.png", "tests/test_repo.py", ".github/workflows/tests.yml", "skills/README.md"]
        z = tool.bundle("0.0.1", self.dir, root=ROOT, files=[f for f in files if (ROOT / f).is_file()])
        with zipfile.ZipFile(z) as zf:
            names = set(zf.namelist())
        self.assertIn("medskill-panda/studio/server.py", names)
        self.assertIn("medskill-panda/assets/logo.png", names)
        self.assertFalse({n for n in names if "/examples/" in n or "/tests/" in n or "/.github/" in n or "bamboo." in n})
        self.assertTrue(self.mod._unpack(z, self.dir / "x").name == "medskill-panda")
        log = "# Changelog\n\n## 2.4.0\n\n- New thing.\n\n## 2.3.2\n\n- Old.\n"
        self.assertEqual(tool.notes("2.4.0", log), "- New thing.\n")

    def test_update_replaces_the_folder_and_keeps_git_and_kept_files(self):
        root = self.dir / "panda"
        (root / ".claude-plugin").mkdir(parents=True)
        (root / ".claude-plugin" / "plugin.json").write_text('{"version": "1.0.0"}', encoding="utf-8")
        (root / "old" / "gone.txt").parent.mkdir()
        (root / "old" / "gone.txt").write_text("stale", encoding="utf-8")
        (root / "keep.bat").write_text("running", encoding="utf-8")
        z = self.dir / "new.zip"
        archive(z, "1.1.0", extra={"keep.bat": "new launcher"})
        kept = self.mod.sync(self.mod._unpack(z, self.dir / "x"), root, keep={"keep.bat"})
        self.assertIn("1.1.0", (root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertTrue((root / "studio" / "server.py").is_file())
        self.assertFalse((root / "old").exists())
        self.assertEqual((root / "keep.bat").read_text(encoding="utf-8"), "running")
        self.assertEqual(kept, ["keep.bat"])
        self.assertEqual(list(root.rglob("*.panda-update")), [])

    def test_a_background_update_reports_its_phases(self):
        import time
        root = self.dir / "panda"
        (root / ".claude-plugin").mkdir(parents=True)
        (root / ".claude-plugin" / "plugin.json").write_text('{"version": "1.0.0"}', encoding="utf-8")
        z = self.dir / "new.zip"
        archive(z, "1.4.0")
        done = []
        self.mod.start(root, done.append, fetch=lambda url, timeout: z.read_bytes())
        for _ in range(200):
            if done:
                break
            time.sleep(0.02)
        job = self.mod.job()
        self.assertEqual(job["phase"], "done")
        self.assertEqual(job["result"]["version"], "1.4.0")
        self.assertEqual(done[0]["version"], "1.4.0")

    def test_download_update_end_to_end_and_unsafe_archives_are_refused(self):
        root = self.dir / "panda"
        (root / ".claude-plugin").mkdir(parents=True)
        (root / ".claude-plugin" / "plugin.json").write_text('{"version": "1.0.0"}', encoding="utf-8")
        z = self.dir / "new.zip"
        archive(z, "1.2.0")
        r = self.mod.apply(root, fetch=lambda url, timeout: z.read_bytes())
        self.assertTrue(r["ok"])
        self.assertEqual((r["version"], r["method"]), ("1.2.0", "download"))
        archive(z, "1.3.0", extra={"../evil.txt": "x"})
        with self.assertRaises(ValueError):
            self.mod.apply(root, fetch=lambda url, timeout: z.read_bytes())
        self.assertIn("1.2.0", (root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))


class InstallToolsTest(unittest.TestCase):
    """studio/install_tools.py: the helper programs on Studio's Setup page."""

    @classmethod
    def setUpClass(cls):
        import importlib.util, sys
        sys.path.insert(0, str(ROOT / "studio"))
        spec = importlib.util.spec_from_file_location("install_tools", ROOT / "studio" / "install_tools.py")
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def test_each_system_gets_a_fixed_command_and_admin_installs_are_only_shown(self):
        on = {"winget": "C:/winget.exe", "brew": "/opt/homebrew/bin/brew"}
        which = lambda name: on.get(name)
        nt = self.mod.plan("libreoffice", which, "nt")
        self.assertTrue(nt["auto"])
        self.assertEqual(nt["argv"][:5], ["C:/winget.exe", "install", "-e", "--id", "TheDocumentFoundation.LibreOffice"])
        mac = self.mod.plan("pandoc", which, "mac")
        self.assertEqual(mac["argv"], ["/opt/homebrew/bin/brew", "install", "pandoc"])
        self.assertEqual(self.mod.plan("libreoffice", which, "mac")["argv"][1:], ["install", "--cask", "libreoffice"])
        latex = self.mod.plan("latex", which, "mac")          # BasicTeX asks for an admin password
        self.assertFalse(latex["auto"])
        self.assertEqual(latex["command"], "brew install --cask basictex")
        linux = self.mod.plan("node", which, "linux")         # apt needs sudo: copy-and-run only
        self.assertFalse(linux["auto"])
        self.assertTrue(linux["command"].startswith("sudo apt install -y "))
        none = self.mod.plan("node", lambda n: None, "nt")    # no winget: the command and the download page
        self.assertFalse(none["auto"])
        self.assertTrue(none["command"].startswith("winget install") and none["url"].startswith("https://"))
        pip = self.mod.plan("python", which, "linux")
        self.assertEqual(pip["argv"][1:4], ["-m", "pip", "install"])
        with self.assertRaises(ValueError):
            self.mod.start("rm -rf /")

    def test_a_background_tool_install_reports_its_output_and_result(self):
        import io, time
        class Proc:
            stdout = io.StringIO("Found Pandoc\nSuccessfully installed\n")
            def wait(self):
                return 0
        self.mod.JOBS.clear()
        found = iter([None, None, "/opt/homebrew/bin/pandoc"])
        plan = {"auto": True, "argv": ["brew", "install", "pandoc"], "command": "brew install pandoc", "url": ""}
        with mock.patch.object(self.mod, "find", side_effect=lambda *a, **k: next(found, "/opt/homebrew/bin/pandoc")), \
                mock.patch.object(self.mod, "plan", return_value=plan):
            self.mod.start("pandoc", popen=lambda *a, **k: Proc())
            for _ in range(100):
                if not self.mod.JOBS["pandoc"]["running"]:
                    break
                time.sleep(0.02)
        r = self.mod._job_state("pandoc")
        self.assertTrue(r["ok"])
        self.assertTrue(r["log"].endswith("Successfully installed"))
        with mock.patch.object(self.mod, "find", return_value=None), \
                mock.patch.object(self.mod, "plan", return_value={**plan, "auto": False}):
            with self.assertRaises(ValueError):
                self.mod.start("latex")

    def test_the_agent_reaches_tools_installed_off_path(self):
        with tempfile.TemporaryDirectory() as td:
            prefix = Path(td) / "tools"
            pkg = prefix / "node_modules" / "pptxgenjs"
            pkg.mkdir(parents=True)
            (pkg / "package.json").write_text('{"version": "3.12.0"}', encoding="utf-8")
            soffice = Path(td) / "LibreOffice" / "soffice"
            soffice.parent.mkdir()
            soffice.write_text("", encoding="utf-8")
            old = self.mod.PREFIX
            self.mod.PREFIX = prefix
            try:
                self.assertEqual(self.mod.find("pptxgenjs"), "pptxgenjs 3.12.0")
                with mock.patch.object(self.mod, "find", side_effect=lambda t, *a: str(soffice) if t == "libreoffice" else None):
                    env = self.mod.child_env({"PATH": os.pathsep.join(["/usr/bin", "/bin"])})
            finally:
                self.mod.PREFIX = old
        self.assertIn(str(soffice.parent), env["PATH"].split(os.pathsep)[2:])
        self.assertTrue(env["NODE_PATH"].startswith(str(prefix / "node_modules")))


class InstallCliTest(unittest.TestCase):
    """studio/install_cli.py: Claude Code or Codex with the vendors' own installers."""

    @classmethod
    def setUpClass(cls):
        import importlib.util, sys
        sys.path.insert(0, str(ROOT / "studio"))
        spec = importlib.util.spec_from_file_location("install_cli", ROOT / "studio" / "install_cli.py")
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def test_only_the_official_install_commands_are_run(self):
        self.assertEqual(self.mod.argv("claude", nt=True)[-1], "irm https://claude.ai/install.ps1 | iex")
        self.assertEqual(self.mod.argv("claude", nt=False)[-1], "curl -fsSL https://claude.ai/install.sh | bash")
        self.assertIn("chatgpt.com/codex/install.sh", self.mod.argv("codex", nt=False)[-1])
        with self.assertRaises(ValueError):
            self.mod.start("rm -rf /")

    def test_a_background_install_reports_its_output_and_result(self):
        import io, time
        class Proc:
            stdout = io.StringIO("Downloading...\nInstalled\n")
            def wait(self):
                return 0
        self.mod.JOBS.clear()
        with mock.patch.object(self.mod, "find", return_value="/home/u/.local/bin/claude"):
            self.mod.start("claude", popen=lambda *a, **k: Proc())
            for _ in range(50):
                if not self.mod.status("claude")["running"]:
                    break
                time.sleep(0.02)
        r = self.mod.status("claude")
        self.assertTrue(r["ok"])
        self.assertTrue(r["log"].endswith("Installed"))

    def test_the_installer_leaves_an_existing_ai_cli_alone(self):
        calls = []
        with mock.patch.object(self.mod, "find", side_effect=lambda t: "/usr/bin/codex" if t == "codex" else None), \
                mock.patch.object(self.mod.subprocess, "call", side_effect=lambda *a: calls.append(a) or 0), \
                mock.patch.dict(os.environ, {"MEDSKILL_PANDA_NO_CLAUDE": ""}):
            self.assertEqual(self.mod.main(), 0)
        self.assertEqual(calls, [])
