#!/usr/bin/env python3
"""Multiple-choice questions written from a lecture: check them against the slides, then export
them for print or for an LMS; and turn a one-page summary into a Word handout.

  python quiz.py check  questions.json --source lecture.pptx
  python quiz.py export questions.json --format docx|md|gift|aiken --out quiz.docx [--shuffle 7] [--no-key]
  python quiz.py handout handout.md --out handout.docx [--title "..."]

questions.json:
  {"title": "...", "language": "vi", "questions": [
    {"id": "Q1", "slide": 4, "stem": "...", "options": ["...", "...", "...", "..."], "answer": "B",
     "explanation": "...", "source_quote": "words copied from slide 4", "level": "apply", "topic": "..."}]}

check   Errors: a stem or explanation missing, fewer than 3 or more than 5 options, two options the
        same, not exactly one valid answer, "all/none of the above" options, a source_quote that is
        not on the slide (or in the notes) it names. Warnings: a negative stem not written in
        capitals (KHÔNG, NOT, EXCEPT), the right answer much longer than the others, answers
        bunched on one letter, every question at the "remember" level, repeated stems.
export  docx: the questions, then the answer key with explanations and slide numbers (--no-key
        leaves it out). md, gift (Moodle) and aiken (Moodle, Canvas and most LMS importers).
        --shuffle SEED reorders the options of every question so answers spread over the letters.
handout A small Markdown subset (#, ##, ###, -, 1., **bold**) to a clean A4 Word handout.

Slides are read with evidence-audit's deck_text.py (.pptx, .html, .pdf); .md and .txt are one
page each, split at lines of "---". Python 3.8+; python-docx for docx.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "evidence-audit" / "scripts"))

LETTERS = "ABCDE"
BANNED = re.compile(r"\b(?:all of the above|none of the above|both a and b|tất cả (?:đều )?(?:đúng|sai|các ý trên)|"
                    r"cả (?:a|b|c|d) và (?:a|b|c|d)|không (?:có )?(?:ý|câu) nào (?:đúng|sai))\b", re.I)
NEGATIVE = re.compile(r"\b(không|ngoại trừ|trừ|not|except|least)\b", re.I)
LEVELS = {"remember", "understand", "apply", "analyse", "analyze", "evaluate"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = re.sub(r"[“”\"'‘’`]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def load_source(path: Path) -> list[dict]:
    ext = path.suffix.lower()
    if ext in (".md", ".txt"):
        parts = re.split(r"(?m)^\s*---\s*$", path.read_text(encoding="utf-8"))
        return [{"index": i, "text": p, "notes": ""} for i, p in enumerate(parts, 1)]
    if ext == ".docx":
        from docx import Document
        return [{"index": 1, "text": "\n".join(p.text for p in Document(str(path)).paragraphs), "notes": ""}]
    if ext == ".json":
        spec = json.loads(path.read_text(encoding="utf-8"))
        out = []
        for i, sl in enumerate(spec.get("slides", []), 1):
            out.append({"index": i, "text": json.dumps({k: v for k, v in sl.items() if k != "notes"}, ensure_ascii=False),
                        "notes": sl.get("notes", "")})
        return out
    from deck_text import load_slides
    return [{"index": s["index"], "text": s["text"], "notes": s.get("notes", "")} for s in load_slides(path)]


def answer_index(q) -> int | None:
    a = q.get("answer")
    if isinstance(a, int) and 0 <= a < len(q.get("options", [])):
        return a
    if isinstance(a, str) and len(a.strip()) == 1 and a.strip().upper() in LETTERS[:len(q.get("options", []))]:
        return LETTERS.index(a.strip().upper())
    return None


def check(spec: dict, slides: list | None) -> tuple[list, list]:
    errors, warnings = [], []
    qs = spec.get("questions", [])
    if not qs:
        return ["no questions"], []
    by_slide = {s["index"]: norm(s["text"] + " " + s.get("notes", "")) for s in slides or []}
    everything = " ".join(by_slide.values())
    seen_stems, positions, levels = Counter(), Counter(), Counter()
    for i, q in enumerate(qs, 1):
        qid = q.get("id") or "Q{}".format(i)
        opts = q.get("options") or []
        if not (q.get("stem") or "").strip():
            errors.append("{}: no stem".format(qid))
        if not 3 <= len(opts) <= 5:
            errors.append("{}: {} options (3 to 5)".format(qid, len(opts)))
        normed = [norm(o) for o in opts]
        if len(set(normed)) != len(normed):
            errors.append("{}: two options are the same".format(qid))
        if any(not o for o in normed):
            errors.append("{}: an empty option".format(qid))
        for o in opts:
            if BANNED.search(o or ""):
                errors.append("{}: option '{}' (all/none of the above) - write a real distractor".format(qid, o))
        ai = answer_index(q)
        if ai is None:
            errors.append("{}: `answer` must be one letter (A–{}) or an index".format(qid, LETTERS[max(len(opts) - 1, 0)]))
        else:
            positions[ai] += 1
            lens = [len(o) for o in opts]
            others = [x for j, x in enumerate(lens) if j != ai]
            if others and lens[ai] > 1.5 * max(others) and lens[ai] - max(others) > 15:
                warnings.append("{}: the right answer is much longer than the others (a cue)".format(qid))
        if not (q.get("explanation") or "").strip():
            errors.append("{}: no explanation".format(qid))
        quote = norm(q.get("source_quote", ""))
        if slides is not None:
            if not quote:
                errors.append("{}: no source_quote (words copied from the slide the question tests)".format(qid))
            else:
                n = q.get("slide")
                text = by_slide.get(n) if n is not None else everything
                if n is not None and n not in by_slide:
                    errors.append("{}: slide {} does not exist ({} slides)".format(qid, n, len(by_slide)))
                elif quote not in (text or ""):
                    where = [k for k, v in by_slide.items() if quote in v]
                    errors.append("{}: source_quote not found on slide {}{}".format(
                        qid, n, " (it is on slide {})".format(where[0]) if where else ""))
        stem = q.get("stem") or ""
        # Only the question itself, not the case vignette before it ("không sốt" is a finding).
        lead_in = re.split(r"(?<=[.!])\s+", stem.strip())[-1]
        neg = NEGATIVE.search(lead_in)
        if neg and not neg.group(0).isupper():
            warnings.append("{}: negative stem - write '{}' in capitals or rephrase".format(qid, neg.group(0)))
        seen_stems[norm(stem)] += 1
        lv = (q.get("level") or "").lower()
        if lv and lv not in LEVELS:
            warnings.append("{}: level '{}' is not one of {}".format(qid, lv, ", ".join(sorted(LEVELS))))
        levels[lv or "?"] += 1
    for stem, c in seen_stems.items():
        if c > 1:
            warnings.append("{} questions share the stem '{}'".format(c, stem[:50]))
    if len(qs) >= 8 and positions and max(positions.values()) > 0.4 * len(qs):
        letter, c = positions.most_common(1)[0]
        warnings.append("{} of {} answers are {}: export with --shuffle".format(c, len(qs), LETTERS[letter]))
    if len(qs) >= 5 and set(levels) <= {"remember", "?"}:
        warnings.append("every question tests recall: add questions that apply or interpret (a case, a result)")
    return errors, warnings


def shuffled(spec: dict, seed: int) -> dict:
    rnd = random.Random(seed)
    out = json.loads(json.dumps(spec))
    for q in out["questions"]:
        ai = answer_index(q)
        order = list(range(len(q["options"])))
        rnd.shuffle(order)
        q["options"] = [q["options"][j] for j in order]
        if ai is not None:
            q["answer"] = LETTERS[order.index(ai)]
    return out


WORDS = {"vi": {"key": "Đáp án", "slide": "slide", "answer": "Đáp án", "name": "Họ tên", "class": "Lớp", "date": "Ngày"},
         "en": {"key": "Answer key", "slide": "slide", "answer": "Answer", "name": "Name", "class": "Class", "date": "Date"}}


def to_markdown(spec, key=True) -> str:
    L = WORDS.get(spec.get("language", "vi"), WORDS["en"])
    out = ["# " + spec.get("title", "Quiz"), ""]
    for i, q in enumerate(spec["questions"], 1):
        out.append("**{}.** {}".format(i, q["stem"]))
        out.append("")
        out += ["{}. {}".format(LETTERS[j], o) for j, o in enumerate(q["options"])]
        out.append("")
    if key:
        out += ["## " + L["key"], ""]
        for i, q in enumerate(spec["questions"], 1):
            out.append("{}. **{}**: {} ({} {})".format(i, LETTERS[answer_index(q)], q.get("explanation", ""), L["slide"], q.get("slide", "–")))
    return "\n".join(out) + "\n"


def _gift_escape(s):
    return re.sub(r"([~=#{}:])", r"\\\1", s)


def to_gift(spec) -> str:
    out = []
    for i, q in enumerate(spec["questions"], 1):
        ai = answer_index(q)
        opts = " ".join(("=" if j == ai else "~") + _gift_escape(o) for j, o in enumerate(q["options"]))
        fb = " #### " + _gift_escape(q.get("explanation", "")) if q.get("explanation") else ""
        out.append("::{}:: {} {{\n{}{}\n}}\n".format(_gift_escape(q.get("id") or "Q{}".format(i)), _gift_escape(q["stem"]), opts, fb))
    return "\n".join(out)


def to_aiken(spec) -> str:
    out = []
    for q in spec["questions"]:
        out.append(re.sub(r"\s+", " ", q["stem"]))
        out += ["{}. {}".format(LETTERS[j], re.sub(r"\s+", " ", o)) for j, o in enumerate(q["options"])]
        out.append("ANSWER: " + LETTERS[answer_index(q)])
        out.append("")
    return "\n".join(out)


def _doc(title):
    from docx import Document
    from docx.shared import Cm, Pt
    doc = Document()
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin = s.bottom_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.paragraph_format.space_after = Pt(3)
    if title:
        doc.add_heading(title, level=1)
    return doc


def to_docx(spec, path: Path, key=True) -> None:
    from docx.enum.text import WD_BREAK
    from docx.shared import Cm
    L = WORDS.get(spec.get("language", "vi"), WORDS["en"])
    doc = _doc(spec.get("title", "Quiz"))
    doc.add_paragraph("{}: ______________________   {}: __________   {}: ___/___/______".format(L["name"], L["class"], L["date"]))
    for i, q in enumerate(spec["questions"], 1):
        p = doc.add_paragraph()
        p.add_run("{}. ".format(i)).bold = True
        p.add_run(q["stem"])
        p.paragraph_format.keep_with_next = True
        for j, o in enumerate(q["options"]):
            op = doc.add_paragraph("{}. {}".format(LETTERS[j], o))
            op.paragraph_format.left_indent = Cm(0.8)
            op.paragraph_format.keep_with_next = j < len(q["options"]) - 1
    if key:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        doc.add_heading(L["key"], level=2)
        for i, q in enumerate(spec["questions"], 1):
            p = doc.add_paragraph()
            p.add_run("{}. {}".format(i, LETTERS[answer_index(q)])).bold = True
            p.add_run(" · {} · {} {}".format(q.get("explanation", ""), L["slide"], q.get("slide", "–")))
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def _inline(p, text):
    for k, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if part:
            p.add_run(part).bold = bool(k % 2)


def handout(md: str, path: Path, title: str | None = None) -> None:
    from docx.shared import Cm
    doc = _doc(title)
    for line in md.splitlines():
        s = line.rstrip()
        if not s.strip():
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", s)
        if m:
            doc.add_heading(m.group(2), level=len(m.group(1)) if title is None else len(m.group(1)) + 1)
            continue
        m = re.match(r"^(\s*)[-*]\s+(.*)", s)
        if m:
            p = doc.add_paragraph(style="List Bullet")
            if m.group(1):
                p.paragraph_format.left_indent = Cm(1.5)
            _inline(p, m.group(2))
            continue
        m = re.match(r"^\s*\d+[.)]\s+(.*)", s)
        if m:
            _inline(doc.add_paragraph(style="List Number"), m.group(1))
            continue
        _inline(doc.add_paragraph(), s)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("questions")
    c.add_argument("--source", help="the lecture (.pptx, .html, .pdf, .md, .docx or deck.json)")
    e = sub.add_parser("export")
    e.add_argument("questions")
    e.add_argument("--format", choices=("docx", "md", "gift", "aiken"), required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--shuffle", type=int, metavar="SEED")
    e.add_argument("--no-key", action="store_true")
    h = sub.add_parser("handout")
    h.add_argument("markdown")
    h.add_argument("--out", required=True)
    h.add_argument("--title")
    args = ap.parse_args(argv)
    if args.cmd == "handout":
        handout(Path(args.markdown).read_text(encoding="utf-8"), Path(args.out), args.title)
        print("handout -> " + args.out)
        return 0
    spec = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    if args.cmd == "check":
        slides = load_source(Path(args.source)) if args.source else None
        errors, warnings = check(spec, slides)
        for w in warnings:
            print("  warning: " + w)
        for x in errors:
            print("  ERROR: " + x)
        print("{} questions, {} error(s), {} warning(s)".format(len(spec.get("questions", [])), len(errors), len(warnings)))
        return 1 if errors else 0
    errors, _ = check(spec, None)
    if errors:
        for x in errors:
            print("  ERROR: " + x)
        return 1
    if args.shuffle is not None:
        spec = shuffled(spec, args.shuffle)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "docx":
        to_docx(spec, out, key=not args.no_key)
    else:
        text = {"md": lambda: to_markdown(spec, key=not args.no_key), "gift": lambda: to_gift(spec),
                "aiken": lambda: to_aiken(spec)}[args.format]()
        out.write_text(text, encoding="utf-8")
    print("{} questions -> {}".format(len(spec["questions"]), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
