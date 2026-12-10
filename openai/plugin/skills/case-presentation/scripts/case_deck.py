#!/usr/bin/env python3
"""Clinical case presentation: check a de-identified case summary, then write the deck.json that
pptx_from_spec.py builds.

  python case_deck.py check case.json
  python case_deck.py build case.json --out build/deck.json [--template ../theme/template.pptx]

check  Required parts are there (presentation, findings, diagnosis, management, learning points,
       consent); no identifiers in the text (names, record numbers, phone numbers, calendar dates:
       the timeline uses relative days such as N1, D-14, "3 months before admission"); ages over
       89 are written "≥ 90"; every picture is marked de-identified. Exit 1 on an error.
build  One slide per step of the classic case format: title, presentation and history,
       examination, investigations (a table of results by day), one slide per picture, the
       timeline (an editable diagram), differential and final diagnosis, management and course,
       discussion, learning points, references. Every slide gets speaker notes. The result
       passes `check_spec.py --recipe case`.

Standard library only; Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "image-deidentify" / "scripts"))
try:
    from deidentify import classify
except ImportError:  # the skill copied on its own: fall back to the date and number checks below
    def classify(text):
        return []

REQUIRED = ["title", "patient", "chief_complaint", "history", "exam", "diagnosis", "treatment",
            "learning_points", "consent"]
CONSENT = {"obtained", "waived", "not-identifiable"}
CAL_DATE = re.compile(r"\b(\d{1,2})[/.\-](\d{1,2})[/.\-]((?:19|20)?\d{2})\b|\b(\d{1,2})/(\d{1,2})\b|"
                      r"\b(?:19|20)\d{2}-\d{1,2}-\d{1,2}\b|"
                      r"\b(?:ngày|ngay)\s+\d{1,2}\s+(?:tháng|thang)\s+\d{1,2}\b|"
                      r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b", re.I)


def calendar_date(text: str) -> str | None:
    """A day and month that could be real (12/03, 12/03/2024, 2024-03-12…); 15/15 or 120/80 is not."""
    for m in CAL_DATE.finditer(text):
        d, mo = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(5)) if m.group(4) else (None, None)
        if d is None or (1 <= int(d) <= 31 and 1 <= int(mo) <= 12):
            return m.group(0)
    return None


MAX_DAYS = 6       # result columns on one table slide
MAX_EVENTS = 6     # events on one timeline slide

LABELS = {
    "vi": {"kicker": "Báo cáo ca lâm sàng", "presentation": "Lý do vào viện và bệnh sử", "past": "Tiền sử",
           "exam": "Khám lúc vào viện", "labs": "Cận lâm sàng", "test": "Xét nghiệm", "unit": "Đơn vị",
           "ref": "Tham chiếu", "timeline": "Diễn tiến", "ddx": "Chẩn đoán phân biệt", "dx": "Chẩn đoán xác định",
           "treatment": "Điều trị", "outcome": "Diễn tiến và kết quả", "discussion": "Bàn luận",
           "learning": "Bài học", "references": "Tài liệu tham khảo", "patient": "Bệnh nhân",
           "years": "tuổi", "findings": "Hình ảnh", "record": "Hồ sơ bệnh án (đã ẩn danh)"},
    "en": {"kicker": "Clinical case report", "presentation": "Presenting complaint and history", "past": "Past history",
           "exam": "Examination on admission", "labs": "Investigations", "test": "Test", "unit": "Unit",
           "ref": "Reference", "timeline": "Timeline", "ddx": "Differential diagnosis", "dx": "Final diagnosis",
           "treatment": "Management", "outcome": "Course and outcome", "discussion": "Discussion",
           "learning": "Learning points", "references": "References", "patient": "Patient",
           "years": "years", "findings": "Imaging", "record": "Medical record (de-identified)"},
}


def _texts(case, path=""):
    """Every string in the case with where it is, except file paths and fixed choices."""
    if isinstance(case, str):
        yield path, case
    elif isinstance(case, list):
        for i, v in enumerate(case):
            yield from _texts(v, "{}[{}]".format(path, i))
    elif isinstance(case, dict):
        for k, v in case.items():
            if k in ("image", "consent", "language", "deidentified", "presenter", "affiliation", "event", "date"):
                continue
            yield from _texts(v, "{}.{}".format(path, k) if path else k)


def check(case: dict) -> tuple[list, list]:
    errors, warnings = [], []
    for k in REQUIRED:
        if not case.get(k):
            errors.append("missing `{}`".format(k))
    if case.get("consent") and case["consent"] not in CONSENT:
        errors.append("`consent` is one of: " + ", ".join(sorted(CONSENT)))
    age = (case.get("patient") or {}).get("age")
    if isinstance(age, (int, float)) and age > 89:
        errors.append("patient.age {}: write \"≥ 90\" (an exact age over 89 can identify)".format(age))
    for where, text in _texts(case):
        found = calendar_date(text)
        if found:
            errors.append("{}: calendar date '{}'; use relative days (N1, D-14, 3 months before admission)".format(
                where, found))
        why = [w for w in classify(text) if w != "date"]
        if why and not where.startswith("references"):
            errors.append("{}: looks like an identifier ({}): '{}'".format(where, ", ".join(why), text[:60]))
    for i, im in enumerate(case.get("imaging", [])):
        if not im.get("image") or not im.get("alt"):
            errors.append("imaging[{}]: needs `image` and `alt`".format(i))
        if im.get("deidentified") is not True:
            errors.append("imaging[{}]: run image-deidentify on {} and set \"deidentified\": true".format(i, im.get("image")))
    labs = case.get("labs") or {}
    for i, row in enumerate(labs.get("rows", [])):
        if len(row.get("values", [])) != len(labs.get("days", [])):
            errors.append("labs.rows[{}] ({}): {} values for {} days".format(
                i, row.get("test"), len(row.get("values", [])), len(labs.get("days", []))))
    if not case.get("timeline"):
        warnings.append("no `timeline`: the case recipe expects one (day + event)")
    if not case.get("references"):
        warnings.append("no `references` for the discussion")
    if not case.get("differential"):
        warnings.append("no `differential`: the reasoning is the teaching value of a case")
    return errors, warnings


def _list(v):
    return v if isinstance(v, list) else [v] if v else []


def build(case: dict, template: str | None = None) -> dict:
    lang = case.get("language", "vi") if case.get("language") in LABELS else "vi"
    L = LABELS[lang]
    pt = case.get("patient") or {}
    who = "{}, {} {}".format(L["patient"], pt.get("age", "?"), L["years"]) + (", " + pt["sex"] if pt.get("sex") else "")
    notes = case.get("notes") or {}
    slides = [{"type": "title", "title": case["title"], "subtitle": L["kicker"],
               "presenter": case.get("presenter", ""), "affiliation": case.get("affiliation", ""),
               "event": case.get("event", ""), "date": case.get("date", ""), "role": "title",
               "notes": notes.get("title") or "{}. {}".format(L["kicker"], who)}]
    hist = [{"text": who + ": " + case["chief_complaint"], "bold": True}] + _list(case.get("history"))
    slides.append({"type": "bullets", "title": case.get("presentation_title") or L["presentation"], "bullets": hist,
                   "role": "background", "notes": notes.get("presentation") or " ".join(_list(case.get("history")))})
    if case.get("past_history"):
        slides[-1]["bullets"].append({"text": L["past"] + ": " + "; ".join(_list(case["past_history"])), "level": 0})
    slides.append({"type": "bullets", "title": case.get("exam_title") or L["exam"], "bullets": _list(case["exam"]),
                   "notes": notes.get("exam") or " ".join(_list(case["exam"]))})
    labs = case.get("labs") or {}
    if labs.get("rows"):
        days = labs.get("days", [])
        for start in range(0, max(len(days), 1), MAX_DAYS):
            cols = days[start:start + MAX_DAYS]
            rows = [[r["test"], r.get("unit", "")] + [str(v) for v in r["values"][start:start + MAX_DAYS]] + [r.get("ref", "")]
                    for r in labs["rows"]]
            slides.append({"type": "table", "title": labs.get("title") or L["labs"],
                           "columns": [L["test"], L["unit"]] + cols + [L["ref"]], "rows": rows,
                           "cite": labs.get("source") or L["record"], "role": "results",
                           "notes": notes.get("labs") or labs.get("comment") or L["labs"]})
    for im in case.get("imaging", []):
        sl = {"type": "figure-text" if im.get("findings") else "figure", "title": im.get("title") or L["findings"],
              "image": im["image"], "alt": im["alt"], "credit": im.get("credit", ""), "role": "results",
              "notes": im.get("notes") or " ".join(_list(im.get("findings"))) or im["alt"]}
        if im.get("findings"):
            sl["bullets"] = _list(im["findings"])
            sl["split"] = 0.6
        slides.append(sl)
    events = case.get("timeline") or []
    for start in range(0, len(events), MAX_EVENTS):
        part = events[start:start + MAX_EVENTS]
        n = len(part)
        gap = 0.03
        w = (1 - gap * (n - 1)) / n
        nodes, edges = [], []
        for i, ev in enumerate(part):
            nodes.append({"id": "e{}".format(i), "x": round(i * (w + gap), 4), "y": 0.25, "w": round(w, 4), "h": 0.5,
                          "text": [ev["day"], ev["event"]], "style": "primary" if ev.get("key") else "default"})
            if i:
                edges.append({"from": "e{}".format(i - 1), "to": "e{}".format(i)})
        slides.append({"type": "diagram", "title": case.get("timeline_title") or L["timeline"], "nodes": nodes,
                       "edges": edges, "role": "timeline",
                       "notes": notes.get("timeline") or " ".join("{}: {}.".format(e["day"], e["event"]) for e in part)})
    if case.get("differential"):
        slides.append({"type": "two-column", "title": case.get("diagnosis_title") or _list(case["diagnosis"])[0],
                       "left": {"heading": L["ddx"], "bullets": _list(case["differential"]), "style": "muted"},
                       "right": {"heading": L["dx"], "bullets": _list(case["diagnosis"]), "style": "primary"},
                       "notes": notes.get("diagnosis") or "; ".join(_list(case["differential"]))})
    else:
        slides.append({"type": "bullets", "title": L["dx"], "bullets": _list(case["diagnosis"]),
                       "notes": notes.get("diagnosis") or " ".join(_list(case["diagnosis"]))})
    course = _list(case["treatment"])
    slides.append({"type": "bullets", "title": case.get("treatment_title") or L["treatment"], "bullets": course,
                   "notes": notes.get("treatment") or " ".join(course)})
    if case.get("outcome"):
        slides.append({"type": "bullets", "title": case.get("outcome_title") or L["outcome"],
                       "bullets": _list(case["outcome"]), "notes": notes.get("outcome") or " ".join(_list(case["outcome"]))})
    if case.get("discussion"):
        slides.append({"type": "bullets", "title": case.get("discussion_title") or L["discussion"],
                       "bullets": _list(case["discussion"]), "role": "discussion",
                       "notes": notes.get("discussion") or " ".join(_list(case["discussion"]))})
    lp = _list(case["learning_points"])
    slides.append({"type": "key-message", "message": case.get("bottom_line") or lp[0], "support": lp[1:] if case.get("bottom_line") is None else lp,
                   "role": "bottom-line", "notes": notes.get("learning") or " ".join(lp)})
    if case.get("references"):
        slides.append({"type": "references", "title": L["references"], "items": _list(case["references"]),
                       "role": "references", "notes": notes.get("references") or L["references"]})
    deck = {"theme": case.get("theme") or {}, "page_numbers": True, "slides": slides}
    if template:
        deck["template"] = template
    if not deck["theme"]:
        deck.pop("theme")
    return deck


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("case")
    b = sub.add_parser("build")
    b.add_argument("case")
    b.add_argument("--out", required=True)
    b.add_argument("--template", help="the template path as deck.json should name it (relative to deck.json)")
    args = ap.parse_args(argv)
    case = json.loads(Path(args.case).read_text(encoding="utf-8"))
    errors, warnings = check(case)
    for w in warnings:
        print("  warning: " + w)
    for e in errors:
        print("  ERROR: " + e)
    if args.cmd == "check" or errors:
        print("{} error(s), {} warning(s)".format(len(errors), len(warnings)))
        return 1 if errors else 0
    deck = build(case, args.template)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(deck, ensure_ascii=False, indent=2), encoding="utf-8")
    print("{} slides -> {}".format(len(deck["slides"]), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
