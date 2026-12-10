"""The 2.7 practice skills: deck-makeover, image-deidentify, case-presentation, research-protocol,
data-analysis, thesis-format and teaching-materials."""
from __future__ import annotations

import contextlib
import csv
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from helpers import ROOT

SK = ROOT / "skills"
for d in ("deck-makeover", "image-deidentify", "case-presentation", "research-protocol", "data-analysis",
          "thesis-format", "teaching-materials"):
    p = str(SK / d / "scripts")
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import analyze  # noqa: E402
import case_deck  # noqa: E402
import deidentify  # noqa: E402
import makeover  # noqa: E402
import quiz  # noqa: E402
import sample_size  # noqa: E402
import stats  # noqa: E402
import thesis_check  # noqa: E402
import variables  # noqa: E402
from thesis_fixture import make_thesis  # noqa: E402

PY = [sys.executable]


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


class Tmp(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()


# ---------------------------------------------------------------- deck-makeover

class MakeoverTest(Tmp):
    def _old_deck(self):
        from PIL import Image
        from pptx import Presentation
        from pptx.util import Inches, Pt
        img = self.tmp / "sq.png"
        Image.new("RGB", (400, 400), "gray").save(img)
        prs = Presentation()
        s = prs.slides.add_slide(prs.slide_layouts[5])
        s.shapes.title.text = "Kết quả chính"
        box = s.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(4)).text_frame
        box.text = "Tái phát 21,3% so với 32,5% (RR 0.65; KTC 95% 0.39–1.11) ở 160 bệnh nhân. " + "chữ " * 60
        box.paragraphs[0].runs[0].font.size = Pt(12)
        s.shapes.add_picture(str(img), Inches(1), Inches(5), Inches(4), Inches(1))  # square shown 4:1
        path = self.tmp / "old.pptx"
        prs.save(str(path))
        return path

    def test_numbers_and_spellings(self):
        got = makeover.numbers("12 bệnh nhân, 3,5 mg, 45 %, 1,234 lượt, 3 nhóm")
        self.assertEqual(got, ["12", "3,5", "45%", "1,234"])
        self.assertTrue(makeover.variants("3,5") & makeover.variants("3.5"))
        self.assertTrue(makeover.variants("1,234") & makeover.variants("1234"))
        self.assertTrue(makeover.variants("21,30") & makeover.variants("21.3"))

    def test_inventory_flags_and_compare(self):
        old = self._old_deck()
        inv = makeover.read_pptx(old, self.tmp / "media")
        probs = " ".join(makeover.problems(inv))
        self.assertIn("stretched", probs)
        self.assertIn("12 pt", probs)
        self.assertIn("words", probs)
        self.assertTrue(list((self.tmp / "media").iterdir()))
        new = self.tmp / "deck.json"
        new.write_text(json.dumps({"slides": [{"type": "big-number", "title": "Tái phát giảm",
                                               "numbers": [{"value": "21.3%", "label": "can thiệp"},
                                                           {"value": "32.5%", "label": "chứng"}],
                                               "notes": "RR 0,65 (0,39 đến 1,11)"}]}), encoding="utf-8")
        res = makeover.compare(old, new)
        self.assertEqual([m["number"] for m in res["missing"]], ["95%", "160"])
        res = makeover.compare(old, new, {"dropped": [{"number": "95%", "why": "in the CI label"},
                                                      {"number": "160", "why": "on the methods slide"}]})
        self.assertTrue(res["ok"])
        self.assertEqual(len(res["dropped_with_reason"]), 2)


# ---------------------------------------------------------------- image-deidentify

def fake_ocr(lines):
    """OCR stand-in: returns a line only while the pixel at its box centre is not black."""
    def run(path):
        from PIL import Image
        with Image.open(path) as f:
            im = f.convert("L")
        out = []
        for text, box in lines:
            x, y, w, h = box
            if im.getpixel((x + w // 2, y + h // 2)) > 10:
                out.append({"text": text, "box": list(box)})
        return out
    return run


class DeidentifyTest(Tmp):
    LINES = [("NGUYEN VAN AN", (10, 10, 200, 30)), ("PID: 20231145678", (10, 50, 220, 30)),
             ("CT SINUS AXIAL", (300, 10, 150, 30))]

    def _image(self, name="ct.jpg"):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (480, 300), (30, 30, 30))
        d = ImageDraw.Draw(im)
        for _, (x, y, w, h) in self.LINES:
            d.rectangle([x, y, x + w, y + h], fill=(230, 230, 230))
        exif = Image.Exif()
        exif[0x010E] = "patient photo"
        p = self.tmp / "in" / name
        p.parent.mkdir(exist_ok=True)
        im.save(p, exif=exif)
        return p

    def test_classify(self):
        for line in ("Họ tên: Trần Thị Bích", "PID 20231145678", "DOB: 12/03/1961", "NGUYEN VAN AN",
                     "SĐT: 0912 345 678", "DOE^JOHN", "Số BA: 24/015873", "Mã BN 1234"):
            with self.subTest(line=line):
                self.assertTrue(deidentify.classify(line))
        for line in ("CT SINUS AXIAL", "W:2000 L:400", "Viêm mũi xoang mạn có polyp", "bệnh nhân tự nhận thấy",
                     "Le Fort fracture", "Series 3 Image 45", "R", "Tran sinus approach"):
            with self.subTest(line=line):
                self.assertEqual(deidentify.classify(line), [])

    def test_scan_and_redact_folder(self):
        src = self._image().parent
        rep = quiet(deidentify.scan, src, self.tmp / "scan", ocr=fake_ocr(self.LINES))
        img = rep["images"][0]
        self.assertEqual(img["status"], "identifiers")
        self.assertEqual(sum(1 for ln in img["lines"] if ln["why"]), 2)
        self.assertTrue(any("EXIF" in m for m in img["metadata"]))
        self.assertTrue((self.tmp / "scan" / "review.html").is_file())
        res = quiet(deidentify.redact, src, self.tmp / "scan" / "scan.json", self.tmp / "clean", ocr=fake_ocr(self.LINES))
        self.assertEqual(res["left"], [])
        from PIL import Image
        with Image.open(self.tmp / "clean" / "ct.jpg") as clean:
            self.assertLess(clean.convert("L").getpixel((100, 25)), 20)        # name covered
            self.assertGreater(clean.convert("L").getpixel((375, 25)), 200)    # series label kept
            self.assertEqual(len(clean.getexif()), 0)

    def test_redact_inside_pptx(self):
        from pptx import Presentation
        from pptx.util import Inches
        img = self._image("ct.png")
        prs = Presentation()
        prs.slides.add_slide(prs.slide_layouts[6]).shapes.add_picture(str(img), Inches(1), Inches(1), Inches(5))
        deck = self.tmp / "case.pptx"
        prs.save(str(deck))
        quiet(deidentify.scan, deck, self.tmp / "scan", ocr=fake_ocr(self.LINES))
        res = quiet(deidentify.redact, deck, self.tmp / "scan" / "scan.json", self.tmp / "clean" / "case.pptx",
                    ocr=fake_ocr(self.LINES))
        self.assertEqual(res["left"], [])
        with zipfile.ZipFile(self.tmp / "clean" / "case.pptx") as z:
            media = [n for n in z.namelist() if n.startswith("ppt/media/")]
            self.assertEqual(len(media), 1)
        Presentation(str(self.tmp / "clean" / "case.pptx"))  # still opens

    def test_without_ocr_nothing_is_called_clean(self):
        src = self._image().parent
        rep = quiet(deidentify.scan, src, self.tmp / "scan", ocr=None) if not deidentify.tesseract() else None
        if rep:
            self.assertEqual(rep["images"][0]["status"], "cannot verify")

    @unittest.skipUnless(deidentify.tesseract(), "Tesseract not installed")
    def test_real_ocr_finds_burned_in_text(self):
        from PIL import Image, ImageDraw, ImageFont
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 26)
        except OSError:
            self.skipTest("no TrueType font")
        im = Image.new("L", (700, 300), 15)
        ImageDraw.Draw(im).text((15, 15), "PID: 20231145678", fill=240, font=font)
        (self.tmp / "in").mkdir()
        im.save(self.tmp / "in" / "frame.png")
        rep = quiet(deidentify.scan, self.tmp / "in", self.tmp / "scan")
        self.assertEqual(rep["images"][0]["status"], "identifiers")


# ---------------------------------------------------------------- case-presentation

class CaseTest(Tmp):
    EXAMPLE = SK / "case-presentation" / "assets" / "example" / "case.json"

    def test_example_checks_builds_and_passes_the_case_recipe(self):
        case = json.loads(self.EXAMPLE.read_text(encoding="utf-8"))
        errors, warnings = case_deck.check(case)
        self.assertEqual(errors, [])
        build = self.tmp / "build"
        build.mkdir()
        shutil.copy(self.EXAMPLE.parent / "ct-schematic.png", build)
        deck = case_deck.build(case)
        (build / "deck.json").write_text(json.dumps(deck, ensure_ascii=False), encoding="utf-8")
        kinds = [s["type"] for s in deck["slides"]]
        for k in ("title", "table", "figure-text", "diagram", "two-column", "key-message", "references"):
            self.assertIn(k, kinds)
        self.assertTrue(all(s.get("notes") for s in deck["slides"]))
        spec = SK / "pptx-deck-building" / "scripts"
        r = subprocess.run(PY + [str(spec / "check_spec.py"), str(build / "deck.json"), "--recipe", "case"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = subprocess.run(PY + [str(spec / "pptx_from_spec.py"), str(build / "deck.json"), str(self.tmp / "case.pptx")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_identifiers_and_dates_are_refused(self):
        case = json.loads(self.EXAMPLE.read_text(encoding="utf-8"))
        case["patient"]["age"] = 93
        case["history"].append("Vào viện ngày 12/03/2024, PID 20231145678")
        case["history"].append("Mạch 80, huyết áp 120/80, Glasgow 15/15")
        case["imaging"][0]["deidentified"] = False
        case["labs"]["rows"][0]["values"] = ["9,8"]
        del case["consent"]
        errors = " | ".join(case_deck.check(case)[0])
        for part in ("≥ 90", "calendar date '12/03/2024'", "identifier", "image-deidentify", "1 values for 2 days",
                     "missing `consent`"):
            self.assertIn(part, errors)
        self.assertNotIn("120/80", errors)
        self.assertNotIn("15/15", errors)


# ---------------------------------------------------------------- research-protocol

class SampleSizeTest(unittest.TestCase):
    def n(self, design, **a):
        return sample_size.solve(design, a)

    def test_textbook_values(self):
        self.assertEqual(self.n("proportion", p=0.5, d=0.05)["n"], 385)
        r = self.n("two-proportions", p1=0.4, p2=0.25)
        self.assertEqual((r["n"], r["n2"]), (152, 152))
        self.assertEqual(self.n("two-proportions", p1=0.4, p2=0.25, cc=True)["n"], 165)
        self.assertEqual(self.n("two-means", sd=10, diff=5)["n"], 63)
        self.assertEqual(self.n("correlation", r=0.3)["n"], 85)
        self.assertEqual(self.n("survival", hr=0.7, p_event=0.4)["extra"]["events"], 247)
        d = self.n("diagnostic", se=0.85, sp=0.9, prev=0.2, d=0.07)
        self.assertEqual((d["extra"]["cases"], d["n"]), (100, 500))

    def test_adjustments_and_text(self):
        r = self.n("two-proportions", p1=0.4, p2=0.25, dropout=0.1)
        self.assertEqual((r["n_adjusted"], r["total"]), (169, 338))
        r2 = self.n("proportion", p=0.3, d=0.05, population=500)
        self.assertLess(r2["n_adjusted"], r2["n"])
        md = sample_size.markdown(self.n("mean", sd=12, d=3), "vi")
        self.assertIn("CHƯA GHI NGUỒN", md)
        self.assertIn("Lwanga", md)
        with self.assertRaises(ValueError):
            self.n("two-proportions", p1=0.3, p2=0.3)


class VariablesTest(Tmp):
    EXAMPLE = SK / "research-protocol" / "assets" / "example" / "variables.csv"

    def test_errors(self):
        bad = self.tmp / "v.csv"
        bad.write_text("name,label,type,values,min,max,role\nTuổi,Tuổi,integer,,90,18,\ngioi,Giới,category,1=Nam,,,\n"
                       "gioi,Giới 2,yesno,,,,id\n", encoding="utf-8")
        errs = " | ".join(variables.read(bad)[1])
        for part in ("name must start", "min 90 is not below max 18", "at least two codes", "duplicate name",
                     "role `outcome`"):
            self.assertIn(part, errs)

    def test_build_codebook_form_and_workbook(self):
        out = self.tmp / "protocol"
        rc = quiet(variables.main, ["build", str(self.EXAMPLE), "--out", str(out)])
        self.assertEqual(rc, 0)
        cb = json.loads((out / "codebook.json").read_text(encoding="utf-8"))
        self.assertEqual(cb["variables"][1]["levels"], {"1": "Chăm sóc có cấu trúc", "2": "Chăm sóc thường quy"})
        from openpyxl import load_workbook
        wb = load_workbook(out / "data-entry.xlsx")
        self.assertEqual(wb["data"].cell(row=1, column=3).value, "tuoi")
        self.assertGreaterEqual(len(wb["data"].data_validations.dataValidation), 7)
        from docx import Document
        text = " ".join(c.text for t in Document(str(out / "crf.docx")).tables for r in t.rows for c in r.cells)
        self.assertIn("☐ 1 Nam", text)
        self.assertNotIn("Mã phiếu nghiên cứu", text)  # the code is on the header line, not a field


# ---------------------------------------------------------------- data-analysis

class StatsTest(unittest.TestCase):
    def test_distributions_match_tables(self):
        self.assertAlmostEqual(stats.t_sf2(2.0, 10), 0.0734, places=4)
        self.assertAlmostEqual(stats.t_ppf(0.975, 10), 2.2281, places=4)
        self.assertAlmostEqual(stats.chi2_sf(3.841459, 1), 0.05, places=5)
        self.assertAlmostEqual(stats.f_sf(3.5, 2, 20), 0.0497, places=4)
        self.assertAlmostEqual(stats.fisher_2x2(8, 2, 1, 5), 0.0350, places=4)
        self.assertAlmostEqual(stats.mann_whitney([1, 2, 3, 4, 5], [6, 7, 8, 9, 10])[2], 0.0122, places=4)
        rm = stats.risk_measures(17, 63, 26, 54)
        self.assertAlmostEqual(rm["rr"][0], (17 / 80) / (26 / 80))


class AnalysisTest(Tmp):
    EX = SK / "data-analysis" / "assets" / "example"

    def test_table1_effect_and_values(self):
        head, data = analyze.read_table(self.EX / "data.csv")
        cb = analyze.load_codebook(self.EX / "codebook.json")
        t = analyze.table1(head, data, cb, "nhom", None)
        self.assertEqual(t["group_n"], {"1": 80, "2": 80})
        tests = {r["name"]: r.get("test") for r in t["rows"]}
        self.assertEqual(tests["tuoi"], "welch")
        self.assertEqual(tests["gioi"], "chi2")
        md = analyze.table1_markdown(t)
        self.assertIn("29 (36,3)", md)  # 29/80 = 36.25 % rounds half up
        e = analyze.effect(head, data, cb, "tai_phat", "nhom", "1")
        (a, b), (c, d) = e["table"]
        self.assertAlmostEqual(e["rr"][0], (a / (a + b)) / (c / (c + d)))
        out = self.tmp / "analysis"
        quiet(analyze.main, ["table1", str(self.EX / "data.csv"), "--codebook", str(self.EX / "codebook.json"),
                             "--by", "nhom", "--out", str(out)])
        quiet(analyze.main, ["effect", str(self.EX / "data.csv"), "--codebook", str(self.EX / "codebook.json"),
                             "--outcome", "tai_phat", "--exposure", "nhom", "--exposed", "1", "--out", str(out)])
        values = json.loads((out / "values.json").read_text(encoding="utf-8"))
        self.assertEqual(values["gioi=2.1.n"], 29)
        self.assertIn("effect.tai_phat.nhom.rr", values)
        self.assertTrue((out / "table1.docx").is_file())

    def test_small_counts_use_fisher_and_profile_finds_errors(self):
        rows = [["ma_phieu", "nhom", "tuoi", "gioi", "hen", "lund_mackay", "snot22", "tai_phat", "snot22_12t"]]
        for i in range(12):
            rows.append(["NC%02d" % (i % 11), 1 + i % 2, 40 + i, 1 + (i % 3 == 0), int(i < 2), 12, 40, int(i % 4 == 0), 20])
        rows[3][2] = 140      # out of range
        rows[4][3] = 7        # unknown code
        path = self.tmp / "d.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        head, data = analyze.read_table(path)
        cb = analyze.load_codebook(self.EX / "codebook.json")
        issues = " | ".join(analyze.profile(head, data, cb)["issues"])
        for part in ("outside 18–85", "codes not in the codebook: 7", "duplicate study codes: NC00"):
            self.assertIn(part, issues)
        t = analyze.table1(head, data, cb, "nhom", ["hen"])
        self.assertEqual(t["rows"][0]["test"], "fisher")


# ---------------------------------------------------------------- thesis-format

class ThesisTest(Tmp):
    EX = SK / "thesis-format" / "assets" / "example"

    def run_check(self, faulty):
        doc = make_thesis(self.tmp / ("bad.docx" if faulty else "good.docx"), faulty)
        spec = json.loads((self.EX / "rules.json").read_text(encoding="utf-8"))
        return thesis_check.check(thesis_check.measure(doc), spec, (self.EX / "regulation.txt").read_text(encoding="utf-8"))

    def test_clean_thesis_meets_every_measurable_rule(self):
        res = self.run_check(False)
        self.assertEqual(res["errors"], [])
        self.assertEqual([r["id"] for r in res["results"] if r["status"] == "not_met"], [])

    def test_faults_are_found(self):
        res = self.run_check(True)
        bad = {r["id"] for r in res["results"] if r["status"] == "not_met"}
        self.assertEqual(bad, {"R2", "R3", "R4", "R5", "R7", "R9", "R10", "R11", "R13", "R15"})
        fixes = " ".join(r["fix"] for r in res["results"])
        self.assertIn("Bảng 3.3: lẽ ra là 3.2", fixes)
        self.assertIn("Bảng 3.1 nằm phía dưới bảng", fixes)

    def test_quote_must_be_in_the_regulation(self):
        spec = {"rules": [{"id": "X", "rule": "Cỡ 12", "quote": "Cỡ chữ 12 cho toàn bộ luận văn.", "kind": "font_size_pt",
                           "min": 12, "max": 12}]}
        m = thesis_check.measure(make_thesis(self.tmp / "g.docx"))
        res = thesis_check.check(m, spec, (self.EX / "regulation.txt").read_text(encoding="utf-8"))
        self.assertTrue(res["errors"])


# ---------------------------------------------------------------- teaching-materials

class QuizTest(Tmp):
    EX = SK / "teaching-materials" / "assets" / "example"

    def spec(self):
        return json.loads((self.EX / "questions.json").read_text(encoding="utf-8"))

    def test_example_is_clean_and_faults_are_caught(self):
        slides = quiz.load_source(self.EX / "lecture.md")
        self.assertEqual(quiz.check(self.spec(), slides), ([], []))
        s = self.spec()
        q = s["questions"]
        q[0]["options"][3] = "Tất cả đều đúng"
        q[1]["source_quote"] = "thuốc kháng nấm uống 12 tuần"
        q[2]["options"][1] = q[2]["options"][0]
        q[3]["answer"] = "F"
        q[3]["stem"] = "Điều nào sau đây không đúng?"
        errors, warnings = quiz.check(s, slides)
        text = " | ".join(errors + warnings)
        for part in ("Q1: option 'Tất cả đều đúng'", "Q2: source_quote not found on slide 3", "Q3: two options are the same",
                     "Q4: `answer` must be one letter", "Q4: negative stem"):
            self.assertIn(part, text)

    def test_exports_keep_the_right_answer(self):
        s = quiz.shuffled(self.spec(), 5)
        for orig, new in zip(self.spec()["questions"], s["questions"]):
            self.assertEqual(orig["options"][quiz.answer_index(orig)], new["options"][quiz.answer_index(new)])
        gift = quiz.to_gift(s)
        self.assertEqual(gift.count("="), 4)
        self.assertIn("::Q1::", gift)
        aiken = quiz.to_aiken(s)
        self.assertEqual(aiken.count("ANSWER: "), 4)
        quiz.to_docx(s, self.tmp / "q.docx")
        quiz.handout((self.EX / "handout.md").read_text(encoding="utf-8"), self.tmp / "h.docx")
        from docx import Document
        self.assertIn("Đáp án", " ".join(p.text for p in Document(str(self.tmp / "q.docx")).paragraphs))
        self.assertTrue(any(p.style.name == "List Number" for p in Document(str(self.tmp / "h.docx")).paragraphs))


if __name__ == "__main__":
    unittest.main()
