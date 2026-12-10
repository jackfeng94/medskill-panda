#!/usr/bin/env python3
"""Take stock of an old PowerPoint before it is rebuilt, and check that the rebuild kept its numbers.

  python makeover.py inventory old.pptx --out makeover/old          # inventory.json + media/
  python makeover.py compare old.pptx new.pptx [--allow allow.json] [--json]

inventory  For each slide: title, paragraphs with their outline level, tables, charts (with their
           data), pictures (saved to media/, with a flag when the picture was stretched), speaker
           notes, word count, the smallest font size, and every number on the slide. Deck-level
           problems (crowded slides, small text, stretched pictures, too many colours) are listed
           so the rebuild can fix them.
compare    Every number on the old deck (slides, tables, charts and notes) must still be in the new
           deck (a .pptx or a deck.json for pptx_from_spec.py). A number that was dropped on purpose
           goes in allow.json as {"dropped": [{"number": "12.5", "why": "duplicate of slide 4"}]}.
           Exit 1 when a number went missing without a reason.

Requires python-pptx. Standard library otherwise; Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WORDS_PER_SLIDE = 60      # more than this on one slide reads as a document
MIN_PT = 18               # the plugin's floor for body text
STRETCH = 0.05            # picture aspect off by more than 5 % = stretched
MAX_COLOURS = 6

# 12  12.5  12,5  1,234  1.234,5  45%  0.003  p<0.05 → "0.05"; a leading minus or ± stays outside.
NUMBER = re.compile(r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)(\s?%)?(?![\w])")


def numbers(text: str) -> list[str]:
    """Numbers worth keeping: anything with a decimal or a %, and integers of 10 or more.

    Single-digit integers are list markers, slide numbers and counts like "3 groups"; they are
    left out so the check is about data, not wording.
    """
    out = []
    for m in NUMBER.finditer(text or ""):
        raw, pct = m.group(1), m.group(2)
        if not pct and re.fullmatch(r"\d", raw):
            continue
        out.append(raw + ("%" if pct else ""))
    return out


def variants(token: str) -> set:
    """Spellings of one number: 3,5 and 3.5 are the same value; 1,234 and 1.234 and 1234 too."""
    pct = token.endswith("%")
    core = token.rstrip("%")
    forms = {core, core.replace(",", "."), core.replace(".", ",")}
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", core):
        forms.add(re.sub(r"[.,]", "", core))
    if re.fullmatch(r"\d{4,}", core):
        n = int(core)
        forms |= {"{:,}".format(n), "{:,}".format(n).replace(",", "."), "{:,}".format(n).replace(",", " ")}
    if re.fullmatch(r"\d+[.,]\d+", core):
        whole, frac = re.split(r"[.,]", core)
        forms |= {whole + "." + frac, whole + "," + frac}
        stripped = frac.rstrip("0")
        if stripped != frac:
            forms |= {whole + "." + stripped, whole + "," + stripped} if stripped else {whole}
    return {f + ("%" if pct else "") for f in forms} | ({f for f in forms} if pct else set())


# ---------------------------------------------------------------- reading a deck

def _pptx():
    try:
        from pptx import Presentation  # noqa: F401
        from pptx.util import Emu  # noqa: F401
    except ImportError:
        sys.exit("python-pptx is needed: pip install python-pptx")
    import pptx
    return pptx


def _shape_text(shape) -> list[dict]:
    paras = []
    if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
        for p in shape.text_frame.paragraphs:
            text = "".join(r.text for r in p.runs) or p.text
            if text.strip():
                sizes = [r.font.size.pt for r in p.runs if r.font.size is not None]
                paras.append({"text": text.strip(), "level": p.level, "pt": min(sizes) if sizes else None})
    return paras


def _colours(shape, seen: set) -> None:
    try:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                for r in p.runs:
                    c = r.font.color
                    if c is not None and c.type is not None and getattr(c, "rgb", None) is not None:
                        seen.add(str(c.rgb))
    except (AttributeError, TypeError, ValueError):
        pass
    try:
        fill = shape.fill
        if fill.type == 1 and fill.fore_color.type is not None:  # solid
            seen.add(str(fill.fore_color.rgb))
    except (AttributeError, TypeError, ValueError, NotImplementedError):
        pass


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "evidence-audit" / "scripts"))
try:
    from deck_text import _pptx_chrome as chrome  # footers, page numbers, credit lines
except ImportError:  # the skill copied on its own
    def chrome(shp):
        return False


def _walk(shapes):
    for shp in shapes:
        if shp.shape_type == 6:  # group
            yield from _walk(shp.shapes)
        else:
            yield shp


def _chart(shape) -> dict:
    ch = shape.chart
    out = {"type": str(ch.chart_type).split(".")[-1].split(" ")[0], "categories": [], "series": []}
    try:
        out["categories"] = [str(c) for c in ch.plots[0].categories]
    except (IndexError, AttributeError, TypeError):
        pass
    for plot in ch.plots:
        for s in plot.series:
            try:
                vals = list(s.values)
            except (AttributeError, TypeError):
                vals = []
            out["series"].append({"name": s.name, "values": vals})
    return out


def _fmt(v) -> str:
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def read_pptx(path: Path, media: Path | None = None) -> dict:
    pptx = _pptx()
    prs = pptx.Presentation(str(path))
    slides, colours = [], set()
    for i, slide in enumerate(prs.slides, 1):
        s = {"slide": i, "layout": slide.slide_layout.name, "title": "", "paragraphs": [], "tables": [],
             "charts": [], "pictures": [], "notes": "", "words": 0, "min_pt": None, "numbers": []}
        title_shape = slide.shapes.title
        for shp in _walk(slide.shapes):
            _colours(shp, colours)
            if shp is title_shape or (title_shape is not None and shp.shape_id == title_shape.shape_id):
                s["title"] = (shp.text_frame.text if shp.has_text_frame else "").strip()
                continue
            if getattr(shp, "has_table", False) and shp.has_table:
                s["tables"].append([[c.text.strip() for c in row.cells] for row in shp.table.rows])
            elif getattr(shp, "has_chart", False) and shp.has_chart:
                s["charts"].append(_chart(shp))
            elif shp.shape_type == 13:  # picture
                pic = {"name": shp.name, "file": None, "stretched": False}
                try:
                    from PIL import Image
                    import io
                    blob = shp.image.blob
                    with Image.open(io.BytesIO(blob)) as im:
                        w, h = im.size
                    crop_w = 1 - (shp.crop_left or 0) - (shp.crop_right or 0)
                    crop_h = 1 - (shp.crop_top or 0) - (shp.crop_bottom or 0)
                    native = (w * crop_w) / max(h * crop_h, 1)
                    shown = shp.width / max(shp.height, 1)
                    pic["aspect_shown"] = round(shown, 3)
                    pic["aspect_native"] = round(native, 3)
                    pic["stretched"] = abs(shown / native - 1) > STRETCH
                    pic["pixels"] = [w, h]
                except Exception:  # noqa: BLE001 - Pillow missing or an odd image: skip the measure
                    blob = getattr(getattr(shp, "image", None), "blob", None)
                if media is not None and blob:
                    media.mkdir(parents=True, exist_ok=True)
                    ext = getattr(shp.image, "ext", "png")
                    f = media / "s{:02d}-{}.{}".format(i, len(s["pictures"]) + 1, ext)
                    f.write_bytes(blob)
                    pic["file"] = str(f)
                s["pictures"].append(pic)
            elif chrome(shp):
                s.setdefault("chrome", []).extend(p["text"] for p in _shape_text(shp))
            else:
                s["paragraphs"].extend(_shape_text(shp))
        if not s["title"] and s["paragraphs"]:
            s["title"] = s["paragraphs"].pop(0)["text"]
        if slide.has_notes_slide:
            s["notes"] = slide.notes_slide.notes_text_frame.text.strip()
        body = " ".join([s["title"]] + [p["text"] for p in s["paragraphs"]] +
                        [c for t in s["tables"] for row in t for c in row])
        s["words"] = len(body.split())
        sizes = [p["pt"] for p in s["paragraphs"] if p["pt"]]
        s["min_pt"] = min(sizes) if sizes else None
        chart_vals = " ".join(_fmt(v) for c in s["charts"] for se in c["series"] for v in se["values"] if v is not None)
        s["numbers"] = numbers(" ".join([body, chart_vals, s["notes"]] + s.get("chrome", [])))
        slides.append(s)
    return {"file": str(path), "slides": slides, "colours": sorted(colours),
            "size_in": [round(prs.slide_width / 914400, 2), round(prs.slide_height / 914400, 2)]}


def problems(inv: dict) -> list[str]:
    out = []
    w, h = inv.get("size_in", [13.33, 7.5])
    if w and h and abs(w / h - 16 / 9) > 0.05:
        out.append("Slides are {}×{} in (not 16:9); the rebuild uses 16:9 unless the template says otherwise.".format(w, h))
    for s in inv["slides"]:
        n = s["slide"]
        if s["words"] > WORDS_PER_SLIDE:
            out.append("Slide {}: {} words; split it or move detail to the notes.".format(n, s["words"]))
        if s["min_pt"] and s["min_pt"] < MIN_PT:
            out.append("Slide {}: text at {:g} pt (under {} pt).".format(n, s["min_pt"], MIN_PT))
        for p in s["pictures"]:
            if p.get("stretched"):
                out.append("Slide {}: picture {} is stretched (shown {} vs real {}).".format(
                    n, p["name"], p.get("aspect_shown"), p.get("aspect_native")))
        if not s["notes"]:
            out.append("Slide {}: no speaker notes.".format(n))
    if len(inv.get("colours", [])) > MAX_COLOURS:
        out.append("{} different colours in text and fills; keep one accent and greys.".format(len(inv["colours"])))
    return out


def deck_json_text(spec: dict) -> list[dict]:
    """Strings of a deck.json, slide by slide, for compare."""
    slides = []
    for i, sl in enumerate(spec.get("slides", []), 1):
        bits = []

        def walk(v):
            if isinstance(v, str):
                bits.append(v)
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                bits.append(_fmt(v))
            elif isinstance(v, list):
                for x in v:
                    walk(x)
            elif isinstance(v, dict):
                for k, x in v.items():
                    if k not in ("image", "x", "y", "w", "h", "at", "split", "col_widths", "level", "id",
                                 "from", "to", "from_side", "to_side", "layout", "section", "current", "minutes"):
                        walk(x)
        walk(sl)
        slides.append({"slide": i, "text": " ".join(bits)})
    return slides


def all_numbers(path: Path) -> list[dict]:
    """[{slide, numbers}] for a .pptx or a deck.json."""
    if path.suffix.lower() == ".json":
        spec = json.loads(path.read_text(encoding="utf-8"))
        return [{"slide": s["slide"], "numbers": numbers(s["text"])} for s in deck_json_text(spec)]
    inv = read_pptx(path)
    return [{"slide": s["slide"], "numbers": s["numbers"]} for s in inv["slides"]]


def compare(old: Path, new: Path, allow: dict | None = None) -> dict:
    old_n = all_numbers(old)
    new_n = all_numbers(new)
    found = {}
    for s in new_n:
        for tok in s["numbers"]:
            for v in variants(tok):
                found.setdefault(v, s["slide"])
    dropped = {}
    for d in (allow or {}).get("dropped", []):
        for v in variants(str(d.get("number", ""))):
            dropped[v] = d.get("why", "")
    missing, excused, kept = [], [], 0
    for s in old_n:
        for tok in s["numbers"]:
            vs = variants(tok)
            if any(v in found for v in vs):
                kept += 1
            elif any(v in dropped and dropped[v] for v in vs):
                excused.append({"slide": s["slide"], "number": tok,
                                "why": next(dropped[v] for v in vs if v in dropped and dropped[v])})
            else:
                missing.append({"slide": s["slide"], "number": tok})
    return {"old_slides": len(old_n), "new_slides": len(new_n), "kept": kept,
            "dropped_with_reason": excused, "missing": missing, "ok": not missing}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inventory")
    a.add_argument("deck")
    a.add_argument("--out", required=True, help="folder for inventory.json and media/")
    c = sub.add_parser("compare")
    c.add_argument("old")
    c.add_argument("new", help="the rebuilt .pptx or its deck.json")
    c.add_argument("--allow", help="JSON listing numbers dropped on purpose, each with a reason")
    c.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.cmd == "inventory":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        inv = read_pptx(Path(args.deck), out / "media")
        inv["problems"] = problems(inv)
        (out / "inventory.json").write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")
        n_num = sum(len(s["numbers"]) for s in inv["slides"])
        print("{} slides, {} numbers, {} pictures -> {}".format(
            len(inv["slides"]), n_num, sum(len(s["pictures"]) for s in inv["slides"]), out / "inventory.json"))
        for p in inv["problems"]:
            print("  - " + p)
        return 0

    allow = json.loads(Path(args.allow).read_text(encoding="utf-8")) if args.allow else None
    res = compare(Path(args.old), Path(args.new), allow)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print("{} -> {} slides; {} numbers kept, {} dropped with a reason, {} missing".format(
            res["old_slides"], res["new_slides"], res["kept"], len(res["dropped_with_reason"]), len(res["missing"])))
        for m in res["missing"]:
            print("  MISSING  slide {}: {}".format(m["slide"], m["number"]))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
