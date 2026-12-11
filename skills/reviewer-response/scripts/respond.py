#!/usr/bin/env python3
"""Answer the editor and reviewers point by point, and prove every change is in the revised file.

  python respond.py split  decision.txt --out response.json
  python respond.py check  response.json --letter decision.txt --revised revised.docx [--original original.docx]
  python respond.py export response.json --out response.docx     (also response.md)

split   Cuts the decision letter into comments: a block per editor and reviewer ("Reviewer #1",
        "Reviewer 2", "Editor", "Associate Editor", "Nhận xét của phản biện 1"…), then the
        numbered points inside it ("1.", "1)", "(1)", "Comment 1:", "Point 2 –"), or its
        paragraphs when nothing is numbered. Each comment keeps the reviewer's words exactly,
        with an id (E1, R1.1, R2.3) and empty fields to fill.
check   Errors: a comment of the letter that is missing or reworded; an empty response; an
        action that is not changed, explained or declined; a "changed" without the new text
        quoted from the revised manuscript, or with a quote that is not there; a quote that was
        already in the original (so nothing changed); a "declined" without a reason. Warnings:
        "changed" without where; a response that only says "Done"; wording that argues with the
        reviewer ("the reviewer misunderstood", "obviously", "phản biện không hiểu"). Reports
        tracked insertions and deletions in a .docx. Exit 1 on any error.
export  The response letter: a short opening, then for each reviewer a table of comment,
        response and the change with where to find it (Word, Times New Roman 12), and the same
        as Markdown.

response.json:
  {"journal": "...", "manuscript": "title or ID", "language": "en", "opening": "...",
   "comments": [{"id": "R1.1", "reviewer": "Reviewer 1", "text": "the reviewer's words",
                 "response": "...", "action": "changed|explained|declined",
                 "change": {"quote": "new text in the revised manuscript", "where": "Methods, p. 6, lines 120-124"}}]}

Manuscripts are read with submission-readiness's reader (.docx, .md, .txt, .tex; .pdf with
pypdf or PyMuPDF). Python 3.8+, standard library; python-docx for the Word letter.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "submission-readiness" / "scripts"))
from submission_check import norm, read_text  # noqa: E402

ACTIONS = ("changed", "explained", "declined")
MIN_QUOTE = 15
BLOCK = re.compile(
    r"(?im)^\s*(?:\*\*)?\s*("
    r"(?:associate |academic |handling |deputy )?editor(?:-in-chief)?(?:'s)?(?: comments?)?|"
    r"reviewer\s*(?:#|no\.?|number)?\s*(\d+)(?:'s)?(?: comments?)?|referee\s*#?\s*(\d+)|"
    r"(?:nhận xét của |ý kiến )?(?:người )?phản biện\s*(?:số\s*)?(\d+)|(?:ý kiến của )?(?:ban )?biên tập(?: viên)?"
    r")\s*(?:\*\*)?\s*[:.\-–]?\s*(?:\*\*)?\s*$")
POINT = re.compile(r"(?m)^\s*(?:\(?(\d{1,2})[.)]|comment\s*(\d{1,2})\s*[:.\-–]|point\s*(\d{1,2})\s*[:.\-–]|ý\s*(\d{1,2})\s*[:.\-–])\s+", re.I)
SALUTATION = re.compile(r"(?i)^\s*(dear |kính gửi|sincerely|yours|best regards|trân trọng|thank you for submitting)")
CLOSING = re.compile(r"(?im)^\s*(?:sincerely|yours (?:sincerely|faithfully|truly)|(?:best|kind|warm) regards|with best wishes|"
                     r"trân trọng|kính thư)\b.*$")
ARGUE = re.compile(r"(?i)\b(the reviewer (?:is wrong|misunderstood|failed to|did not read|has not read)|obviously|clearly the reviewer|"
                   r"as (?:we )?(?:already|clearly) stated|we disagree strongly|irrelevant|phản biện (?:không hiểu|sai|đọc không kỹ)|"
                   r"rõ ràng là|như đã nói rõ)\b")
BARE = re.compile(r"(?i)^\s*(done|corrected|changed|fixed|revised|addressed|ok|đã sửa|đã chỉnh|đã bổ sung|đồng ý)\s*[.!]?\s*$")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def split(letter: str) -> list[dict]:
    letter = unicodedata.normalize("NFC", letter)
    heads = list(BLOCK.finditer(letter))
    if heads:
        end = CLOSING.search(letter, heads[-1].end())
        if end:
            letter = letter[:end.start()]
    comments = []
    r_count = 0
    e_count = 0
    for i, h in enumerate(heads):
        body = letter[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(letter)]
        num = h.group(2) or h.group(3) or h.group(4)
        label = _clean(h.group(1)).rstrip(":").strip()
        if num:
            prefix, who = "R" + num, "Reviewer " + num
            r_count += 1
        else:
            e_count += 1
            prefix, who = "E" if e_count == 1 else "E%d." % e_count, label[:1].upper() + label[1:]
        points = list(POINT.finditer(body))
        if points:
            parts = [body[p.end():points[k + 1].start() if k + 1 < len(points) else len(body)] for k, p in enumerate(points)]
            # Text before the first number is a general comment when it is more than a greeting.
            lead = body[:points[0].start()]
        else:
            parts = re.split(r"\n\s*\n", body)
            lead = ""
        texts = []
        if lead.strip() and len(_clean(lead).split()) >= 12 and not SALUTATION.match(lead.strip()):
            texts.append(lead)
        texts += parts
        k = 0
        for t in texts:
            t = _clean(t)
            if not t or SALUTATION.match(t) or len(t.split()) < 3:
                continue
            k += 1
            cid = "{}{}".format(prefix, k) if prefix.startswith("E") and not prefix.endswith(".") else "{}.{}".format(prefix.rstrip("."), k)
            comments.append({"id": cid, "reviewer": who, "text": t, "response": "", "action": "",
                             "change": {"quote": "", "where": ""}})
    return comments


def tracked(path: str | None) -> dict | None:
    if not path or not str(path).lower().endswith(".docx"):
        return None
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    return {"insertions": len(re.findall(r"<w:ins\b", xml)), "deletions": len(re.findall(r"<w:del\b", xml))}


def _in(quote: str, text_norm: str) -> bool:
    q = norm(quote)
    return q in text_norm or re.sub(r"[\s-]", "", q) in re.sub(r"[\s-]", "", text_norm)


def check(spec: dict, letter: str | None = None, revised: str | None = None, original: str | None = None) -> tuple[list, list]:
    errors, warnings = [], []
    comments = spec.get("comments") or []
    if not comments:
        return ["comments: none"], []
    ids = [c.get("id") for c in comments]
    for d in sorted({x for x in ids if ids.count(x) > 1}):
        errors.append("{}: id used twice".format(d))
    if letter is not None:
        have = {norm(c.get("text", "")) for c in comments}
        for c in split(letter):
            if norm(c["text"]) not in have:
                errors.append("{}: this comment of the letter has no entry (or its words were changed): '{}'".format(
                    c["id"], c["text"][:70]))
    rn = norm(revised) if revised is not None else None
    on = norm(original) if original is not None else None
    for c in comments:
        cid = c.get("id", "?")
        resp = (c.get("response") or "").strip()
        action = (c.get("action") or "").strip().lower()
        ch = c.get("change") or {}
        if not resp:
            errors.append("{}: no response".format(cid))
            continue
        if action not in ACTIONS:
            errors.append("{}: action must be changed, explained or declined".format(cid))
        if action == "changed":
            q = (ch.get("quote") or "").strip()
            if len(norm(q)) < MIN_QUOTE:
                errors.append("{}: 'changed' needs the new text quoted from the revised manuscript (change.quote)".format(cid))
            else:
                if rn is not None and not _in(q, rn):
                    errors.append("{}: change.quote not found in the revised manuscript: '{}'".format(cid, q[:70]))
                if on is not None and _in(q, on):
                    errors.append("{}: change.quote was already in the original manuscript; quote the new or changed text".format(cid))
            if not (ch.get("where") or "").strip():
                warnings.append("{}: say where the change is (section, page, lines)".format(cid))
        if action == "declined" and len(resp.split()) < 15:
            errors.append("{}: a declined point needs the reason, with evidence or a reference".format(cid))
        if BARE.match(resp):
            warnings.append("{}: '{}' alone; say what was changed".format(cid, resp))
        m = ARGUE.search(resp)
        if m:
            warnings.append("{}: '{}' reads as arguing with the reviewer; state the evidence instead".format(cid, m.group(0)))
    if revised is None:
        warnings.append("no --revised: quotes not checked against the revised manuscript")
    return errors, warnings


L10N = {
    "en": dict(title="Response to the editor and reviewers", comment="Comment", response="Response",
               change="Change in the manuscript", action={"changed": "Changed", "explained": "Explained", "declined": "Not changed"},
               manuscript="Manuscript", journal="Journal"),
    "vi": dict(title="Trả lời ý kiến biên tập và phản biện", comment="Ý kiến", response="Trả lời",
               change="Chỉnh sửa trong bản thảo", action={"changed": "Đã sửa", "explained": "Giải thích", "declined": "Giữ nguyên"},
               manuscript="Bản thảo", journal="Tạp chí"),
}


def groups(spec: dict) -> list:
    out = []
    for c in spec.get("comments", []):
        if not out or out[-1][0] != c.get("reviewer"):
            out.append((c.get("reviewer"), []))
        out[-1][1].append(c)
    return out


def to_markdown(spec: dict) -> str:
    L = L10N.get(spec.get("language"), L10N["en"])
    lines = ["# " + L["title"], ""]
    if spec.get("journal"):
        lines.append("{}: {}".format(L["journal"], spec["journal"]))
    if spec.get("manuscript"):
        lines.append("{}: {}".format(L["manuscript"], spec["manuscript"]))
    if spec.get("opening"):
        lines += ["", spec["opening"]]
    for who, items in groups(spec):
        lines += ["", "## " + str(who), ""]
        for c in items:
            ch = c.get("change") or {}
            lines += ["**{} · {}:** _{}_".format(c["id"], L["comment"], c.get("text", "")), "",
                      "**{}** ({}): {}".format(L["response"], L["action"].get(c.get("action"), c.get("action", "")), c.get("response", ""))]
            if ch.get("quote"):
                lines += ["", "> {} ({}): “{}”".format(L["change"], ch.get("where", ""), ch["quote"])]
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def to_docx(spec: dict, path: Path) -> None:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    L = L10N.get(spec.get("language"), L10N["en"])
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.2)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for name in ("Title", "Heading 1", "Heading 2"):
        doc.styles[name].font.name = "Times New Roman"
        doc.styles[name].font.color.rgb = RGBColor(0x16, 0x21, 0x2B)
        fonts = doc.styles[name].element.rPr.rFonts
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            fonts.attrib.pop(qn(attr), None)
    doc.add_heading(L["title"], level=1)
    for key in ("journal", "manuscript"):
        if spec.get(key):
            p = doc.add_paragraph()
            p.add_run(L[key] + ": ").bold = True
            p.add_run(spec[key])
    if spec.get("opening"):
        doc.add_paragraph(spec["opening"])

    def borders(table):
        tbl = table._tbl
        pr = tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom", "insideH"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "6")
            el.set(qn("w:color"), "8A99A6")
            b.append(el)
        pr.append(b)

    for who, items in groups(spec):
        doc.add_heading(str(who), level=2)
        t = doc.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(t)
        widths = (Cm(5.6), Cm(6.0), Cm(5.0))
        for cell, text, w in zip(t.rows[0].cells, (L["comment"], L["response"], L["change"]), widths):
            cell.width = w
            r = cell.paragraphs[0].add_run(text)
            r.bold = True
        for c in items:
            row = t.add_row().cells
            ch = c.get("change") or {}
            p = row[0].paragraphs[0]
            p.add_run(c["id"] + ". ").bold = True
            r = p.add_run(c.get("text", ""))
            r.italic = True
            r.font.color.rgb = RGBColor(0x44, 0x50, 0x5C)
            p = row[1].paragraphs[0]
            p.add_run(L["action"].get(c.get("action"), "") + ". ").bold = True
            p.add_run(c.get("response", ""))
            p = row[2].paragraphs[0]
            if ch.get("where"):
                p.add_run(ch["where"] + ": ").bold = True
            if ch.get("quote"):
                p.add_run("“{}”".format(ch["quote"]))
            for cell, w in zip(row, widths):
                cell.width = w
                for par in cell.paragraphs:
                    for run in par.runs:
                        run.font.size = Pt(11)
        doc.add_paragraph()
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split")
    s.add_argument("letter")
    s.add_argument("--out", required=True)
    s.add_argument("--lang", default="en", choices=sorted(L10N))
    c = sub.add_parser("check")
    c.add_argument("response")
    c.add_argument("--letter")
    c.add_argument("--revised")
    c.add_argument("--original")
    c.add_argument("--json", action="store_true")
    e = sub.add_parser("export")
    e.add_argument("response")
    e.add_argument("--out", required=True)
    a = ap.parse_args(argv)

    if a.cmd == "split":
        out = Path(a.out)
        if out.exists():
            print("respond: {} exists; not overwritten".format(out), file=sys.stderr)
            return 1
        comments = split(read_text(a.letter))
        if not comments:
            print("respond: no editor or reviewer heading found; add lines like 'Reviewer 1' and run again", file=sys.stderr)
            return 1
        out.parent.mkdir(parents=True, exist_ok=True)
        spec = {"journal": "", "manuscript": "", "language": a.lang, "opening": "", "comments": comments}
        out.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        who = {}
        for x in comments:
            who[x["reviewer"]] = who.get(x["reviewer"], 0) + 1
        print("respond: wrote {} ({} comments: {})".format(out, len(comments), ", ".join("{} {}".format(k, v) for k, v in who.items())))
        return 0
    spec = json.loads(Path(a.response).read_text(encoding="utf-8"))
    if a.cmd == "export":
        out = Path(a.out)
        to_docx(spec, out.with_suffix(".docx"))
        out.with_suffix(".md").write_text(to_markdown(spec), encoding="utf-8")
        print("respond: wrote {} and {}".format(out.with_suffix(".docx"), out.with_suffix(".md")))
        return 0
    errors, warnings = check(spec, read_text(a.letter) if a.letter else None,
                             read_text(a.revised) if a.revised else None,
                             read_text(a.original) if a.original else None)
    tr = tracked(a.revised)
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "tracked": tr}, ensure_ascii=False, indent=2))
    else:
        for x in errors:
            print("ERROR   " + x)
        for x in warnings:
            print("warning " + x)
        if tr is not None:
            print("revised manuscript: {} tracked insertions, {} deletions{}".format(
                tr["insertions"], tr["deletions"], "" if tr["insertions"] + tr["deletions"] else
                " (no tracked changes: most journals also want a marked copy)"))
        acts = {}
        for x in spec.get("comments", []):
            acts[x.get("action") or "?"] = acts.get(x.get("action") or "?", 0) + 1
        print("respond: {} comments ({}); {} errors, {} warnings".format(
            len(spec.get("comments", [])), ", ".join("{} {}".format(k, v) for k, v in acts.items()), len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
