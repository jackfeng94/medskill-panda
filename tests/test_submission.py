"""submission-readiness: measured facts, validation of checks.json against the guidelines and the manuscript, the report."""
from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

SKILL = ROOT / "skills" / "submission-readiness"
sys.path.insert(0, str(SKILL / "scripts"))
import submission_check as sc  # noqa: E402

DOCX = ROOT / "examples" / "demo-crs" / "manuscript" / "demo-crs.docx"
GUIDE = SKILL / "assets" / "example" / "guidelines.txt"
CHECKS = SKILL / "assets" / "example" / "checks.json"

MARKDOWN = """# Short course of steroids after sinus surgery

## Abstract

Background: A short course was compared with none.
Methods: Simulated cohort.
Results: Fewer recurrences.
Conclusions: Worth a trial.

Keywords: sinusitis, steroids

## Introduction

Earlier work (Smith et al., 2019) and (Lee and Park, 2021) found mixed results, see Figure 2 and Figure 1.

## Methods

Data in Table 1. TODO add the ethics number.

## Discussion

As Figure 3 shows.

## Declarations

Competing interests: none. Funding: none.

## References

Smith J et al. Rhinology. 2019.

Figure 1. Recurrence by group.

Figure 2. Flow of patients.
"""


def quiet(fn, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = fn(*args)
    return code, out.getvalue()


class FactsTest(unittest.TestCase):
    @unittest.skipUnless(DOCX.is_file(), "the worked example is not in this copy")
    def test_word_manuscript_is_measured(self):
        f = sc.facts(DOCX)
        self.assertTrue(f["title"]["text"].startswith("Structured postoperative care"))
        self.assertEqual(f["abstract"]["words"], 134)                     # the English abstract only
        self.assertEqual(f["abstract"]["headings"], ["background", "conclusions", "methods", "results"])
        self.assertEqual(f["keywords"]["count"], 5)
        self.assertEqual(f["sections"]["conclusions"], "para 48")        # a run-in "Conclusion:" counts
        self.assertIsNone(f["declarations"]["funding"])
        self.assertEqual(f["references"], {"found": True, "count": 3, "style": "numeric", "where": "para 49"})
        self.assertEqual(f["layout"], {"line_numbers": False, "line_spacing": "single", "page_numbers": False})
        self.assertEqual(f["placeholders"][0]["text"], "[MISSING: authors to confirm]")

    def test_markdown_figures_declarations_and_references(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "paper.md"
            p.write_text(MARKDOWN, encoding="utf-8")
            f = sc.facts(p)
        self.assertEqual(f["keywords"]["items"], ["sinusitis", "steroids"])
        self.assertEqual(f["figures"]["cited"], [1, 2, 3])
        self.assertEqual(f["figures"]["cited_without_legend"], [3])
        self.assertTrue(f["figures"]["out_of_order"])                    # Figure 2 is cited before Figure 1
        self.assertEqual(f["tables"]["cited_without_legend"], [1])
        self.assertEqual(f["references"]["style"], "author-year")
        self.assertTrue(f["declarations"]["competing_interests"] and f["declarations"]["funding"])
        self.assertIsNone(f["declarations"]["ethics"])
        self.assertEqual(f["placeholders"][0]["text"], "TODO")
        self.assertNotIn("layout", f)


@unittest.skipUnless(DOCX.is_file(), "the worked example is not in this copy")
class ValidateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads(CHECKS.read_text(encoding="utf-8"))
        cls.guide = GUIDE.read_text(encoding="utf-8")
        cls.text = "\n".join(b["text"] for b in sc.read_manuscript(DOCX)[0])
        cls.facts = sc.facts(DOCX)

    def codes(self, mutate):
        spec = copy.deepcopy(self.spec)
        mutate({c["id"]: c for c in spec["checks"]})
        errors, warnings = sc.validate(spec, self.guide, self.text, self.facts)
        return sorted({e["code"] for e in errors}), sorted({w["code"] for w in warnings})

    def test_the_worked_example_passes(self):
        self.assertEqual(self.codes(lambda c: None), ([], []))

    def test_every_rule_quotes_the_guidelines_and_every_verdict_has_evidence(self):
        def rewrite_rule(c):
            c["C04"]["guideline_quote"] = "The abstract should be short and clear"
        def met_without_evidence(c):
            c["C07"]["evidence"] = []
        def invented_quote(c):
            c["C03"]["evidence"] = [{"quote": "Professor Jane Doe, Hanoi Medical University"}]
        def unknown_fact(c):
            c["C01"]["evidence"] = [{"fact": "words.discussion"}]
        def no_fix(c):
            c["C02"]["fix"] = ""
        def no_reason(c):
            c["C10"]["finding"] = ""
        for mutate, code in ((rewrite_rule, "S02"), (met_without_evidence, "S03"), (invented_quote, "S04"),
                             (unknown_fact, "S05"), (no_fix, "S06"), (no_reason, "S07")):
            with self.subTest(code=code):
                self.assertEqual(self.codes(mutate)[0], [code])

    def test_a_measured_limit_cannot_be_called_met_when_it_fails(self):
        def too_long(c):
            c["C04"]["evidence"] = [{"fact": "abstract.words", "max": 100}]
        self.assertEqual(self.codes(too_long)[0], ["S08"])
        def wrongly_unmet(c):
            c["C07"].update(status="not_met", fix="Add keywords", finding="Too few")
        self.assertEqual(self.codes(wrongly_unmet), ([], ["S08"]))   # 5 keywords pass 3–10: only a warning


@unittest.skipUnless(DOCX.is_file(), "the worked example is not in this copy")
class ReportTest(unittest.TestCase):
    def test_report_verdict_counts_and_languages(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "submission" / "readiness.html"
            args = ["report", str(CHECKS), "--guidelines", str(GUIDE), "--manuscript", str(DOCX), "--out", str(out)]
            code, printed = quiet(sc.main, args)
            self.assertEqual(code, 0)
            page = out.read_text(encoding="utf-8")
            md = out.with_suffix(".md").read_text(encoding="utf-8")
            self.assertIn("Not ready to submit: 3 blocking problem(s).", md)
            self.assertIn("| 14 | 6 | 2 | 4 | 2 | 58.3% |", md)                  # (6 + 1) / 12 verifiable
            self.assertIn("not the chance of acceptance", page)
            self.assertNotIn("<script", page)
            self.assertNotIn("http", page.split("</style>")[1])                     # no outside requests
            self.assertEqual(page.count('<ul class="todo">'), 4)                   # blocking, major, minor, unverified
            code, _ = quiet(sc.main, args + ["--lang", "vi"])
            vi = out.with_suffix(".md").read_text(encoding="utf-8")
            self.assertIn("Chưa nên nộp: còn 3 lỗi chặn việc nộp.", vi)
            self.assertIn("58,3%", out.read_text(encoding="utf-8"))

    def test_report_refuses_checks_that_fail_validation(self):
        spec = json.loads(CHECKS.read_text(encoding="utf-8"))
        spec["checks"][0]["guideline_quote"] = "Main text must be short"
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "checks.json"
            bad.write_text(json.dumps(spec), encoding="utf-8")
            out = Path(d) / "readiness.html"
            code, printed = quiet(sc.main, ["report", str(bad), "--guidelines", str(GUIDE), "--manuscript", str(DOCX),
                                            "--out", str(out)])
        self.assertEqual(code, 1)
        self.assertIn("S02 error [C01]", printed)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
