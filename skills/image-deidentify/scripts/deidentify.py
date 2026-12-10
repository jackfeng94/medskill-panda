#!/usr/bin/env python3
"""Find and cover patient identifiers burned into images: CT/MRI frames, endoscopy captures,
screenshots of the hospital information system, photos of request forms.

  python deidentify.py scan  <image | folder | deck.pptx | doc.docx> --out deid/
  python deidentify.py redact <same input> --scan deid/scan.json --out deid/clean [--boxes boxes.json] [--all-text]

scan    Reads the text in every picture with Tesseract OCR and flags lines that look like
        identifiers: labels (Họ tên, PID, Mã BN, Số BA, Ngày sinh, BHYT, Name, MRN, DOB…), dates,
        long ID numbers, phone numbers, names written in capitals the way PACS prints them
        (NGUYEN VAN A, DOE^JOHN). It also lists metadata (EXIF, PNG text, DICOM headers) that
        can carry the same data. Writes scan.json, scan.md and review.html (every picture with
        its flagged boxes, for a person to look at).
redact  Covers the flagged boxes (and the boxes in boxes.json, and with --all-text every line of
        text) with solid black, drops all metadata, and writes clean copies: a folder of images,
        or a new .pptx/.docx with the pictures replaced. Then scans the clean copies again.

OCR finds printed text, not faces, tattoos or handwriting, and can miss small or low-contrast
text: the report never calls a picture safe, only "no identifier found by OCR"; a person
checks review.html. Without Tesseract every picture is "cannot verify".

Python 3.8+, Pillow; Tesseract (with the Vietnamese language data when available) on PATH or in
its usual install folder. pydicom, when installed, is used for .dcm files.
"""
from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif", ".webp"}
CONTAINERS = {".pptx": "ppt/media/", ".docx": "word/media/", ".xlsx": "xl/media/"}
PAD = 4

# Labels are matched without accents and in lower case.
LABELS = [
    "ho ten", "ho va ten", "ten benh nhan", "ten bn", "benh nhan", "nguoi benh", "ma bn", "ma benh nhan",
    "ma nb", "ma y te", "so ba", "so benh an", "so vao vien", "so luu tru", "ngay sinh", "nam sinh", "dia chi",
    "so dien thoai", "dien thoai", "sdt", "bhyt", "the bhyt", "cccd", "cmnd", "can cuoc",
    "patient name", "patient id", "pat id", "name", "pid", "mrn", "hospital number", "hosp no", "dob",
    "date of birth", "birth date", "address", "phone", "tel", "accession", "acc no", "acc#",
]
SURNAMES = {"nguyen", "tran", "le", "pham", "hoang", "huynh", "phan", "vu", "vo", "dang", "bui", "do", "ho",
            "ngo", "duong", "ly", "dinh", "truong", "lam", "mai", "trinh", "doan", "luong", "luu", "ha", "cao",
            "chau", "ta", "quach", "to", "thai", "la", "kieu", "tang"}
DATE = re.compile(r"\b(?:\d{1,2}[/.\-]\d{1,2}[/.\-](?:19|20)\d{2}|(?:19|20)\d{2}[/.\-]\d{1,2}[/.\-]\d{1,2}|"
                  r"(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01]))\b")
LONG_ID = re.compile(r"(?<![\d.,])[A-Z]{0,3}\d{6,}(?![\d.,])")
PHONE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.\-]?\d){8,10}(?!\d)")
DICOM_NAME = re.compile(r"\b[A-Z][A-Za-z\-]+\^[A-Z][A-Za-z\-]+")


def plain(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


# Words that are also ordinary prose ("bệnh nhân", "name", "address") count only as a label: followed by
# ":" or "#". Codes such as PID, MRN, DOB, BHYT count on their own.
STRONG = {"pid", "mrn", "dob", "bhyt", "cccd", "cmnd", "ma bn", "ma nb", "so ba", "accession", "acc no", "acc#", "sdt",
          "the bhyt", "hosp no", "pat id"}
_alt = "|".join(re.escape(l) for l in sorted(LABELS, key=len, reverse=True))
LABEL_RE = re.compile(r"(?:^|[^a-z0-9])(" + _alt + r")\s*[:#]")
STRONG_RE = re.compile(r"(?:^|[^a-z0-9])(" + "|".join(re.escape(l) for l in sorted(STRONG, key=len, reverse=True)) +
                       r")(?![a-z])")


def classify(text: str) -> list[str]:
    """Why a line of OCR text looks like an identifier (empty list: it does not)."""
    why = []
    p = plain(text)
    m = LABEL_RE.search(p) or STRONG_RE.search(p)
    if m:
        why.append("label '{}'".format(m.group(1)))
    if DATE.search(text):
        why.append("date")
    if LONG_ID.search(text):
        why.append("ID number")
    if PHONE.search(text):
        why.append("phone number")
    if DICOM_NAME.search(text):
        why.append("name (DICOM style)")
    words = re.findall(r"[^\W\d_]+", text)
    # Capitalised words starting with a common surname, as PACS and the HIS print them:
    # NGUYEN VAN A, TRẦN THỊ BÍCH. "Le Fort" (two words, not in capitals) is not a name.
    for i, w in enumerate(words):
        if plain(w) in SURNAMES and w[:1].isupper():
            run = 0
            for x in words[i:i + 5]:
                if not x[:1].isupper():
                    break
                run += 1
            if run >= 3 or (run == 2 and w.isupper() and len(w) > 1):
                why.append("name")
                break
    return why


# ---------------------------------------------------------------- OCR

def tesseract() -> str | None:
    exe = shutil.which("tesseract")
    if exe:
        return exe
    for place in (r"%ProgramFiles%\Tesseract-OCR\tesseract.exe", r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe",
                  "/opt/homebrew/bin/tesseract", "/usr/local/bin/tesseract"):
        p = os.path.expandvars(place)
        if os.path.isfile(p):
            return p
    return None


def languages(exe: str) -> str:
    try:
        out = subprocess.run([exe, "--list-langs"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return "eng"
    have = set(out.split())
    return "+".join(l for l in ("vie", "eng") if l in have) or "eng"


def ocr_lines(path: Path, exe: str, langs: str) -> list[dict]:
    """Lines of text with their boxes, from Tesseract's TSV output (on a 2x upscale for small text)."""
    from PIL import Image
    with Image.open(path) as f:
        im = f.copy()
    scale = 2 if max(im.size) < 1600 else 1
    work = im.convert("L")
    if scale > 1:
        work = work.resize((im.width * scale, im.height * scale))
    tmp = path.parent / ("._ocr_" + path.stem + ".png")
    work.save(tmp)
    try:
        res = subprocess.run([exe, str(tmp), "stdout", "-l", langs, "--psm", "11", "tsv"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass
    rows = [r.split("\t") for r in res.stdout.splitlines()[1:]]
    lines = {}
    for r in rows:
        if len(r) < 12 or not r[11].strip():
            continue
        try:
            conf = float(r[10])
        except ValueError:
            conf = -1
        if conf < 30:
            continue
        key = (r[2], r[3], r[4])  # block, paragraph, line
        x, y, w, h = (int(v) // scale for v in r[6:10])
        ln = lines.setdefault(key, {"words": [], "box": [x, y, x + w, y + h]})
        ln["words"].append(r[11])
        b = ln["box"]
        ln["box"] = [min(b[0], x), min(b[1], y), max(b[2], x + w), max(b[3], y + h)]
    out = []
    for ln in lines.values():
        x0, y0, x1, y1 = ln["box"]
        out.append({"text": " ".join(ln["words"]), "box": [x0, y0, x1 - x0, y1 - y0]})
    return out


def metadata(path: Path) -> list[str]:
    found = []
    if path.suffix.lower() == ".dcm":
        try:
            import pydicom
            ds = pydicom.dcmread(str(path), stop_before_pixels=True)
            for tag in ("PatientName", "PatientID", "PatientBirthDate", "PatientAddress", "InstitutionName",
                        "ReferringPhysicianName", "AccessionNumber", "OtherPatientIDs", "StudyDate"):
                if str(getattr(ds, tag, "") or "").strip():
                    found.append("DICOM " + tag)
        except ImportError:
            found.append("DICOM header (install pydicom to list it)")
        except Exception:  # noqa: BLE001 - a broken header is still a header
            found.append("DICOM header (unreadable)")
        return found
    try:
        from PIL import Image
        with Image.open(path) as im:
            exif = im.getexif()
            info = dict(im.info or {})
        if exif and len(exif):
            found.append("EXIF ({} fields)".format(len(exif)))
        for k in info:
            if k not in ("dpi", "gamma", "transparency", "srgb", "aspect", "jfif", "jfif_version", "jfif_unit",
                         "jfif_density", "progressive", "progression", "icc_profile", "adobe", "adobe_transform",
                         "interlace", "duration", "loop", "background", "compression", "exif"):
                found.append("metadata '{}'".format(k))
    except Exception:  # noqa: BLE001
        pass
    return found


# ---------------------------------------------------------------- inputs

def collect(src: Path, work: Path) -> list[dict]:
    """Pictures to check: [{"file": path on disk, "member": zip member or None, "name": shown name}]."""
    items = []
    ext = src.suffix.lower()
    if src.is_dir():
        for p in sorted(src.rglob("*")):
            if p.suffix.lower() in IMAGE_EXT | {".dcm"} and not p.name.startswith("._ocr_"):
                items.append({"file": str(p), "member": None, "name": str(p.relative_to(src))})
    elif ext in CONTAINERS:
        media = work / "media"
        media.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(src) as z:
            for m in z.namelist():
                if m.startswith(CONTAINERS[ext]) and Path(m).suffix.lower() in IMAGE_EXT | {".emf", ".wmf"}:
                    f = media / Path(m).name
                    f.write_bytes(z.read(m))
                    items.append({"file": str(f), "member": m, "name": m})
    elif ext in IMAGE_EXT or ext == ".dcm":
        items.append({"file": str(src), "member": None, "name": src.name})
    else:
        sys.exit("unsupported input: " + str(src))
    return items


def scan(src: Path, out: Path, ocr=None) -> dict:
    """ocr(path) -> lines; None uses Tesseract when installed."""
    out.mkdir(parents=True, exist_ok=True)
    exe = tesseract()
    langs = languages(exe) if exe else ""
    if ocr is None and exe:
        def ocr(p):
            return ocr_lines(p, exe, langs)
    results = []
    for it in collect(src, out):
        p = Path(it["file"])
        r = dict(it, metadata=metadata(p), lines=[], status="")
        if p.suffix.lower() in (".emf", ".wmf"):
            r["status"] = "cannot verify"
            r["note"] = "vector picture: open it and check by eye"
        elif p.suffix.lower() == ".dcm":
            r["status"] = "identifiers" if r["metadata"] else "cannot verify"
            r["note"] = "DICOM: export the frames as PNG without the header, then scan those"
        elif ocr is None:
            r["status"] = "cannot verify"
            r["note"] = "Tesseract OCR is not installed"
        else:
            try:
                lines = ocr(p)
            except Exception as e:  # noqa: BLE001
                lines, r["note"] = [], "OCR failed: {}".format(e)
            for ln in lines:
                ln["why"] = classify(ln["text"])
            r["lines"] = lines
            flagged = [ln for ln in lines if ln["why"]]
            r["status"] = ("identifiers" if flagged or r["metadata"] else
                           "text to review" if lines else "no text found")
            if r.get("note"):
                r["status"] = "cannot verify"
        results.append(r)
    report = {"input": str(src), "ocr": "tesseract ({})".format(langs) if exe else "not installed",
              "images": results, "counts": {}}
    for r in results:
        report["counts"][r["status"]] = report["counts"].get(r["status"], 0) + 1
    (out / "scan.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "scan.md").write_text(markdown(report), encoding="utf-8")
    (out / "review.html").write_text(review_html(report, out), encoding="utf-8")
    return report


def markdown(rep: dict) -> str:
    rows = ["# Identifiers in images", "", "Input: `{}` · OCR: {}".format(rep["input"], rep["ocr"]), ""]
    rows.append(" · ".join("{}: {}".format(k, v) for k, v in sorted(rep["counts"].items())))
    rows += ["", "| Image | Status | What was found |", "|---|---|---|"]
    for r in rep["images"]:
        found = ["{} (`{}`)".format(", ".join(ln["why"]), ln["text"][:40]) for ln in r["lines"] if ln.get("why")]
        found += r["metadata"]
        if r.get("note"):
            found.append(r["note"])
        rows.append("| {} | {} | {} |".format(r["name"], r["status"], "; ".join(found) or "-"))
    rows += ["", "OCR reads printed text only. Faces, tattoos, handwriting and very small text are not",
             "detected: look at every picture in review.html before the deck is shown."]
    return "\n".join(rows) + "\n"


def review_html(rep: dict, out: Path) -> str:
    cards = []
    for r in rep["images"]:
        src = os.path.relpath(r["file"], out).replace(os.sep, "/")
        boxes = ""
        try:
            from PIL import Image
            with Image.open(r["file"]) as im:
                w, h = im.size
            for ln in r["lines"]:
                x, y, bw, bh = ln["box"]
                cls = "flag" if ln.get("why") else "text"
                boxes += ('<i class="{}" style="left:{:.2f}%;top:{:.2f}%;width:{:.2f}%;height:{:.2f}%" title="{}"></i>'
                          .format(cls, 100 * x / w, 100 * y / h, 100 * bw / w, 100 * bh / h, html.escape(ln["text"])))
        except Exception:  # noqa: BLE001
            pass
        cards.append('<figure><div class="pic"><img src="{}" alt="">{}</div><figcaption><b>{}</b> · {}</figcaption></figure>'
                     .format(html.escape(src), boxes, html.escape(r["name"]), html.escape(r["status"])))
    return ("<!doctype html><meta charset='utf-8'><title>Review</title><style>"
            "body{font:15px/1.4 system-ui,sans-serif;margin:24px;color:#1a1a1a}"
            "figure{display:inline-block;vertical-align:top;width:300px;margin:0 16px 24px 0}"
            ".pic{position:relative}.pic img{width:100%;display:block;border:1px solid #ccc}"
            ".pic i{position:absolute;border:2px solid #d7262e}.pic i.text{border:1px dashed #5b6b82}"
            "</style><h1>Check every picture</h1><p>Red: flagged as an identifier. Dashed: other text OCR read. "
            "OCR does not see faces, tattoos or handwriting.</p>" + "".join(cards))


# ---------------------------------------------------------------- redaction

def _cover(path: Path, boxes: list, dest: Path) -> None:
    from PIL import Image, ImageDraw
    with Image.open(path) as f:
        fmt = f.format or "PNG"
        info = dict(f.info)
        im = f.copy()
        im.info = info
    if im.mode == "P":
        im = im.convert("RGBA" if "transparency" in im.info else "RGB")
    # A new image from the pixels alone: no EXIF, ICC comments or PNG text chunks come along.
    clean = Image.frombytes(im.mode, im.size, im.tobytes())
    mode = clean.mode
    d = ImageDraw.Draw(clean)
    fill = 0 if mode in ("L", "1", "I", "F") else (0, 0, 0, 255) if mode in ("RGBA", "LA") else (0, 0, 0)
    if mode == "LA":
        fill = (0, 255)
    for x, y, w, h in boxes:
        d.rectangle([max(0, x - PAD), max(0, y - PAD), x + w + PAD, y + h + PAD], fill=fill)
    dest.parent.mkdir(parents=True, exist_ok=True)
    kw = {"quality": 95} if fmt.upper() in ("JPEG", "JPG") else {}
    if fmt.upper() in ("JPEG", "JPG") and clean.mode not in ("RGB", "L"):
        clean = clean.convert("RGB")
    clean.save(dest, format=fmt, **kw)  # a new image: no EXIF, no text chunks


def redact(src: Path, scan_json: Path, out: Path, extra: dict | None = None, all_text: bool = False, ocr=None) -> dict:
    rep = json.loads(scan_json.read_text(encoding="utf-8"))
    extra = extra or {}
    work = out.parent / (out.name + ".media")
    done = {}
    for r in rep["images"]:
        p = Path(r["file"])
        if p.suffix.lower() not in IMAGE_EXT:
            continue
        boxes = [ln["box"] for ln in r["lines"] if ln.get("why") or all_text]
        boxes += [b for k, v in extra.items() if k in (r["name"], p.name) for b in v]
        dest = (work / p.name) if r["member"] else (out / r["name"] if src.is_dir() else out / p.name)
        _cover(p, boxes, dest)
        done[r["member"] or r["name"]] = dest
    if src.suffix.lower() in CONTAINERS:
        out.parent.mkdir(parents=True, exist_ok=True)
        target = out if out.suffix.lower() == src.suffix.lower() else out.with_suffix(src.suffix)
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                data = Path(done[info.filename]).read_bytes() if info.filename in done else zin.read(info.filename)
                if info.filename in ("docProps/core.xml",):
                    data = re.sub(rb"<dc:creator>.*?</dc:creator>", b"<dc:creator></dc:creator>", data)
                    data = re.sub(rb"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", b"<cp:lastModifiedBy></cp:lastModifiedBy>", data)
                zout.writestr(info, data)
        recheck_src = target
    else:
        recheck_src = out if src.is_dir() else next(iter(done.values()), out)
    again = scan(recheck_src, out.parent / (out.stem + ".recheck"), ocr=ocr)
    left = [ln for r in again["images"] for ln in r["lines"] if ln.get("why")]
    return {"cleaned": len(done), "output": str(recheck_src), "recheck": again["counts"], "left": left}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("input")
    s.add_argument("--out", required=True)
    r = sub.add_parser("redact")
    r.add_argument("input")
    r.add_argument("--scan", required=True)
    r.add_argument("--out", required=True, help="a folder, or the clean .pptx/.docx")
    r.add_argument("--boxes", help='JSON {"image name": [[x, y, w, h], ...]} for areas OCR missed')
    r.add_argument("--all-text", action="store_true", help="cover every line of text OCR found")
    args = ap.parse_args(argv)
    if args.cmd == "scan":
        rep = scan(Path(args.input), Path(args.out))
        print("OCR: {} · {}".format(rep["ocr"], ", ".join("{} {}".format(v, k) for k, v in sorted(rep["counts"].items()))))
        print("Report: {} · look at every picture: {}".format(Path(args.out) / "scan.md", Path(args.out) / "review.html"))
        return 1 if rep["counts"].get("identifiers") else 0
    extra = json.loads(Path(args.boxes).read_text(encoding="utf-8")) if args.boxes else None
    res = redact(Path(args.input), Path(args.scan), Path(args.out), extra, args.all_text)
    print("{} pictures covered -> {} · re-scan: {}".format(res["cleaned"], res["output"], res["recheck"]))
    for ln in res["left"]:
        print("  STILL FLAGGED: " + ln["text"])
    return 1 if res["left"] else 0


if __name__ == "__main__":
    sys.exit(main())
