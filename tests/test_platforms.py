"""Studio, the OpenAI package and the Bamboo MCP app: the parts that run outside Claude Code."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

try:
    import yaml  # noqa: F401
except ImportError:  # the OpenAI build needs PyYAML
    yaml = None


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MCP = load("bamboo_mcp", ROOT / "openai" / "mcp" / "server.py")


class BambooCatalogTest(unittest.TestCase):
    def test_catalog_sizes(self):
        refs = ROOT / "skills" / "presentation-bamboo" / "references"
        slides = json.loads((refs / "bamboo.json").read_text(encoding="utf-8"))
        posters = json.loads((refs / "posters.json").read_text(encoding="utf-8"))
        self.assertEqual(len(slides["scenarios"]), 192)
        self.assertEqual(len(slides["patterns"]), 60)
        self.assertEqual(len(slides["themes"]), 7)
        self.assertEqual(len(posters["scenarios"]), 24)
        self.assertEqual(len(posters["patterns"]), 8)

    def test_catalogue_is_organised_by_talk_job_and_kind(self):
        slides = json.loads((ROOT / "skills" / "presentation-bamboo" / "references" / "bamboo.json").read_text(encoding="utf-8"))
        pats, talks = slides["patterns"], {t["id"] for t in slides["talks"]}
        in_jobs = [p for j in slides["jobs"] for p in j["patterns"]]
        self.assertEqual(len(slides["jobs"]), 8)
        self.assertEqual(sorted(in_jobs), sorted(pats))  # every slide type in exactly one job
        for pid, p in pats.items():
            self.assertTrue(p.get("vi"), pid)
            self.assertIn(pid, next(j for j in slides["jobs"] if j["id"] == p["job"])["patterns"])
        for s in slides["scenarios"]:
            self.assertTrue(s["talk"] and set(s["talk"]) <= talks, s["id"])
            self.assertEqual(s["kind"], "example" if s["slides"] == 1 else "recipe", s["id"])
            self.assertEqual(s["slides"], len(s["sequence"]), s["id"])
            if s["kind"] == "example":
                self.assertEqual(s["job"], pats[s["sequence"][0]]["job"], s["id"])
        for t in talks:  # every kind of talk has at least three whole-talk skeletons of its own
            self.assertGreaterEqual(sum(1 for s in slides["scenarios"] if s["kind"] == "recipe" and t in s["talk"]), 3, t)

    def test_suggestions_fit_the_talk_and_the_job_and_say_why(self):
        sys.path.insert(0, str(ROOT / "skills" / "presentation-bamboo" / "scripts"))
        from bamboo_suggest import load, reason_text, suggest
        b = load()
        case = suggest(b, "case")
        self.assertEqual(case[0]["id"], "S191")
        self.assertTrue(all(x["kind"] == "recipe" for x in case))
        jc = suggest(b, "journal-club", "clinical")
        self.assertEqual(len(jc), 3)
        self.assertEqual(jc[0]["id"], "S012")  # a forest plot comes before rarer clinical slide types
        for x in jc:
            self.assertIn("journal-club", next(s for s in b["scenarios"] if s["id"] == x["id"])["talk"])
            self.assertTrue(any(b["patterns"][p]["job"] == "clinical" for p in x["sequence"]))
            self.assertIn("Journal club", reason_text(x["reasons"], b, "en"))
        self.assertEqual(len({tuple(x["sequence"]) for x in jc}), 3)  # three different layouts
        self.assertEqual(suggest(b, None, "charts", "funnel")[0]["id"], "S037")
        self.assertEqual(suggest(b, "teaching", None, "zzzz"), [])
        cli = subprocess.run([sys.executable, "-B", str(ROOT / "skills/presentation-bamboo/scripts/find-layout.py"), "--suggest", "--talk", "proposal", "--lang", "en"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        out = json.loads(cli.stdout)
        self.assertEqual([x["id"] for x in out][:1], ["S084"])
        self.assertIn("6-slide skeleton", out[0]["why"])

    def test_mcp_browse_takes_talk_and_job(self):
        d = MCP.search("", "slide", "lab", "omics")
        self.assertEqual(len(d["suggestions"]), 3)
        self.assertTrue(all("Lab meeting" in x["why"] for x in d["suggestions"]))
        self.assertTrue(all("lab" in x["talk"] for x in d["scenarios"]))
        with self.assertRaises(ValueError):
            MCP.search("", "slide", "unknown")
        props = MCP.rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"][0]["inputSchema"]["properties"]
        self.assertEqual(set(props), {"query", "kind", "talk", "job"})

    def test_search_matches_whole_words_and_trial_abbreviations(self):
        ali = [s["id"] for s in MCP.search("ALI")["scenarios"]]
        self.assertTrue(ali)
        for sid in ali:  # "ALI" must not find "validation" or "quality"
            text = " ".join(str(MCP.SCENARIOS[sid].get(k, "")) for k in ("id", "vi", "en", "group", "guidance"))
            self.assertRegex(text.lower(), r"(?<!\w)ali")
        self.assertIn("P001", [s["id"] for s in MCP.search("RCT", "poster")["scenarios"]])
        self.assertEqual(MCP.search("", "poster")["matches"], 24)

    def test_mcp_lists_both_tools_and_the_widget(self):
        tools = MCP.rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, {"browse_bamboo", "get_bamboo_layout"})
        res = MCP.rpc({"jsonrpc": "2.0", "id": 2, "method": "resources/list"})["result"]["resources"]
        self.assertEqual(res[0]["mimeType"], "text/html;profile=mcp-app")


class StudioTest(unittest.TestCase):
    """Studio's own end-to-end checks, run against a simulated CLI (no model is called)."""

    def run_script(self, name):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HOME=home, PANDA_STUDIO_HOME=home)
            res = subprocess.run([sys.executable, "-B", str(ROOT / "studio" / "tests" / name)],
                                 capture_output=True, text=True, timeout=240, env=env, cwd=str(ROOT), encoding="utf-8", errors="replace")
        self.assertEqual(res.returncode, 0, res.stdout[-2000:] + res.stderr[-2000:])
        self.assertIn("PASS", res.stdout)

    def test_claude_bridge(self):
        self.run_script("test_studio.py")

    def test_codex_adapter(self):
        self.run_script("test_codex.py")


@unittest.skipIf(yaml is None, "PyYAML is not installed")
class OpenAIPackageTest(unittest.TestCase):
    def test_committed_package_matches_a_fresh_build(self):
        """openai/plugin is generated: rebuild it after changing a skill or the Panda agent."""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "plugin"
            subprocess.run([sys.executable, "-B", str(ROOT / "openai" / "tools" / "build_plugin.py"),
                            "--output", str(out)], check=True, capture_output=True, timeout=240)
            fresh = {p.relative_to(out): p.read_bytes() for p in out.rglob("*") if p.is_file()}
            committed = {p.relative_to(ROOT / "openai" / "plugin"): p.read_bytes()
                         for p in (ROOT / "openai" / "plugin").rglob("*")
                         if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(sorted(map(str, fresh)), sorted(map(str, committed)))
        stale = [str(k) for k in fresh if fresh[k] != committed[k]]
        self.assertFalse(stale, f"rebuild openai/plugin: {stale[:5]}")

    def test_versions_agree(self):
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        manifest = json.loads((ROOT / "openai" / "plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], version)


class LocalModelTest(unittest.TestCase):
    """Studio's local-model engine: address checks, model listing, and a clean child environment."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("local_llm", ROOT / "studio" / "local_llm.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def test_only_this_computer_unless_allowed(self):
        m = self.m
        self.assertEqual(m.check_url("http://127.0.0.1:11434/"), "http://127.0.0.1:11434")
        self.assertEqual(m.check_url("http://localhost:1234"), "http://localhost:1234")
        for bad in ("http://example.com:11434", "http://10.0.0.5:8080", "file:///etc/passwd", "http://u:p@127.0.0.1:1", "ftp://127.0.0.1"):
            with self.subTest(url=bad), self.assertRaises(ValueError):
                m.check_url(bad)
        os.environ["PANDA_LOCAL_LLM_ALLOW_REMOTE"] = "1"
        try:
            self.assertEqual(m.check_url("http://10.0.0.5:8080"), "http://10.0.0.5:8080")
        finally:
            del os.environ["PANDA_LOCAL_LLM_ALLOW_REMOTE"]
        with self.assertRaises(ValueError):
            m.check_model("qwen3; rm -rf /")
        self.assertEqual(m.check_model("qwen3-coder:30b"), "qwen3-coder:30b")

    def test_child_env_points_every_model_at_the_local_server_and_drops_credentials(self):
        m = self.m
        base = {"PATH": "/bin", "ANTHROPIC_API_KEY": "sk-real", "CLAUDE_CODE_OAUTH_TOKEN": "oauth-real",
                "CLAUDE_CODE_USE_BEDROCK": "1", "ANTHROPIC_CUSTOM_HEADERS": "x: y", "NO_PROXY": "corp"}
        env = m.child_env(base, m.resolve("lmstudio"), "gpt-oss:20b")
        self.assertEqual(env["ANTHROPIC_BASE_URL"], "http://127.0.0.1:1234")
        self.assertEqual(env["ANTHROPIC_AUTH_TOKEN"], "lmstudio")
        self.assertEqual(env["ANTHROPIC_API_KEY"], "")
        for k in ("ANTHROPIC_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL", "ANTHROPIC_SMALL_FAST_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL"):
            self.assertEqual(env[k], "gpt-oss:20b", k)
        for k in ("CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "ANTHROPIC_CUSTOM_HEADERS"):
            self.assertNotIn(k, env)
        self.assertIn("127.0.0.1", env["NO_PROXY"])
        self.assertTrue(env["NO_PROXY"].startswith("corp"))

    def test_list_models_reads_the_running_server_and_reports_one_that_is_off(self):
        import http.server
        import threading

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                body = json.dumps({"data": [{"id": "qwen3-coder"}, {"id": "bad name;"}]}).encode()
                self.send_response(200 if self.path == "/v1/models" else 404)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            got = self.m.list_models("custom", "http://127.0.0.1:%d" % srv.server_port)
            self.assertTrue(got["reachable"])
            self.assertEqual(got["models"], ["qwen3-coder"])
        finally:
            srv.shutdown()
            srv.server_close()
        off = self.m.list_models("custom", "http://127.0.0.1:%d" % srv.server_port)
        self.assertFalse(off["reachable"])
        self.assertEqual(off["models"], [])

    def test_every_interface_string_has_an_english_version(self):
        import re
        i18n = (ROOT / "studio" / "web" / "i18n.js").read_text(encoding="utf-8")
        app = (ROOT / "studio" / "web" / "app.js").read_text(encoding="utf-8")
        html = (ROOT / "studio" / "web" / "index.html").read_text(encoding="utf-8")
        keys = set(re.findall(r"(?:^|,)\s*'((?:[^'\\]|\\.)*)':", i18n, re.M))
        vi = re.compile("[ăâđêôơưạảãầấậẩẫằắặẳẵẹẻẽềếệểễịỉĩọỏõồốộổỗờớợởỡụủũừứựửữỳýỵỷỹ]", re.I)
        texts = re.findall(r">([^<>]+)<", html) + re.findall(r'placeholder="([^"]+)"', html)
        texts += re.findall(r"t\('([^']+)'\)", app)
        missing = []
        for s in texts:
            s = s.strip().replace("&nbsp;", "\u00a0").replace("&amp;", "&")
            if s and vi.search(s) and s not in keys:
                missing.append(s[:70])
        self.assertEqual(missing, [], "Vietnamese text without an English entry in i18n.js")


if __name__ == "__main__":
    unittest.main()


@unittest.skipIf(os.name == "nt", "fake CLIs are shell scripts")
class ConnectTest(unittest.TestCase):
    """One-click checks, sign-in and model names in Studio."""

    @classmethod
    def setUpClass(cls):
        cls.c = load("panda_connect", ROOT / "studio" / "connect.py")
        sys.path.insert(0, str(ROOT / "studio"))
        try:
            cls.codex = load("panda_codex", ROOT / "studio" / "codex_provider.py")
        finally:
            sys.path.remove(str(ROOT / "studio"))

    def fake(self, d, body):
        p = Path(d) / "cli"
        p.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        p.chmod(0o755)
        return str(p)

    def test_model_names(self):
        for ok in ("fable", "opus", "sonnet", "haiku", "claude-opus-5-5", "claude-sonnet-4-6[1m]"):
            self.assertEqual(self.c.claude_model(ok), ok)
        self.assertIsNone(self.c.claude_model("default"))
        for bad in ("gpt-5", "opus; rm -rf /", "--dangerously-skip-permissions"):
            with self.assertRaises(ValueError):
                self.c.claude_model(bad)
        self.assertIsNone(self.codex.check_model(""))
        with self.assertRaises(ValueError):
            self.codex.check_model("-c x=1")
        args = self.codex.arguments("codex", None, "gpt-5.5")
        self.assertEqual(args[args.index("-m") + 1], "gpt-5.5")
        self.assertNotIn("-m", self.codex.arguments("codex"))

    def test_checks_report_install_and_sign_in(self):
        with tempfile.TemporaryDirectory() as d:
            cli = self.fake(d, 'case "$1" in --version) echo "9.9.9 (Claude Code)";;\n'
                               'auth) echo \'{"loggedIn": true, "authMethod": "claude.ai", "email": "x@y"}\';; esac\n')
            r = self.c.check_claude(cli)
            self.assertEqual((r["installed"], r["version"], r["signed_in"], r["method"]),
                             (True, "9.9.9 (Claude Code)", True, "claude.ai"))
            self.assertNotIn("x@y", json.dumps(r))
            cli = self.fake(d, 'case "$1" in --version) echo codex-cli 1.0;; login) echo "Not logged in"; exit 1;; esac\n')
            r = self.c.check_codex(cli)
            self.assertEqual((r["version"], r["signed_in"]), ("codex-cli 1.0", False))
        self.assertFalse(self.c.check_claude(None)["installed"])

    def test_sign_in_returns_the_link_the_cli_prints(self):
        with tempfile.TemporaryDirectory() as d:
            cli = self.fake(d, 'echo "If the browser did not open, visit:"\necho "https://example.test/oauth?x=1"\nsleep 1\n')
            r = self.c.start_login("claude", cli)
            self.assertEqual(r["url"], "https://example.test/oauth?x=1")
            self.c.LOGINS["claude"]["proc"].wait(timeout=5)
        with self.assertRaises(ValueError):
            self.c.start_login("shell", "/bin/sh")

    def test_cli_found_when_installed_but_not_on_path(self):
        # The Windows Claude Code installer leaves ~/.local/bin off PATH; Studio must still find it.
        with tempfile.TemporaryDirectory() as d:
            cli = self.fake(d, "exit 0\n")
            self.assertEqual(self.c.first_program([Path(d) / "missing", Path(cli)]), cli)
            old = os.environ.get("PATH", "")
            try:
                os.environ["PATH"] = "/usr/bin"
                self.assertFalse(self.c.on_path(cli))
                os.environ["PATH"] = d + os.pathsep + "/usr/bin"
                self.assertTrue(self.c.on_path(cli))
            finally:
                os.environ["PATH"] = old
        self.assertIn(Path.home() / ".local/bin" / "claude", self.c.cli_places("claude"))
        with self.assertRaises(ValueError):
            self.c.add_to_user_path("/x/claude")  # Windows only

    def test_codex_models_come_from_the_users_config(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "config.toml").write_text('model = "gpt-a"\n[profiles.fast]\nmodel = "gpt-b"\n', encoding="utf-8")
            Path(d, "models_cache.json").write_text(json.dumps({"models": [{"slug": "gpt-c"}, {"slug": "bad name"}]}), encoding="utf-8")
            r = self.c.codex_models(d)
            self.assertEqual(r, {"default": "gpt-a", "models": ["gpt-a", "gpt-b", "gpt-c"]})
        self.assertEqual(self.c.codex_models("/nonexistent"), {"default": None, "models": []})


class TextEncodingTest(unittest.TestCase):
    """Windows reads text files as cp1252 unless told otherwise, so every text-mode file or
    subprocess call names its encoding. Studio once failed to start on Windows for this reason."""

    def test_text_io_names_its_encoding(self):
        import ast
        bad = []
        for f in sorted(ROOT.rglob("*.py")):
            rel = f.relative_to(ROOT)
            if rel.parts[0] in (".git", "node_modules") or rel.parts[:2] == ("openai", "plugin"):
                continue
            try:
                tree = ast.parse(f.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            for n in ast.walk(tree):
                if not isinstance(n, ast.Call):
                    continue
                kw = {k.arg for k in n.keywords}
                if "encoding" in kw or None in kw:
                    continue
                fn = n.func
                if isinstance(fn, ast.Attribute) and fn.attr in ("read_text", "write_text"):
                    bad.append("%s:%d %s" % (rel, n.lineno, fn.attr))
                elif isinstance(fn, ast.Name) and fn.id == "open":
                    mode = n.args[1] if len(n.args) > 1 else next((k.value for k in n.keywords if k.arg == "mode"), None)
                    if mode is None or (isinstance(mode, ast.Constant) and "b" not in str(mode.value)):
                        bad.append("%s:%d open" % (rel, n.lineno))
                elif isinstance(fn, ast.Attribute) and fn.attr in ("run", "Popen", "check_output") and \
                        ("text" in kw or "universal_newlines" in kw):
                    bad.append("%s:%d %s(text=True)" % (rel, n.lineno, fn.attr))
        self.assertEqual(bad, [], "add encoding='utf-8' (and errors='replace' for subprocess output)")

    def test_windows_launcher_forces_utf8(self):
        bat = (ROOT / "Start Medskill Panda.bat").read_text(encoding="utf-8")
        self.assertIn("PYTHONUTF8=1", bat)
