#!/usr/bin/env python3
"""From one table of variables to the codebook, the case report form and the data-entry workbook.

  python variables.py check variables.csv
  python variables.py build variables.csv --out protocol/ [--title "Phiếu thu thập số liệu"] [--lang vi]

variables.csv (UTF-8, one row per variable; Excel "CSV UTF-8" works):

  name,label,type,unit,values,min,max,required,section,role
  ma_phieu,Mã phiếu,text,,,,,yes,Hành chính,id
  tuoi,Tuổi,integer,năm,,18,90,yes,Đặc điểm chung,covariate
  gioi,Giới,category,,1=Nam;2=Nữ,,,yes,Đặc điểm chung,group
  tai_phat,Tái phát sau 12 tháng,yesno,,,,,yes,Kết quả,outcome

type: number, integer, category, yesno, date, text. values: codes for a category ("1=Nam;2=Nữ").
role (optional): id, group, outcome, exposure, covariate. The study code (`id`) is a code given
by the study, never the hospital record number.

build writes codebook.json (read by data-analysis), crf.docx (the paper form: every variable with
its unit and tick boxes) and data-entry.xlsx (one column per variable, with drop-down lists and
range checks, and a codebook sheet). check reports names that statistics software will refuse,
duplicate names, broken code lists and ranges. Needs python-docx and openpyxl for build.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TYPES = {"number", "integer", "category", "yesno", "date", "text"}
ROLES = {"", "id", "group", "outcome", "exposure", "covariate"}
NAME = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
YESNO = {"vi": {"1": "Có", "0": "Không"}, "en": {"1": "Yes", "0": "No"}}
WORDS = {
    "vi": {"title": "Phiếu thu thập số liệu", "code": "Mã phiếu", "date": "Ngày thu thập", "who": "Người thu thập",
           "note": "Không ghi họ tên, số hồ sơ, địa chỉ hay số điện thoại của người bệnh trên phiếu này.",
           "codebook": "Từ điển biến", "variable": "Biến", "label": "Nội dung", "type": "Kiểu", "unit": "Đơn vị",
           "values": "Mã", "range": "Khoảng", "required": "Bắt buộc"},
    "en": {"title": "Case report form", "code": "Form code", "date": "Date collected", "who": "Collected by",
           "note": "Do not write the patient's name, record number, address or phone number on this form.",
           "codebook": "Codebook", "variable": "Variable", "label": "Label", "type": "Type", "unit": "Unit",
           "values": "Codes", "range": "Range", "required": "Required"},
}


def _num(v):
    v = (v or "").strip().replace(",", ".")
    if not v:
        return None
    return float(v) if "." in v else int(v)


def read(path: Path, lang: str = "vi") -> tuple[list, list]:
    """(variables, errors)."""
    errors, out, seen = [], [], set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return [], ["no rows in " + str(path)]
    for i, r in enumerate(rows, 2):
        r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
        name, typ = r.get("name", ""), r.get("type", "").lower()
        where = "line {} ({})".format(i, name or "?")
        if not NAME.match(name):
            errors.append("{}: name must start with a letter and use a-z, 0-9 and _ (32 characters at most)".format(where))
        if name in seen:
            errors.append("{}: duplicate name".format(where))
        seen.add(name)
        if typ not in TYPES:
            errors.append("{}: type '{}' is not one of {}".format(where, typ, ", ".join(sorted(TYPES))))
        if not r.get("label"):
            errors.append("{}: no label".format(where))
        role = r.get("role", "").lower()
        if role not in ROLES:
            errors.append("{}: role '{}' is not one of {}".format(where, role, ", ".join(sorted(ROLES - {""}))))
        levels = {}
        if typ == "category":
            for part in [p for p in re.split(r"[;|]", r.get("values", "")) if p.strip()]:
                if "=" not in part:
                    errors.append("{}: code '{}' needs the form 1=Label".format(where, part.strip()))
                    continue
                code, lab = part.split("=", 1)
                if code.strip() in levels:
                    errors.append("{}: code {} used twice".format(where, code.strip()))
                levels[code.strip()] = lab.strip()
            if len(levels) < 2:
                errors.append("{}: a category needs at least two codes in `values`".format(where))
        elif typ == "yesno":
            levels = dict(YESNO[lang])
        try:
            lo, hi = _num(r.get("min")), _num(r.get("max"))
        except ValueError:
            errors.append("{}: min/max must be numbers".format(where))
            lo = hi = None
        if lo is not None and hi is not None and lo >= hi:
            errors.append("{}: min {} is not below max {}".format(where, lo, hi))
        if (lo is not None or hi is not None) and typ not in ("number", "integer"):
            errors.append("{}: min/max only apply to number and integer".format(where))
        out.append({"name": name, "label": r.get("label", ""), "type": typ, "unit": r.get("unit", ""),
                    "levels": levels, "min": lo, "max": hi,
                    "required": r.get("required", "").lower() in ("yes", "y", "1", "true", "có", "co", "x"),
                    "section": r.get("section", ""), "role": role})
    if not any(v["role"] == "id" for v in out):
        errors.append("no variable with role `id` (the study's own code for each form)")
    if not any(v["role"] == "outcome" for v in out):
        errors.append("no variable with role `outcome`: mark the main outcome")
    return out, errors


def write_crf(vars_: list, path: Path, title: str, lang: str) -> None:
    from docx import Document
    from docx.shared import Pt, Cm
    W = WORDS[lang]
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin = s.bottom_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    doc.add_heading(title, level=1)
    p = doc.add_paragraph("{}: ____________    {}: ___/___/______    {}: ________________".format(W["code"], W["date"], W["who"]))
    note = doc.add_paragraph(W["note"])
    note.runs[0].italic = True
    section = None
    table = None
    n = 0
    for v in vars_:
        if v["role"] == "id":
            continue
        if v["section"] != section or table is None:
            section = v["section"]
            if section:
                doc.add_heading(section, level=2)
            table = doc.add_table(rows=0, cols=2)
            table.style = "Table Grid"
        n += 1
        label = "{}. {}".format(n, v["label"]) + (" ({})".format(v["unit"]) if v["unit"] else "")
        if v["levels"]:
            field = "    ".join("☐ {} {}".format(c, lab) for c, lab in v["levels"].items())
        elif v["type"] == "date":
            field = "___/___/______"
        elif v["type"] in ("number", "integer"):
            field = "__________" + ("  [{} – {}]".format(v["min"] if v["min"] is not None else "",
                                                          v["max"] if v["max"] is not None else "")
                                     if v["min"] is not None or v["max"] is not None else "")
        else:
            field = "_" * 40
        row = table.add_row().cells
        row[0].text = label
        row[1].text = field
        row[0].width = Cm(8)
        row[1].width = Cm(9)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def write_xlsx(vars_: list, path: Path, lang: str, rows: int = 1000) -> None:
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    W = WORDS[lang]
    wb = Workbook()
    ws = wb.active
    ws.title = "data"
    head = Font(bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor="15202B")
    for j, v in enumerate(vars_, 1):
        c = ws.cell(row=1, column=j, value=v["name"])
        c.font, c.fill = head, fill
        tip = v["label"] + (" ({})".format(v["unit"]) if v["unit"] else "")
        if v["levels"]:
            tip += "\n" + "; ".join("{}={}".format(k, x) for k, x in v["levels"].items())
        c.comment = Comment(tip, "codebook")
        col = get_column_letter(j)
        ws.column_dimensions[col].width = max(10, min(28, len(v["name"]) + 4))
        rng = "{0}2:{0}{1}".format(col, rows + 1)
        dv = None
        if v["levels"]:
            dv = DataValidation(type="list", formula1='"{}"'.format(",".join(v["levels"])), allow_blank=True)
        elif v["type"] in ("number", "integer"):
            kind = "whole" if v["type"] == "integer" else "decimal"
            lo = v["min"] if v["min"] is not None else -1e9
            hi = v["max"] if v["max"] is not None else 1e9
            dv = DataValidation(type=kind, operator="between", formula1=str(lo), formula2=str(hi), allow_blank=True)
        elif v["type"] == "date":
            dv = DataValidation(type="date", operator="greaterThan", formula1="1", allow_blank=True)
            for i in range(2, rows + 2):
                ws.cell(row=i, column=j).number_format = "dd/mm/yyyy"
        if dv is not None:
            dv.error = tip
            dv.errorTitle = v["name"]
            dv.showErrorMessage = True
            ws.add_data_validation(dv)
            dv.add(rng)
    ws.freeze_panes = "B2"
    cb = wb.create_sheet(W["codebook"])
    cols = [W["variable"], W["label"], W["type"], W["unit"], W["values"], W["range"], W["required"], "role"]
    for j, h in enumerate(cols, 1):
        c = cb.cell(row=1, column=j, value=h)
        c.font, c.fill = head, fill
    for i, v in enumerate(vars_, 2):
        vals = [v["name"], v["label"], v["type"], v["unit"], "; ".join("{}={}".format(k, x) for k, x in v["levels"].items()),
                "" if v["min"] is None and v["max"] is None else "{} – {}".format(
                    "" if v["min"] is None else v["min"], "" if v["max"] is None else v["max"]),
                "x" if v["required"] else "", v["role"]]
        for j, x in enumerate(vals, 1):
            cb.cell(row=i, column=j, value=x)
    for j, w in enumerate((16, 40, 10, 10, 36, 14, 10, 12), 1):
        cb.column_dimensions[get_column_letter(j)].width = w
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(path))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("csv")
    c.add_argument("--lang", choices=("vi", "en"), default="vi")
    b = sub.add_parser("build")
    b.add_argument("csv")
    b.add_argument("--out", required=True)
    b.add_argument("--title")
    b.add_argument("--lang", choices=("vi", "en"), default="vi")
    args = ap.parse_args(argv)
    vars_, errors = read(Path(args.csv), args.lang)
    for e in errors:
        print("  ERROR: " + e)
    if errors or args.cmd == "check":
        print("{} variables, {} error(s)".format(len(vars_), len(errors)))
        return 1 if errors else 0
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "codebook.json").write_text(json.dumps({"language": args.lang, "variables": vars_}, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    write_crf(vars_, out / "crf.docx", args.title or WORDS[args.lang]["title"], args.lang)
    write_xlsx(vars_, out / "data-entry.xlsx", args.lang)
    print("{} variables -> {}".format(len(vars_), ", ".join(str(out / f) for f in ("codebook.json", "crf.docx", "data-entry.xlsx"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
