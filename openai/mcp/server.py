#!/usr/bin/env python3
"""Read-only, stateless Bamboo MCP prototype. Standard library, local by default.
No filesystem input, user uploads, secrets, model calls or arbitrary command execution.
Deploy behind a real TLS reverse proxy only after verifying host compatibility.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import argparse,json,os,re,sys
ROOT=Path(__file__).resolve().parents[2]
B=ROOT/'skills/presentation-bamboo/references'
SLIDES=json.loads((B/'bamboo.json').read_text(encoding='utf-8'))
POSTERS=json.loads((B/'posters.json').read_text(encoding='utf-8'))
SCENARIOS={x['id']:x for x in SLIDES['scenarios']+POSTERS['scenarios']}
sys.path.insert(0,str(ROOT/'skills/presentation-bamboo/scripts'))
from bamboo_suggest import reason_text, suggest  # noqa: E402  same rules as Studio and find-layout.py
TALKS=[t['id'] for t in SLIDES['talks']];JOBS=[j['id'] for j in SLIDES['jobs']]
URI='ui://medskill-panda/bamboo-v1.html'
PROTOCOLS=('2025-11-25','2025-06-18','2025-03-26','2024-11-05')
DOMAIN=os.environ.get('PANDA_WIDGET_DOMAIN','').rstrip('/')
if DOMAIN and not re.fullmatch(r'https://[a-zA-Z0-9.-]+(?::\d+)?',DOMAIN):raise SystemExit('PANDA_WIDGET_DOMAIN must be the real HTTPS origin')
ANN={'readOnlyHint':True,'destructiveHint':False,'idempotentHint':True,'openWorldHint':False}
TOOLS=[{'name':'browse_bamboo','title':'Browse Bamboo','description':'Open the Medskill Panda slide/poster layout catalog and compare designs. Give the kind of talk and, for one slide, what it has to say, to get three suggested layouts with reasons. Returns reference layouts only, not scientific findings.','inputSchema':{'type':'object','properties':{'query':{'type':'string','maxLength':120},'kind':{'type':'string','enum':['all','slide','poster']},'talk':{'type':'string','enum':TALKS,'description':'What is being presented: journal club, research report, lecture, clinical case, proposal or lab meeting'},'job':{'type':'string','enum':JOBS,'description':'What one slide has to say; each of the 60 slide types belongs to one of these 8 jobs'}},'additionalProperties':False},'annotations':ANN,'_meta':{'ui':{'resourceUri':URI},'openai/outputTemplate':URI}}, {'name':'get_bamboo_layout','title':'Get Bamboo layout','description':'Read the exact design recipe for a selected scenario. Use the result as design guidance, not author approval or research evidence.','inputSchema':{'type':'object','properties':{'id':{'type':'string','enum':sorted(SCENARIOS)},'style':{'type':'string','enum':sorted(SLIDES['themes'])}},'required':['id'],'additionalProperties':False},'annotations':ANN}]
ALIASES={'rct':('randomized','randomised','ngẫu nhiên'),'rcts':('randomized','randomised','ngẫu nhiên')}
def matches(query,text):
 # Every query word must start a word in the text ("ALI" finds ALI, not "validation"); "RCT" also finds randomised trials.
 text=text.casefold()
 return all(re.search(r'(?<!\w)'+re.escape(t),text) or any(a in text for a in ALIASES.get(t,())) for t in query.casefold().split())
def search(query='',kind='all',talk=None,job=None):
 if not isinstance(query,str) or len(query)>120 or kind not in ('all','slide','poster') or talk not in (None,'',*TALKS) or job not in (None,'',*JOBS):raise ValueError('Invalid search')
 q=query.casefold().strip();items=[];pats=SLIDES['patterns']
 for s in SCENARIOS.values():
  slide=s['id'][0]=='S'
  if kind!='all' and slide!=(kind=='slide'):continue
  if (talk or job) and not slide:continue
  if talk and talk not in s['talk']:continue
  if job and not any(pats[p]['job']==job for p in s['sequence']):continue
  if q and not matches(q,' '.join(str(s.get(k,'')) for k in ('id','vi','en','group','guidance'))):continue
  items.append(dict({k:s[k] for k in ('id','vi','en','group','theme')},**({'kind':s['kind'],'talk':s['talk']} if slide else {})))
 sugg=[] if kind=='poster' else [{'id':x['id'],'en':x['en'],'vi':x['vi'],'why':reason_text(x['reasons'],SLIDES,'en')} for x in suggest(SLIDES,talk or None,job or None,query)]
 return {'query':query,'kind':kind,'talk':talk or '','job':job or '','suggestions':sugg,'matches':len(items),'scenarios':items[:30],'total':len(SCENARIOS),'style_ids':list(SLIDES['themes']),
  'talks':[{k:t[k] for k in ('id','en')} for t in SLIDES['talks']],'jobs':[{k:j[k] for k in ('id','en')} for j in SLIDES['jobs']]}
def layout(id,style=None):
 if not isinstance(id,str) or id not in SCENARIOS:raise ValueError('Unknown scenario ID')
 s=SCENARIOS[id]; style=style or s['theme'];
 if not isinstance(style,str) or style not in SLIDES['themes']:raise ValueError('Unknown style')
 p=([SLIDES['patterns'][k] for k in s['sequence']] if id.startswith('S') else [POSTERS['patterns'][s['pattern']]])
 return {'scenario':s,'style_id':style,'style':SLIDES['themes'][style],'patterns':p,'note':'Layout reference only. Preserve author approvals, source figures, verified data, and required audits.'}
def widget_html():
 data=json.dumps({'slides':SLIDES,'posters':POSTERS},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 return (Path(__file__).parent/'widget.html').read_text(encoding='utf-8').replace('__BAMBOO_DATA__',data)
def rpc(msg):
 if not isinstance(msg,dict) or msg.get('jsonrpc')!='2.0':return {'jsonrpc':'2.0','id':None,'error':{'code':-32600,'message':'Invalid request'}}
 method=msg.get('method');p=msg.get('params') or {};id=msg.get('id')
 if 'id' not in msg:return None
 try:
  if not isinstance(p,dict):raise ValueError('Invalid params')
  if method=='initialize':
   v=p.get('protocolVersion');result={'protocolVersion':v if v in PROTOCOLS else PROTOCOLS[0],'capabilities':{'tools':{},'resources':{}},'serverInfo':{'name':'medskill-panda-bamboo','version':'3.0.0'}}
  elif method=='ping':result={}
  elif method=='tools/list':result={'tools':TOOLS}
  elif method=='resources/list':result={'resources':[{'uri':URI,'name':'Bamboo layout browser','mimeType':'text/html;profile=mcp-app'}]}
  elif method=='resources/templates/list':result={'resourceTemplates':[]}
  elif method=='resources/read':
   if p.get('uri')!=URI:raise ValueError('Unknown resource')
   ui={'prefersBorder':True,'csp':{'connectDomains':[],'resourceDomains':[]}}
   if DOMAIN:ui['domain']=DOMAIN
   result={'contents':[{'uri':URI,'mimeType':'text/html;profile=mcp-app','text':widget_html(),'_meta':{'ui':ui}}]}
  elif method=='tools/call':
   name=p.get('name');a=p.get('arguments') or {}
   if not isinstance(a,dict):raise ValueError('Invalid arguments')
   if name=='browse_bamboo':
    if set(a)-{'query','kind','talk','job'}:raise ValueError('Unexpected argument')
    d=search(**a);text=(('Suggested: '+'; '.join(x['id']+' '+x['en']+' ('+x['why']+')' for x in d['suggestions'])+'. ') if d['suggestions'] else '')+f"{d['matches']} matching layouts; {d['total']} total. First {len(d['scenarios'])}: "+'; '.join(x['id']+' '+x['en'] for x in d['scenarios'])+'. Use the widget to browse all matches. No data or research files were created.'
   elif name=='get_bamboo_layout':
    if set(a)-{'id','style'} or 'id' not in a:raise ValueError('Invalid arguments')
    d=layout(**a);text=json.dumps(d,ensure_ascii=False)
   else:raise ValueError('Unknown tool')
   result={'content':[{'type':'text','text':text}],'structuredContent':d}
  else:return {'jsonrpc':'2.0','id':id,'error':{'code':-32601,'message':'Method not found'}}
  return {'jsonrpc':'2.0','id':id,'result':result}
 except (TypeError,ValueError,KeyError):return {'jsonrpc':'2.0','id':id,'error':{'code':-32602,'message':'Invalid request parameters'}}
class Handler(BaseHTTPRequestHandler):
 def send_json(self,code,data=None):
  b=b'' if data is None else json.dumps(data,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.path=='/health':return self.send_json(200,{'status':'ok','catalog':len(SCENARIOS),'mode':'read-only'})
  self.send_json(405 if self.path=='/mcp' else 404,{'error':'Use POST /mcp'})
 def do_DELETE(self):self.send_json(405,{'error':'Stateless server'})
 def do_POST(self):
  if self.path!='/mcp':return self.send_json(404,{'error':'Not found'})
  allowed_hosts={'127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port)}
  if DOMAIN:allowed_hosts.add(DOMAIN.split('://')[1])
  if self.headers.get('Host') not in allowed_hosts or (self.headers.get('Origin') and self.headers['Origin']!=DOMAIN):return self.send_json(403,{'error':'Invalid Host/Origin'})
  if self.headers.get_content_type()!='application/json':return self.send_json(415,{'error':'Expected JSON'})
  try:
   n=int(self.headers.get('Content-Length','0'));assert 0<n<=65536
   msg=json.loads(self.rfile.read(n));res=rpc(msg)
   self.send_json(202 if res is None else 200,res)
  except (ValueError,AssertionError):self.send_json(400,{'error':'Invalid JSON or request length'})
def main():
 a=argparse.ArgumentParser();a.add_argument('--port',type=int,default=8766);x=a.parse_args();s=ThreadingHTTPServer(('127.0.0.1',x.port),Handler);print(f'Bamboo MCP development: http://127.0.0.1:{s.server_port}/mcp',flush=True);s.serve_forever()
if __name__=='__main__':main()
