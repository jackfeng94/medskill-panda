#!/usr/bin/env python3
"""List the figures and tables of the source papers, crop them and extract table rows, so the plan
can put the paper's own evidence on slides instead of retelling it.

  python source_inventory.py SOURCE [SOURCE ...] -o <talk>/figures/source [--dpi 200] [--json]

SOURCE is a file or a folder: PDF, DOCX, PPTX, PNG/JPG. Writes to the output folder:

  inventory.json   {"sources": [...], "items": [...], "notes": [...]}
  inventory.md     one row per item: ID, label, source and page, caption, image, table size
  F2.png, T1.png   crops of each figure and table (PDF: rendered at --dpi; DOCX/PPTX: the
                   embedded picture as stored)
  T1.json          a table's rows as {"columns": [...], "rows": [[...]]}, ready for a `table` slide

IDs follow the paper when there is one source (Figure 2 -> F2, Table 1 -> T1, Figure S1 -> FS1);
with several sources they are numbered in order. Cropping a PDF needs PyMuPDF (pip install pymupdf);
without it, captions and pages are still listed (pypdf), and pdf_figures.py can crop by hand.
When PyMuPDF is missing, the notes give the install command for this Python; ask the user before
running it (it changes their Python environment), then run the inventory again. Never install
without a yes. A crop is a starting point: look at it, and re-crop with `pdf_figures.py raster` when it cut too
much or too little. Credits and licences are still recorded in figures/manifest.json.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CAPTION = re.compile(r"^\s*(?P<kind>Figure|Fig\.?|Table|Hình|Bảng|Supplementary\s+Figure|Supplementary\s+Table)"
                     r"\s*(?P<num>S?\d{1,2}[A-Za-z]?)\b\s*(?P<sep>[.:|—–-]?)", re.I)
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff", ".bmp"}
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "rel": "http://schemas.openxmlformats.org/package/2006/relationships"}
MAX_CAPTION = 1500


def _kind(word: str) -> str:
    return "table" if re.search(r"table|bảng", word, re.I) else "figure"


def _clean(text) -> str:
    return " ".join(str(text or "").split())


def _caption(text):
    """(kind, number, score) when text starts like a caption; in-text mentions score lower."""
    m = CAPTION.match(text or "")
    if not m:
        return None
    rest = text[m.end():].lstrip()
    score = 2 if m.group("sep") else 1 if rest[:1].isupper() else 0
    if re.match(r"(?:shows|show|and|in|of|was|were|is|are|cho thấy)\b", rest, re.I):
        score = 0
    num = m.group("num").upper()
    if re.search(r"supplementary", m.group("kind"), re.I) and not num.startswith("S"):
        num = "S" + num
    return _kind(m.group("kind")), num, score


def install_command() -> str:
    """The command that installs PyMuPDF into the Python running this script."""
    exe = sys.executable or "python"
    return (f'"{exe}"' if " " in exe else exe) + " -m pip install pymupdf"


def _fitz():
    for name in ("pymupdf", "fitz"):
        try:
            return __import__(name)
        except ImportError:
            continue
    return None


# ------------------------------------------------------------------ PDF

def _union(a, b):
    return [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]


def _overlap_x(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 0.2 * min(a[2] - a[0], b[2] - b[0])


def _clusters(rects, gap=8.0):
    boxes = [list(r) for r in rects]
    changed = True
    while changed:
        changed = False
        out = []
        while boxes:
            b = boxes.pop()
            i = 0
            while i < len(boxes):
                o = boxes[i]
                if not (o[0] > b[2] + gap or o[2] < b[0] - gap or o[1] > b[3] + gap or o[3] < b[1] - gap):
                    b = _union(b, boxes.pop(i))
                    changed = True
                else:
                    i += 1
            out.append(b)
        boxes = out
    return boxes


def _grow(cands, cap, above, limit=140.0):
    """The block of graphics nearest the caption, above it (figures) or below it (tables)."""
    if above:
        near = sorted((b for b in cands if b[3] <= cap[1] + 6 and _overlap_x(b, cap)), key=lambda b: -b[3])
        if not near or cap[1] - near[0][3] > limit:
            return None
    else:
        near = sorted((b for b in cands if b[1] >= cap[3] - 6 and _overlap_x(b, cap)), key=lambda b: b[1])
        if not near or near[0][1] - cap[3] > limit:
            return None
    region = list(near[0])
    for b in near[1:]:
        if (above and b[3] >= region[1] - 24) or (not above and b[1] <= region[3] + 24):
            region = _union(region, b)
    return region


def _pdf_items(path: Path, out: Path, dpi: int, notes: list) -> list:
    fitz = _fitz()
    if fitz is None:
        return _pdf_captions_only(path, notes)
    items = []
    doc = fitz.open(str(path))
    for pno, page in enumerate(doc, 1):
        W, H = page.rect.width, page.rect.height
        blocks = [b for b in page.get_text("blocks") if b[6] == 0]
        caps = []
        for b in blocks:
            c = _caption(b[4])
            if c:
                caps.append((c, [b[0], b[1], b[2], b[3]], _clean(b[4])[:MAX_CAPTION]))
        if not caps:
            continue
        cands = []
        for info in page.get_image_info():
            r = info.get("bbox")
            if r and (r[2] - r[0]) > 30 and (r[3] - r[1]) > 30:
                cands.append(list(r))
        rects = []
        for d in page.get_drawings():
            r = d.get("rect")
            if r is None or (r.width > 0.95 * W and r.height > 0.9 * H):
                continue
            rects.append([r.x0, r.y0, r.x1, r.y1])
        cands += [b for b in _clusters(rects) if (b[2] - b[0]) > 40 and (b[3] - b[1]) > 25]
        try:
            tables = list(page.find_tables().tables)
        except Exception:  # older PyMuPDF has no table finder
            tables = []
        for (kind, num, score), cap, text in caps:
            region, rows = None, None
            if kind == "table":
                best = None
                for t in tables:
                    bb = list(t.bbox)
                    dist = bb[1] - cap[3] if bb[1] >= cap[3] - 6 else cap[1] - bb[3] + 60
                    if dist < 200 and (best is None or dist < best[0]):
                        best = (dist, bb, t)
                if best:
                    region = best[1]
                    try:
                        rows = [[_clean(c) for c in r] for r in best[2].extract()]
                    except Exception:
                        rows = None
                region = region or _grow(cands, cap, above=False) or _grow(cands, cap, above=True)
            else:
                region = _grow(cands, cap, above=True) or _grow(cands, cap, above=False)
            if region:
                # Axis labels and panel letters are text just outside the line art.
                pad = [region[0] - 14, region[1] - 8, region[2] + 14, region[3] + 8]
                for b in blocks:
                    if b[3] - b[1] < 40 and not (b[0] > pad[2] or b[2] < pad[0] or b[1] > pad[3] or b[3] < pad[1]) \
                            and not _caption(b[4]):
                        region = _union(region, [b[0], b[1], b[2], b[3]])
                if kind == "figure" and region[3] > cap[1] and region[1] < cap[1]:
                    region[3] = cap[1] - 1
                region = [max(0, region[0] - 4), max(0, region[1] - 4), min(W, region[2] + 4), min(H, region[3] + 4)]
            items.append({"kind": kind, "num": num, "score": score, "source": path.name, "page": pno,
                          "caption": text, "rect": [round(v, 1) for v in region] if region else None,
                          "_render": (page, region) if region else None, "rows": rows})
    keep = {}
    for it in items:  # one entry per figure/table: the caption-like mention wins over in-text ones
        key = (it["kind"], it["num"])
        if key not in keep or it["score"] > keep[key]["score"] or \
                (it["score"] == keep[key]["score"] and it["rect"] and not keep[key]["rect"]):
            keep[key] = it
    chosen = [it for it in items if keep.get((it["kind"], it["num"])) is it and it["score"] > 0]
    for it in chosen:
        it["_dpi"] = dpi
    if not chosen:
        notes.append(f"{path.name}: no figure or table captions found")
    return chosen


def _pdf_captions_only(path: Path, notes: list) -> list:
    try:
        from pypdf import PdfReader
    except ImportError:
        notes.append(f"{path.name}: install pymupdf (or pypdf) to read PDF sources")
        return []
    notes.append(f"{path.name}: PyMuPDF is not installed, so captions are listed without crops. "
                 f"Ask the user before installing it: {install_command()}")
    items, seen = [], set()
    for pno, page in enumerate(PdfReader(str(path)).pages, 1):
        for line in (page.extract_text() or "").splitlines():
            c = _caption(line)
            if c and c[2] > 0 and (c[0], c[1]) not in seen:
                seen.add((c[0], c[1]))
                items.append({"kind": c[0], "num": c[1], "score": c[2], "source": path.name, "page": pno,
                              "caption": _clean(line)[:MAX_CAPTION], "rect": None, "rows": None})
    return items


# ------------------------------------------------------------------ DOCX / PPTX

def _rels(z: zipfile.ZipFile, part: str) -> dict:
    folder, name = part.rsplit("/", 1)
    rel = f"{folder}/_rels/{name}.rels"
    if rel not in z.namelist():
        return {}
    out = {}
    for r in ET.fromstring(z.read(rel)).findall("rel:Relationship", NS):
        target = r.get("Target", "")
        if not target.startswith("http"):
            target = str(Path(folder, target)).replace("\\", "/")
            parts = []
            for seg in target.split("/"):
                if seg == "..":
                    parts and parts.pop()
                else:
                    parts.append(seg)
            target = "/".join(parts)
        out[r.get("Id")] = target
    return out


def _table_rows(tbl, cell_tag, para_tag) -> list:
    rows = []
    for tr in tbl.iter(cell_tag[0]):
        rows.append([_clean("".join(t.text or "" for t in tc.iter(para_tag))) for tc in tr.iter(cell_tag[1])])
    return rows


def _docx_items(path: Path, notes: list) -> list:
    items = []
    with zipfile.ZipFile(path) as z:
        rels = _rels(z, "word/document.xml")
        body = ET.fromstring(z.read("word/document.xml")).find("w:body", NS)
        seq = []  # ("image", part) | ("table", rows) | ("caption", text)
        for el in list(body):
            tag = el.tag.split("}")[1]
            if tag == "tbl":
                seq.append(("table", _table_rows(el, (f"{{{NS['w']}}}tr", f"{{{NS['w']}}}tc"), f"{{{NS['w']}}}t")))
                continue
            for blip in el.iter(f"{{{NS['a']}}}blip"):
                part = rels.get(blip.get(f"{{{NS['r']}}}embed"))
                if part:
                    seq.append(("image", part))
            text = _clean("".join(t.text or "" for t in el.iter(f"{{{NS['w']}}}t")))
            if _caption(text):
                seq.append(("caption", text))
        used = set()
        for i, (what, val) in enumerate(seq):
            if what != "caption":
                continue
            kind, num, score = _caption(val)
            want = "table" if kind == "table" else "image"
            order = range(i + 1, len(seq)) if kind == "table" else range(i - 1, -1, -1)
            hit = next((j for j in order if seq[j][0] == want and j not in used), None)
            if hit is None:  # captions on the other side
                order = range(i - 1, -1, -1) if kind == "table" else range(i + 1, len(seq))
                hit = next((j for j in order if seq[j][0] == want and j not in used), None)
            item = {"kind": kind, "num": num, "score": score, "source": path.name, "page": None,
                    "caption": val[:MAX_CAPTION], "rect": None, "rows": None}
            if hit is not None and abs(hit - i) <= 3:
                used.add(hit)
                if want == "table":
                    item["rows"] = seq[hit][1]
                else:
                    item["_blob"] = z.read(seq[hit][1])
                    item["_ext"] = Path(seq[hit][1]).suffix.lower()
            items.append(item)
        n = 0
        for j, (what, val) in enumerate(seq):  # pictures and tables without a caption
            if j in used or what == "caption":
                continue
            n += 1
            item = {"kind": "table" if what == "table" else "figure", "num": f"x{n}", "score": 1,
                    "source": path.name, "page": None, "caption": "(no caption)", "rect": None, "rows": None}
            if what == "table":
                item["rows"] = val
            else:
                item["_blob"], item["_ext"] = z.read(val), Path(val).suffix.lower()
            items.append(item)
    return [i for i in items if i["score"] > 0]


def _pptx_items(path: Path, notes: list) -> list:
    items = []
    with zipfile.ZipFile(path) as z:
        slides = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                        key=lambda n: int(re.findall(r"\d+", n)[-1]))
        for sno, part in enumerate(slides, 1):
            rels = _rels(z, part)
            root = ET.fromstring(z.read(part))
            k = 0
            for blip in root.iter(f"{{{NS['a']}}}blip"):
                target = rels.get(blip.get(f"{{{NS['r']}}}embed"))
                if target and target in z.namelist() and Path(target).suffix.lower() in IMAGES:
                    k += 1
                    items.append({"kind": "figure", "num": f"s{sno}.{k}", "score": 1, "source": path.name,
                                  "page": sno, "caption": f"Picture {k} on slide {sno}", "rect": None, "rows": None,
                                  "_blob": z.read(target), "_ext": Path(target).suffix.lower()})
            for t, tbl in enumerate(root.iter(f"{{{NS['a']}}}tbl"), 1):
                items.append({"kind": "table", "num": f"s{sno}.{t}", "score": 1, "source": path.name, "page": sno,
                              "caption": f"Table {t} on slide {sno}", "rect": None,
                              "rows": _table_rows(tbl, (f"{{{NS['a']}}}tr", f"{{{NS['a']}}}tc"), f"{{{NS['a']}}}t")})
    return items


# ------------------------------------------------------------------ main

def collect(sources) -> list:
    files = []
    for s in sources:
        p = Path(s)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.is_file() and not f.name.startswith((".", "~$")))
        elif p.is_file():
            files.append(p)
    return [f for f in files if f.suffix.lower() in {".pdf", ".docx", ".pptx"} | IMAGES]


def inventory(sources, out: Path, dpi: int = 200) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    notes, items, used_sources = [], [], []
    for f in collect(sources):
        ext = f.suffix.lower()
        try:
            if ext == ".pdf":
                found = _pdf_items(f, out, dpi, notes)
            elif ext == ".docx":
                found = _docx_items(f, notes)
            elif ext == ".pptx":
                found = _pptx_items(f, notes)
            else:
                found = [{"kind": "figure", "num": f"i{len(used_sources) + 1}", "score": 1, "source": f.name,
                          "page": None, "caption": f.stem, "rect": None, "rows": None,
                          "_blob": f.read_bytes(), "_ext": ext}]
        except (OSError, zipfile.BadZipFile, ET.ParseError, KeyError, ValueError, RuntimeError) as exc:
            notes.append(f"{f.name}: could not be read ({type(exc).__name__}: {exc})")
            continue
        used_sources.append(f.name)
        items += found
    keys = [(i["kind"], i["num"]) for i in items]
    paper_ids = len(set(keys)) == len(keys) and all(re.match(r"S?\d", i["num"]) for i in items)
    counters = {"figure": 0, "table": 0}
    result = []
    for it in items:
        letter = "T" if it["kind"] == "table" else "F"
        counters[it["kind"]] += 1
        ident = letter + (it["num"] if paper_ids else str(counters[it["kind"]]))
        label = ("Table " if it["kind"] == "table" else "Figure ") + it["num"] \
            if re.match(r"S?\d", it["num"]) else it["caption"]
        entry = {"id": ident, "kind": it["kind"], "label": label, "source": it["source"], "page": it["page"],
                 "caption": it["caption"], "rect": it["rect"], "image": None, "table": None}
        if it.get("_render"):
            page, region = it["_render"]
            pix = page.get_pixmap(clip=region, dpi=it.get("_dpi", dpi))
            pix.save(str(out / f"{ident}.png"))
            entry["image"] = f"{ident}.png"
        elif it.get("_blob"):
            name = f"{ident}{it['_ext'] if it['_ext'] in IMAGES else '.png'}"
            (out / name).write_bytes(it["_blob"])
            entry["image"] = name
        rows = [r for r in (it.get("rows") or []) if any(c for c in r)]
        if rows:
            width = max(len(r) for r in rows)
            rows = [r + [""] * (width - len(r)) for r in rows]
            (out / f"{ident}.json").write_text(json.dumps({"columns": rows[0], "rows": rows[1:]}, ensure_ascii=False,
                                                          indent=1), encoding="utf-8")
            entry["table"] = {"file": f"{ident}.json", "rows": len(rows) - 1, "columns": width}
        result.append(entry)
    data = {"sources": used_sources, "items": result, "notes": notes}
    (out / "inventory.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "inventory.md").write_text(markdown(data), encoding="utf-8")
    return data


def markdown(data: dict) -> str:
    lines = ["# Source figures and tables", "",
             "Name these IDs in plan.md (Source column) and as `from_source` on the slide. Image paths are",
             "relative to this folder; from build/deck.json use `../figures/source/<file>`.", "",
             "| ID | Label | Source, page | Caption | Image | Table |", "|----|-------|--------------|---------|-------|-------|"]
    for i in data["items"]:
        cap = i["caption"].replace("|", "/")
        cap = cap if len(cap) <= 120 else cap[:119] + "…"
        where = i["source"] + (f", p. {i['page']}" if i["page"] else "")
        table = f"{i['table']['rows']} × {i['table']['columns']} ({i['table']['file']})" if i["table"] else "–"
        lines.append(f"| {i['id']} | {i['label']} | {where} | {cap} | {i['image'] or 'not cropped'} | {table} |")
    if data["notes"]:
        lines += ["", "Notes:"] + [f"- {n}" for n in data["notes"]]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sources", nargs="+")
    ap.add_argument("-o", "--out", required=True, help="output folder, usually <talk>/figures/source")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not collect(a.sources):
        print("no PDF, DOCX, PPTX or image found in the given sources", file=sys.stderr)
        return 1
    data = inventory(a.sources, Path(a.out), a.dpi)
    if a.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(markdown(data), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
