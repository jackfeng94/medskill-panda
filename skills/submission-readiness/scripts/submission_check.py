#!/usr/bin/env python3
"""Check a manuscript against a journal's author guidelines and write a readiness report.

Three steps, each a subcommand:

  facts   MANUSCRIPT [--json]
          Measures what a script can measure: title and abstract length, abstract headings,
          keywords, main-text words, sections, declarations, figure and table citations
          against their legends, reference count and style, placeholders, and (Word files)
          line numbers, line spacing and page numbers.

  check   CHECKS.json --guidelines FILE --manuscript FILE
          Validates the checks the agent wrote from the guidelines. Every rule must quote the
          guidelines word for word; a rule marked met or partly met needs evidence, either a
          quote found in the manuscript or a measured fact; every unmet rule needs a fix.

  report  CHECKS.json --guidelines FILE --manuscript FILE --out report.html [--lang vi|en] [--pdf]
          Runs the check, then writes a printable HTML report (summary, what to fix first,
          revision checklist, every check) and a Markdown summary next to it; --pdf also prints
          it to PDF with Chrome, Edge or Chromium when one is installed.

Evidence is a list of {"quote": "…", "where": "para 4"} (found word for word in the manuscript)
or {"fact": "abstract.words", "max": 250} (a value from facts, with an optional min, max,
present or equals that the script tests against the status).

Reads .md, .txt, .tex and .docx with the standard library; .pdf needs pypdf or PyMuPDF.
The score measures how much of the guidelines the document follows, not the chance of
acceptance. Exit code 1 when validation finds an error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MAX_BYTES = 40 * 1024 * 1024
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
STATUSES = ("met", "partial", "not_met", "cannot_verify")
PRIORITIES = ("blocker", "major", "minor")
MIN_QUOTE = 12

# --------------------------------------------------------------------------- reading


def _block(kind, text, where):
    return {"kind": kind, "text": " ".join(text.split()), "where": where}


def read_markdown(src):
    blocks, para, start, fence = [], [], 0, False

    def flush():
        if para:
            blocks.append(_block("para", " ".join(para), "line %d" % start))
            para.clear()

    for n, line in enumerate(src.splitlines(), 1):
        s = line.strip()
        if s.startswith(("```", "~~~")):
            flush()
            fence = not fence
            continue
        if fence:
            continue
        if not s:
            flush()
        elif s.startswith("#"):
            flush()
            blocks.append(_block("heading", s.lstrip("#"), "line %d" % n))
        elif s.startswith("|"):
            flush()
            blocks.append(_block("table", s.strip("|").replace("|", " "), "line %d" % n))
        else:
            if not para:
                start = n
            para.append(s)
    flush()
    return blocks


def read_tex(src):
    src = re.sub(r"(?<!\\)%[^\n]*", "", src)
    begin = src.find("\\begin{document}")
    if begin != -1:
        src = src[begin:]
    blocks = []
    for n, chunk in enumerate(re.split(r"\n\s*\n", src), 1):
        h = re.match(r"\s*\\(?:section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}", chunk)
        if h:
            blocks.append(_block("heading", h.group(1), "block %d" % n))
            chunk = chunk[h.end():]
        text = re.sub(r"\\(?:cite\w*|ref|eqref)\{[^}]*\}", "[1]", chunk)
        text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", text).replace("{", "").replace("}", "")
        if text.strip():
            blocks.append(_block("para", text, "block %d" % n))
    return blocks


def read_docx(path):
    with zipfile.ZipFile(path) as z:
        info = z.getinfo("word/document.xml")
        if info.file_size > MAX_BYTES:
            raise SystemExit("submission_check: document.xml is too large")
        root = ET.fromstring(z.read(info))
        footers = " ".join(z.read(n).decode("utf-8", "replace") for n in z.namelist()
                           if re.match(r"word/(footer|header)\d*\.xml$", n))
        styles = z.read("word/styles.xml").decode("utf-8", "replace") if "word/styles.xml" in z.namelist() else ""
    blocks, count, spacing = [], 0, []
    for p in root.iter(W + "p"):
        count += 1
        text = "".join(t.text or "" for t in p.iter(W + "t"))
        sp = p.find(W + "pPr/" + W + "spacing")
        if sp is not None and sp.get(W + "line") and sp.get(W + "lineRule", "auto") == "auto":
            spacing.append(int(sp.get(W + "line")))
        if not text.strip():
            continue
        style = p.find(W + "pPr/" + W + "pStyle")
        sval = (style.get(W + "val") if style is not None else "") or ""
        kind = "heading" if re.match(r"(?i)heading|title|u\d", sval.replace(" ", "")) else "para"
        blocks.append(_block(kind, text, "para %d" % count))
    default = re.search(r'<w:pPrDefault>.*?<w:spacing[^>]*w:line="(\d+)"', styles, re.S)
    if not spacing and default:
        spacing.append(int(default.group(1)))
    usual = max(set(spacing), key=spacing.count) if spacing else 240
    layout = {
        "line_numbers": root.find(".//" + W + "sectPr/" + W + "lnNumType") is not None,
        "line_spacing": "double" if usual >= 460 else "1.5" if usual >= 340 else "single",
        "page_numbers": bool(re.search(r"\bPAGE\b", footers)),
    }
    return blocks, layout


def read_pdf(path):
    """Text blocks of a PDF: PyMuPDF keeps the layout's blocks; pypdf gives lines, grouped at blank lines."""
    pages = []
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        with fitz.open(str(path)) as doc:
            pages = [[b[4] for b in pg.get_text("blocks") if b[6] == 0] for pg in doc]
    except ImportError:
        try:
            from pypdf import PdfReader
        except ImportError:
            raise SystemExit("submission_check: reading a PDF needs PyMuPDF or pypdf (pip install pymupdf)")
        pages = [re.split(r"\n\s*\n", pg.extract_text() or "") for pg in PdfReader(str(path)).pages]
    blocks = []
    for i, parts in enumerate(pages, 1):
        for part in parts:
            part = re.sub(r"-\n(?=[a-z])", "", part)
            lines = [l.strip() for l in part.splitlines() if l.strip()]
            if not lines:
                continue
            if len(lines) == 1 and len(lines[0]) < 60 and HEADING_WORDS.match(lines[0]) and not re.search(r"[:.]\s*\S", lines[0]):
                blocks.append(_block("heading", lines[0], "page %d" % i))
            else:
                blocks.append(_block("para", " ".join(lines), "page %d" % i))
    return blocks


def read_manuscript(path):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise SystemExit("submission_check: %s is too large" % path.name)
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return read_docx(path)
    if suffix == ".pdf":
        return read_pdf(path), None
    src = path.read_text(encoding="utf-8", errors="replace")
    return (read_tex(src) if suffix == ".tex" else read_markdown(src)), None


def read_text(path):
    path = Path(path)
    if path.suffix.lower() in (".docx", ".pdf", ".md", ".tex"):
        blocks = read_manuscript(path)[0]
        return "\n".join(b["text"] for b in blocks)
    return path.read_text(encoding="utf-8", errors="replace")


# --------------------------------------------------------------------------- facts

HEADING_WORDS = re.compile(
    r"(?i)^\s*(?:\d+[.)]?\s*)?(abstract|summary|tóm tắt|keywords?|từ khóa|từ khoá|introduction|background|đặt vấn đề|"
    r"methods?|materials and methods|patients and methods|phương pháp|đối tượng và phương pháp|results?|kết quả|"
    r"discussion|bàn luận|conclusions?|kết luận|references|tài liệu tham khảo|declarations|acknowledg|"
    r"funding|competing interests|abbreviations)")
SECTIONS = {
    "introduction": r"introduction|background|đặt vấn đề|tổng quan",
    "methods": r"methods?|materials and methods|patients and methods|phương pháp|đối tượng và phương pháp",
    "results": r"results?|kết quả",
    "discussion": r"discussion|bàn luận",
    "conclusions": r"conclusions?|kết luận",
}
DECLARATIONS = {
    "ethics": r"ethics approval|ethical approval|ethics committee|institutional review board|\bIRB\b|hội đồng đạo đức|chấp thuận của hội đồng",
    "consent_participate": r"consent to participate|informed consent|đồng ý tham gia|chấp thuận tham gia",
    "consent_publication": r"consent for publication|đồng ý (?:cho phép )?công bố",
    "competing_interests": r"competing interests?|conflicts? of interest|declaration of interest|xung đột lợi ích",
    "funding": r"\bfunding\b|financial support|kinh phí|tài trợ",
    "author_contributions": r"authors?'? contributions?|author contributions?|credit authorship|đóng góp của (?:các )?tác giả",
    "data_availability": r"availability of data|data availability|data sharing|chia sẻ dữ liệu|dữ liệu sẵn có",
    "acknowledgements": r"acknowledg(?:e)?ments?|lời cảm ơn",
    "abbreviations": r"\babbreviations\b|chữ viết tắt",
    "ai_use": r"(?:generative )?(?:ai|artificial intelligence)[- ]assisted|use of (?:generative )?ai|large language model|trí tuệ nhân tạo",
    "trial_registration": r"trial registration|clinicaltrials\.gov|\bNCT\d{8}\b|isrctn|đăng ký thử nghiệm",
}
ABSTRACT_HEADS = r"background|objectives?|aims?|methods?|results?|conclusions?|đặt vấn đề|mục tiêu|phương pháp|kết quả|kết luận"
PLACEHOLDER = re.compile(r"\bTODO\b|\bTBD\b|\[\s*MISSING\b[^\]]*\]|lorem ipsum|\bXX(?:[.,]X+)?\s?%|\[\?\]|(?<![\w?])\?\?(?![\w?])", re.I)
FIG_CITE = re.compile(r"\b(?:fig(?:ure)?s?\.?|hình)\s*(\d+)(?:\s*(?:[-–]|and|và|,)\s*(\d+))?", re.I)
TAB_CITE = re.compile(r"\b(?:tables?|bảng)\s*(\d+)(?:\s*(?:[-–]|and|và|,)\s*(\d+))?", re.I)
FIG_LEGEND = re.compile(r"^(?:fig(?:ure)?\.?|hình)\s*(\d+)\s*[.:|–-]", re.I)
TAB_LEGEND = re.compile(r"^(?:table|bảng)\s*(\d+)\s*[.:|–-]", re.I)


def _words(text):
    return len(re.findall(r"\w+(?:[-'’]\w+)*", text))


def _cited(regex, texts):
    """Numbers cited, in the order each is first cited."""
    out = []
    for t in texts:
        for m in regex.finditer(t):
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else a
            if 0 < a <= b <= a + 30:
                out += [n for n in range(a, b + 1) if n not in out]
    return out


def facts(path):
    blocks, layout = read_manuscript(path)
    heading = lambda b, rx: b["kind"] == "heading" and re.match(r"(?i)\s*(?:\d+[.)]?\s*)?(?:%s)\b" % rx, b["text"])
    runin = lambda b, rx: re.match(r"(?i)\s*(?:%s)\s*[:.]" % rx, b["text"])
    out = {"file": Path(path).name, "format": Path(path).suffix.lower().lstrip(".")}

    # Abstract: a heading "Abstract"/"Tóm tắt" and what follows up to the next main heading, or a run-in label.
    abstract, start = [], None
    for i, b in enumerate(blocks):
        if heading(b, r"abstract|summary|tóm tắt") or runin(b, r"abstract|tóm tắt"):
            start = i
            if b["kind"] != "heading":
                abstract.append(re.sub(r"(?i)^\s*(?:abstract|tóm tắt)\s*[:.]\s*", "", b["text"]))
            for c in blocks[i + 1:]:
                if (c["kind"] == "heading" and not re.match(r"(?i)\s*(?:%s)\b" % ABSTRACT_HEADS, c["text"])) \
                        or runin(c, r"keywords?|key words|từ khóa|từ khoá"):
                    break
                if c["kind"] == "heading":
                    abstract.append(c["text"] + ":")
                else:
                    abstract.append(c["text"])
            break
    abs_text = " ".join(abstract)
    heads = sorted({m.group(1).lower() for m in re.finditer(r"(?i)\b(%s)\s*:" % ABSTRACT_HEADS, abs_text)})
    # Title: a Title/heading style before the abstract, else the longest short line there that is not a label.
    front = blocks[:start] if start is not None else blocks[:8]
    title = next((b for b in front if b["kind"] == "heading" and not HEADING_WORDS.match(b["text"])), None)
    if title is None:
        cands = [b for b in front if 3 <= _words(b["text"]) <= 50 and not re.match(r"^[\w ]{1,30}:", b["text"])]
        title = max(cands, key=lambda b: _words(b["text"]), default=None)
    out["title"] = {"text": title["text"][:300], "words": _words(title["text"]), "characters": len(title["text"]),
                    "where": title["where"]} if title else None
    out["abstract"] = {"found": start is not None, "words": _words(re.sub(r"(?i)\b(?:%s)\s*:" % ABSTRACT_HEADS, " ", abs_text)),
                       "headings": heads, "where": blocks[start]["where"] if start is not None else None}

    kw = next((b for b in blocks if runin(b, r"keywords?|key words|từ khóa|từ khoá")), None)
    if kw is None:
        i = next((i for i, b in enumerate(blocks) if heading(b, r"keywords?|key words|từ khóa|từ khoá")), None)
        kw = blocks[i + 1] if i is not None and i + 1 < len(blocks) else None
    items = []
    if kw:
        body = re.sub(r"(?i)^\s*(?:keywords?|key words|từ khóa|từ khoá)\s*[:.]?\s*", "", kw["text"])
        items = [x.strip(" .") for x in re.split(r"[;,·|]", body) if x.strip(" .")]
    out["keywords"] = {"found": bool(kw), "count": len(items), "items": items[:20], "where": kw["where"] if kw else None}

    # Sections are looked for after the abstract and keywords, as headings or run-in labels ("Conclusion: …").
    after = blocks.index(kw) + 1 if kw in blocks else (start + 1 if start is not None else 0)
    rest = blocks[after:]
    out["sections"] = {k: next((b["where"] for b in rest if heading(b, rx)), None)
                          or next((b["where"] for b in rest if runin(b, rx)), None) for k, rx in SECTIONS.items()}
    out["declarations"] = {k: next((b["where"] for b in blocks if (b["kind"] == "heading" or runin(b, rx) or re.search(rx, b["text"][:120], re.I))
                                    and re.search(rx, b["text"], re.I)), None)
                           for k, rx in DECLARATIONS.items()}

    ref_i = next((i for i, b in enumerate(blocks) if heading(b, r"references|bibliography|tài liệu tham khảo")), None)
    body = blocks[:ref_i] if ref_i is not None else blocks
    refs = blocks[ref_i + 1:] if ref_i is not None else []
    refs = [b for b in refs if b["kind"] != "heading" or not HEADING_WORDS.match(b["text"])]
    texts = [b["text"] for b in body]
    numeric = sum(len(re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", t)) for t in texts)
    author_year = sum(len(re.findall(r"\([A-Z][\w-]+(?: et al\.?| and [A-Z][\w-]+)?,? (?:19|20)\d\d[a-z]?\)", t)) for t in texts)
    out["references"] = {"found": ref_i is not None, "count": len(refs),
                         "style": "numeric" if numeric > author_year else "author-year" if author_year else "unknown",
                         "where": blocks[ref_i]["where"] if ref_i is not None else None}

    legends_f = [int(FIG_LEGEND.match(b["text"]).group(1)) for b in blocks if FIG_LEGEND.match(b["text"])]
    legends_t = [int(TAB_LEGEND.match(b["text"]).group(1)) for b in blocks if TAB_LEGEND.match(b["text"])]
    body_text = [b["text"] for b in body if not FIG_LEGEND.match(b["text"]) and not TAB_LEGEND.match(b["text"])]
    for key, cited, legends in (("figures", _cited(FIG_CITE, body_text), legends_f), ("tables", _cited(TAB_CITE, body_text), legends_t)):
        out[key] = {"cited": sorted(cited), "first_cited_order": cited, "legends": sorted(set(legends)),
                    "cited_without_legend": sorted(n for n in cited if n not in legends),
                    "legend_not_cited": sorted(n for n in set(legends) if n not in cited),
                    "out_of_order": cited != list(range(1, len(cited) + 1))}

    main = []
    started = False
    for b in body:
        if heading(b, SECTIONS["introduction"]):
            started = True
        if started and b["kind"] != "table" and not FIG_LEGEND.match(b["text"]) and not TAB_LEGEND.match(b["text"]):
            main.append(b["text"])
    out["words"] = {"total": sum(_words(b["text"]) for b in blocks), "main_text": sum(_words(t) for t in main),
                    "note": "main text runs from the Introduction to the References, without tables and legends"}
    out["placeholders"] = [{"text": m.group(0), "where": b["where"]} for b in blocks for m in PLACEHOLDER.finditer(b["text"])][:30]
    if layout:
        out["layout"] = layout
    return out


# --------------------------------------------------------------------------- checks


def norm(text):
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\u00ad", "").replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = re.sub(r"[‘’‚′`]", "'", text)
    text = re.sub(r"[“”„″]", '"', text)
    text = re.sub(r"[‐‑‒–—−]", "-", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def fact_value(data, key):
    cur = data
    for part in key.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise KeyError(key)
    return cur


def limits(e):
    return ", ".join("%s %s" % (k, json.dumps(e[k], ensure_ascii=False)) for k in ("min", "max", "present", "equals") if k in e)


def meets(value, e):
    """True or False when the evidence item states a limit (min, max, present, equals); None when it states none."""
    if not any(k in e for k in ("min", "max", "present", "equals")):
        return None
    size = value if isinstance(value, (int, float)) and not isinstance(value, bool) else \
        len(value) if isinstance(value, (list, str)) else None
    if "present" in e and bool(value) != bool(e["present"]):
        return False
    if "equals" in e and value != e["equals"]:
        return False
    if "min" in e and (size is None or size < e["min"]):
        return False
    if "max" in e and (size is None or size > e["max"]):
        return False
    return True


def validate(spec, guidelines, manuscript, measured):
    """Return (errors, warnings); each a dict with code, check id and message."""
    errors, warnings = [], []
    g, m = norm(guidelines), norm(manuscript)
    add = lambda bucket, code, cid, msg: bucket.append({"code": code, "check": cid, "message": msg})
    checks = spec.get("checks")
    if not isinstance(checks, list) or not checks:
        add(errors, "S01", "-", "checks must be a non-empty list")
        return errors, warnings
    seen = set()
    for i, c in enumerate(checks, 1):
        cid = str(c.get("id") or "#%d" % i)
        if cid in seen:
            add(errors, "S01", cid, "duplicate id")
        seen.add(cid)
        for f in ("area", "rule", "guideline_quote", "status"):
            if not str(c.get(f) or "").strip():
                add(errors, "S01", cid, "missing %s" % f)
        status, prio = c.get("status"), c.get("priority", "major")
        if status and status not in STATUSES:
            add(errors, "S01", cid, "status must be one of %s" % ", ".join(STATUSES))
        if prio not in PRIORITIES:
            add(errors, "S01", cid, "priority must be one of %s" % ", ".join(PRIORITIES))
        quote = str(c.get("guideline_quote") or "")
        if quote:
            if len(quote.strip()) < MIN_QUOTE:
                add(errors, "S02", cid, "the guideline quote is too short to identify the rule")
            elif norm(quote) not in g:
                add(errors, "S02", cid, "guideline quote not found word for word in the guidelines: %r" % quote[:80])
        evidence = c.get("evidence") or []
        if not isinstance(evidence, list):
            add(errors, "S01", cid, "evidence must be a list")
            evidence = []
        if status in ("met", "partial") and not evidence:
            add(errors, "S03", cid, "a rule marked %s needs evidence from the manuscript" % status)
        for e in evidence:
            if not isinstance(e, dict):
                add(errors, "S01", cid, "each evidence item is {\"quote\": …} or {\"fact\": …}")
            elif "quote" in e:
                q = str(e["quote"])
                if len(q.strip()) < 3 or norm(q) not in m:
                    add(errors, "S04", cid, "evidence quote not found in the manuscript: %r" % q[:80])
            elif "fact" in e:
                try:
                    value = fact_value(measured, str(e["fact"]))
                except KeyError:
                    add(errors, "S05", cid, "unknown fact %r (see the facts command)" % e["fact"])
                    continue
                ok = meets(value, e)
                if ok is False and status == "met":
                    add(errors, "S08", cid, "marked met, but %s = %s fails %s" % (e["fact"], json.dumps(value, ensure_ascii=False), limits(e)))
                elif ok is True and status == "not_met":
                    add(warnings, "S08", cid, "marked not met, but %s = %s passes %s" % (e["fact"], json.dumps(value, ensure_ascii=False), limits(e)))
            else:
                add(errors, "S01", cid, "each evidence item is {\"quote\": …} or {\"fact\": …}")
        if status in ("partial", "not_met") and not str(c.get("fix") or "").strip():
            add(errors, "S06", cid, "an unmet rule needs a fix")
        if status in ("partial", "not_met", "cannot_verify") and not str(c.get("finding") or "").strip():
            add(errors if status == "cannot_verify" else warnings, "S07", cid,
                "say why it cannot be verified" if status == "cannot_verify" else "describe what is wrong")
    return errors, warnings


def tally(checks):
    n = {s: sum(1 for c in checks if c.get("status") == s) for s in STATUSES}
    n["total"] = len(checks)
    verifiable = n["total"] - n["cannot_verify"]
    n["score"] = round(100.0 * (n["met"] + 0.5 * n["partial"]) / verifiable, 1) if verifiable else None
    return n


def ranked(checks):
    order = {"blocker": 0, "major": 1, "minor": 2}
    todo = [c for c in checks if c.get("status") in ("not_met", "partial")]
    return sorted(todo, key=lambda c: (order.get(c.get("priority", "major"), 1), c.get("status") != "not_met"))


def verdict(checks, n, lang):
    L = LABELS[lang]
    blockers = [c for c in checks if c.get("status") in ("not_met", "partial") and c.get("priority") == "blocker"]
    if blockers:
        return "stop", L["v_stop"] % len(blockers)
    if n["not_met"] or n["partial"]:
        return "fix", L["v_fix"] % (n["not_met"] + n["partial"])
    if n["cannot_verify"]:
        return "verify", L["v_verify"] % n["cannot_verify"]
    return "ok", L["v_ok"]


# --------------------------------------------------------------------------- report

LABELS = {
    "en": {
        "kicker": "Submission readiness", "title": "The manuscript against the author guidelines",
        "manuscript": "Manuscript", "guidelines": "Guidelines", "checked": "Checked",
        "total": "checks", "met": "met", "partial": "partly met", "not_met": "not met", "cannot_verify": "cannot verify",
        "score": "Compliance", "score_note": "(met + ½ partly met) ÷ checks that could be verified. It measures how closely the document follows the guidelines, not the chance of acceptance.",
        "first": "Fix first", "none": "Nothing left to fix among the checks that could be verified.",
        "checklist": "Revision checklist", "blocker": "Blocking", "major": "Major", "minor": "Minor",
        "all": "Every check", "col_id": "#", "col_area": "Area", "col_rule": "Rule", "col_status": "Status", "col_found": "What was found",
        "rule_says": "Guidelines:", "where": "Where:", "unverified": "Could not be verified here",
        "v_stop": "Not ready to submit: %d blocking problem(s).", "v_fix": "Revise before submitting: %d rule(s) not or only partly met.",
        "v_verify": "Every verifiable rule is met; %d rule(s) still need a person to check.", "v_ok": "Every rule checked here is met.",
        "foot": "Each check quotes the guidelines word for word and was checked against the manuscript by script. Read the journal's current guidelines before submitting; this report does not replace the authors' own check.",
    },
    "vi": {
        "kicker": "Kiểm tra trước khi nộp", "title": "Đối chiếu bản thảo với hướng dẫn tác giả",
        "manuscript": "Bản thảo", "guidelines": "Hướng dẫn", "checked": "Ngày kiểm tra",
        "total": "điều kiểm tra", "met": "đạt", "partial": "đạt một phần", "not_met": "chưa đạt", "cannot_verify": "chưa kiểm chứng được",
        "score": "Mức tuân thủ", "score_note": "(đạt + ½ đạt một phần) ÷ số điều kiểm chứng được. Con số này đo mức bản thảo theo đúng hướng dẫn, không phải khả năng được nhận đăng.",
        "first": "Sửa trước", "none": "Không còn điều nào cần sửa trong những điều kiểm chứng được.",
        "checklist": "Danh sách việc cần sửa", "blocker": "Chặn việc nộp", "major": "Quan trọng", "minor": "Nhỏ",
        "all": "Toàn bộ điều kiểm tra", "col_id": "#", "col_area": "Phần", "col_rule": "Yêu cầu", "col_status": "Kết quả", "col_found": "Ghi nhận",
        "rule_says": "Hướng dẫn ghi:", "where": "Vị trí:", "unverified": "Chưa kiểm chứng được ở đây",
        "v_stop": "Chưa nên nộp: còn %d lỗi chặn việc nộp.", "v_fix": "Cần sửa trước khi nộp: %d yêu cầu chưa đạt hoặc mới đạt một phần.",
        "v_verify": "Mọi yêu cầu kiểm chứng được đều đạt; còn %d yêu cầu cần người kiểm tra.", "v_ok": "Mọi yêu cầu được kiểm tra ở đây đều đạt.",
        "foot": "Mỗi điều kiểm tra trích nguyên văn hướng dẫn và được script đối chiếu với bản thảo. Hãy đọc hướng dẫn hiện hành của tạp chí trước khi nộp; báo cáo này không thay cho việc tác giả tự kiểm tra.",
    },
}
COLORS = {"met": "#1f6f5c", "partial": "#b7791f", "not_met": "#a63d2a", "cannot_verify": "#8a948f"}

CSS = """
@page{size:A4;margin:16mm 15mm}
*{box-sizing:border-box}
body{margin:0;color:#1d2522;font:10.5pt/1.5 Inter,"Segoe UI",Helvetica,Arial,sans-serif;background:#fff}
.sheet{max-width:190mm;margin:0 auto;padding:10mm 0}
h1,h2,.serif{font-family:"Source Serif 4","Source Serif Pro",Georgia,serif;font-weight:600}
.kicker{font-size:8.5pt;letter-spacing:.14em;text-transform:uppercase;color:#5d6a65;border-bottom:2px solid #1d2522;padding-bottom:4px}
h1{font-size:21pt;line-height:1.2;margin:10px 0 6px}
h2{font-size:13pt;margin:22px 0 8px;padding-bottom:4px;border-bottom:1px solid #1d2522}
.meta{display:grid;grid-template-columns:auto 1fr;gap:1px 12px;font-size:9pt;color:#4a5652;margin:0 0 14px}
.meta b{font-weight:600;color:#1d2522}
.verdict{border-left:4px solid var(--v);padding:6px 0 6px 12px;font-family:"Source Serif 4",Georgia,serif;font-size:14pt;line-height:1.35;margin:12px 0 16px}
.tally{display:grid;grid-template-columns:repeat(5,1fr);border-top:1px solid #c9d1cd;border-bottom:1px solid #c9d1cd}
.tally div{padding:8px 10px;border-left:1px solid #c9d1cd}.tally div:first-child{border-left:0}
.tally strong{display:block;font-family:"Source Serif 4",Georgia,serif;font-size:22pt;line-height:1.1}
.tally span{font-size:8.5pt;color:#4a5652}
.bar{display:flex;height:9px;margin:12px 0 5px}.bar i{display:block}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:8.5pt;color:#4a5652}
.legend i{display:inline-block;width:9px;height:9px;margin-right:5px;vertical-align:-1px}
.score{display:grid;grid-template-columns:auto 1fr;gap:14px;align-items:baseline;margin-top:12px}
.score strong{font-family:"Source Serif 4",Georgia,serif;font-size:20pt}
.score p{margin:0;font-size:8.5pt;color:#4a5652}
ol.first{list-style:none;margin:0;padding:0;counter-reset:f}
ol.first li{counter-increment:f;display:grid;grid-template-columns:26px 1fr auto;gap:2px 10px;padding:8px 0;border-bottom:1px solid #e1e6e3}
ol.first li:before{content:counter(f,decimal-leading-zero);font-family:"JetBrains Mono",Consolas,monospace;font-size:9pt;color:var(--c);grid-row:span 3}
ol.first b{font-weight:600}
.area{font-size:8.5pt;color:#4a5652;text-align:right}
.quote{grid-column:2/4;font-size:8.5pt;color:#4a5652}
.fix{grid-column:2/4;font-size:9.5pt}
.page{break-before:page;page-break-before:always}
.group{margin:10px 0 4px;font-size:8.5pt;letter-spacing:.12em;text-transform:uppercase;color:#4a5652}
ul.todo{list-style:none;margin:0;padding:0}
ul.todo li{display:grid;grid-template-columns:16px 1fr;gap:10px;padding:5px 0;border-bottom:1px solid #eef1ef}
ul.todo li:before{content:"";width:11px;height:11px;border:1.3px solid #1d2522;margin-top:4px}
ul.todo small{display:block;color:#5d6a65;font-size:8.5pt}
table{width:100%;border-collapse:collapse;font-size:8.5pt;margin-top:6px}
th{text-align:left;font-weight:600;border-bottom:1.5px solid #1d2522;padding:4px 6px}
td{border-bottom:1px solid #e1e6e3;padding:4px 6px;vertical-align:top}
td.s{white-space:nowrap;font-weight:600}
.foot{margin-top:18px;padding-top:6px;border-top:1px solid #c9d1cd;font-size:8pt;color:#5d6a65}
@media screen{body{background:#f2f4f3}.sheet{background:#fff;padding:14mm 15mm;margin:16px auto;border:1px solid #dfe5e2}}
"""


def _e(x):
    return html.escape(str(x if x is not None else ""))


def _evidence_text(c, measured):
    parts = []
    for e in c.get("evidence") or []:
        if "quote" in e:
            parts.append("“%s”%s" % (e["quote"][:140], " (%s)" % e["where"] if e.get("where") else ""))
        elif "fact" in e:
            try:
                v = fact_value(measured, e["fact"])
            except KeyError:
                v = "?"
            parts.append("%s = %s" % (e["fact"], json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v))
    return "; ".join(parts)


def render_html(spec, measured, lang, today):
    L = LABELS[lang]
    checks = spec["checks"]
    n = tally(checks)
    kind, line = verdict(checks, n, lang)
    vcolor = {"stop": COLORS["not_met"], "fix": COLORS["partial"], "verify": COLORS["cannot_verify"], "ok": COLORS["met"]}[kind]
    g = spec.get("guidelines") or {}
    title = " · ".join(x for x in (spec.get("journal"), spec.get("article_type")) if x)
    out = ['<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"><title>%s · %s</title><style>%s</style></head><body><div class="sheet">'
           % (lang, _e(L["kicker"]), _e(title or "report"), CSS)]
    out.append('<div class="kicker">%s%s</div><h1>%s</h1>' % (_e(L["kicker"]), (" · " + _e(title)) if title else "", _e(L["title"])))
    meta = [(L["manuscript"], spec.get("manuscript") or measured.get("file")),
            (L["guidelines"], "%s%s" % (g.get("source", ""), (" (%s)" % g["retrieved"]) if g.get("retrieved") else "")),
            (L["checked"], today)]
    out.append('<div class="meta">%s</div>' % "".join("<b>%s</b><span>%s</span>" % (_e(k), _e(v)) for k, v in meta if v))
    out.append('<div class="verdict" style="--v:%s">%s</div>' % (vcolor, _e(line)))
    out.append('<div class="tally"><div><strong>%d</strong><span>%s</span></div>%s</div>' % (
        n["total"], _e(L["total"]),
        "".join('<div><strong style="color:%s">%d</strong><span>%s</span></div>' % (COLORS[s], n[s], _e(L[s])) for s in STATUSES)))
    out.append('<div class="bar">%s</div>' % "".join(
        '<i style="width:%.2f%%;background:%s"></i>' % (100.0 * n[s] / n["total"], COLORS[s]) for s in STATUSES if n[s]))
    out.append('<div class="legend">%s</div>' % "".join(
        '<span><i style="background:%s"></i>%s %d</span>' % (COLORS[s], _e(L[s]), n[s]) for s in STATUSES))
    score = "—" if n["score"] is None else ("%.1f%%" % n["score"]).replace(".", "," if lang == "vi" else ".")
    out.append('<div class="score"><strong>%s</strong><p><b>%s.</b> %s</p></div>' % (score, _e(L["score"]), _e(L["score_note"])))

    todo = ranked(checks)
    out.append("<h2>%s</h2>" % _e(L["first"]))
    if todo:
        out.append('<ol class="first">')
        for c in todo[:5]:
            out.append('<li style="--c:%s"><b>%s</b><span class="area">%s · %s</span><span class="fix">%s</span>'
                       '<span class="quote">%s “%s”</span></li>' % (
                           COLORS[c["status"]], _e(c.get("finding") or c["rule"]), _e(c["area"]), _e(L[c.get("priority", "major")]),
                           _e(c.get("fix")), _e(L["rule_says"]), _e(c["guideline_quote"][:220])))
        out.append("</ol>")
    else:
        out.append("<p>%s</p>" % _e(L["none"]))

    out.append('<div class="page"></div><h2>%s</h2>' % _e(L["checklist"]))
    for prio in PRIORITIES:
        group = [c for c in todo if c.get("priority", "major") == prio]
        if group:
            out.append('<div class="group">%s</div><ul class="todo">' % _e(L[prio]))
            for c in group:
                where = "; ".join(e.get("where") for e in c.get("evidence") or [] if isinstance(e, dict) and e.get("where"))
                out.append("<li><span>%s<small>%s%s</small></span></li>" % (
                    _e(c["fix"]), _e(c["area"]), (" · %s %s" % (_e(L["where"]), _e(where))) if where else ""))
            out.append("</ul>")
    unverified = [c for c in checks if c.get("status") == "cannot_verify"]
    if unverified:
        out.append('<div class="group">%s</div><ul class="todo">' % _e(L["unverified"]))
        for c in unverified:
            out.append("<li><span>%s<small>%s · %s</small></span></li>" % (_e(c["rule"]), _e(c["area"]), _e(c.get("finding"))))
        out.append("</ul>")

    out.append("<h2>%s</h2><table><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        _e(L["all"]), _e(L["col_id"]), _e(L["col_area"]), _e(L["col_rule"]), _e(L["col_status"]), _e(L["col_found"])))
    for c in checks:
        found = c.get("finding") or ""
        ev = _evidence_text(c, measured)
        out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td class="s" style="color:%s">%s</td><td>%s%s</td></tr>' % (
            _e(c.get("id")), _e(c["area"]), _e(c["rule"]), COLORS[c["status"]], _e(L[c["status"]]),
            _e(found), ("<br><small>%s</small>" % _e(ev)) if ev else ""))
    out.append('</table><div class="foot">%s</div></div></body></html>' % _e(L["foot"]))
    return "\n".join(out)


def render_markdown(spec, lang):
    L = LABELS[lang]
    checks = spec["checks"]
    n = tally(checks)
    line = verdict(checks, n, lang)[1]
    score = "—" if n["score"] is None else "%.1f%%" % n["score"]
    rows = ["**%s**" % line, "",
            "| %s | %s | %s | %s | %s | %s |" % (L["total"], L["met"], L["partial"], L["not_met"], L["cannot_verify"], L["score"]),
            "|---|---|---|---|---|---|",
            "| %d | %d | %d | %d | %d | %s |" % (n["total"], n["met"], n["partial"], n["not_met"], n["cannot_verify"], score),
            "", "**%s**" % L["first"], ""]
    todo = ranked(checks)
    rows += ["%d. %s (%s, %s): %s" % (i, c.get("finding") or c["rule"], c["area"], L[c.get("priority", "major")], c["fix"])
             for i, c in enumerate(todo[:5], 1)] or [L["none"]]
    rows += ["", "_%s_" % L["score_note"]]
    return "\n".join(rows) + "\n"


# --------------------------------------------------------------------------- CLI


def browser():
    """A Chromium-family browser that can print HTML to PDF (Chrome, Edge, Chromium), or None."""
    import os
    import shutil
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "msedge", "microsoft-edge"):
        hit = shutil.which(name)
        if hit:
            return hit
    places = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            places += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                       os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    return next((p for p in places if os.path.isfile(p)), None)


def print_pdf(page, pdf):
    import subprocess
    exe = browser()
    if not exe:
        return "No Chrome, Edge or Chromium found: open the HTML report and print it to PDF."
    try:
        subprocess.run([exe, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=%s" % pdf,
                        Path(page).resolve().as_uri()], capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "Could not print the PDF (%s): open the HTML report and print it." % e
    return None if Path(pdf).is_file() else "The browser wrote no PDF: open the HTML report and print it."


def load(args):
    spec = json.loads(Path(args.checks).read_text(encoding="utf-8"))
    guidelines = read_text(args.guidelines)
    manuscript_text = "\n".join(b["text"] for b in read_manuscript(args.manuscript)[0])
    measured = facts(args.manuscript)
    return spec, guidelines, manuscript_text, measured


def print_findings(errors, warnings):
    for kind, items in (("error", errors), ("warning", warnings)):
        for f in items:
            print("%s %s [%s] %s" % (f["code"], kind, f["check"], f["message"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("facts", help="measure the manuscript")
    f.add_argument("manuscript")
    f.add_argument("--json", action="store_true", help="JSON output (default: JSON too; kept for symmetry)")
    for name in ("check", "report"):
        p = sub.add_parser(name)
        p.add_argument("checks")
        p.add_argument("--guidelines", required=True)
        p.add_argument("--manuscript", required=True)
        if name == "report":
            p.add_argument("--out", required=True, help="report.html; a .md summary is written next to it")
            p.add_argument("--lang", choices=("vi", "en"), default=None)
            p.add_argument("--pdf", action="store_true", help="also print report.pdf with Chrome, Edge or Chromium")
    args = ap.parse_args(argv)

    if args.cmd == "facts":
        print(json.dumps(facts(args.manuscript), ensure_ascii=False, indent=2))
        return 0
    spec, guidelines, manuscript_text, measured = load(args)
    errors, warnings = validate(spec, guidelines, manuscript_text, measured)
    print_findings(errors, warnings)
    if args.cmd == "check" or errors:
        n = tally(spec.get("checks") or []) if not errors else None
        if n:
            print("OK: %d checks · met %d · partly met %d · not met %d · cannot verify %d"
                  % (n["total"], n["met"], n["partial"], n["not_met"], n["cannot_verify"]))
        if errors:
            print("%d error(s): fix checks.json before writing the report." % len(errors))
        return 1 if errors else 0
    lang = args.lang or (spec.get("language") if spec.get("language") in LABELS else "en")
    today = dt.date.today().isoformat()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(spec, measured, lang, today), encoding="utf-8", newline="\n")
    out.with_suffix(".md").write_text(render_markdown(spec, lang), encoding="utf-8", newline="\n")
    print("Wrote %s and %s" % (out, out.with_suffix(".md")))
    if args.pdf:
        problem = print_pdf(out, out.with_suffix(".pdf"))
        print(problem or "Wrote %s" % out.with_suffix(".pdf"))
    print(render_markdown(spec, lang))
    return 0


if __name__ == "__main__":
    sys.exit(main())
