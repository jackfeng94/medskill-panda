"""studio/progress.py: live progress from the stream, the agent's to-do list and STATUS.md."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

from helpers import ROOT

sys.path.insert(0, str(ROOT / "studio"))
import progress  # noqa: E402

STATUS = """# STATUS
| # | Stage | State |
|---|-------|-------|
| 1 | Brief | done |
| 2 | Plan | done, approved |
| 3 | Evidence | done |
| 4 | Figures | doing |
| 5 | Build | todo |
| 6 | Audit | todo |
"""


class ProgressTest(unittest.TestCase):
    def test_tool_calls_are_described_without_contents(self):
        with tempfile.TemporaryDirectory() as d:
            t = progress.Tracker(d)
            w = t.tool("Write", {"file_path": os.path.join(d, "talk", "plan.md"), "content": "secret text"})
            self.assertEqual((w["kind"], w["target"]), ("write", "talk/plan.md"))
            r = t.tool("Bash", {"command": "python3 build.py " + "x" * 200, "description": "Build the deck"})
            self.assertEqual((r["kind"], r["target"]), ("run", "Build the deck"))
            self.assertEqual(t.tool("mcp__pubmed__search_articles", {})["target"], "search_articles")
            self.assertEqual(t.snapshot(d)["steps"], 3)
            self.assertNotIn("secret", json.dumps(t.snapshot(d)))

    def test_partial_tool_call_shows_its_file_while_it_is_written(self):
        with tempfile.TemporaryDirectory() as d:
            t = progress.Tracker(d)
            t.stream({"type": "content_block_start", "content_block": {"type": "tool_use", "name": "Write"}})
            path = json.dumps(os.path.join(d, "talk", "build", "deck.json"))
            for piece in ('{"file_pa', 'th": ' + path[:6], path[6:] + ', "content": "', "a" * 5000):
                t.stream({"type": "content_block_delta", "delta": {"type": "input_json_delta", "partial_json": piece}})
            c = t.snapshot(d)["composing"]
            self.assertEqual((c["tool"], c["target"]), ("Write", "talk/build/deck.json"))
            self.assertGreater(c["chars"], 5000)
            self.assertNotIn("head", c)
            t.stream({"type": "content_block_stop"})
            self.assertIsNone(t.snapshot(d)["composing"])

    def test_percent_and_current_stage_come_from_status_md(self):
        with tempfile.TemporaryDirectory() as d:
            talk = Path(d) / "crs-talk"
            talk.mkdir()
            (talk / "brief.md").write_text("brief", encoding="utf-8")
            (talk / "STATUS.md").write_text(STATUS, encoding="utf-8")
            snap = progress.Tracker(d).snapshot(d)
            self.assertEqual([s["state"] for s in snap["stages"]], ["done"] * 3 + ["doing", "todo", "todo"])
            self.assertEqual(snap["stage"]["name"], "Figures")
            self.assertEqual(snap["percent"], round(100 * 3.5 / 6))

    def test_todo_list_gives_percent_when_there_is_no_talk_folder(self):
        with tempfile.TemporaryDirectory() as d:
            t = progress.Tracker(d)
            t.tool("TodoWrite", {"todos": [{"content": "Read the paper", "status": "completed"},
                                           {"content": "Draft methods", "status": "in_progress"},
                                           {"content": "Check references", "status": "pending"},
                                           {"content": "Lint", "status": "pending"}]})
            snap = t.snapshot(d)
            self.assertEqual(snap["percent"], round(100 * 1.5 / 4))
            self.assertEqual(len(snap["todos"]), 4)
            t.last_at = time.time() - 60
            self.assertGreaterEqual(t.snapshot(d)["idle"], 59)


if __name__ == "__main__":
    unittest.main()
