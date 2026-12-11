#!/usr/bin/env python3
"""Check a conference abstract against the call's rules before it is submitted.

  python abstract.py measure abstract.md [--json]
  python abstract.py check   abstract.md --rules rules.json [--call call.txt] [--values values.json] [--json]
  python abstract.py compare abstract_vi.md abstract_en.md

abstract.md (plain text or Markdown; .docx is read too):
  # Title of the abstract
  Authors: A. Nguyen, B. Tran
  Affiliations: ...
  Background: ...
  Methods: ...
  Results: ...
  Conclusions: ...
  Keywords: ...

  Lines before the first section heading other than the title, "Authors:", "Affiliations:" and
  "Keywords:" are front matter and are never counted as the body. Headings may be run-in
  ("Methods: ...") or on their own line ("## Methods").

rules.json (from the call for abstracts; every limit quotes the call when --call is given):
  {"conference": "...", "language": "en",
   "limits": {"words": 300, "count": "body|body+title|all", "characters": null,
              "characters_spaces": true, "title_words": 20, "title_characters": null,
              "keywords_max": 5, "authors_max": null},
   "headings": ["Background", "Methods", "Results", "Conclusions"],
   "no_references": true, "no_abbreviations_in_title": true,
   "allowed_numbers": ["12", "18"],   (design numbers that are not results: follow-up months, ages)
   "quotes": {"words": "Abstracts must not exceed 300 words", "headings": "..."}}

measure  Words (body, title, all), characters with and without spaces, the sections found and
         the words in each, abbreviations, numbers, placeholders.
check    Errors: over a limit, a required heading missing or out of order, an empty Results
         without numbers, citations or reference lists where none are allowed, an abbreviation
         in the title, an abbreviation used before it is defined, placeholders, a number not in
         values.json, a rule quote not found in the call text. Warnings: claims a single study
         cannot make ("proves", "chứng minh"), "p = 0.000", a conclusion with no number in the
         results to back it. Exit 1 on any error.
compare  The same abstract in two languages: every number in one must be in the other
         (3,5 and 3.5 are the same number). Exit 1 when one is missing.

Python 3.8+, standard library (.docx is read with zipfile).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "deck-makeover" / "scripts"))
sys.path.insert(0, str(SKILLS / "submission-readiness" / "scripts"))
from makeover import numbers, variants  # noqa: E402
from submission_check import norm, read_text  # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
FRONT = re.compile(r"(?i)^\s*(authors?|tác giả|affiliations?|đơn vị|nơi công tác|correspondence|liên hệ|email)\s*:")
KEYWORDS = re.compile(r"(?i)^\s*(keywords?|key words|từ khóa|từ khoá)\s*:\s*(.*)$")
SECTION_NAMES = (r"background|introduction|objectives?|aims?|purpose|methods?|materials and methods|design|setting|"
                 r"participants|interventions?|main outcome measures?|results?|findings|conclusions?|conclusion and relevance|"
                 r"discussion|case presentation|case report|trial registration|"
                 r"đặt vấn đề|mục tiêu|đối tượng và phương pháp|phương pháp|kết quả|kết luận|bàn luận|ca lâm sàng|giới thiệu")
HEAD_LINE = re.compile(r"(?i)^\s*#{1,4}\s*(%s)\s*:?\s*$" % SECTION_NAMES)
RUN_IN = re.compile(r"(?i)^\s*(?:\*\*)?(%s)(?:\*\*)?\s*:\s*(?:\*\*)?\s*(.*)$" % SECTION_NAMES)
TITLE = re.compile(r"^\s*#\s+(.+?)\s*$")
CITATION = re.compile(r"(?m)\[\d+(?:[-–,]\s*\d+)*\]|\((?:[A-Z][\w-]+(?: et al\.?)?,? (?:19|20)\d\d)\)|^\s*(?:references|tài liệu tham khảo)\s*:?\s*$", re.I)
PLACEHOLDER = re.compile(r"\bTODO\b|\bTBD\b|\[\s*MISSING\b[^\]]*\]|\bXX+\b|\?\?|\[\s*\.\.\.\s*\]|lorem ipsum", re.I)
OVERCLAIM = re.compile(r"\b(prove[sd]?|proof|definitive(?:ly)?|for the first time|chứng minh|khẳng định chắc chắn|lần đầu tiên)\b", re.I)
NOT_DATA = re.compile(r"[A-Za-zÀ-ỹ]+-\d+\b|\b\d+-(?:items?|points?|days?|weeks?|months?|years?)\b|\b95\s?%(?=\s*(?:CI|KTC|confidence|khoảng))|\b(?:CI|KTC)\s*95\s?%", re.I)
P_ZERO = re.compile(r"\bp\s*[=<]\s*0[.,]000\b", re.I)
ABBREV = re.compile(r"(?<![\w-])([A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)*s?)(?![\w-])")
DEFINED = re.compile(r"\(([A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)*s?)\)")
# Abbreviations nobody defines in a medical abstract.
COMMON = {"CI", "OR", "RR", "HR", "SD", "IQR", "USA", "UK", "WHO", "HIV", "DNA", "RNA", "CT", "MRI", "ICU", "BMI", "AIDS",
          "COVID-19", "SARS-COV-2", "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII", "KTC", "TP", "HCM", "VN",
          "ID", "PCR", "ECG", "ENT", "TMH", "TODO", "TBD", "MISSING", "XX", "XXX"}


def words(text: str) -> int:
    return len(re.findall(r"\w+(?:[-'’.,]\w+)*", text or ""))


def chars(text: str, spaces: bool = True) -> int:
    t = re.sub(r"\s+", " ", text or "").strip()
    return len(t) if spaces else len(t.replace(" ", ""))


def read(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        lines = []
        for p in root.iter(W + "p"):
            text = "".join(t.text or "" for t in p.iter(W + "t")).strip()
            style = p.find(W + "pPr/" + W + "pStyle")
            sval = (style.get(W + "val") if style is not None else "") or ""
            if text:
                lines.append(("# " if re.match(r"(?i)title|heading1|tieude", sval) and not lines else "") + text)
        return "\n".join(lines)
    return path.read_text(encoding="utf-8", errors="replace")


def parse(text: str) -> dict:
    text = unicodedata.normalize("NFC", text)
    title, front, keywords, sections = "", [], [], []
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = TITLE.match(line)
        if m and not title and not sections and not HEAD_LINE.match(line):
            title = m.group(1).strip()
            continue
        k = KEYWORDS.match(line)
        if k:
            keywords = [x.strip(" .") for x in re.split(r"[;,·|]", k.group(2)) if x.strip(" .")]
            current = None
            continue
        if FRONT.match(line) and not sections:
            front.append(line)
            continue
        h = HEAD_LINE.match(line)
        if h:
            current = {"heading": h.group(1).strip(), "text": ""}
            sections.append(current)
            continue
        r = RUN_IN.match(line)
        if r:
            current = {"heading": r.group(1).strip(), "text": r.group(2).strip()}
            sections.append(current)
            continue
        if current is None:
            if not title and not sections:
                title = line.lstrip("# ").strip()
            elif not sections:
                front.append(line)
            else:
                sections[-1]["text"] += " " + line
            continue
        current["text"] = (current["text"] + " " + line).strip()
    return {"title": title, "front": front, "keywords": keywords, "sections": sections}


def body_text(doc: dict) -> str:
    return " ".join(s["text"] for s in doc["sections"])


def abbreviations(doc: dict) -> dict:
    """First use and first definition of each abbreviation in the body."""
    text = body_text(doc)
    out = {}
    for m in ABBREV.finditer(text):
        a = m.group(1)
        if a in COMMON or a.rstrip("s") in COMMON or re.fullmatch(r"[IVX]+", a):
            continue
        out.setdefault(a, {"first_use": m.start(), "defined_at": None})
    for m in DEFINED.finditer(text):
        a = m.group(1)
        if a in out and out[a]["defined_at"] is None:
            out[a]["defined_at"] = m.start()
    return out


def measure(doc: dict, spaces: bool = True) -> dict:
    body = body_text(doc)
    abbr = abbreviations(doc)
    results = " ".join(s["text"] for s in doc["sections"] if re.match(r"(?i)results?|findings|kết quả", s["heading"]))
    return {
        "title": {"text": doc["title"], "words": words(doc["title"]), "characters": chars(doc["title"], spaces)},
        "words": {"body": words(body), "body+title": words(body) + words(doc["title"]),
                  "all": words(body) + words(doc["title"]) + sum(words(x) for x in doc["front"]) + sum(words(k) for k in doc["keywords"])},
        "characters": {"body": chars(body, spaces), "body+title": chars(body, spaces) + chars(doc["title"], spaces)},
        "sections": [{"heading": s["heading"], "words": words(s["text"])} for s in doc["sections"]],
        "keywords": doc["keywords"],
        "authors": _authors(doc["front"]),
        "abbreviations": {a: ("defined" if v["defined_at"] is not None and v["defined_at"] <= v["first_use"] + len(a) + 2
                              else "used before definition" if v["defined_at"] is not None else "not defined")
                          for a, v in abbr.items()},
        "numbers": numbers(body),
        "results_numbers": len(numbers(results)),
        "placeholders": [m.group(0) for m in PLACEHOLDER.finditer(doc["title"] + " " + body)],
    }


def _authors(front: list) -> int:
    for line in front:
        if re.match(r"(?i)\s*(authors?|tác giả)\s*:", line):
            names = re.split(r",|;|\band\b|\bvà\b", line.split(":", 1)[1])
            return len([n for n in names if n.strip()])
    return 0


def _canon(h: str) -> str:
    h = h.lower()
    for key, rx in (("background", r"background|introduction|đặt vấn đề|giới thiệu"), ("objective", r"objectives?|aims?|purpose|mục tiêu"),
                    ("methods", r"methods?|materials and methods|design|đối tượng và phương pháp|phương pháp"),
                    ("results", r"results?|findings|kết quả"), ("conclusions", r"conclusions?|kết luận"),
                    ("discussion", r"discussion|bàn luận"), ("case", r"case presentation|case report|ca lâm sàng")):
        if re.fullmatch(rx, h):
            return key
    return h


def flatten(values) -> list:
    out = []
    if isinstance(values, dict):
        for v in values.values():
            out += flatten(v)
    elif isinstance(values, list):
        for v in values:
            out += flatten(v)
    elif isinstance(values, (int, float)) and not isinstance(values, bool):
        out.append(values)
    elif isinstance(values, str):
        out += numbers(values)
    return out


def value_forms(values) -> set:
    forms = set()
    for v in flatten(values):
        if isinstance(v, str):
            forms |= variants(v.rstrip("%"))
            continue
        # Signs are not part of a number in the text; proportions may be written as percentages.
        for x in {abs(v), abs(v) * 100} if abs(v) < 1 else {abs(v)}:
            for nd in (0, 1, 2, 3):
                forms |= variants("{:.{}f}".format(x, nd))
            if float(x).is_integer():
                forms.add(str(int(x)))
    return forms


def check(doc: dict, rules: dict, call: str | None = None, values=None) -> tuple[list, list, dict]:
    lim = rules.get("limits") or {}
    m = measure(doc, lim.get("characters_spaces", True))
    errors, warnings = [], []
    count = lim.get("count", "body")
    if lim.get("words") and m["words"].get(count, m["words"]["body"]) > lim["words"]:
        over = m["words"][count] - lim["words"]
        errors.append("words: {} ({}), limit {}: cut {} words".format(m["words"][count], count, lim["words"], over))
    if lim.get("characters"):
        key = "body+title" if count != "body" else "body"
        if m["characters"][key] > lim["characters"]:
            errors.append("characters: {} ({}, {} spaces), limit {}".format(
                m["characters"][key], key, "with" if lim.get("characters_spaces", True) else "without", lim["characters"]))
    if lim.get("title_words") and m["title"]["words"] > lim["title_words"]:
        errors.append("title: {} words, limit {}".format(m["title"]["words"], lim["title_words"]))
    if lim.get("title_characters") and m["title"]["characters"] > lim["title_characters"]:
        errors.append("title: {} characters, limit {}".format(m["title"]["characters"], lim["title_characters"]))
    if lim.get("keywords_max") and len(m["keywords"]) > lim["keywords_max"]:
        errors.append("keywords: {}, limit {}".format(len(m["keywords"]), lim["keywords_max"]))
    if lim.get("authors_max") and m["authors"] > lim["authors_max"]:
        errors.append("authors: {}, limit {}".format(m["authors"], lim["authors_max"]))
    if not doc["title"]:
        errors.append("title: none found (first line, or a line starting with '# ')")

    wanted = [_canon(h) for h in rules.get("headings", [])]
    have = [_canon(s["heading"]) for s in doc["sections"]]
    missing = [h for h, c in zip(rules.get("headings", []), wanted) if c not in have]
    for h in missing:
        errors.append("heading '{}' missing".format(h))
    present = [h for h in have if h in wanted]
    if not missing and present != [w for w in wanted if w in present]:
        errors.append("headings out of order: {} (expected {})".format(", ".join(present), ", ".join(wanted)))
    for s in doc["sections"]:
        if not s["text"].strip():
            errors.append("section '{}' is empty".format(s["heading"]))
    if any(_canon(s["heading"]) == "results" for s in doc["sections"]) and m["results_numbers"] == 0:
        errors.append("Results has no numbers: give the main result with its size and precision")

    body = body_text(doc)
    if rules.get("no_references", True) and CITATION.search(body):
        errors.append("citation or reference list in the abstract ('{}'); the call allows none".format(CITATION.search(body).group(0)))
    if rules.get("no_abbreviations_in_title", True):
        t_abbr = [a for a in ABBREV.findall(doc["title"]) if a not in COMMON and not re.fullmatch(r"[IVX]+", a)]
        if t_abbr:
            errors.append("abbreviation in the title: {}".format(", ".join(sorted(set(t_abbr)))))
    for a, state in m["abbreviations"].items():
        if state == "used before definition":
            errors.append("{} is used before it is defined; define it at first use".format(a))
        elif state == "not defined":
            warnings.append("{} is never defined; write it out at first use unless every reader knows it".format(a))
    for p in m["placeholders"]:
        errors.append("placeholder left in: '{}'".format(p))
    if values is not None:
        forms = value_forms(values)
        for x in rules.get("allowed_numbers", []):
            forms |= variants(str(x))
        # Names with numbers (SNOT-22, COVID-19), the confidence level and years are not results.
        plain = NOT_DATA.sub(" ", body)
        for n in numbers(plain):
            core = n.rstrip("%")
            if re.fullmatch(r"(?:19|20)\d\d", core):
                continue
            if not (variants(core) & forms):
                errors.append("{} is not in values.json; numbers come from the analysis".format(n))
    if call is not None:
        cn = norm(call)
        for key, quote in (rules.get("quotes") or {}).items():
            if norm(quote) not in cn:
                errors.append("rules.quotes.{}: not found word for word in the call: '{}'".format(key, quote[:80]))
        for key in ("words", "characters", "title_words", "title_characters", "keywords_max", "authors_max"):
            if lim.get(key) and key not in (rules.get("quotes") or {}):
                warnings.append("limits.{}: no quote from the call to back it".format(key))
    for mo in OVERCLAIM.finditer(body):
        warnings.append("'{}': a single study rarely proves anything; say what it showed".format(mo.group(0)))
    if P_ZERO.search(body):
        warnings.append("'{}': write p < 0.001".format(P_ZERO.search(body).group(0)))
    return errors, warnings, m


def compare(a: dict, b: dict) -> list:
    """Numbers in one version missing from the other."""
    def bag(doc):
        return [n.rstrip("%") for n in numbers(doc["title"] + " " + body_text(doc))]
    na, nb = bag(a), bag(b)
    fa = set().union(*[variants(x) for x in na]) if na else set()
    fb = set().union(*[variants(x) for x in nb]) if nb else set()
    out = ["{} is in the first version only".format(x) for x in dict.fromkeys(na) if not (variants(x) & fb)]
    out += ["{} is in the second version only".format(x) for x in dict.fromkeys(nb) if not (variants(x) & fa)]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("abstract")
    m.add_argument("--json", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("abstract")
    c.add_argument("--rules", required=True)
    c.add_argument("--call")
    c.add_argument("--values")
    c.add_argument("--json", action="store_true")
    p = sub.add_parser("compare")
    p.add_argument("first")
    p.add_argument("second")
    a = ap.parse_args(argv)

    if a.cmd == "compare":
        issues = compare(parse(read(Path(a.first))), parse(read(Path(a.second))))
        for x in issues:
            print("ERROR   " + x)
        print("abstract compare: {} number(s) differ".format(len(issues)))
        return 1 if issues else 0
    doc = parse(read(Path(a.abstract)))
    if a.cmd == "measure":
        res = measure(doc)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print("title: {} words, {} characters".format(res["title"]["words"], res["title"]["characters"]))
            print("body: {} words ({} with the title, {} with everything), {} characters".format(
                res["words"]["body"], res["words"]["body+title"], res["words"]["all"], res["characters"]["body"]))
            for s in res["sections"]:
                print("  {:<28} {:>4} words".format(s["heading"], s["words"]))
            print("keywords: {}; authors: {}".format(len(res["keywords"]), res["authors"]))
        return 0
    rules = json.loads(Path(a.rules).read_text(encoding="utf-8"))
    call = read_text(a.call) if a.call else None
    values = json.loads(Path(a.values).read_text(encoding="utf-8")) if a.values else None
    errors, warnings, res = check(doc, rules, call, values)
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "measured": res}, ensure_ascii=False, indent=2))
    else:
        for x in errors:
            print("ERROR   " + x)
        for x in warnings:
            print("warning " + x)
        lim = rules.get("limits") or {}
        print("abstract: {} words ({}){}; {} errors, {} warnings".format(
            res["words"].get(lim.get("count", "body"), res["words"]["body"]), lim.get("count", "body"),
            " of {}".format(lim["words"]) if lim.get("words") else "", len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
