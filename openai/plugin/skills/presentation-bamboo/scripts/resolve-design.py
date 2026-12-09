#!/usr/bin/env python3
"""Resolve a Medskill Panda Bamboo design recipe (not a final evidence manifest)."""
import argparse, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/"references"
a=json.loads((root/"bamboo.json").read_text(encoding="utf-8"))
p=json.loads((root/"posters.json").read_text(encoding="utf-8"))
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument("--id", required=True); cli.add_argument("--style", choices=list(a["themes"]))
cli.add_argument("--variant", choices=["A","B","C"], default="A")
cli.add_argument("--orientation", choices=["portrait","landscape"], default="portrait")
args=cli.parse_args(); ident=args.id.upper(); poster=ident.startswith("P")
cat=p if poster else a
s=next((r for r in cat["scenarios"] if r["id"]==ident),None)
if s is None: cli.error("unknown scenario ID")
tid=args.style or s["theme"]; t=a["themes"][tid]
if poster:
    if args.variant!="A": cli.error("poster uses orientation, not slide variant")
    layout=cat["patterns"][s["pattern"]]
    out={"orientation":args.orientation,"layout":layout,"regions_grid_12":layout[args.orientation],"slot_labels":s["labels"],"size_presets_mm":p["sizes"]}
else:
    if args.variant not in s["variants"]: cli.error("variant not available for this scenario")
    out={"variant":args.variant,"layouts":[{"pattern_id":k,**a["patterns"][k]} for k in s["sequence"]]}
    for lay in out["layouts"]:
        # JSON loaded from file is local; each scenario occurrence has independent coordinates.
        lay["regions"]=[dict(r) for r in lay["regions"]]
        if args.variant=="B":
            for r in lay["regions"]: r["x"]=round(1-r["x"]-r["w"],6)
        elif args.variant=="C" and len(lay["regions"])==2:
            for r, y,h in zip(lay["regions"],[.02,.70],[.62,.24]):r.update(x=0,y=y,w=1,h=h)
        # Check the actual geometry visually and adapt in the final builder when necessary.
colors={k:"#"+t[v] for k,v in {"primary":"accent","ink":"ink","muted":"muted","line":"border","bg":"bg","title_text":"ink"}.items()}
print(json.dumps({"brand":"Medskill Panda Bamboo","mode":"poster" if poster else "slide","scenario":s,"style_id":tid,"style":t,"design_recipe_only":True,"pptx_theme":{"colors":colors},**out},ensure_ascii=False,indent=2))
