#!/usr/bin/env python3
"""Sample size for the designs most protocols use, with the formula, its source and every input written out.

  python sample_size.py proportion --p 0.3 --d 0.05
  python sample_size.py proportion --p 0.3 --rel 0.2                       # relative precision
  python sample_size.py mean --sd 12 --d 3
  python sample_size.py two-proportions --p1 0.40 --p2 0.25 [--ratio 1]
  python sample_size.py two-means --sd 10 --diff 5 [--ratio 1]
  python sample_size.py correlation --r 0.3
  python sample_size.py diagnostic --se 0.85 --sp 0.90 --prev 0.2 --d 0.07
  python sample_size.py survival --hr 0.7 --p-event 0.4 [--ratio 1]

Common options: --alpha 0.05, --power 0.8, --deff 1 (cluster sampling), --dropout 0.1,
--population N (finite population correction), --source "where the assumed values come from",
--lang vi|en, --json, --md out.md (a paragraph and a table ready for the protocol).

Every result is rounded up. The assumed values (p, SD, the difference worth detecting) decide the
answer: they come from a cited study, a pilot or a stated clinical judgement, never from a guess.
Standard library only; Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from statistics import NormalDist

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

Z = NormalDist().inv_cdf

SOURCES = {
    "proportion": "Lwanga SK, Lemeshow S. Sample size determination in health studies: a practical manual. Geneva: WHO; 1991.",
    "mean": "Lwanga SK, Lemeshow S. Sample size determination in health studies: a practical manual. Geneva: WHO; 1991.",
    "two-proportions": "Fleiss JL, Levin B, Paik MC. Statistical Methods for Rates and Proportions. 3rd ed. Wiley; 2003.",
    "two-means": "Chow SC, Shao J, Wang H. Sample Size Calculations in Clinical Research. 2nd ed. Chapman & Hall/CRC; 2008.",
    "correlation": "Hulley SB, Cummings SR, Browner WS, et al. Designing Clinical Research. 4th ed. Lippincott Williams & Wilkins; 2013.",
    "diagnostic": "Buderer NM. Statistical methodology: I. Incorporating the prevalence of disease into the sample size calculation for sensitivity and specificity. Acad Emerg Med. 1996;3(9):895-900.",
    "survival": "Schoenfeld DA. Sample-size formula for the proportional-hazards regression model. Biometrics. 1983;39(2):499-503.",
}

FORMULA = {
    "proportion": "n = Z²(1−α/2) · p(1−p) / d²",
    "proportion-rel": "n = Z²(1−α/2) · (1−p) / (ε² · p)",
    "mean": "n = Z²(1−α/2) · σ² / d²",
    "two-proportions": "n₁ = [Z(1−α/2)·√(p̄q̄(1+1/k)) + Z(1−β)·√(p₁q₁ + p₂q₂/k)]² / (p₁−p₂)², n₂ = k·n₁, p̄ = (p₁+k·p₂)/(1+k)",
    "two-means": "n₁ = (1+1/k) · σ² · (Z(1−α/2)+Z(1−β))² / Δ², n₂ = k·n₁",
    "correlation": "n = [(Z(1−α/2)+Z(1−β)) / C]² + 3, C = ½·ln[(1+r)/(1−r)]",
    "diagnostic": "n(Se) = Z²(1−α/2)·Se(1−Se) / (d²·P), n(Sp) = Z²(1−α/2)·Sp(1−Sp) / (d²·(1−P)); n = max",
    "survival": "events = (Z(1−α/2)+Z(1−β))² / (a(1−a)·(ln HR)²), a = 1/(1+k); n = events / P(event)",
}

TEXT = {
    "vi": {"n": "Cỡ mẫu", "per_group": "mỗi nhóm", "total": "tổng", "formula": "Công thức", "source": "Nguồn công thức",
           "inputs": "Tham số", "assumed": "Giá trị giả định lấy từ", "missing_source": "CHƯA GHI NGUỒN cho giá trị giả định",
           "after": "Sau hiệu chỉnh", "deff": "hệ số thiết kế", "dropout": "tỷ lệ mất mẫu dự kiến", "fpc": "hiệu chỉnh quần thể hữu hạn",
           "two_sided": "hai phía", "power": "lực mẫu", "events": "số biến cố cần", "cases": "số người bệnh", "noncases": "số người không bệnh"},
    "en": {"n": "Sample size", "per_group": "per group", "total": "total", "formula": "Formula", "source": "Formula source",
           "inputs": "Inputs", "assumed": "Assumed values taken from", "missing_source": "NO SOURCE GIVEN for the assumed values",
           "after": "After adjustment", "deff": "design effect", "dropout": "expected loss to follow-up", "fpc": "finite population correction",
           "two_sided": "two-sided", "power": "power", "events": "events needed", "cases": "with the condition", "noncases": "without the condition"},
}


def _check(name, v, lo=0.0, hi=1.0, open_lo=True, open_hi=True):
    ok = (v > lo if open_lo else v >= lo) and (v < hi if open_hi else v <= hi)
    if not ok:
        raise ValueError("{} = {} is out of range".format(name, v))


def compute(design: str, a: dict) -> dict:
    """Return {"n1", "n2" (or None), "raw", "extra"} before adjustments."""
    alpha, power = a.get("alpha", 0.05), a.get("power", 0.8)
    _check("alpha", alpha)
    _check("power", power)
    za, zb = Z(1 - alpha / 2), Z(power)
    k = a.get("ratio") or 1.0
    extra = {}
    if design == "proportion":
        p = a["p"]
        _check("p", p)
        if a.get("rel"):
            _check("rel", a["rel"])
            raw = za ** 2 * (1 - p) / (a["rel"] ** 2 * p)
        else:
            _check("d", a["d"])
            raw = za ** 2 * p * (1 - p) / a["d"] ** 2
        return {"n1": raw, "n2": None, "extra": extra}
    if design == "mean":
        if a["sd"] <= 0 or a["d"] <= 0:
            raise ValueError("sd and d must be positive")
        return {"n1": za ** 2 * a["sd"] ** 2 / a["d"] ** 2, "n2": None, "extra": extra}
    if design == "two-proportions":
        p1, p2 = a["p1"], a["p2"]
        _check("p1", p1)
        _check("p2", p2)
        if p1 == p2:
            raise ValueError("p1 and p2 must differ")
        pbar = (p1 + k * p2) / (1 + k)
        n1 = (za * math.sqrt(pbar * (1 - pbar) * (1 + 1 / k)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2) / k)) ** 2 / (p1 - p2) ** 2
        if a.get("cc"):
            # Fleiss continuity correction
            n1 = n1 / 4 * (1 + math.sqrt(1 + 2 * (k + 1) / (n1 * k * abs(p1 - p2)))) ** 2
        return {"n1": n1, "n2": k * n1, "extra": extra}
    if design == "two-means":
        if a["sd"] <= 0 or a["diff"] == 0:
            raise ValueError("sd must be positive and diff not zero")
        n1 = (1 + 1 / k) * a["sd"] ** 2 * (za + zb) ** 2 / a["diff"] ** 2
        return {"n1": n1, "n2": k * n1, "extra": extra}
    if design == "correlation":
        r = a["r"]
        _check("|r|", abs(r))
        c = 0.5 * math.log((1 + r) / (1 - r))
        return {"n1": ((za + zb) / c) ** 2 + 3, "n2": None, "extra": extra}
    if design == "diagnostic":
        se, sp, prev, d = a["se"], a["sp"], a["prev"], a["d"]
        for name, v in (("se", se), ("sp", sp), ("prev", prev), ("d", d)):
            _check(name, v)
        n_se = za ** 2 * se * (1 - se) / d ** 2
        n_sp = za ** 2 * sp * (1 - sp) / d ** 2
        tot_se, tot_sp = n_se / prev, n_sp / (1 - prev)
        extra = {"cases": math.ceil(n_se), "noncases": math.ceil(n_sp),
                 "total_for_se": math.ceil(tot_se), "total_for_sp": math.ceil(tot_sp)}
        return {"n1": max(tot_se, tot_sp), "n2": None, "extra": extra}
    if design == "survival":
        hr, pe = a["hr"], a["p_event"]
        if hr <= 0 or hr == 1:
            raise ValueError("hr must be positive and not 1")
        _check("p_event", pe)
        alloc = 1 / (1 + k)
        events = (za + zb) ** 2 / (alloc * (1 - alloc) * math.log(hr) ** 2)
        extra = {"events": math.ceil(events)}
        total = events / pe
        return {"n1": total / (1 + k), "n2": total * k / (1 + k), "extra": extra}
    raise ValueError("unknown design " + design)


def adjust(n: float, a: dict) -> float:
    if a.get("population"):
        n = n / (1 + (n - 1) / a["population"])
    n *= a.get("deff") or 1
    if a.get("dropout"):
        _check("dropout", a["dropout"], 0, 1, open_lo=False)
        n /= 1 - a["dropout"]
    return n


def solve(design: str, a: dict) -> dict:
    base = compute(design, a)
    n1 = math.ceil(round(base["n1"], 6))
    n2 = math.ceil(round(base["n2"], 6)) if base["n2"] is not None else None
    adj1 = math.ceil(round(adjust(base["n1"], a), 6))
    adj2 = math.ceil(round(adjust(base["n2"], a), 6)) if base["n2"] is not None else None
    key = "proportion-rel" if design == "proportion" and a.get("rel") else design
    return {"design": design, "inputs": {k: v for k, v in a.items() if v is not None and k != "lang"},
            "formula": FORMULA[key], "formula_source": SOURCES[design],
            "n": n1, "n2": n2, "n_adjusted": adj1, "n2_adjusted": adj2,
            "total": adj1 + (adj2 or 0), "extra": base["extra"], "assumptions_source": a.get("source") or None}


def markdown(res: dict, lang: str = "vi") -> str:
    T = TEXT[lang]
    inp = res["inputs"]
    rows = ["| {} | {} |".format(k, v) for k, v in inp.items() if k not in ("source",)]
    two = res["n2"] is not None
    if two:
        g = "nhóm" if lang == "vi" else "group"
        head = "{}: {} 1 = {}, {} 2 = {} ({} {})".format(
            T["n"], g, res["n_adjusted"], g, res["n2_adjusted"], T["total"], res["total"])
    else:
        head = "{}: {}".format(T["n"], res["n_adjusted"])
    out = ["**" + head + "**", "",
           "{}: `{}`".format(T["formula"], res["formula"]), "",
           "| {} | |".format(T["inputs"]), "|---|---|"] + rows + [""]
    adj = []
    if inp.get("population"):
        adj.append("{} (N = {})".format(T["fpc"], inp["population"]))
    if inp.get("deff"):
        adj.append("{} {}".format(T["deff"], inp["deff"]))
    if inp.get("dropout"):
        adj.append("{} {:.0%}".format(T["dropout"], inp["dropout"]))
    if adj:
        out.append("{}: {} → {}".format(T["after"], res["n"] + (res["n2"] or 0), ", ".join(adj)))
        out.append("")
    if res["extra"]:
        out.append(", ".join("{}: {}".format(T.get(k, k), v) for k, v in res["extra"].items()))
        out.append("")
    out.append("{}: {}".format(T["source"], res["formula_source"]))
    out.append("")
    out.append("{}: {}".format(T["assumed"], res["assumptions_source"]) if res["assumptions_source"]
               else "> " + T["missing_source"])
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", choices=sorted(SOURCES))
    for name in ("p", "d", "rel", "sd", "diff", "p1", "p2", "r", "se", "sp", "prev", "hr", "p-event", "ratio",
                 "deff", "dropout"):
        ap.add_argument("--" + name, type=float)
    ap.add_argument("--population", type=int)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--power", type=float, default=0.8)
    ap.add_argument("--cc", action="store_true", help="two proportions: Fleiss continuity correction")
    ap.add_argument("--source", help="where the assumed values come from (study, pilot, clinical judgement)")
    ap.add_argument("--lang", choices=("vi", "en"), default="vi")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--md", help="write the Markdown paragraph to this file")
    args = ap.parse_args(argv)
    a = {k.replace("-", "_"): v for k, v in vars(args).items()
         if k not in ("design", "lang", "json", "md") and v not in (None, False)}
    need = {"proportion": [("p",), ("d", "rel")], "mean": [("sd",), ("d",)], "two-proportions": [("p1",), ("p2",)],
            "two-means": [("sd",), ("diff",)], "correlation": [("r",)], "diagnostic": [("se",), ("sp",), ("prev",), ("d",)],
            "survival": [("hr",), ("p_event",)]}[args.design]
    for group in need:
        if not any(g in a for g in group):
            ap.error("{} needs --{}".format(args.design, " or --".join(g.replace("_", "-") for g in group)))
    try:
        res = solve(args.design, a)
    except ValueError as e:
        ap.error(str(e))
    md = markdown(res, args.lang)
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write(md)
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
