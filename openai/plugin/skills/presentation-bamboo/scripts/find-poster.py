#!/usr/bin/env python3
"""Search the offline scientific poster bamboo; no network."""
import argparse,json,pathlib,unicodedata
p=argparse.ArgumentParser();p.add_argument('query',nargs='?',default='');p.add_argument('--id');p.add_argument('--top',type=int,default=8);a=p.parse_args()
data=json.loads((pathlib.Path(__file__).resolve().parents[1]/'references'/'posters.json').read_text(encoding="utf-8"))
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.casefold().replace('đ','d')) if unicodedata.category(c)!='Mn')
if a.id:
 r=next((s for s in data['scenarios'] if s['id'].casefold()==a.id.casefold()),None)
 if not r:p.error('Unknown poster ID')
 print(json.dumps({'scenario':r,'layout':data['patterns'][r['pattern']],'sizes_mm':data['sizes']},ensure_ascii=False,indent=2))
else:
 q=norm(a.query).split()
 def score(r):return sum(5*(t in norm(r['vi']+' '+r['en']))+(t in norm(json.dumps(r,ensure_ascii=False))) for t in q)
 rows=[r for r in data['scenarios'] if not q or score(r)>0];rows.sort(key=score,reverse=True)
 print(json.dumps(rows[:max(0,a.top)],ensure_ascii=False,indent=2))
