#!/usr/bin/env python3
"""Teach to learning objectives: check that each objective is measurable, plan the lecture from
them, and map objectives to slides and exam questions (a test blueprint).

  python objectives.py check     objectives.json
  python objectives.py plan      objectives.json --out plan.md
  python objectives.py blueprint objectives.json --questions questions.json [--source lecture.pptx] --out blueprint.md

objectives.json:
  {"title": "...", "language": "vi", "learners": "Sinh viên Y4", "minutes": 45,
   "objectives": [{"id": "O1", "text": "Mô tả đặc điểm lâm sàng của nấm cầu xoang", "weight": 1,
                   "slides": [2], "level": "understand"}]}

  `level` is optional: it is read from the verb ("liệt kê" remember, "giải thích" understand,
  "chẩn đoán" apply, "phân biệt" analyse, "đánh giá" evaluate, "lập kế hoạch" create; the
  English verbs likewise). `weight` is the share of teaching time and of questions (default 1).
  Questions in questions.json name their objective in `"objective": "O1"`.

check      Errors: no id or text, a duplicate id, a verb that cannot be observed ("hiểu", "biết",
           "nắm được", "understand", "know", "be aware of"), a verb with no level and no `level`.
           Warnings: two verbs in one objective, every objective at the recall level.
plan       plan.md in deck-planning's format: a section per objective with minutes and slides
           in proportion to its weight, and slide types that fit its level (a vignette and a
           question for "apply", a comparison for "analyse"…), then a summary and questions.
blueprint  The matrix of objectives by level with the questions for each, the slides that
           teach it (from `slides`, or found by --source when a question's quote is on a
           slide), and the share of questions against the weight. Errors: an objective with no
           question or no slide, a question with no or an unknown objective. Warnings: an
           objective tested only below its level, a share of questions more than 15 points from
           its weight. Writes .md and .html.

Python 3.8+, standard library. --source reads slides with evidence-audit's deck_text.py.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LEVELS = ["remember", "understand", "apply", "analyse", "evaluate", "create"]
ALIAS = {"analyze": "analyse", "recall": "remember", "knowledge": "remember", "comprehension": "understand",
         "application": "apply", "analysis": "analyse", "evaluation": "evaluate", "synthesis": "create"}
# Verbs at the start of an objective. Longest match wins, so "chẩn đoán phân biệt" is analyse, not apply.
VERBS = {
    "remember": ["liệt kê", "kể tên", "kể được", "nêu", "nêu được", "định nghĩa", "nhắc lại", "nhận biết", "ghi nhớ",
                 "list", "name", "define", "state", "recall", "identify", "recognise", "recognize"],
    "understand": ["mô tả", "trình bày", "giải thích", "tóm tắt", "minh họa", "minh hoạ", "diễn giải", "phân loại",
                   "describe", "explain", "summarise", "summarize", "classify", "outline", "discuss", "interpret"],
    "apply": ["áp dụng", "vận dụng", "chẩn đoán", "xử trí", "sử dụng", "thực hiện", "tính", "tính toán", "chỉ định",
              "kê đơn", "làm được", "thăm khám", "khám", "đọc", "đọc được",
              "apply", "diagnose", "manage", "use", "perform", "calculate", "prescribe", "examine", "demonstrate", "carry out"],
    "analyse": ["phân tích", "phân biệt", "so sánh", "chẩn đoán phân biệt", "biện luận", "giải thích kết quả",
                "analyse", "analyze", "differentiate", "distinguish", "compare", "contrast", "make a differential diagnosis"],
    "evaluate": ["đánh giá", "nhận định", "lựa chọn", "quyết định", "thẩm định", "bình luận", "cân nhắc",
                 "evaluate", "assess", "appraise", "judge", "justify", "choose", "select", "decide", "critique"],
    "create": ["lập kế hoạch", "xây dựng", "thiết kế", "đề xuất", "lập", "soạn",
               "plan", "design", "develop", "construct", "formulate", "propose", "create"],
}
VAGUE = ["hiểu", "hiểu biết", "hiểu được", "biết", "biết được", "nắm được", "nắm vững", "nắm", "làm quen", "nhận thức",
         "có kiến thức", "understand", "know", "learn", "appreciate", "be aware of", "be familiar with", "become familiar with",
         "gain", "have knowledge"]
LEAD_VI = re.compile(r"(?i)^\s*(?:sau (?:khi học )?(?:bài|buổi) (?:học|giảng)(?: này)?,?\s*)?(?:(?:sinh viên|học viên|người học|học sinh)\s*)?"
                     r"(?:có thể|phải)?\s*")
LEAD_EN = re.compile(r"(?i)^\s*(?:by the end of (?:the|this) (?:session|lecture|course),?\s*)?(?:(?:the )?(?:learners?|students?|participants?)\s*)?"
                     r"(?:will |should )?(?:be able to\s*)?")
SLIDES_FOR = {
    "remember": "bullets or a table with the facts to remember",
    "understand": "a diagram or a figure with labels; one example",
    "apply": "a short case (vignette), then a question slide the audience answers",
    "analyse": "a comparison (two-column or table) of the look-alikes; one case to sort",
    "evaluate": "a case with two defensible options and the evidence for each; the group decides",
    "create": "a worked plan the audience builds step by step",
}
SLIDES_FOR_VI = {
    "remember": "gạch đầu dòng hoặc bảng các điểm cần nhớ",
    "understand": "sơ đồ hoặc hình có chú thích; một ví dụ",
    "apply": "một ca lâm sàng ngắn, rồi một slide câu hỏi cho người nghe trả lời",
    "analyse": "bảng hoặc hai cột so sánh các bệnh dễ nhầm; một ca để phân loại",
    "evaluate": "một ca có hai hướng xử trí đều có lý và bằng chứng cho từng hướng; cả nhóm quyết định",
    "create": "một kế hoạch mẫu người học cùng dựng từng bước",
}
LEVEL_VI = {"remember": "nhớ", "understand": "hiểu", "apply": "áp dụng", "analyse": "phân tích", "evaluate": "đánh giá",
            "create": "sáng tạo"}


def strip_lead(text: str) -> str:
    """The objective without its preamble ("Sau bài học, học viên có thể", "Learners will be able to")."""
    return LEAD_EN.sub("", LEAD_VI.sub("", text, count=1), count=1)


def _n(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip().lower()


def verb_level(text: str) -> tuple[str | None, str | None, bool]:
    """(verb, level, vague) for the verb the objective starts with."""
    t = _n(strip_lead(_n(text)))
    best = None
    for v in VAGUE:
        if re.match(re.escape(v) + r"\b", t):
            if best is None or len(v) > len(best[0]):
                best = (v, None, True)
    for lvl, verbs in VERBS.items():
        for v in verbs:
            if re.match(re.escape(v) + r"\b", t) and (best is None or len(v) > len(best[0])):
                best = (v, lvl, False)
    return best if best else (None, None, False)


def level_of(o: dict) -> str | None:
    lvl = str(o.get("level") or "").strip().lower()
    lvl = ALIAS.get(lvl, lvl)
    if lvl in LEVELS:
        return lvl
    return verb_level(o.get("text", ""))[1]


def check(spec: dict) -> tuple[list, list]:
    errors, warnings = [], []
    objs = spec.get("objectives") or []
    if not objs:
        return ["objectives: none"], []
    seen = set()
    for i, o in enumerate(objs):
        oid = o.get("id") or "objectives[{}]".format(i)
        if not o.get("id") or not o.get("text"):
            errors.append("{}: needs `id` and `text`".format(oid))
            continue
        if oid in seen:
            errors.append("{}: id used twice".format(oid))
        seen.add(oid)
        verb, lvl, vague = verb_level(o["text"])
        if vague:
            errors.append("{}: '{}' cannot be observed or tested; start with a verb such as mô tả, chẩn đoán, phân biệt "
                          "(describe, diagnose, distinguish)".format(oid, verb))
        elif level_of(o) is None:
            errors.append("{}: no level for the verb '{}'; add `level` ({})".format(oid, _n(o["text"]).split(" ")[0], ", ".join(LEVELS)))
        rest = _n(strip_lead(_n(o["text"])))[len(verb or ""):]
        if re.search(r"\b(và|and)\s+(?:%s)\b" % "|".join(re.escape(v) for vs in VERBS.values() for v in vs), rest):
            warnings.append("{}: two verbs in one objective; split it so each can be tested".format(oid))
        if o.get("weight") is not None and not (isinstance(o["weight"], (int, float)) and o["weight"] > 0):
            errors.append("{}: weight must be a positive number".format(oid))
    levels = [level_of(o) for o in objs if o.get("text")]
    if levels and all(l in ("remember", None) for l in levels):
        warnings.append("every objective is at the recall level; clinicians learn by applying (diagnose, manage, choose)")
    return errors, warnings


def _weights(objs):
    total = sum(float(o.get("weight") or 1) for o in objs) or 1
    return {o["id"]: float(o.get("weight") or 1) / total for o in objs}


def plan(spec: dict) -> str:
    vi = spec.get("language", "vi") == "vi"
    objs = spec["objectives"]
    minutes = float(spec.get("minutes") or 45)
    teach = max(minutes - 8, minutes * 0.7)  # opening, summary and questions take the rest
    w = _weights(objs)
    lines = ["# " + (spec.get("title") or ""), "",
             ("Người học: {} · Thời lượng: {:g} phút" if vi else "Learners: {} · Time: {:g} minutes").format(
                 spec.get("learners", ""), minutes), ""]
    lines += ["## {} 1 · {} · 2 slides".format("Phần" if vi else "Section", "Mở đầu và mục tiêu" if vi else "Opening and objectives"), ""]
    lines += ["| # | " + ("Slide | Nội dung" if vi else "Slide | Content") + " |", "|---|---|---|",
              "| 1 | title | {} |".format(spec.get("title", "")),
              "| 2 | agenda | {} |".format("Mục tiêu bài học: " + "; ".join(o["id"] for o in objs) if vi else
                                         "Learning objectives: " + "; ".join(o["id"] for o in objs)), ""]
    n = 3
    for k, o in enumerate(objs, 2):
        lvl = level_of(o) or "understand"
        mins = teach * w[o["id"]]
        count = max(1, round(mins / 1.5))
        lines += ["## {} {} · {} · {} slides".format("Phần" if vi else "Section", k, o["id"] + ": " + o["text"], count), "",
                  ("Mức: {} · khoảng {:.0f} phút · loại slide gợi ý: {}" if vi else "Level: {} · about {:.0f} minutes · suggested slides: {}").format(
                      LEVEL_VI[lvl] if vi else lvl, mins, SLIDES_FOR_VI[lvl] if vi else SLIDES_FOR[lvl]), "",
                  "| # | Slide | " + ("Nội dung" if vi else "Content") + " |", "|---|---|---|"]
        for j in range(count):
            lines.append("| {} | | |".format(n))
            n += 1
        lines.append("")
    k = len(objs) + 2
    lines += ["## {} {} · {} · 2 slides".format("Phần" if vi else "Section", k, "Tổng kết và câu hỏi" if vi else "Summary and questions"), "",
              "| # | Slide | " + ("Nội dung" if vi else "Content") + " |", "|---|---|---|",
              "| {} | key-message | {} |".format(n, "Mỗi mục tiêu một câu" if vi else "One sentence per objective"),
              "| {} | bullets | {} |".format(n + 1, "Câu hỏi kiểm tra nhanh, mỗi mục tiêu ít nhất một câu" if vi else
                                         "Quick check: at least one question per objective"), ""]
    return "\n".join(lines)


def _slides_with(quote: str, slides: list) -> list:
    q = _n(quote)
    return [s["index"] for s in slides if q and q in _n(s.get("text", "") + " " + s.get("notes", ""))]


def blueprint(spec: dict, questions: dict, slides: list | None = None) -> tuple[dict, list, list]:
    errors, warnings = [], []
    objs = spec["objectives"]
    ids = {o["id"] for o in objs}
    qs = questions.get("questions", [])
    rows = {o["id"]: {"objective": o, "level": level_of(o), "questions": [], "slides": set(o.get("slides") or [])} for o in objs}
    for q in qs:
        oid = q.get("objective")
        if not oid:
            errors.append("{}: no `objective`".format(q.get("id")))
            continue
        if oid not in ids:
            errors.append("{}: objective {} is not in objectives.json".format(q.get("id"), oid))
            continue
        rows[oid]["questions"].append(q)
        if q.get("slide"):
            rows[oid]["slides"].add(q["slide"])
        if slides and q.get("source_quote"):
            rows[oid]["slides"].update(_slides_with(q["source_quote"], slides))
    w = _weights(objs)
    total = len([q for q in qs if q.get("objective") in ids]) or 1
    for oid, r in rows.items():
        if not r["questions"]:
            errors.append("{}: no question tests this objective".format(oid))
        if not r["slides"]:
            errors.append("{}: no slide teaches this objective (add `slides`)".format(oid))
        lv = r["level"]
        qlv = [ALIAS.get(str(q.get("level", "")).lower(), str(q.get("level", "")).lower()) for q in r["questions"]]
        qlv = [l for l in qlv if l in LEVELS]
        if lv and qlv and max(LEVELS.index(l) for l in qlv) < LEVELS.index(lv):
            warnings.append("{}: objective at '{}' but its questions stop at '{}'; add a question at its level".format(
                oid, lv, LEVELS[max(LEVELS.index(l) for l in qlv)]))
        share = len(r["questions"]) / total
        if r["questions"] and abs(share - w[oid]) > 0.15:
            warnings.append("{}: {:.0f}% of the questions for {:.0f}% of the weight".format(oid, 100 * share, 100 * w[oid]))
        r["share"], r["weight"] = share, w[oid]
    return rows, errors, warnings


def blueprint_md(spec, rows) -> str:
    vi = spec.get("language", "vi") == "vi"
    head = ["Mục tiêu", "Mức", "Slide", "Câu hỏi", "Tỷ lệ câu / trọng số"] if vi else ["Objective", "Level", "Slides", "Questions", "Questions / weight"]
    lines = ["# " + ("Bảng đối chiếu mục tiêu: " if vi else "Test blueprint: ") + spec.get("title", ""), "",
             "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for oid, r in rows.items():
        lv = r["level"] or "?"
        lines.append("| {} {} | {} | {} | {} | {:.0f}% / {:.0f}% |".format(
            oid, r["objective"]["text"].replace("|", "/"), LEVEL_VI.get(lv, lv) if vi else lv,
            ", ".join(str(s) for s in sorted(r["slides"])) or "–",
            ", ".join("{} ({})".format(q.get("id"), q.get("level", "?")) for q in r["questions"]) or "–",
            100 * r.get("share", 0), 100 * r.get("weight", 0)))
    lines += ["", "| " + ("Mục tiêu" if vi else "Objective") + " | " + " | ".join(LEVEL_VI[l] if vi else l for l in LEVELS) + " |",
              "|" + "---|" * (len(LEVELS) + 1)]
    for oid, r in rows.items():
        cells = []
        for l in LEVELS:
            c = sum(1 for q in r["questions"] if ALIAS.get(str(q.get("level", "")).lower(), str(q.get("level", "")).lower()) == l)
            mark = "●" if l == r["level"] else ""
            cells.append("{}{}".format(c or "", " " + mark if mark else "").strip())
        lines.append("| {} | {} |".format(oid, " | ".join(cells)))
    lines += ["", "● " + ("mức của mục tiêu" if vi else "the objective's level"), ""]
    return "\n".join(lines)


def blueprint_html(spec, rows, errors, warnings) -> str:
    vi = spec.get("language", "vi") == "vi"
    e = html.escape
    th = "".join("<th>{}</th>".format(e(LEVEL_VI[l] if vi else l)) for l in LEVELS)
    body = []
    for oid, r in rows.items():
        cells = []
        for l in LEVELS:
            qs = [q for q in r["questions"] if ALIAS.get(str(q.get("level", "")).lower(), str(q.get("level", "")).lower()) == l]
            cls = ' class="lvl"' if l == r["level"] else ""
            cells.append("<td{}>{}</td>".format(cls, " ".join(e(str(q.get("id"))) for q in qs)))
        body.append('<tr><td class="o"><b>{}</b> {}</td><td class="s">{}</td>{}<td class="n">{:.0f}% / {:.0f}%</td></tr>'.format(
            e(oid), e(r["objective"]["text"]), e(", ".join(str(s) for s in sorted(r["slides"])) or "–"), "".join(cells),
            100 * r.get("share", 0), 100 * r.get("weight", 0)))
    notes = "".join('<li class="err">{}</li>'.format(e(x)) for x in errors) + "".join("<li>{}</li>".format(e(x)) for x in warnings)
    css = ("body{font:15px/1.5 Inter,'Segoe UI',Arial,sans-serif;color:#16212B;max-width:1180px;margin:32px auto;padding:0 24px}"
           "h1{font:700 26px/1.25 'Source Serif 4',Georgia,serif;margin:0 0 4px}.meta{color:#55636F;margin:0 0 18px}"
           "table{border-collapse:collapse;width:100%;border-top:2px solid #16212B}th,td{border-bottom:1px solid #D9D4CB;padding:8px 10px;"
           "text-align:left;vertical-align:top}th{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:#6B6458}"
           "td.lvl{background:#E6F0F4;font-weight:700;color:#0F5E7A}td.o{width:34%}td.s,td.n{white-space:nowrap;color:#33414D}"
           "ul{padding-left:18px}li.err{color:#B4362C;font-weight:600}.key{font-size:13px;color:#55636F}")
    return ('<!doctype html><html lang="{}"><head><meta charset="utf-8"><title>{}</title><style>{}</style></head><body>'
            '<h1>{}</h1><p class="meta">{}</p><table><thead><tr><th>{}</th><th>{}</th>{}<th>{}</th></tr></thead><tbody>{}</tbody></table>'
            '<p class="key">{}</p><ul>{}</ul></body></html>').format(
        "vi" if vi else "en", e(spec.get("title", "")), css,
        e(("Bảng đối chiếu mục tiêu: " if vi else "Test blueprint: ") + spec.get("title", "")),
        e("{} · {} {}".format(spec.get("learners", ""), spec.get("minutes", ""), "phút" if vi else "minutes")),
        "Mục tiêu" if vi else "Objective", "Slide", th, "Câu / trọng số" if vi else "Questions / weight", "".join(body),
        e("Ô tô màu: mức của mục tiêu. Mỗi ô ghi các câu hỏi ở mức đó." if vi else "Shaded: the objective's level. Each cell lists the questions at that level."),
        notes)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("objectives")
    p = sub.add_parser("plan")
    p.add_argument("objectives")
    p.add_argument("--out", required=True)
    b = sub.add_parser("blueprint")
    b.add_argument("objectives")
    b.add_argument("--questions", required=True)
    b.add_argument("--source")
    b.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.objectives).read_text(encoding="utf-8"))
    errors, warnings = check(spec)
    if a.cmd == "check" or errors:
        for x in errors:
            print("ERROR   " + x)
        for x in warnings:
            print("warning " + x)
        for o in spec.get("objectives", []):
            if o.get("text"):
                print("  {:<4} {:<10} {}".format(o.get("id", ""), level_of(o) or "?", o["text"]))
        print("objectives: {} errors, {} warnings".format(len(errors), len(warnings)))
        return 1 if errors else 0
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if a.cmd == "plan":
        out.write_text(plan(spec), encoding="utf-8")
        print("objectives: wrote {}".format(out))
        return 0
    questions = json.loads(Path(a.questions).read_text(encoding="utf-8"))
    slides = None
    if a.source:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from quiz import load_source
        slides = load_source(Path(a.source))
    rows, errs, warns = blueprint(spec, questions, slides)
    out.with_suffix(".md").write_text(blueprint_md(spec, rows), encoding="utf-8")
    out.with_suffix(".html").write_text(blueprint_html(spec, rows, errs, warns), encoding="utf-8")
    for x in errs:
        print("ERROR   " + x)
    for x in warns + warnings:
        print("warning " + x)
    print("objectives: wrote {} and {}; {} errors, {} warnings".format(out.with_suffix(".md"), out.with_suffix(".html"),
                                                                     len(errs), len(warns) + len(warnings)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
