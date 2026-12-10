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
    def test_status_md_without_numbers_or_as_a_list_is_read(self):
        table = "| Stage | Skill | Status |\n|---|---|---|\n| Interview | deck-grilling | **done** |\n" \
                "| Plan | deck-planning | doing 2/5 |\n| Build | pptx | todo |\n"
        rows = progress.parse_status(table)
        self.assertEqual([(r["n"], r["name"], r["state"]) for r in rows],
                         [(1, "Interview", "done"), (2, "Plan", "doing"), (3, "Build", "todo")])
        self.assertEqual((rows[1]["count"], rows[1]["total"]), (2, 5))
        listed = "# Status\n- Brief: xong\n- Dàn ý — đang làm 1/4\n- [ ] Dựng slide\n- [x] Template\n"
        self.assertEqual([(r["name"], r["state"]) for r in progress.parse_status(listed)],
                         [("Brief", "done"), ("Dàn ý", "doing"), ("Dựng slide", "todo"), ("Template", "done")])

    def test_without_a_readable_status_md_the_talk_folder_files_give_the_stage(self):
        with tempfile.TemporaryDirectory() as d:
            talk = Path(d) / "seminar" / "classic-revision"
            talk.mkdir(parents=True)
            (talk / "brief.md").write_text("brief", encoding="utf-8")
            (talk / "STATUS.md").write_text("Working on the plan.", encoding="utf-8")
            snap = progress.Tracker(d).snapshot(d)
            self.assertEqual(snap["stage"]["name"], "Plan")
            self.assertEqual(snap["stages"][0]["state"], "done")
            self.assertIsNotNone(snap["percent"])
            self.assertIsNotNone(snap["eta"])
            (talk / "plan.md").write_text("plan", encoding="utf-8")
            (talk / "evidence").mkdir()
            (talk / "evidence" / "claims.json").write_text("[]", encoding="utf-8")
            snap = progress.Tracker(d).snapshot(d)
            self.assertEqual(snap["stage"]["name"], "Evidence")
            self.assertEqual([s["state"] for s in snap["stages"][:3]], ["done", "done", "doing"])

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
            weights = [progress.typical(n) for n in ("Brief", "Plan", "Evidence", "Figures", "Build", "Audit")]
            self.assertEqual(snap["percent"], round(100 * (sum(weights[:3]) + 0.3 * weights[3]) / sum(weights)))
            self.assertEqual(snap["stage_eta"], int(0.7 * progress.typical("Figures")))
            self.assertEqual(snap["eta"], snap["stage_eta"] + progress.typical("Build") + progress.typical("Audit"))

    def test_stage_count_gives_its_percent_and_pace(self):
        with tempfile.TemporaryDirectory() as d:
            talk = Path(d) / "crs-talk"
            talk.mkdir()
            (talk / "brief.md").write_text("brief", encoding="utf-8")
            (talk / "STATUS.md").write_text(STATUS.replace("| Figures | doing |", "| Figures | doing 2/8 |"),
                                            encoding="utf-8")
            t = progress.Tracker(d)
            t.snapshot(d)
            t.stage_start["Figures"] = time.time() - 120  # two of eight figures took two minutes
            snap = t.snapshot(d)
            self.assertEqual((snap["stage"]["count"], snap["stage"]["total"], snap["stage"]["percent"]), (2, 8, 25))
            self.assertAlmostEqual(snap["stage_eta"], 360, delta=3)
            (talk / "STATUS.md").write_text(STATUS.replace("| Figures | doing |", "| Figures | doing 3/6 sections, chờ bạn duyệt |"),
                                            encoding="utf-8")
            waiting = t.snapshot(d)
            self.assertEqual(waiting["stage"]["state"], "blocked")
            self.assertIsNone(waiting["eta"])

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
