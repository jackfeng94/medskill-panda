#!/usr/bin/env python3
"""Local bamboo search; no dependencies or network."""
import argparse, json, pathlib, re, unicodedata

def norm(s):
    s=unicodedata.normalize('NFD',s.casefold().replace('đ','d'))
    return ''.join(c for c in s if unicodedata.category(c)!='Mn')

p=argparse.ArgumentParser();p.add_argument('query',nargs='?',default='');p.add_argument('--id');p.add_argument('--top',type=int,default=8);p.add_argument('--slides',type=int);p.add_argument('--group');p.add_argument('--style');a=p.parse_args()
bamboo=json.loads((pathlib.Path(__file__).resolve().parents[1]/'references'/'bamboo.json').read_text(encoding='utf-8'))
rows=bamboo['scenarios']
if a.id:
    found=next((r for r in rows if r['id'].casefold()==a.id.casefold()),None)
    if not found:p.error('Unknown scenario ID')
    print(json.dumps({'scenario':found,'layouts':{k:bamboo['patterns'][k] for k in found['sequence']}},ensure_ascii=False,indent=2));raise SystemExit
q=norm(a.query); tokens=re.findall(r'[\w-]+',q)
def score(r):
    title=norm(r['vi']+' '+r['en']); body=norm(r['group']+' '+r['guidance']+' '+' '.join(r['sequence']))
    return (20 if q and q in title else 0)+sum(5*(t in title)+1*(t in body) for t in tokens)
rows=[r for r in rows if (a.slides is None or r['slides']==a.slides) and (not tokens or score(r)>0) and (not a.group or norm(a.group) in norm(r['group'])) and (not a.style or a.style==r.get('theme','academic'))]
rows.sort(key=score,reverse=True)
print(json.dumps(rows[:max(0,a.top)],ensure_ascii=False,indent=2))
