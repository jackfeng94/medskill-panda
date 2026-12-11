"""The 2.8 skills: journal-club, conference-abstract, reviewer-response, the learning-objective
tools of teaching-materials, and the DEMO-STUDY example that chains the practice skills."""
from __future__ import annotations

import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

SK = ROOT / "skills"
for d in ("journal-club", "conference-abstract", "reviewer-response", "teaching-materials", "pptx-deck-building",
          "data-analysis", "thesis-format"):
    p = str(SK / d / "scripts")
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import abstract  # noqa: E402
import analyze  # noqa: E402
import appraise  # noqa: E402
import check_spec  # noqa: E402
import objectives  # noqa: E402
import quiz  # noqa: E402
import respond  # noqa: E402
import thesis_check  # noqa: E402
from thesis_fixture import make_thesis  # noqa: E402


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


class Tmp(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- journal-club

class JournalClubTest(Tmp):
    EX = SK / "journal-club" / "assets" / "example"

    def setUp(self):
        super().setUp()
        self.spec = load(self.EX / "appraisal.json")
        self.paper = (self.EX / "paper.md").read_text(encoding="utf-8")

    def test_example_passes_and_builds_a_classic_deck(self):
        self.assertEqual(appraise.check(self.spec, self.paper), ([], []))
        deck = appraise.deck(self.spec)
        self.assertEqual(check_spec.check(deck, "jc-classic"), [])
        self.assertTrue(all(s.get("notes") for s in deck["slides"]))
        quiet(appraise.main, ["report", str(self.EX / "appraisal.json"), "--paper", str(self.EX / "paper.md"),
                              "--out", str(self.tmp / "w.md")])
        self.assertIn("Không rõ: 2", (self.tmp / "w.md").read_text(encoding="utf-8"))
        self.assertIn("<q>", (self.tmp / "w.html").read_text(encoding="utf-8"))

    def test_every_answer_is_tied_to_the_paper(self):
        s = copy.deepcopy(self.spec)
        s["items"][1]["quote"] = "Randomisation used a coin tossed by the surgeon in theatre"
        s["items"][4]["quote"] = ""
        s["items"][10]["quote"], s["items"][10]["comment"] = "", ""
        del s["items"][11]
        s["results"][2]["value"] = "0,74 (0,23–0,96)"
        s["certainty"] = {"rating": "low", "reasons": []}
        s["bottom_line"] = ""
        errors = " | ".join(appraise.check(s, self.paper)[0])
        for part in ("items[R2]: quote not found", "items[R5]: 'yes' needs", "items[R11]: 'unclear' needs",
                     "R12 not answered", "results[2]: 0,74", "give the reasons for downgrading", "bottom_line"):
            self.assertIn(part, errors)

    def test_checklists(self):
        for design, (tool, items) in appraise.CHECKLISTS.items():
            ids = [i[0] for i in items]
            self.assertEqual(len(ids), len(set(ids)), design)
            self.assertTrue(all(i[2].endswith("?") and i[3].endswith("?") for i in items), design)
            blank = appraise.checklist(design, "en")
            self.assertEqual(len(blank["items"]), len(items))
            self.assertIn(design, appraise.START)
        self.assertIn("design must be", appraise.check({"design": "case-series"}, None)[0][0])


# ---------------------------------------------------------------- conference-abstract

class AbstractTest(Tmp):
    EX = SK / "conference-abstract" / "assets" / "example"

    def doc(self, name="abstract_en.md"):
        return abstract.parse((self.EX / name).read_text(encoding="utf-8"))

    def test_example_passes_the_call_and_the_numbers(self):
        rules, call, values = load(self.EX / "rules.json"), (self.EX / "call.txt").read_text(encoding="utf-8"), load(self.EX / "values.json")
        errors, warnings, m = abstract.check(self.doc(), rules, call, values)
        self.assertEqual((errors, warnings), ([], []))
        self.assertEqual([s["heading"] for s in m["sections"]], ["Background", "Methods", "Results", "Conclusions"])
        self.assertEqual(m["authors"], 2)
        self.assertEqual(len(m["keywords"]), 5)
        self.assertEqual(m["abbreviations"], {"ESS": "defined", "SNOT-22": "defined"})
        vi = abstract.check(self.doc("abstract_vi.md"), load(self.EX / "rules_vi.json"), call, values)
        self.assertEqual(vi[:2], ([], []))
        self.assertEqual(abstract.compare(self.doc("abstract_vi.md"), self.doc()), [])

    def test_faults_are_caught(self):
        text = (self.EX / "abstract_en.md").read_text(encoding="utf-8")
        text = text.replace("(21.3%)", "(23.1%)").replace("(ESS)", "").replace("Results: Of", "Results: TODO Of")
        text = text.replace("# Structured follow-up", "# ESS and structured follow-up").replace("with routine care.", "with routine care [1].")
        text += "\nThis proves the benefit." + " word" * 120
        rules = load(self.EX / "rules.json")
        rules["quotes"]["words"] = "must not exceed 300 words"
        errors, warnings, _ = abstract.check(abstract.parse(text), rules, (self.EX / "call.txt").read_text(encoding="utf-8"),
                                             load(self.EX / "values.json"))
        joined = " | ".join(errors + warnings)
        for part in ("words: ", "citation", "abbreviation in the title: ESS", "placeholder", "23.1% is not in values.json",
                     "rules.quotes.words", "'proves'"):
            self.assertIn(part, joined)
        self.assertNotIn("SNOT-22 is not", joined)  # names with numbers are not results

    def test_counting_and_compare(self):
        d = abstract.parse("# A short title\nAuthors: X, Y and Z\n## Background\nOne two three.\n## Results\nRate 3,5% (n = 12).\n")
        m = abstract.measure(d)
        self.assertEqual((m["words"]["body"], m["title"]["words"], m["authors"]), (7, 3, 3))
        e = abstract.parse("# A short title\nBackground: One two three.\nResults: Rate 3.5% (n = 13).\n")
        self.assertEqual(abstract.compare(d, e), ["12 is in the first version only", "13 is in the second version only"])
        rules = {"limits": {"words": 5}, "headings": ["Background", "Methods", "Results"]}
        errors = abstract.check(d, rules)[0]
        self.assertIn("heading 'Methods' missing", errors)
        self.assertTrue(any(x.startswith("words: 7") for x in errors))


# ---------------------------------------------------------------- reviewer-response

class ResponseTest(Tmp):
    EX = SK / "reviewer-response" / "assets" / "example"

    def texts(self):
        return [(self.EX / n).read_text(encoding="utf-8") for n in ("decision.txt", "revised.md", "original.md")]

    def test_split_keeps_every_point_in_the_reviewers_words(self):
        letter = self.texts()[0]
        got = respond.split(letter)
        self.assertEqual([c["id"] for c in got], ["E1", "R1.1", "R1.2", "R1.3", "R2.1", "R2.2", "R2.3"])
        self.assertTrue(got[-1]["text"].endswith("should be estimated."))
        self.assertIn("Please report the number of patients lost to follow-up in each group.", [c["text"] for c in got])
        vi = respond.split("Ý kiến phản biện\n\nNhận xét của phản biện 1\n1. Cần nêu rõ tiêu chuẩn chọn bệnh nhân.\n"
                           "2. Bảng 2 thiếu đơn vị đo.\n\nPhản biện 2\nĐề nghị bổ sung tài liệu tham khảo mới hơn.\n")
        self.assertEqual([c["id"] for c in vi], ["R1.1", "R1.2", "R2.1"])

    def test_example_passes_and_changes_must_be_real(self):
        letter, revised, original = self.texts()
        spec = load(self.EX / "response.json")
        self.assertEqual(respond.check(spec, letter, revised, original), ([], []))
        s = copy.deepcopy(spec)
        s["comments"][1]["change"]["quote"] = "patients were assigned by a computer-generated list"
        s["comments"][0]["change"]["quote"] = "Structured follow-up care after endoscopic sinus surgery"
        s["comments"][6]["response"] = "We prefer not to."
        s["comments"][3]["response"] = "The reviewer misunderstood the analysis; obviously the conclusion stands."
        s["comments"][2]["response"] = "Done."
        del s["comments"][5]
        errors, warnings = respond.check(s, letter, revised, original)
        joined = " | ".join(errors + warnings)
        for part in ("R1.1: change.quote not found", "E1: change.quote was already in the original",
                     "R2.3: a declined point needs the reason", "this comment of the letter has no entry",
                     "R1.3: 'The reviewer misunderstood'", "R1.2: 'Done.' alone"):
            self.assertIn(part, joined)

    def test_export(self):
        spec = load(self.EX / "response.json")
        respond.to_docx(spec, self.tmp / "r.docx")
        md = respond.to_markdown(spec)
        self.assertEqual(len(re.findall(r"\*\*R\d\.\d", md)), 6)
        from docx import Document
        doc = Document(str(self.tmp / "r.docx"))
        self.assertEqual(len(doc.tables), 3)
        self.assertEqual(sum(len(t.rows) - 1 for t in doc.tables), 7)


# ---------------------------------------------------------------- teaching-materials: learning objectives

class ObjectivesTest(Tmp):
    EX = SK / "teaching-materials" / "assets" / "example"

    def test_verbs_and_levels(self):
        cases = {"Liệt kê các nguyên nhân": "remember", "Mô tả cơ chế": "understand", "Chẩn đoán viêm xoang": "apply",
                 "Chẩn đoán phân biệt nấm xâm lấn": "analyse", "Sau bài học, học viên có thể đánh giá mức độ nặng": "evaluate",
                 "Lập kế hoạch điều trị": "create", "By the end of the session, learners will be able to diagnose otitis": "apply"}
        for text, level in cases.items():
            self.assertEqual(objectives.verb_level(text)[1], level, text)
        bad = {"objectives": [{"id": "A", "text": "Hiểu cơ chế bệnh sinh"}, {"id": "B", "text": "Nắm được các thuốc"},
                              {"id": "C", "text": "Understand the anatomy"}, {"id": "D", "text": "Phân biệt viêm và đánh giá mức độ"},
                              {"id": "D", "text": "Ghép nối các thông tin"}]}
        errors, warnings = objectives.check(bad)
        joined = " | ".join(errors + warnings)
        for part in ("A: 'hiểu'", "B: 'nắm được'", "C: 'understand'", "D: id used twice", "no level for the verb", "D: two verbs"):
            self.assertIn(part, joined)

    def test_example_plan_and_blueprint(self):
        spec = load(self.EX / "objectives.json")
        self.assertEqual(objectives.check(spec), ([], []))
        plan = objectives.plan(spec)
        sections = check_spec.parse_plan(plan)
        self.assertEqual(len(sections), len(spec["objectives"]) + 2)
        slides = quiz.load_source(self.EX / "lecture.md")
        rows, errors, warnings = objectives.blueprint(spec, load(self.EX / "questions.json"), slides)
        self.assertEqual((errors, warnings), ([], []))
        self.assertEqual([len(r["questions"]) for r in rows.values()], [1, 2, 1])
        qs = load(self.EX / "questions.json")
        qs["questions"][3]["objective"] = "O2"
        qs["questions"][1]["level"] = "remember"
        qs["questions"][2]["level"] = "remember"
        qs["questions"][3]["level"] = "understand"
        rows, errors, warnings = objectives.blueprint(spec, qs)
        self.assertIn("O3: no question tests this objective", errors)
        self.assertTrue(any("O2: objective at 'apply'" in w for w in warnings))
        self.assertIn("|", objectives.blueprint_md(spec, rows))
        self.assertIn("lvl", objectives.blueprint_html(spec, rows, errors, warnings))


# ---------------------------------------------------------------- fixes carried in 2.8

class FixesTest(Tmp):
    def test_values_json_rounds_like_the_table(self):
        self.assertEqual(analyze._r(36.25, 1), 36.3)
        self.assertEqual(analyze._r(21.25, 1), 21.3)
        self.assertEqual(analyze._r(-0.1125, 3), -0.113)
        self.assertIsNone(analyze._r(float("nan")))

    def test_thesis_report_measures_in_the_reports_language(self):
        ex = SK / "thesis-format" / "assets" / "example"
        res = thesis_check.check(thesis_check.measure(make_thesis(self.tmp / "t.docx", faulty=True)), load(ex / "rules.json"))
        measured = " ".join(r["measured"] for r in res["results"])
        for english in ("caption(s)", "deepest numbering", "references:", "lines "):
            self.assertNotIn(english, measured)
        self.assertIn("tên bảng", measured)
        fixes = " ".join(r["fix"] for r in res["results"])
        self.assertNotIn("1.5–1.5", fixes)


class DemoStudyTest(unittest.TestCase):
    def test_abstract_example_values_are_the_analysis_output(self):
        # check.sh rebuilds analysis/values.json and compares it with the abstract example's copy.
        x = ROOT / "examples" / "demo-study"
        self.assertEqual(load(x / "analysis" / "values.json"), load(SK / "conference-abstract" / "assets" / "example" / "values.json"))
        for lang in ("vi", "en"):
            deck = load(x / "deck" / lang / "deck.json")
            self.assertEqual(check_spec.check(deck, "conference"), [])
            self.assertTrue(all(s.get("notes") for s in deck["slides"]))


if __name__ == "__main__":
    unittest.main()
