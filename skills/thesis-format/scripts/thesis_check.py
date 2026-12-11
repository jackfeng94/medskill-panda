#!/usr/bin/env python3
"""Check a thesis (.docx) against the formatting rules of a university or a training institution.

  python thesis_check.py measure thesis.docx                              # what the document actually uses (JSON)
  python thesis_check.py check thesis.docx --rules rules.json [--regulation regulation.txt] --out thesis-check/report

measure  Page size and margins of every section, the body text's font, size, line spacing,
         first-line indent and alignment (the values that cover most of the body text, with
         where the exceptions are), headings and how deep their numbering goes, table and figure
         captions (numbering by chapter, caption above or below, cited in the text or not), page
         numbers, the reference list (count, Vietnamese and foreign entries, order), the page count
         Word saved, and words.
check    Tests each rule in rules.json against those measures and writes report.md, report.html and
         report.json: met, not met (with what to change), or to check by eye. With --regulation,
         every rule's `quote` must be found word for word in the regulation text.

rules.json: {"source": "...", "language": "vi", "rules": [{"id", "area", "rule", "quote", "kind", ...}]}
kinds: page_size, margins_cm, font, font_size_pt, line_spacing, first_line_indent_cm, alignment,
page_numbers, caption_numbering, table_caption_position, figure_caption_position, captions_cited,
heading_depth, max_pages, min_pages, references_min, references_order, manual.
Requires python-docx. Python 3.8+.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
EMU_CM = 360000
PAGE_SIZES = {"A4": (21.0, 29.7), "Letter": (21.59, 27.94), "A5": (14.8, 21.0)}
TABLE_CAP = re.compile(r"^\s*(Bảng|Bang|Table)\s+(\d+)(?:[.\-](\d+))?\b", re.I)
FIG_CAP = re.compile(r"^\s*(Hình|Hinh|Biểu đồ|Bieu do|Sơ đồ|So do|Ảnh|Figure|Fig\.)\s+(\d+)(?:[.\-](\d+))?\b", re.I)
CHAPTER = re.compile(r"^\s*(?:CHƯƠNG|Chương|CHAPTER|Chapter)\s+(\d+|[IVX]+)\b")
NUMBERED_HEAD = re.compile(r"^\s*(\d+(?:\.\d+)*)\.?\s+\S")
REF_HEAD = re.compile(r"^\s*(TÀI LIỆU THAM KHẢO|Tài liệu tham khảo|REFERENCES|References|Bibliography)\s*$")
END_HEAD = re.compile(r"^\s*(PHỤ LỤC|Phụ lục|APPENDIX|Appendix|APPENDICES)\b")
VI_CHARS = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵ]")
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}


# ---------------------------------------------------------------- effective formatting

def _style_chain(style):
    while style is not None:
        yield style
        style = style.base_style


def _theme_fonts(doc) -> dict:
    out = {}
    for rel in doc.part.rels.values():
        if rel.reltype.endswith("/theme"):
            xml = rel.target_part.blob.decode("utf-8", "replace")
            for kind in ("minorFont", "majorFont"):
                m = re.search(r"<a:" + kind + r">\s*<a:latin typeface=\"([^\"]*)\"", xml)
                if m:
                    out[kind[:5]] = m.group(1)
    return out


def _defaults(doc) -> dict:
    st = doc.styles.element
    d = {"font": None, "size": None, "line": None, "rule": None}
    rpr = st.find(W + "docDefaults/" + W + "rPrDefault/" + W + "rPr")
    theme = _theme_fonts(doc)
    if rpr is not None:
        f = rpr.find(W + "rFonts")
        if f is not None:
            d["font"] = f.get(W + "ascii") or theme.get("minor" if "minor" in (f.get(W + "asciiTheme") or "minor") else "major")
        sz = rpr.find(W + "sz")
        if sz is not None:
            d["size"] = int(sz.get(W + "val")) / 2
    ppr = st.find(W + "docDefaults/" + W + "pPrDefault/" + W + "pPr/" + W + "spacing")
    if ppr is not None and ppr.get(W + "line"):
        d["line"], d["rule"] = int(ppr.get(W + "line")), ppr.get(W + "lineRule") or "auto"
    d["theme"] = theme
    return d


def _style_font(style, defaults):
    for s in _style_chain(style):
        rf = s.element.find(W + "rPr/" + W + "rFonts") if s.element is not None else None
        if rf is not None:
            if rf.get(W + "ascii"):
                return rf.get(W + "ascii")
            if rf.get(W + "asciiTheme"):
                return defaults["theme"].get("major" if "major" in rf.get(W + "asciiTheme") else "minor")
    return defaults["font"]


def run_font(run, para, defaults):
    rf = run._element.find(W + "rPr/" + W + "rFonts")
    if rf is not None:
        if rf.get(W + "ascii"):
            return rf.get(W + "ascii")
        if rf.get(W + "asciiTheme"):
            return defaults["theme"].get("major" if "major" in rf.get(W + "asciiTheme") else "minor")
    return _style_font(para.style, defaults)


def run_size(run, para, defaults):
    if run.font.size is not None:
        return run.font.size.pt
    for s in _style_chain(para.style):
        if s.font is not None and s.font.size is not None:
            return s.font.size.pt
    return defaults["size"] or 10.0


def line_spacing(para, defaults):
    """('multiple', 1.5) or ('exact'|'atLeast', points)."""
    for pf in [para.paragraph_format] + [s.paragraph_format for s in _style_chain(para.style)]:
        ls = pf.line_spacing
        if ls is not None:
            if isinstance(ls, float):
                return ("multiple", round(ls, 2))
            rule = str(pf.line_spacing_rule or "")
            return ("atLeast" if "LEAST" in rule else "exact", round(ls.pt, 1))
    if defaults["line"]:
        if defaults["rule"] == "auto":
            return ("multiple", round(defaults["line"] / 240, 2))
        return ("exact", defaults["line"] / 20)
    return ("multiple", 1.0)


def first_indent(para):
    for pf in [para.paragraph_format] + [s.paragraph_format for s in _style_chain(para.style)]:
        if pf.first_line_indent is not None:
            return round(pf.first_line_indent / EMU_CM, 2)
    return 0.0


def alignment(para):
    for pf in [para.paragraph_format] + [s.paragraph_format for s in _style_chain(para.style)]:
        if pf.alignment is not None:
            return str(pf.alignment).split(".")[-1].split(" ")[0].lower()
    return "left"


def _is_heading(para):
    name = (para.style.name or "").lower() if para.style is not None else ""
    return name.startswith("heading") or name.startswith("title") or name.startswith("đề mục") or \
        para._element.find(W + "pPr/" + W + "outlineLvl") is not None


def _level(para):
    name = para.style.name if para.style is not None else ""
    m = re.search(r"(\d+)$", name or "")
    if m:
        return int(m.group(1))
    lvl = para._element.find(W + "pPr/" + W + "outlineLvl")
    return int(lvl.get(W + "val")) + 1 if lvl is not None else 1


# ---------------------------------------------------------------- measure

def measure(path: Path) -> dict:
    from docx import Document
    doc = Document(str(path))
    defaults = _defaults(doc)
    sections = []
    for i, s in enumerate(doc.sections, 1):
        w, h = s.page_width / EMU_CM, s.page_height / EMU_CM
        size = next((k for k, (a, b) in PAGE_SIZES.items() if {round(min(w, h), 1), round(max(w, h), 1)} ==
                     {round(a, 1), round(b, 1)}), "{:.1f}×{:.1f} cm".format(w, h))
        sections.append({"section": i, "size": size, "orientation": "landscape" if w > h else "portrait",
                         "margins_cm": {k: round(getattr(s, k + "_margin") / EMU_CM, 2) for k in ("top", "bottom", "left", "right")}})

    body = doc.element.body
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    blocks = []
    for el in body.iterchildren():
        if el.tag == W + "p":
            blocks.append(("p", Paragraph(el, doc)))
        elif el.tag == W + "tbl":
            blocks.append(("t", Table(el, doc)))

    fonts, sizes, spacings, indents, aligns = Counter(), Counter(), Counter(), Counter(), Counter()
    where = {"font": {}, "size": {}, "spacing": {}}
    headings, captions, refs, cited_text = [], [], [], []
    chapter, in_refs, n_par, words = 0, False, 0, 0
    for idx, (kind, b) in enumerate(blocks):
        if kind == "t":
            continue
        text = b.text.strip()
        if not text:
            continue
        n_par += 1
        words += len(text.split())
        m = CHAPTER.match(text)
        if m:
            g = m.group(1)
            chapter = int(g) if g.isdigit() else ROMAN.get(g.upper(), chapter + 1)
        if REF_HEAD.match(text):
            in_refs = True
            headings.append({"text": text, "level": 1, "numbered": None})
            continue
        if in_refs and (END_HEAD.match(text) or (_is_heading(b) and not REF_HEAD.match(text))):
            in_refs = False
        if _is_heading(b) or m:
            num = NUMBERED_HEAD.match(text)
            headings.append({"text": text[:90], "level": _level(b), "numbered": num.group(1) if num else None,
                             "chapter": chapter})
            continue
        tm, fm = TABLE_CAP.match(text), FIG_CAP.match(text)
        if (tm or fm) and len(text) < 300:
            kind_c = "table" if tm else "figure"
            mm = tm or fm
            a, c = mm.group(2), mm.group(3)
            pos = _caption_position(blocks, idx, kind_c)
            captions.append({"kind": kind_c, "label": mm.group(0).strip(), "chapter_part": int(a) if c else None,
                             "number": int(c) if c else int(a), "chapter": chapter, "position": pos, "text": text[:90]})
            continue
        if in_refs:
            refs.append(text)
            continue
        cited_text.append(text)
        if (b.style.name or "").lower().startswith(("toc", "mục lục")):
            continue
        for r in b.runs:
            n = len(r.text)
            if not n:
                continue
            f, sz = run_font(r, b, defaults), run_size(r, b, defaults)
            fonts[f] += n
            sizes[sz] += n
            where["font"].setdefault(f, text[:50])
            where["size"].setdefault(sz, text[:50])
        ls = line_spacing(b, defaults)
        spacings[ls] += len(text)
        where["spacing"].setdefault(ls, text[:50])
        indents[first_indent(b)] += len(text)
        aligns[alignment(b)] += len(text)

    def top(c):
        tot = sum(c.values())
        return [{"value": k, "share": round(v / tot, 3)} for k, v in c.most_common(4)] if tot else []

    joined = "\n".join(cited_text)
    for cap in captions:
        num = "{}.{}".format(cap["chapter_part"], cap["number"]) if cap["chapter_part"] is not None else str(cap["number"])
        word = r"(?:Bảng|Bang|Table)" if cap["kind"] == "table" else r"(?:Hình|Hinh|Biểu đồ|Sơ đồ|Ảnh|Figure|Fig\.)"
        cap["cited"] = bool(re.search(word + r"\s+" + re.escape(num) + r"(?![\d.]\d)", joined, re.I))

    footer_xml = ""
    with zipfile.ZipFile(str(path)) as z:
        for n in z.namelist():
            if re.match(r"word/(footer|header)\d*\.xml$", n):
                footer_xml += z.read(n).decode("utf-8", "replace")
        app = z.read("docProps/app.xml").decode("utf-8", "replace") if "docProps/app.xml" in z.namelist() else ""
    pages = re.search(r"<Pages>(\d+)</Pages>", app)

    ref_vi = [r for r in refs if VI_CHARS.search(r)]
    order = "none"
    if refs:
        kinds = ["vi" if VI_CHARS.search(r) else "other" for r in refs]
        first_other = kinds.index("other") if "other" in kinds else len(kinds)
        order = "vi-first" if all(k == "other" for k in kinds[first_other:]) else "mixed"
        if not ref_vi:
            order = "foreign-only"
    return {
        "file": str(path), "sections": sections,
        "body": {"font": top(fonts), "size_pt": top(sizes),
                 "line_spacing": [{"value": list(x["value"]), "share": x["share"]} for x in top(spacings)],
                 "first_line_indent_cm": top(indents), "alignment": top(aligns),
                 "examples": {"font": where["font"], "size_pt": {str(k): v for k, v in where["size"].items()}}},
        "headings": headings, "heading_depth": max([h["numbered"].count(".") + 1 for h in headings if h.get("numbered")] or [0]),
        "captions": captions,
        "page_numbers": bool(re.search(r"PAGE\b", footer_xml)),
        "pages_saved_by_word": int(pages.group(1)) if pages else None,
        "references": {"count": len(refs), "vietnamese": len(ref_vi), "other": len(refs) - len(ref_vi), "order": order,
                       "numbered": bool(refs) and all(re.match(r"^\s*\[?\d+[.)\]]", r) for r in refs)},
        "paragraphs": n_par, "words": words,
    }


def _caption_position(blocks, idx, kind):
    """above / below / unknown: is the table or picture right after or right before the caption?"""
    def nxt(step):
        j = idx + step
        while 0 <= j < len(blocks):
            k, b = blocks[j]
            if k == "t":
                return "table"
            if b._element.findall(".//" + W + "drawing") or b._element.findall(".//" + W + "pict"):
                return "picture"
            if b.text.strip():
                return "text"
            j += step
        return None
    want = "table" if kind == "table" else "picture"
    if nxt(1) == want:
        return "above"
    if nxt(-1) == want:
        return "below"
    return "unknown"


# ---------------------------------------------------------------- rules

MSG = {
    "size": ("Layout → Size → {} for sections {}", "Bố cục → Khổ giấy → {} cho phần (section) {}"),
    "margin": ("section {} {} {} cm (want {})", "phần {}: lề {} {} cm (cần {})"),
    "font": ("Body text in {} (now {}); e.g. '{}'", "Đổi phông chữ phần thân bài sang {} (đang là {}); ví dụ đoạn '{}'"),
    "no_text": ("no text found", "không tìm thấy đoạn văn"),
    "fsize": ("Body text size {} pt (now mostly {:g} pt)", "Cỡ chữ thân bài {} pt (đang chủ yếu {:g} pt)"),
    "ls_kind": ("Line spacing as a multiple ({}) instead of {} {} pt", "Giãn dòng kiểu Multiple ({}) thay cho {} {} pt"),
    "ls": ("Paragraph → Line spacing → Multiple {} (now {})", "Paragraph → Line spacing → Multiple {} (đang là {})"),
    "indent": ("First-line indent {} cm (now {} cm)", "Thụt đầu dòng {} cm (đang là {} cm)"),
    "align": ("Align body text: {} (now {})", "Căn lề thân bài: {} (đang là {})"),
    "pagenum": ("Insert → Page Number", "Insert → Page Number (chèn số trang)"),
    "cap_pos": ("{} is {} the {}", "{} nằm {} {}"),
    "unclear": ("position unclear: ", "không rõ vị trí: "),
    "cite": ("Cite in the text before it appears: ", "Nhắc trong văn bản trước khi xuất hiện: "),
    "no_chap": ("{}: no chapter number (x.y)", "{}: chưa có số chương (x.y)"),
    "in_chap": ("{}: in chapter {}", "{}: nằm ở chương {}"),
    "expected": ("{}: expected {}", "{}: lẽ ra là {}"),
    "depth": ("Merge or unnumber headings deeper than {} levels: {}", "Gộp hoặc bỏ đánh số các mục sâu hơn {} cấp: {}"),
    "pages_unknown": ("Open in Word, save, and run again; or count by eye", "Mở bằng Word, lưu lại rồi chạy lại; hoặc đếm bằng mắt"),
    "pages_max": ("At most {} pages", "Tối đa {} trang"),
    "pages_min": ("At least {} pages", "Tối thiểu {} trang"),
    "refs_min": ("At least {} references", "Tối thiểu {} tài liệu tham khảo"),
    "refs_order": ("Vietnamese references first, then the others", "Xếp tài liệu tiếng Việt trước, tài liệu nước ngoài sau"),
    "m_pagenum": ("page number field: {}", "trường số trang: {}"),
    "m_caps_pos": ("{} {} caption(s); {} {}", "{} tên {}; {} nằm {}"),
    "m_no_caps": ("no {} captions found", "không tìm thấy tên {}"),
    "m_cited": ("{} captions, {} not cited", "{} tên bảng/hình, {} chưa được nhắc trong bài"),
    "m_caps": ("{} captions", "{} tên bảng/hình"),
    "m_depth": ("deepest numbering: {} levels", "đánh số sâu nhất: {} cấp"),
    "m_pages_unsaved": ("page count not saved in the file", "file chưa lưu số trang"),
    "m_pages": ("{} pages (as Word last saved; includes all parts)", "{} trang (theo lần lưu cuối của Word, tính cả các phần)"),
    "m_refs": ("{} references", "{} tài liệu"),
    "m_refs_order": ("{} references: {} Vietnamese, {} other; order {}", "{} tài liệu: {} tiếng Việt, {} nước ngoài; thứ tự: {}"),
}
WORD = {"above": ("above", "phía trên"), "below": ("below", "phía dưới"), "table": ("table", "bảng"),
        "figure": ("figure", "hình"), "justify": ("justify", "căn đều"), "left": ("left", "căn trái"),
        "center": ("center", "căn giữa"), "right": ("right", "căn phải"), "top": ("top", "trên"),
        "bottom": ("bottom", "dưới"), "lines": ("lines", "dòng"), "yes": ("yes", "có"), "no": ("no", "không"),
        "vi-first": ("Vietnamese first", "tiếng Việt trước"), "mixed": ("mixed", "xen kẽ"),
        "foreign-only": ("foreign only", "chỉ tài liệu nước ngoài"), "none": ("none", "không có")}
LANG = "en"


def msg(key, *a):
    return MSG[key][1 if LANG == "vi" else 0].format(*a)


def word(w):
    return WORD.get(w, (w, w))[1 if LANG == "vi" else 0]


def _within(v, lo, hi, tol=0.05):
    return v is not None and (lo is None or v >= lo - tol) and (hi is None or v <= hi + tol)


def _span(lo, hi):
    if lo is None or hi is None or lo == hi:
        return "{:g}".format(lo if lo is not None else hi)
    return "{:g}–{:g}".format(lo, hi)


def _rng(r):
    return r.get("min"), r.get("max")


def evaluate(rule: dict, m: dict) -> tuple[str, str, str]:
    """(status, measured, fix). status: met / not_met / check."""
    k = rule.get("kind")
    body = m["body"]
    main = lambda key: body[key][0]["value"] if body[key] else None  # noqa: E731
    share = lambda key: body[key][0]["share"] if body[key] else 0  # noqa: E731
    if k == "page_size":
        bad = [s for s in m["sections"] if s["size"] != rule["size"]]
        got = ", ".join(sorted({s["size"] for s in m["sections"]}))
        return ("not_met" if bad else "met", got,
                msg("size", rule["size"], ", ".join(str(s["section"]) for s in bad)) if bad else "")
    if k == "margins_cm":
        probs = []
        for s in m["sections"]:
            for side in ("top", "bottom", "left", "right"):
                if side in rule:
                    lo, hi = rule[side] if isinstance(rule[side], list) else (rule[side], rule[side])
                    if not _within(s["margins_cm"][side], lo, hi):
                        probs.append(msg("margin", s["section"], word(side) if side in ("top", "bottom") else
                                         {"left": "trái", "right": "phải"}[side] if LANG == "vi" else side,
                                         s["margins_cm"][side], "{}–{}".format(lo, hi) if lo != hi else lo))
        side_word = lambda a: word(a) if a in ("top", "bottom") else ({"left": "trái", "right": "phải"}[a] if LANG == "vi" else a)  # noqa: E731
        got = "; ".join("{}: {}".format(s["section"], ", ".join("{} {}".format(side_word(a), b) for a, b in s["margins_cm"].items()))
                        for s in m["sections"])
        return ("not_met" if probs else "met", got, "; ".join(probs))
    if k == "font":
        want = rule["family"].lower()
        f = main("font")
        others = [x for x in body["font"][1:] if x["value"] and x["value"].lower() != want and x["share"] > 0.02]
        got = ", ".join("{} {:.0%}".format(x["value"], x["share"]) for x in body["font"]) or "?"
        ok = f is not None and f.lower() == want and not others
        fix = "" if ok else msg("font",
            rule["family"], f, body["examples"]["font"].get(others[0]["value"] if others else f, "")) if f else msg("no_text")
        return ("met" if ok else "not_met", got, fix)
    if k == "font_size_pt":
        lo, hi = _rng(rule)
        v = main("size_pt")
        got = ", ".join("{:g} pt {:.0%}".format(x["value"], x["share"]) for x in body["size_pt"])
        ok = _within(v, lo, hi) and share("size_pt") >= 0.85
        return ("met" if ok else "not_met", got, "" if ok else msg("fsize", _span(lo, hi), v or 0))
    if k == "line_spacing":
        lo, hi = _rng(rule)
        v = main("line_spacing")
        got = ", ".join("{} {} {:.0%}".format(x["value"][1], word("lines") if x["value"][0] == "multiple" else "pt " + x["value"][0],
                                              x["share"]) for x in body["line_spacing"])
        if not v:
            return ("check", got, "")
        if v[0] != "multiple":
            return ("not_met", got, msg("ls_kind", _span(lo, hi), v[0], v[1]))
        ok = _within(v[1], lo, hi, 0.01)
        return ("met" if ok else "not_met", got, "" if ok else msg("ls", _span(lo, hi), v[1]))
    if k == "first_line_indent_cm":
        lo, hi = _rng(rule)
        v = main("first_line_indent_cm")
        got = ", ".join("{} cm {:.0%}".format(x["value"], x["share"]) for x in body["first_line_indent_cm"])
        ok = _within(v, lo, hi, 0.03)
        return ("met" if ok else "not_met", got, "" if ok else msg("indent", _span(lo, hi), v))
    if k == "alignment":
        v = main("alignment")
        got = ", ".join("{} {:.0%}".format(word(x["value"]), x["share"]) for x in body["alignment"])
        ok = v == rule["value"]
        return ("met" if ok else "not_met", got, "" if ok else msg("align", word(rule["value"]), word(v)))
    if k == "page_numbers":
        ok = m["page_numbers"]
        return ("met" if ok else "not_met", msg("m_pagenum", word("yes" if ok else "no")),
                "" if ok else msg("pagenum"))
    if k in ("caption_numbering", "captions_cited", "table_caption_position", "figure_caption_position"):
        caps = m["captions"]
        if k.startswith("table") or k.startswith("figure"):
            kind = "table" if k.startswith("table") else "figure"
            caps = [c for c in caps if c["kind"] == kind]
            bad = [c for c in caps if c["position"] not in (rule["value"], "unknown")]
            unk = [c for c in caps if c["position"] == "unknown"]
            got = msg("m_caps_pos", len(caps), word(kind), len(caps) - len(bad) - len(unk), word(rule["value"]))
            if not caps:
                return ("check", msg("m_no_caps", word(kind)), "")
            return ("not_met" if bad else "check" if unk else "met", got,
                    "; ".join(msg("cap_pos", c["label"], word(c["position"]), word(kind)) for c in bad) +
                    ("; " + msg("unclear") + ", ".join(c["label"] for c in unk) if unk else ""))
        if k == "captions_cited":
            bad = [c for c in caps if not c["cited"]]
            return ("not_met" if bad else "met" if caps else "check", msg("m_cited", len(caps), len(bad)),
                    msg("cite") + ", ".join(c["label"] for c in bad) if bad else "")
        probs = []
        for kind in ("table", "figure"):
            seen = {}
            for c in [c for c in caps if c["kind"] == kind]:
                if rule.get("pattern", "chapter") == "chapter":
                    if c["chapter_part"] is None:
                        probs.append(msg("no_chap", c["label"]))
                        continue
                    if c["chapter"] and c["chapter_part"] != c["chapter"]:
                        probs.append(msg("in_chap", c["label"], c["chapter"]))
                    exp = seen.get(c["chapter_part"], 0) + 1
                    if c["number"] != exp:
                        probs.append(msg("expected", c["label"], "{}.{}".format(c["chapter_part"], exp)))
                    seen[c["chapter_part"]] = c["number"]
                else:
                    exp = seen.get(0, 0) + 1
                    if c["number"] != exp:
                        probs.append(msg("expected", c["label"], exp))
                    seen[0] = c["number"]
        return ("not_met" if probs else "met" if caps else "check", msg("m_caps", len(caps)), "; ".join(probs[:8]))
    if k == "heading_depth":
        d = m["heading_depth"]
        ok = d <= rule["max"]
        deep = [h["numbered"] for h in m["headings"] if h.get("numbered") and h["numbered"].count(".") + 1 > rule["max"]]
        return ("met" if ok else "not_met", msg("m_depth", d),
                "" if ok else msg("depth", rule["max"], ", ".join(deep[:5])))
    if k in ("max_pages", "min_pages"):
        p = m["pages_saved_by_word"]
        if p is None:
            return ("check", msg("m_pages_unsaved"), msg("pages_unknown"))
        ok = p <= rule["max"] if k == "max_pages" else p >= rule["min"]
        return ("met" if ok else "not_met", msg("m_pages", p),
                "" if ok else msg("pages_max", rule["max"]) if k == "max_pages" else msg("pages_min", rule["min"]))
    if k == "references_min":
        n = m["references"]["count"]
        return ("met" if n >= rule["min"] else "not_met", msg("m_refs", n),
                "" if n >= rule["min"] else msg("refs_min", rule["min"]))
    if k == "references_order":
        o = m["references"]["order"]
        ok = o == rule["value"] or (rule["value"] == "vi-first" and o == "foreign-only")
        return ("met" if ok else "not_met" if o != "none" else "check",
                msg("m_refs_order", m["references"]["count"], m["references"]["vietnamese"], m["references"]["other"], word(o)),
                "" if ok else msg("refs_order"))
    return ("check", "", rule.get("how", ""))


def _norm(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


def check(m: dict, spec: dict, regulation: str | None = None) -> dict:
    global LANG
    LANG = spec.get("language", "vi")
    out, errors = [], []
    reg = _norm(regulation) if regulation else None
    for r in spec.get("rules", []):
        if not r.get("id") or not r.get("kind") or not r.get("rule"):
            errors.append("rule without id, kind or rule text: {}".format(r))
            continue
        if reg is not None and (not r.get("quote") or _norm(r["quote"]) not in reg):
            errors.append("{}: quote not found in the regulation text".format(r["id"]))
        status, got, fix = evaluate(r, m)
        out.append(dict(r, status=status, measured=got, fix=fix))
    tally = Counter(x["status"] for x in out)
    return {"source": spec.get("source", ""), "language": spec.get("language", "vi"), "file": m["file"],
            "results": out, "tally": dict(tally), "errors": errors}


LBL = {"vi": {"title": "Kiểm tra trình bày luận văn", "met": "Đạt", "not_met": "Chưa đạt", "check": "Cần xem bằng mắt",
              "rule": "Quy định", "measured": "Đo được", "fix": "Cần sửa", "source": "Theo", "area": "Mục",
              "note": "Báo cáo đối chiếu file Word với quy định được cung cấp. Số trang lấy theo lần lưu gần nhất của Word."},
       "en": {"title": "Thesis formatting check", "met": "Met", "not_met": "Not met", "check": "Check by eye",
              "rule": "Rule", "measured": "Measured", "fix": "To change", "source": "Against", "area": "Area",
              "note": "The report compares the Word file with the rules supplied. The page count is the one Word last saved."}}


def render_md(res: dict) -> str:
    L = LBL.get(res["language"], LBL["en"])
    t = res["tally"]
    lines = ["# " + L["title"], "", "{}: {} · `{}`".format(L["source"], res["source"], Path(res["file"]).name), "",
             "{}: {} · {}: {} · {}: {}".format(L["met"], t.get("met", 0), L["not_met"], t.get("not_met", 0), L["check"], t.get("check", 0)), ""]
    for status in ("not_met", "check", "met"):
        rows = [r for r in res["results"] if r["status"] == status]
        if not rows:
            continue
        lines += ["## " + L[status], "", "| {} | {} | {} | {} |".format(L["area"], L["rule"], L["measured"], L["fix"]), "|---|---|---|---|"]
        lines += ["| {} | {} | {} | {} |".format(r.get("area", ""), r["rule"], r["measured"].replace("|", "/"), r["fix"].replace("|", "/") or "-")
                  for r in rows]
        lines.append("")
    lines.append("_" + L["note"] + "_")
    return "\n".join(lines) + "\n"


def render_html(res: dict) -> str:
    L = LBL.get(res["language"], LBL["en"])
    t = res["tally"]
    colors = {"met": "#2e6b4f", "not_met": "#b3261e", "check": "#8a6d1f"}
    parts = []
    for status in ("not_met", "check", "met"):
        rows = [r for r in res["results"] if r["status"] == status]
        if not rows:
            continue
        parts.append("<h2 style='color:{}'>{} · {}</h2><table><tr><th>{}</th><th>{}</th><th>{}</th><th>{}</th></tr>".format(
            colors[status], L[status], len(rows), L["area"], L["rule"], L["measured"], L["fix"]))
        for r in rows:
            parts.append("<tr><td>{}</td><td>{}<div class=q>{}</div></td><td>{}</td><td>{}</td></tr>".format(
                html.escape(r.get("area", "")), html.escape(r["rule"]), html.escape(r.get("quote", "")),
                html.escape(r["measured"]), html.escape(r["fix"] or "–")))
        parts.append("</table>")
    return ("<!doctype html><html lang='{}'><meta charset='utf-8'><title>{}</title><style>"
            "body{{font:16px/1.5 Georgia,'Source Serif 4',serif;max-width:1000px;margin:40px auto;color:#15202b;padding:0 20px}}"
            "h1{{font-size:30px;border-bottom:2px solid #15202b;padding-bottom:8px}}h2{{font-size:20px;margin-top:32px}}"
            "table{{border-collapse:collapse;width:100%;font:14px/1.45 system-ui,sans-serif}}"
            "th,td{{text-align:left;vertical-align:top;padding:8px;border-bottom:1px solid #d9d9d9}}th{{border-bottom:1px solid #15202b}}"
            ".q{{color:#5b6b82;font-style:italic;margin-top:4px}}.tally{{font:15px system-ui,sans-serif;color:#5b6b82}}"
            "</style><h1>{}</h1><p class=tally>{}: {} · {}</p><p class=tally>{}: {} · {}: {} · {}: {}</p>{}<p class=tally>{}</p>").format(
        res["language"], L["title"], L["title"], L["source"], html.escape(res["source"]), html.escape(Path(res["file"]).name),
        L["met"], t.get("met", 0), L["not_met"], t.get("not_met", 0), L["check"], t.get("check", 0), "".join(parts), L["note"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("measure")
    a.add_argument("docx")
    c = sub.add_parser("check")
    c.add_argument("docx")
    c.add_argument("--rules", required=True)
    c.add_argument("--regulation", help="the regulation as plain text: every rule's quote must be in it")
    c.add_argument("--out", required=True, help="path without extension: writes .md, .html and .json")
    args = ap.parse_args(argv)
    m = measure(Path(args.docx))
    if args.cmd == "measure":
        print(json.dumps(m, ensure_ascii=False, indent=2))
        return 0
    spec = json.loads(Path(args.rules).read_text(encoding="utf-8"))
    reg = Path(args.regulation).read_text(encoding="utf-8") if args.regulation else None
    res = check(m, spec, reg)
    for e in res["errors"]:
        print("  ERROR: " + e)
    if res["errors"]:
        return 2
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".md").write_text(render_md(res), encoding="utf-8")
    out.with_suffix(".html").write_text(render_html(res), encoding="utf-8")
    out.with_suffix(".json").write_text(json.dumps(dict(res, measures=m), ensure_ascii=False, indent=2), encoding="utf-8")
    print(render_md(res))
    return 1 if res["tally"].get("not_met") else 0


if __name__ == "__main__":
    sys.exit(main())
