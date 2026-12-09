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
        self.assertEqual(len(slides["scenarios"]), 188)
        self.assertEqual(len(slides["patterns"]), 60)
        self.assertEqual(len(slides["themes"]), 7)
        self.assertEqual(len(posters["scenarios"]), 24)
        self.assertEqual(len(posters["patterns"]), 8)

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
                                 capture_output=True, text=True, timeout=240, env=env, cwd=str(ROOT))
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


if __name__ == "__main__":
    unittest.main()
