#!/usr/bin/env python3
"""Clean-data check, Table 1 and effect estimates from a study's data file, every number written to
values.json so slides and the manuscript use the computed values, never retyped ones.

  python analyze.py profile data.xlsx --codebook codebook.json --out analysis/
  python analyze.py table1  data.xlsx --codebook codebook.json --by nhom --out analysis/ [--vars a,b,c] [--lang vi]
  python analyze.py effect  data.xlsx --codebook codebook.json --outcome tai_phat --exposure nhom --exposed 1 --out analysis/

profile  Missing values, values outside the codebook's range, codes the codebook does not know, text
         in number columns, duplicate study codes, columns the codebook does not list. Exit 1 when
         the data need cleaning before analysis.
table1   One row per variable, one column per group (and the total): mean ± SD, or median [Q1–Q3]
         when the distribution is skewed (|skewness| > 1 in any group) or with --summary median;
         n (%) for categories (only the "yes" row for yes/no variables). Tests: Welch t or
         Mann-Whitney U for two groups, ANOVA or Kruskal-Wallis for more, chi-square, or Fisher's
         exact test for a 2×2 table with an expected count under 5. Writes table1.md, table1.docx
         and updates results.json and values.json.
effect   Binary outcome: risk in each group, risk ratio, odds ratio and risk difference with 95% CI.
         Numeric outcome: mean difference (Welch) with 95% CI, and medians. Writes effect.md and
         updates results.json and values.json.

Reads .csv (UTF-8), .xlsx (the first sheet, or one named "data") and .sav (with pyreadstat).
Without a codebook, types are guessed (numbers with more than 6 distinct values are continuous).
Standard library, plus openpyxl for .xlsx and python-docx for table1.docx. Python 3.8+.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stats as st  # noqa: E402

MISSING = {"", "na", "n/a", ".", "-", "nan", "none", "null", "#n/a"}
T = {
    "vi": {"char": "Đặc điểm", "total": "Chung", "p": "p", "yes": "Có", "mean": "TB ± ĐLC", "median": "TV [KTPV]",
           "n": "n (%)", "missing": "thiếu", "foot": "TB ± ĐLC: trung bình ± độ lệch chuẩn; TV [KTPV]: trung vị [tứ phân vị 25–75]; n (%): số lượng (tỷ lệ % theo cột).",
           "tests": {"welch": "kiểm định t Welch", "mw": "kiểm định Mann-Whitney U", "anova": "ANOVA một yếu tố",
                     "kw": "kiểm định Kruskal-Wallis", "chi2": "kiểm định khi bình phương", "fisher": "kiểm định chính xác Fisher"},
           "low": "có ô kỳ vọng < 5", "rr": "Nguy cơ tương đối (RR)", "or": "Tỷ số chênh (OR)", "rd": "Hiệu số nguy cơ",
           "risk": "Nguy cơ", "md": "Hiệu số trung bình", "ci": "KTC 95%", "exposed": "nhóm phơi nhiễm", "ref": "nhóm so sánh"},
    "en": {"char": "Characteristic", "total": "Overall", "p": "p", "yes": "Yes", "mean": "mean ± SD", "median": "median [IQR]",
           "n": "n (%)", "missing": "missing", "foot": "Mean ± SD; median [interquartile range]; n (column %).",
           "tests": {"welch": "Welch t-test", "mw": "Mann-Whitney U test", "anova": "one-way ANOVA",
                     "kw": "Kruskal-Wallis test", "chi2": "chi-square test", "fisher": "Fisher's exact test"},
           "low": "an expected count < 5", "rr": "Risk ratio (RR)", "or": "Odds ratio (OR)", "rd": "Risk difference",
           "risk": "Risk", "md": "Mean difference", "ci": "95% CI", "exposed": "exposed", "ref": "reference"},
}


# ---------------------------------------------------------------- reading

def read_table(path: Path) -> tuple[list, list]:
    ext = path.suffix.lower()
    if ext == ".xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(str(path), read_only=True, data_only=True)
        ws = wb["data"] if "data" in wb.sheetnames else wb.worksheets[0]
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
    elif ext == ".sav":
        import pyreadstat
        df, _ = pyreadstat.read_sav(str(path))
        rows = [list(df.columns)] + df.values.tolist()
    else:
        with open(path, encoding="utf-8-sig", newline="") as f:
            sample = f.read(4096)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            rows = list(csv.reader(f, dialect))
    rows = [r for r in rows if any(c not in (None, "") for c in r)]
    head = [str(h).strip() if h is not None else "" for h in rows[0]]
    data = [{head[j]: (r[j] if j < len(r) else None) for j in range(len(head)) if head[j]} for r in rows[1:]]
    return head, data


def cell(v):
    """None for missing; a float for numbers; a normalised string otherwise (1.0 → "1")."""
    if v is None:
        return None
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        return None if isinstance(v, float) and math.isnan(v) else float(v)
    s = str(v).strip()
    if s.lower() in MISSING:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    if re.fullmatch(r"-?\d+,\d+", s):  # decimal comma: 3,5
        return float(s.replace(",", "."))
    return s


def code(v) -> str | None:
    """A category code as text: 1, 1.0 and "1" are all "1"."""
    if v is None:
        return None
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(v)
    return str(v)


def load_codebook(path) -> dict:
    if not path:
        return {}
    cb = json.loads(Path(path).read_text(encoding="utf-8"))
    return {v["name"]: v for v in cb.get("variables", [])}


def infer(name, values) -> dict:
    vals = [v for v in values if v is not None]
    nums = [v for v in vals if isinstance(v, float)]
    distinct = {code(v) for v in vals}
    if vals and len(nums) >= 0.9 * len(vals) and len(distinct) > 6:
        return {"name": name, "label": name, "type": "number", "levels": {}}
    levels = {c: c for c in sorted(distinct, key=lambda x: (len(x), x))}
    typ = "yesno" if set(levels) <= {"0", "1"} and len(levels) == 2 else "category"
    if typ == "yesno":
        levels = {"1": "1", "0": "0"}
    return {"name": name, "label": name, "type": typ, "levels": levels}


def columns(head, data, cb) -> dict:
    out = {}
    for h in head:
        if not h:
            continue
        values = [cell(r.get(h)) for r in data]
        spec = cb.get(h) or infer(h, values)
        out[h] = {"spec": spec, "values": values}
    return out


# ---------------------------------------------------------------- profile

def profile(head, data, cb) -> dict:
    cols = columns(head, data, cb)
    issues, per = [], []
    for name, c in cols.items():
        sp, vals = c["spec"], c["values"]
        miss = sum(v is None for v in vals)
        row = {"name": name, "type": sp["type"], "n": len(vals) - miss, "missing": miss, "problems": []}
        if sp["type"] in ("number", "integer"):
            text = [v for v in vals if isinstance(v, str)]
            if text:
                row["problems"].append("{} non-numeric value(s), e.g. '{}'".format(len(text), text[0]))
            nums = [v for v in vals if isinstance(v, float)]
            lo, hi = sp.get("min"), sp.get("max")
            out = [v for v in nums if (lo is not None and v < lo) or (hi is not None and v > hi)]
            if out:
                row["problems"].append("{} value(s) outside {}–{}: {}".format(
                    len(out), lo, hi, ", ".join(code(v) for v in out[:5])))
            if sp["type"] == "integer":
                frac = [v for v in nums if not v.is_integer()]
                if frac:
                    row["problems"].append("{} non-integer value(s)".format(len(frac)))
        elif sp.get("levels"):
            bad = sorted({code(v) for v in vals if v is not None and code(v) not in sp["levels"]})
            if bad:
                row["problems"].append("codes not in the codebook: " + ", ".join(bad[:8]))
        if sp.get("required") and miss:
            row["problems"].append("{} missing in a required variable".format(miss))
        if sp.get("role") == "id":
            ids = [code(v) for v in vals if v is not None]
            dup = sorted({i for i in ids if ids.count(i) > 1})
            if dup:
                row["problems"].append("duplicate study codes: " + ", ".join(dup[:8]))
        per.append(row)
        issues += ["{}: {}".format(name, p) for p in row["problems"]]
    unknown = [h for h in head if h and cb and h not in cb]
    missing_cols = [n for n in cb if n not in head]
    if unknown:
        issues.append("columns not in the codebook: " + ", ".join(unknown))
    if missing_cols:
        issues.append("codebook variables with no column: " + ", ".join(missing_cols))
    return {"rows": len(data), "variables": per, "issues": issues}


# ---------------------------------------------------------------- table 1

def fmt(x, d=1, lang="vi"):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    from decimal import ROUND_HALF_UP, Decimal
    # Half up, as tables are read: 29/80 = 36.25 % is 36.3, not Python's 36.2.
    s = str(Decimal(repr(round(x, 10))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
    if s in ("-0", "-0.0", "-0.00"):
        s = s[1:]
    return s.replace(".", ",") if lang == "vi" else s


def p_text(p, lang="vi"):
    s = fmt_p(p, lang)
    return "p " + s if s.startswith("<") else "p = " + s


def fmt_p(p, lang="vi"):
    if p is None or math.isnan(p):
        return "–"
    s = "< 0.001" if p < 0.001 else "{:.3f}".format(p)
    return s.replace(".", ",") if lang == "vi" else s


def numeric_row(name, vals, groups, summary, GROUPS):
    by = [[v for v, g in zip(vals, groups) if g == k and isinstance(v, float)] for k in GROUPS]
    allv = [v for v in vals if isinstance(v, float)]
    skew = summary == "median" or (summary == "auto" and any(abs(st.skewness(b)) > 1 for b in by if len(b) > 2))
    cells = []
    res = {"kind": "median" if skew else "mean", "groups": {}}
    for k, b in zip(GROUPS + ["all"], by + [allv]):
        if skew:
            q = (st.quantile(b, 0.5), st.quantile(b, 0.25), st.quantile(b, 0.75)) if b else (float("nan"),) * 3
            res["groups"][k] = {"n": len(b), "median": q[0], "q1": q[1], "q3": q[2]}
        else:
            res["groups"][k] = {"n": len(b), "mean": st.mean(b) if b else float("nan"), "sd": st.sd(b) if b else float("nan")}
    valid = [b for b in by if len(b) >= 2]
    if len(valid) == 2 and len(by) == 2:
        if skew:
            _, z, p = st.mann_whitney(*by)
            res.update(test="mw", stat=z, p=p)
        else:
            t, df, p, diff, ci = st.welch(*by)
            res.update(test="welch", stat=t, df=df, p=p, diff=diff, ci=list(ci))
    elif len(valid) >= 3:
        if skew:
            h, df, p = st.kruskal(valid)
            res.update(test="kw", stat=h, df=df, p=p)
        else:
            f, d1, d2, p = st.anova(valid)
            res.update(test="anova", stat=f, df=[d1, d2], p=p)
    return res


def category_row(name, vals, groups, levels, yesno, GROUPS):
    codes = [code(v) for v in vals]
    show = ["1"] if yesno else list(levels)
    counts = {lv: [sum(1 for c, g in zip(codes, groups) if c == lv and g == k) for k in GROUPS] for lv in levels}
    n_by = [sum(1 for c, g in zip(codes, groups) if c in levels and g == k) for k in GROUPS]
    res = {"kind": "n", "levels": {}, "n": dict(zip(GROUPS, n_by))}
    for lv in show:
        res["levels"][lv] = {k: {"n": c, "pct": 100 * c / n if n else float("nan")} for k, c, n in zip(GROUPS, counts[lv], n_by)}
        tot = sum(counts[lv])
        res["levels"][lv]["all"] = {"n": tot, "pct": 100 * tot / sum(n_by) if sum(n_by) else float("nan")}
    table = [counts[lv] for lv in levels if sum(counts[lv])]  # rows: levels, columns: groups
    if len(table) >= 2 and len(GROUPS) >= 2:
        chi, df, p, emin = st.chi_square(table)
        if len(table) == 2 and len(table[0]) == 2 and emin < 5:
            (a, b), (c, d) = table
            res.update(test="fisher", p=st.fisher_2x2(a, b, c, d))
        else:
            res.update(test="chi2", stat=chi, df=df, p=p, low_expected=emin < 5)
    return res


def table1(head, data, cb, by, vars_, summary="auto", lang="vi") -> dict:
    cols = columns(head, data, cb)
    if by not in cols:
        raise SystemExit("no column '{}'".format(by))
    gspec = cols[by]["spec"]
    gvals = [code(v) for v in cols[by]["values"]]
    GROUPS = [k for k in (gspec.get("levels") or {}) if k in gvals] or sorted({g for g in gvals if g})
    names = vars_ or [n for n, c in cols.items() if n != by and c["spec"].get("role") not in ("id",) and
                      c["spec"]["type"] not in ("text", "date")]
    rows = []
    for n in names:
        sp, vals = cols[n]["spec"], cols[n]["values"]
        if sp["type"] in ("number", "integer"):
            r = numeric_row(n, vals, gvals, summary, GROUPS)
        else:
            r = category_row(n, vals, gvals, list(sp.get("levels") or {}), sp["type"] == "yesno", GROUPS)
        r.update(name=n, label=sp.get("label") or n, unit=sp.get("unit", ""), levels_label=sp.get("levels") or {},
                 missing=sum(v is None for v in vals))
        rows.append(r)
    glabels = {k: (gspec.get("levels") or {}).get(k, k) for k in GROUPS}
    gn = {k: sum(1 for g in gvals if g == k) for k in GROUPS}
    return {"by": by, "by_label": gspec.get("label", by), "groups": GROUPS, "group_labels": glabels,
            "group_n": gn, "n": len(data), "rows": rows, "lang": lang}


def table1_lines(t: dict) -> tuple[list, list, list]:
    """(header, body rows, footnotes) as text."""
    L = T[t["lang"]]
    lang = t["lang"]
    head = [L["char"]] + ["{} (n = {})".format(t["group_labels"][k], t["group_n"][k]) for k in t["groups"]] + \
           ["{} (n = {})".format(L["total"], t["n"]), L["p"]]
    used, body = [], []
    marks = "abcdefg"
    for r in t["rows"]:
        test = r.get("test")
        mark = ""
        if test:
            if test not in used:
                used.append(test)
            mark = marks[used.index(test)]
        label = r["label"] + (" ({})".format(r["unit"]) if r.get("unit") else "")
        if r["kind"] in ("mean", "median"):
            cells = []
            for k in t["groups"] + ["all"]:
                g = r["groups"][k]
                cells.append("{} ± {}".format(fmt(g["mean"], 1, lang), fmt(g["sd"], 1, lang)) if r["kind"] == "mean" else
                             "{} [{}–{}]".format(fmt(g["median"], 1, lang), fmt(g["q1"], 1, lang), fmt(g["q3"], 1, lang)))
            body.append(["{}, {}".format(label, L["mean"] if r["kind"] == "mean" else L["median"])] + cells +
                        [fmt_p(r.get("p"), lang) + (" " + mark if mark else "")])
        else:
            levels = list(r["levels"])
            yes_only = levels == ["1"] and set(r["levels_label"]) <= {"0", "1"}
            if yes_only:
                lv = r["levels"]["1"]
                body.append(["{}, {}".format(label, L["n"])] +
                            ["{} ({})".format(lv[k]["n"], fmt(lv[k]["pct"], 1, lang)) for k in t["groups"] + ["all"]] +
                            [fmt_p(r.get("p"), lang) + (" " + mark if mark else "")])
            else:
                body.append(["{}, {}".format(label, L["n"])] + [""] * (len(t["groups"]) + 1) +
                            [fmt_p(r.get("p"), lang) + (" " + mark if mark else "")])
                for code_, lv in r["levels"].items():
                    body.append(["    " + str(r["levels_label"].get(code_, code_))] +
                                ["{} ({})".format(lv[k]["n"], fmt(lv[k]["pct"], 1, lang)) for k in t["groups"] + ["all"]] + [""])
    foot = [L["foot"]] + ["{}: {}".format(marks[i], L["tests"][x]) for i, x in enumerate(used)]
    if any(r.get("low_expected") for r in t["rows"]):
        foot.append(("Chi-square: " if lang == "en" else "Khi bình phương: ") + L["low"] + " ({}).".format(
            ", ".join(r["label"] for r in t["rows"] if r.get("low_expected"))))
    miss = [r for r in t["rows"] if r["missing"]]
    if miss:
        foot.append(("Missing: " if lang == "en" else "Số liệu thiếu: ") +
                    "; ".join("{} {}".format(r["label"], r["missing"]) for r in miss) + ".")
    return head, body, foot


def table1_markdown(t: dict) -> str:
    head, body, foot = table1_lines(t)
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(out) + "\n\n" + "\n".join(foot) + "\n"


def table1_docx(t: dict, path: Path, title: str) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt
    head, body, foot = table1_lines(t)
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(11)
    p = doc.add_paragraph()
    p.add_run(title).bold = True
    tb = doc.add_table(rows=1, cols=len(head))
    tb.style = "Table Grid"
    for j, h in enumerate(head):
        tb.rows[0].cells[j].text = h
        tb.rows[0].cells[j].paragraphs[0].runs[0].bold = True
    for r in body:
        cells = tb.add_row().cells
        for j, v in enumerate(r):
            cells[j].text = v
            if j:
                cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for f in foot:
        q = doc.add_paragraph(f)
        q.runs[0].font.size = Pt(9)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


# ---------------------------------------------------------------- effect

def effect(head, data, cb, outcome, exposure, exposed=None, lang="vi") -> dict:
    cols = columns(head, data, cb)
    for n in (outcome, exposure):
        if n not in cols:
            raise SystemExit("no column '{}'".format(n))
    osp, esp = cols[outcome]["spec"], cols[exposure]["spec"]
    ev = [code(v) for v in cols[exposure]["values"]]
    levels = [k for k in (esp.get("levels") or {}) if k in ev] or sorted({e for e in ev if e})
    if len(levels) != 2:
        raise SystemExit("exposure '{}' must have two groups (it has {})".format(exposure, len(levels)))
    exp_ = exposed if exposed in levels else levels[0]
    ref = [k for k in levels if k != exp_][0]
    lab = esp.get("levels") or {}
    res = {"outcome": outcome, "outcome_label": osp.get("label", outcome), "exposure": exposure,
           "exposed": exp_, "reference": ref, "exposed_label": lab.get(exp_, exp_), "reference_label": lab.get(ref, ref)}
    ov = cols[outcome]["values"]
    if osp["type"] in ("number", "integer"):
        a = [v for v, e in zip(ov, ev) if e == exp_ and isinstance(v, float)]
        b = [v for v, e in zip(ov, ev) if e == ref and isinstance(v, float)]
        t, df, p, diff, ci = st.welch(a, b)
        res.update(kind="numeric", n=[len(a), len(b)], mean=[st.mean(a), st.mean(b)], sd=[st.sd(a), st.sd(b)],
                   median=[st.quantile(a, .5), st.quantile(b, .5)], md=[diff, ci[0], ci[1]], p=p, test="welch")
        return res
    yes = "1" if "1" in (osp.get("levels") or {"1": 1}) else list(osp["levels"])[0]
    oc = [code(v) for v in ov]
    cnt = lambda grp, y: sum(1 for o, e in zip(oc, ev) if e == grp and o is not None and (o == yes) == y)  # noqa: E731
    a, b, c, d = cnt(exp_, True), cnt(exp_, False), cnt(ref, True), cnt(ref, False)
    m = st.risk_measures(a, b, c, d)
    chi, df, p, emin = st.chi_square([[a, b], [c, d]])
    if emin < 5:
        p, test = st.fisher_2x2(a, b, c, d), "fisher"
    else:
        test = "chi2"
    res.update(kind="binary", table=[[a, b], [c, d]], risk=[m["risk_exposed"], m["risk_unexposed"]],
               rr=list(m["rr"]), **{"or": list(m["or"])}, rd=list(m["rd"]), p=p, test=test,
               corrected=bool(m.get("corrected")))
    return res


def effect_markdown(r: dict, lang: str = "vi") -> str:
    L = T[lang]
    head = "**{}** · {}: {} vs {}: {}".format(r["outcome_label"], L["exposed"], r["exposed_label"], L["ref"], r["reference_label"])
    if r["kind"] == "numeric":
        lines = [head, "",
                 "- {}: {} ± {} (n = {}) vs {} ± {} (n = {})".format(L["mean"], fmt(r["mean"][0], 1, lang), fmt(r["sd"][0], 1, lang),
                                                                     r["n"][0], fmt(r["mean"][1], 1, lang), fmt(r["sd"][1], 1, lang), r["n"][1]),
                 "- {}: {} ({} {} đến {}); {} ({})".format(L["md"], fmt(r["md"][0], 1, lang), L["ci"], fmt(r["md"][1], 1, lang),
                                                               fmt(r["md"][2], 1, lang), p_text(r["p"], lang), L["tests"]["welch"])
                 if lang == "vi" else
                 "- {}: {} ({} {} to {}); {} ({})".format(L["md"], fmt(r["md"][0], 1, lang), L["ci"], fmt(r["md"][1], 1, lang),
                                                              fmt(r["md"][2], 1, lang), p_text(r["p"], lang), L["tests"]["welch"])]
        return "\n".join(lines) + "\n"
    (a, b), (c, d) = r["table"]
    to = " đến " if lang == "vi" else " to "
    ci = lambda v, k=2: "{} ({} {}{}{})".format(fmt(v[0], k, lang), L["ci"], fmt(v[1], k, lang), to, fmt(v[2], k, lang))  # noqa: E731
    lines = [head, "",
             "- {}: {}/{} ({}%) vs {}/{} ({}%)".format(L["risk"], a, a + b, fmt(100 * r["risk"][0], 1, lang), c, c + d,
                                                       fmt(100 * r["risk"][1], 1, lang)),
             "- {}: {}".format(L["rr"], ci(r["rr"])),
             "- {}: {}".format(L["or"], ci(r["or"])),
             "- {}: {} điểm %".format(L["rd"], ci([100 * x for x in r["rd"]], 1)) if lang == "vi" else
             "- {}: {} percentage points".format(L["rd"], ci([100 * x for x in r["rd"]], 1)),
             "- {} ({})".format(p_text(r["p"], lang), L["tests"][r["test"]])]
    if r.get("corrected"):
        lines.append("- " + ("0,5 được cộng vào mỗi ô vì có ô bằng 0." if lang == "vi" else "0.5 added to every cell (a zero cell)."))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- values.json

def _r(x, d=4):
    """Rounded half up like the tables (fmt), so values.json and table1 show the same digits."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return float(fmt(x, d, "en"))


def flatten_table1(t: dict) -> dict:
    v = {}
    for r in t["rows"]:
        n = r["name"]
        if r["kind"] in ("mean", "median"):
            for g, s in r["groups"].items():
                for k, x in s.items():
                    v["{}.{}.{}".format(n, g, k)] = _r(x, 2) if k != "n" else x
        else:
            for lv, gs in r["levels"].items():
                for g, s in gs.items():
                    v["{}={}.{}.n".format(n, lv, g)] = s["n"]
                    v["{}={}.{}.pct".format(n, lv, g)] = _r(s["pct"], 1)
        if r.get("p") is not None:
            v["{}.p".format(n)] = _r(r["p"], 4)
    for g, k in t["group_n"].items():
        v["{}={}.n".format(t["by"], g)] = k
    v["n"] = t["n"]
    return v


def flatten_effect(r: dict) -> dict:
    key = "effect.{}.{}".format(r["outcome"], r["exposure"])
    v = {key + ".p": _r(r["p"])}
    if r["kind"] == "numeric":
        v.update({key + ".md": _r(r["md"][0], 2), key + ".md_lo": _r(r["md"][1], 2), key + ".md_hi": _r(r["md"][2], 2)})
    else:
        for m in ("rr", "or", "rd"):
            v.update({key + "." + m: _r(r[m][0], 3), key + "." + m + "_lo": _r(r[m][1], 3), key + "." + m + "_hi": _r(r[m][2], 3)})
        v[key + ".risk_exposed_pct"] = _r(100 * r["risk"][0], 1)
        v[key + ".risk_reference_pct"] = _r(100 * r["risk"][1], 1)
    return v


def merge_json(path: Path, key: str, value) -> None:
    cur = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if key:
        cur[key] = value
    else:
        cur.update(value)
    path.write_text(json.dumps(cur, ensure_ascii=False, indent=2, default=lambda x: None), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("profile", "table1", "effect"):
        s = sub.add_parser(name)
        s.add_argument("data")
        s.add_argument("--codebook")
        s.add_argument("--out", required=True)
        s.add_argument("--lang", choices=("vi", "en"), default="vi")
        if name == "table1":
            s.add_argument("--by", required=True)
            s.add_argument("--vars", help="comma-separated, in the order wanted")
            s.add_argument("--summary", choices=("auto", "mean", "median"), default="auto")
            s.add_argument("--title")
        if name == "effect":
            s.add_argument("--outcome", required=True)
            s.add_argument("--exposure", required=True)
            s.add_argument("--exposed", help="the code of the exposed (intervention) group")
    args = ap.parse_args(argv)
    head, data = read_table(Path(args.data))
    cb = load_codebook(args.codebook)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.cmd == "profile":
        p = profile(head, data, cb)
        (out / "profile.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
        lines = ["# Data check", "", "{} rows, {} columns".format(p["rows"], len(p["variables"])), "",
                 "| Variable | Type | n | Missing | Problems |", "|---|---|---|---|---|"]
        lines += ["| {} | {} | {} | {} | {} |".format(r["name"], r["type"], r["n"], r["missing"], "; ".join(r["problems"]) or "-")
                  for r in p["variables"]]
        if p["issues"]:
            lines += ["", "To fix before analysis:", ""] + ["- " + i for i in p["issues"]]
        (out / "profile.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("{} rows; {} issue(s) -> {}".format(p["rows"], len(p["issues"]), out / "profile.md"))
        for i in p["issues"]:
            print("  - " + i)
        return 1 if p["issues"] else 0
    if args.cmd == "table1":
        t = table1(head, data, cb, args.by, [v.strip() for v in args.vars.split(",")] if args.vars else None,
                   args.summary, args.lang)
        md = table1_markdown(t)
        (out / "table1.md").write_text(md, encoding="utf-8")
        title = args.title or ("Bảng 1. Đặc điểm của đối tượng nghiên cứu theo " + t["by_label"].lower() if args.lang == "vi"
                               else "Table 1. Characteristics of participants by " + t["by_label"].lower())
        table1_docx(t, out / "table1.docx", title)
        merge_json(out / "results.json", "table1", t)
        merge_json(out / "values.json", None, flatten_table1(t))
        print(md)
        return 0
    r = effect(head, data, cb, args.outcome, args.exposure, args.exposed, args.lang)
    md = effect_markdown(r, args.lang)
    with open(out / "effect.md", "a", encoding="utf-8") as f:
        f.write(md + "\n")
    merge_json(out / "results.json", "effect.{}.{}".format(args.outcome, args.exposure), r)
    merge_json(out / "values.json", None, flatten_effect(r))
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
