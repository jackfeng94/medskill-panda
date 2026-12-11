#!/usr/bin/env python3
"""Local Bamboo search; no dependencies or network.

  find-layout.py --suggest --talk journal-club [--job clinical] ["forest plot"]   three picks with reasons
  find-layout.py --jobs                                                           the 8 jobs and their slide types
  find-layout.py "RNA-seq" [--talk lab] [--job omics] [--kind recipe|example]     ranked search
  find-layout.py --id S002                                                        one scenario and its layouts
"""
import argparse
import json
import pathlib
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bamboo_suggest import load, norm, reason_text, score, suggest  # noqa: E402

bamboo = load()
TALKS = [t["id"] for t in bamboo["talks"]]
JOBS = [j["id"] for j in bamboo["jobs"]]
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("query", nargs="?", default="")
p.add_argument("--id")
p.add_argument("--top", type=int, help="how many (3 for --suggest, 8 for a search)")
p.add_argument("--slides", type=int)
p.add_argument("--group", help="old group name, still accepted")
p.add_argument("--style")
p.add_argument("--talk", choices=TALKS, help="what is being presented")
p.add_argument("--job", choices=JOBS, help="what the slide has to say")
p.add_argument("--kind", choices=["recipe", "example"], help="recipe = several slides, example = one slide type")
p.add_argument("--suggest", action="store_true", help="three picks with the reason for each")
p.add_argument("--jobs", action="store_true", help="list the jobs and their slide types")
p.add_argument("--lang", choices=["vi", "en"], default="vi")
a = p.parse_args()
rows = bamboo["scenarios"]

if a.id:
    found = next((r for r in rows if r["id"].casefold() == a.id.casefold()), None)
    if not found:
        p.error("Unknown scenario ID")
    print(json.dumps({"scenario": found, "layouts": {k: bamboo["patterns"][k] for k in found["sequence"]}}, ensure_ascii=False, indent=2))
    raise SystemExit
if a.jobs:
    for j in bamboo["jobs"]:
        print(f"{j['id']:9} {j[a.lang]}")
        for pid in j["patterns"]:
            pat = bamboo["patterns"][pid]
            n = sum(1 for s in rows if s["kind"] == "example" and s["sequence"] == [pid])
            print(f"  {pid:19} {pat['vi'] if a.lang == 'vi' else pat['label']}" + (f"  ({n} ví dụ)" if n and a.lang == "vi" else f"  ({n} examples)" if n else ""))
    raise SystemExit
if a.suggest:
    out = suggest(bamboo, a.talk, a.job, a.query, a.top or 3)
    for s in out:
        s["why"] = reason_text(s.pop("reasons"), bamboo, a.lang)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit

found = []
for r in rows:
    if a.slides is not None and r["slides"] != a.slides:
        continue
    if a.group and norm(a.group) not in norm(r["group"]):
        continue
    if a.style and a.style != r.get("theme", "academic"):
        continue
    if a.kind and r["kind"] != a.kind:
        continue
    sc = score(r, bamboo, a.talk, a.job, a.query)
    if sc is None:
        continue
    found.append((sc[0], r))
found.sort(key=lambda x: (-x[0], x[1]["id"]))
print(json.dumps([r for _, r in found[:max(0, a.top or 8)]], ensure_ascii=False, indent=2))
