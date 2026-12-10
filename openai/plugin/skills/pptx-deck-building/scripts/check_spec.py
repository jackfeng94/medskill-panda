#!/usr/bin/env python3
"""Check a deck.json before building: fields each slide type needs, notes, sources, and whether
the deck has every component its talk type requires.

  python check_spec.py build/deck.json [--recipe jc-classic] [--plan plan.md] [--json]

Recipes follow the structures in deck-planning/structures.md:
  jc-classic           title page, why this paper, background, methods, results, summary of
                       results, discussion, strengths and limitations, conclusion, critique, references
  journal-club         (jc-appraisal) title, question, design diagram, a result slide, appraisal,
                       bottom line, references (agenda when the deck has more than 8 slides)
  journal-club-report  the same without the agenda
  conference           title, design diagram, a result slide, bottom line
  research             title, background, design, a result slide, limitations, conclusion
  evidence-synthesis   title, question, selection flow, a result slide, conclusion, references
  basic-science        title, background, approach, a result slide, limitations, conclusion
  guideline            title, what changed, bottom line, references
  case                 title, timeline, bottom line, references
  lecture              title, agenda, bottom line, references

A component is found by slide type, by the slide's optional `role` (e.g. `"role": "why"`) or by its
optional `section` name ("Why this paper?", "Phương pháp").

Plan check: when plan.md (given with --plan, or found next to the talk folder's build/) groups its
slides under `## Section N · Name · k slides` headings, every section must have that many slides
in deck.json (slides carry `"section": N` or the section name), and every source figure or table
the plan names (F1, T2… from figures/source/inventory.json) must appear on a slide as
`"from_source": "F1"`. The inventory itself, when found, is advisory: a deck that uses none of the
source's figures or tables is reported.

Exit code 1 when a required component or field is missing, or a slide has no speaker notes.
Credit lines are advisory: a credit longer than 90 characters, or one that describes the figure
instead of naming where it comes from, is reported without failing the check.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REQUIRED = {
    "title": ["title"], "closing": ["title"], "bullets": ["title", "bullets"],
    "figure": ["title", "image", "alt"], "figure-text": ["title", "image", "alt", "bullets"],
    "big-number": ["title", "numbers"], "table": ["title", "columns", "rows"],
    "diagram": ["title", "nodes"], "chart": ["title", "chart", "categories", "series"],
    "references": ["title", "items"], "agenda": ["title", "items"], "section": ["title"],
    "key-message": ["message"], "two-column": ["title", "left", "right"],
    "comparison": ["title", "left", "right"], "pico": ["title", "rows"],
}
DATA = {"figure", "figure-text", "big-number", "table", "chart"}
RESULT = {"figure", "figure-text", "chart", "big-number", "table"}
CREDIT_CHARS = 90
# A credit names the source; describing the picture is the title's job.
CREDIT_DESCRIBES = re.compile(
    r"\b(?:shows|showing|illustrates|demonstrates|depicts|highlights)\b|"
    r"(?:cho\s+thấy|thể\s+hiện|minh\s+h[oọ]a\s+cho|mô\s+tả)", re.I)
# component -> (slide types, roles, section-name pattern, what to add when missing)
COMPONENTS = {
    "title": ({"title"}, {"title"}, r"title page|trang (?:bìa|tiêu đề)",
              "a `title` slide: paper, journal, presenter, date"),
    "why": (set(), {"why"}, r"why this|lý do|vì sao", "a slide on why this paper was chosen (`role`: why)"),
    "background": (set(), {"background", "question"}, r"background|introduction|bối cảnh|đặt vấn đề|tổng quan",
                   "a background slide: what was known, the gap, the aims (`role`: background)"),
    "question": ({"pico"}, {"question"}, r"question|câu hỏi",
                 "a `pico` slide: the question in the framework that fits the design (PICO, PECO, PIRD…)"),
    "design": ({"diagram"}, {"design", "methods", "flow", "timeline"}, r"method|design|phương pháp|thiết kế",
               "a `diagram` slide: the study schema, flow or timeline"),
    "result": (RESULT, {"results"}, r"^results?$|^kết quả$",
               "a result slide (`figure-text`, `chart`, `big-number`, `table`): the main result"),
    "results-summary": (set(), {"results-summary"}, r"summary of results|tóm tắt kết quả",
                        "a summary-of-results slide (`big-number` or `table`, `role`: results-summary)"),
    "discussion": (set(), {"discussion"}, r"discussion|bàn luận",
                   "a discussion slide (`role`: discussion)"),
    "appraisal": ({"two-column", "comparison"}, {"appraisal", "limitations"},
                  r"strength|limitation|điểm mạnh|hạn chế", "a `two-column` slide: strengths and limitations"),
    "critique": (set(), {"critique"}, r"critique|nhận xét|phê bình|đánh giá của",
                 "a critique slide: the presenter's own view (`role`: critique)"),
    "change": ({"comparison", "two-column", "table"}, {"change"}, r"what changed|thay đổi",
               "a slide per major change: old vs new, class and level"),
    "bottom-line": ({"key-message"}, {"conclusion", "bottom-line"}, r"conclusion|take-home|kết luận",
                    "a `key-message` slide: the one sentence to remember"),
    "references": ({"references"}, {"references"}, r"references|tài liệu tham khảo", "a `references` slide"),
    "agenda": ({"agenda"}, {"agenda"}, r"agenda|outline|nội dung chính", "an `agenda` slide after the title"),
}
RECIPES = {
    "jc-classic": ["title", "why", "background", "design", "result", "results-summary", "discussion",
                   "appraisal", "bottom-line", "critique", "references"],
    "journal-club": ["title", "question", "design", "result", "appraisal", "bottom-line", "references", "agenda?"],
    "journal-club-report": ["title", "question", "design", "result", "appraisal", "bottom-line", "references"],
    "conference": ["title", "design", "result", "bottom-line"],
    "research": ["title", "background", "design", "result", "appraisal", "bottom-line"],
    "evidence-synthesis": ["title", "question", "design", "result", "bottom-line", "references"],
    "basic-science": ["title", "background", "design", "result", "appraisal", "bottom-line"],
    "guideline": ["title", "change", "bottom-line", "references"],
    "case": ["title", "design", "bottom-line", "references"],
    "lecture": ["title", "agenda", "bottom-line", "references"],
}
SECTION_HEAD = re.compile(r"^#{2,3}\s*(?:Section|Phần|Mục)\s*(\d{1,2})\s*[·:.\-–]\s*(.+?)\s*[·|\-–]\s*(\d{1,2})\s*slides?\b",
                          re.I | re.M)
PLAN_ROW = re.compile(r"^\|\s*\d{1,3}\s*\|(.*)$")
SOURCE_ID = re.compile(r"\b([FT]S?\d{1,2})\b")


def _norm(text) -> str:
    return re.sub(r"[^0-9a-zà-ỹđ]+", " ", str(text or "").lower()).strip()


def _has(comp: str, slides: list) -> bool:
    kinds, roles, pattern, _ = COMPONENTS[comp]
    rx = re.compile(pattern, re.I)
    for s in slides:
        if s.get("type") in kinds or str(s.get("role", "")).lower() in roles:
            return True
        sec = s.get("section")
        if isinstance(sec, str) and rx.search(sec.strip()):
            return True
    return False


def parse_plan(text: str) -> list[dict]:
    """Sections of a plan.md written as `## Section N · Name · k slides`, each with its table rows."""
    heads = list(SECTION_HEAD.finditer(text))
    out = []
    for i, m in enumerate(heads):
        body = text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        rows = [r.group(1) for r in map(PLAN_ROW.match, body.splitlines()) if r]
        out.append({"n": int(m.group(1)), "name": m.group(2).strip(), "slides": int(m.group(3)),
                    "rows": len(rows), "sources": sorted({x for r in rows for x in SOURCE_ID.findall(r)})})
    return out


def check_plan(spec: dict, sections: list[dict]) -> list[dict]:
    found = []
    slides = spec.get("slides", [])
    if not sections:
        return found
    if not any("section" in s for s in slides):
        return [{"kind": "plan-sections", "slide": 0, "serious": True,
                 "message": "plan.md is split into sections but no slide says which one it belongs to; "
                            "add `\"section\": N` to every slide"}]
    by_n = {sec["n"]: sec for sec in sections}
    by_name = {_norm(sec["name"]): sec for sec in sections}
    counts = {sec["n"]: 0 for sec in sections}
    for i, s in enumerate(slides, 1):
        if "section" not in s:
            continue
        v = s["section"]
        sec = by_n.get(v) if isinstance(v, int) else by_n.get(int(v)) if str(v).isdigit() else by_name.get(_norm(v))
        if not sec:
            found.append({"kind": "plan-sections", "slide": i, "serious": True,
                          "message": f"section {v!r} is not in plan.md"})
            continue
        counts[sec["n"]] += 1
    for sec in sections:
        want = sec["rows"] or sec["slides"]
        if counts[sec["n"]] != want:
            found.append({"kind": "plan-sections", "slide": 0, "serious": True,
                          "message": f"section {sec['n']} ({sec['name']}): plan.md has {want} slide(s), "
                                     f"deck.json has {counts[sec['n']]}"})
    used = {str(s.get("from_source", "")).upper() for s in slides}
    for sec in sections:
        for ident in sec["sources"]:
            if ident not in used:
                found.append({"kind": "plan-source", "slide": 0, "serious": True,
                              "message": f"plan.md puts source {ident} in section {sec['n']}, but no slide has "
                                         f"`\"from_source\": \"{ident}\"`"})
    return found


def check_inventory(spec: dict, inventory: dict) -> list[dict]:
    items = inventory.get("items", []) if isinstance(inventory, dict) else []
    if not items or any(s.get("from_source") for s in spec.get("slides", [])):
        return []
    figs = sum(i.get("kind") == "figure" for i in items)
    return [{"kind": "source-unused", "slide": 0, "serious": False,
             "message": f"the source has {figs} figure(s) and {len(items) - figs} table(s) "
                        "(figures/source/inventory.md) and no slide uses one; show the paper's own "
                        "results where they carry the message"}]


def check(spec: dict, recipe: str | None) -> list[dict]:
    found = []

    def add(kind, slide, msg, serious=True):
        found.append({"kind": kind, "slide": slide, "message": msg, "serious": serious})

    slides = spec.get("slides", [])
    deck_cite = spec.get("cite")
    for i, s in enumerate(slides, 1):
        t = s.get("type", "")
        if t not in REQUIRED:
            add("unknown-type", i, f"type {t!r} is not one of {sorted(REQUIRED)}")
            continue
        for f in REQUIRED[t]:
            if not s.get(f):
                add("missing-field", i, f"{t} needs `{f}`")
        if not s.get("notes"):
            add("no-notes", i, "no speaker notes")
        if t in DATA and not (s.get("cite") or deck_cite or s.get("credit")):
            add("no-source", i, f"{t} slide shows data but has no `cite` or `credit`")
        credit = s.get("credit") or ""
        if len(credit) > CREDIT_CHARS:
            add("long-credit", i, f"credit is {len(credit)} characters; keep it to author, journal, year and "
                "panel (e.g. `Source: Long GV et al. NEJM 2026, Fig. 1A`)", serious=False)
        if CREDIT_DESCRIBES.search(credit):
            add("credit-describes", i, "the credit describes the figure; name its source and move the "
                "message to the title", serious=False)
    if recipe:
        for comp in RECIPES[recipe]:
            optional = comp.endswith("?")
            comp = comp.rstrip("?")
            if optional and len(slides) <= 8:
                continue
            if not _has(comp, slides):
                add("missing-component", 0, f"{recipe}: no {comp} slide; add {COMPONENTS[comp][3]}")
    return found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--recipe", choices=sorted(RECIPES))
    ap.add_argument("--plan", help="plan.md (default: ../plan.md next to build/, when it exists)")
    ap.add_argument("--inventory", help="figures/source/inventory.json (default: found next to build/)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    spec_path = Path(a.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    found = check(spec, a.recipe)
    talk = spec_path.resolve().parent.parent
    plan = Path(a.plan) if a.plan else talk / "plan.md"
    if plan.is_file():
        found += check_plan(spec, parse_plan(plan.read_text(encoding="utf-8", errors="replace")))
    inv = Path(a.inventory) if a.inventory else talk / "figures" / "source" / "inventory.json"
    if inv.is_file():
        try:
            found += check_inventory(spec, json.loads(inv.read_text(encoding="utf-8")))
        except ValueError:
            pass
    if a.json:
        print(json.dumps({"slides": len(spec.get("slides", [])), "findings": found}, ensure_ascii=False, indent=2))
    else:
        print(f"# check_spec: {Path(a.spec).name}, {len(spec.get('slides', []))} slides, {len(found)} finding(s)"
              + (f", recipe {a.recipe}" if a.recipe else ""))
        for f in found:
            print(f"- {'slide ' + str(f['slide']) if f['slide'] else 'deck'}: {f['kind']}: {f['message']}")
    return 1 if any(f["serious"] for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())
