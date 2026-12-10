"""source_inventory.py (figures and tables of the source papers) and check_spec's structure checks."""
from __future__ import annotations

import importlib.util
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

from helpers import ROOT

FIG = ROOT / "skills" / "medical-figures" / "scripts"
SPEC = ROOT / "skills" / "pptx-deck-building" / "scripts"
for d in (FIG, SPEC):
    sys.path.insert(0, str(d))
import check_spec  # noqa: E402
import source_inventory as inv  # noqa: E402

HAS = {m: importlib.util.find_spec(m) is not None for m in ("reportlab", "pypdf", "docx")}
HAS["fitz"] = inv._fitz() is not None


def png(path: Path, w=4, h=3):
    raw = b"".join(b"\x00" + b"\x80\x40\x20" * w for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def paper_pdf(path: Path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Table, TableStyle
    c = canvas.Canvas(str(path), pagesize=A4)
    W, H = A4
    c.setFont("Helvetica", 10)
    c.drawString(60, H - 60, "Results. Figure 1 shows recurrence-free survival in both arms.")
    x0, y0 = 100, H - 330
    c.line(x0, y0, x0 + 300, y0)
    c.line(x0, y0, x0, y0 + 200)
    pts = [(0, 190), (60, 190), (60, 160), (150, 160), (150, 120), (300, 120)]
    for (a, b), (d, e) in zip(pts, pts[1:]):
        c.line(x0 + a, y0 + b, x0 + d, y0 + e)
    c.drawString(x0 + 130, y0 - 18, "Months")
    c.drawString(60, y0 - 45, "Figure 1. Kaplan-Meier estimates of recurrence-free survival.")
    c.drawString(60, H - 450, "Table 1. Baseline characteristics.")
    t = Table([["Characteristic", "Drug", "Placebo"], ["Age, years", "54", "55"], ["Female, %", "41", "44"]])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.8, colors.black)]))
    _, h = t.wrapOn(c, W, H)
    t.drawOn(c, 60, H - 470 - h)
    c.showPage()
    c.save()


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_caption_lines_and_in_text_mentions(self):
        self.assertEqual(inv._caption("Figure 2. Kaplan–Meier curves")[:2], ("figure", "2"))
        self.assertEqual(inv._caption("Bảng 1: Đặc điểm nền")[:2], ("table", "1"))
        self.assertEqual(inv._caption("Supplementary Figure 3. Subgroups")[:2], ("figure", "S3"))
        self.assertEqual(inv._caption("Figure 2 shows the curves")[2], 0)
        self.assertIsNone(inv._caption("The figure below"))

    @unittest.skipUnless(HAS["reportlab"] and HAS["fitz"], "needs reportlab and PyMuPDF")
    def test_pdf_figure_is_cropped_and_table_rows_extracted(self):
        paper_pdf(self.dir / "paper.pdf")
        data = inv.inventory([self.dir / "paper.pdf"], self.dir / "out")
        ids = {i["id"]: i for i in data["items"]}
        self.assertEqual(sorted(ids), ["F1", "T1"])
        self.assertEqual(ids["F1"]["page"], 1)
        self.assertTrue((self.dir / "out" / "F1.png").stat().st_size > 1000)
        rect = ids["F1"]["rect"]
        self.assertLess(rect[3], 842 - (842 - 330 - 45) + 5)  # stops above the caption
        table = json.loads((self.dir / "out" / "T1.json").read_text(encoding="utf-8"))
        self.assertEqual(table["columns"], ["Characteristic", "Drug", "Placebo"])
        self.assertEqual(table["rows"][1], ["Female, %", "41", "44"])
        self.assertIn("| F1 | Figure 1 | paper.pdf, p. 1 |", (self.dir / "out" / "inventory.md").read_text(encoding="utf-8"))

    @unittest.skipUnless(HAS["reportlab"] and HAS["pypdf"], "needs reportlab and pypdf")
    def test_without_pymupdf_captions_are_still_listed(self):
        paper_pdf(self.dir / "paper.pdf")
        with mock.patch.object(inv, "_fitz", return_value=None):
            data = inv.inventory([self.dir], self.dir / "out")
        self.assertEqual([(i["id"], i["image"]) for i in data["items"]], [("F1", None), ("T1", None)])
        self.assertTrue(any("PyMuPDF" in n and inv.install_command() in n for n in data["notes"]))

    @unittest.skipUnless(HAS["docx"], "needs python-docx")
    def test_docx_pictures_and_tables_follow_their_captions(self):
        import docx
        png(self.dir / "pic.png")
        d = docx.Document()
        d.add_paragraph("Methods were standard.")
        d.add_picture(str(self.dir / "pic.png"))
        d.add_paragraph("Figure 1. Endoscopic view at week 24.")
        d.add_paragraph("Table 1: Outcomes at week 24")
        t = d.add_table(rows=2, cols=2)
        for r, row in enumerate([["Outcome", "Change"], ["Polyp score", "-2.1"]]):
            for c, v in enumerate(row):
                t.cell(r, c).text = v
        d.save(str(self.dir / "draft.docx"))
        data = inv.inventory([self.dir / "draft.docx"], self.dir / "out")
        ids = {i["id"]: i for i in data["items"]}
        self.assertEqual(ids["F1"]["image"], "F1.png")
        self.assertEqual(json.loads((self.dir / "out" / "T1.json").read_text(encoding="utf-8"))["rows"],
                         [["Polyp score", "-2.1"]])

    def test_studio_reports_pdf_tools_and_the_install_command(self):
        sys.path.insert(0, str(ROOT / "studio"))
        import connect
        tools = connect.pdf_tools()
        self.assertEqual(tools["pymupdf"] is not None, HAS["fitz"])
        self.assertTrue(tools["install"].endswith("-m pip install pymupdf"))
        self.assertEqual(tools["install"], inv.install_command())

    def test_several_sources_are_numbered_in_order(self):
        png(self.dir / "a.png")
        png(self.dir / "b.png")
        data = inv.inventory([self.dir / "a.png", self.dir / "b.png"], self.dir / "out")
        self.assertEqual([i["id"] for i in data["items"]], ["F1", "F2"])
        self.assertTrue((self.dir / "out" / "F2.png").is_file())


def slide(kind, section, **kw):
    base = {"title": "x", "notes": "n", "credit": "Doe 2026"}
    extra = {"figure-text": {"image": "a.png", "alt": "a", "bullets": ["b"]}, "table": {"columns": ["a"], "rows": [["1"]]},
             "key-message": {"message": "m"}, "two-column": {"left": {"heading": "a"}, "right": {"heading": "b"}}, "bullets": {"bullets": ["b"]},
             "references": {"items": ["r"]}, "diagram": {"nodes": [{"id": "a"}]}, "big-number": {"numbers": [{"value": "1"}]}}
    return dict(base, type=kind, section=section, **extra.get(kind, {}), **kw)


PLAN = """# Plan: Test
Structure: jc-classic

## Section 1 · Title page · 1 slide · 0:30
| # | Assertion title | Visual | Source | Claims | Notes | Time |
|---|---|---|---|---|---|---|
| 1 | Paper | title | – | – | – | 0:30 |

## Section 2 · Results · 2 slides · 2:00
| 2 | RFS improved | figure-text | F2 | HR | – | 1:00 |
| 3 | Baseline | table | T1 | – | – | 1:00 |
"""


class StructureCheckTest(unittest.TestCase):
    def test_classic_journal_club_is_found_by_role_and_section(self):
        deck = {"slides": [slide("title", 1), slide("bullets", 2, role="why"), slide("bullets", "Background"),
                           slide("diagram", "Materials and methods"), slide("figure-text", "Results"),
                           slide("big-number", 6, role="results-summary"), slide("two-column", "Discussion"),
                           slide("two-column", "Strengths and limitations"), slide("key-message", "Conclusion"),
                           slide("bullets", "Critique"), slide("references", 11)]}
        self.assertEqual(check_spec.check(deck, "jc-classic"), [])
        missing = check_spec.check({"slides": deck["slides"][:5]}, "jc-classic")
        self.assertEqual({f["message"].split(";")[0] for f in missing},
                         {f"jc-classic: no {c} slide" for c in ("results-summary", "discussion", "appraisal",
                                                                "bottom-line", "critique", "references")})

    def test_deck_follows_the_sections_of_the_plan(self):
        sections = check_spec.parse_plan(PLAN)
        self.assertEqual([(s["n"], s["name"], s["slides"], s["rows"], s["sources"]) for s in sections],
                         [(1, "Title page", 1, 1, []), (2, "Results", 2, 2, ["F2", "T1"])])
        good = {"slides": [slide("title", 1), slide("figure-text", 2, from_source="F2"), slide("table", "Results", from_source="T1")]}
        self.assertEqual(check_spec.check_plan(good, sections), [])
        short = {"slides": [slide("title", 1), slide("figure-text", 2)]}
        msgs = [f["message"] for f in check_spec.check_plan(short, sections)]
        self.assertIn("section 2 (Results): plan.md has 2 slide(s), deck.json has 1", msgs)
        self.assertTrue(any("source T1" in m for m in msgs))
        self.assertEqual(check_spec.check_plan({"slides": [{"type": "title"}]}, sections)[0]["kind"], "plan-sections")

    def test_unused_source_figures_are_reported_without_failing(self):
        items = {"items": [{"id": "F1", "kind": "figure"}, {"id": "T1", "kind": "table"}]}
        found = check_spec.check_inventory({"slides": [slide("bullets", 1)]}, items)
        self.assertEqual(len(found), 1)
        self.assertFalse(found[0]["serious"])
        self.assertEqual(check_spec.check_inventory({"slides": [slide("table", 1, from_source="T1")]}, items), [])


if __name__ == "__main__":
    unittest.main()
