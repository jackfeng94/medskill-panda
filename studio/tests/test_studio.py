#!/usr/bin/env python3
"""Local integration test. Uses a clearly simulated CLI, not Claude or AI output."""
import base64, json, os, re, subprocess, sys, tempfile, time, urllib.request, urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MOCK=r'''#!/usr/bin/env python3
import sys as _s, traceback as _t
_s.excepthook=lambda *e:(open(_s.argv[0]+'.log','a',encoding='utf-8').write(''.join(_t.format_exception(*e))),_s.__excepthook__(*e))
import json, os, subprocess, sys
from pathlib import Path
args=sys.argv[1:]
def opt(name):return args[args.index(name)+1] if name in args else None
sid=opt('--resume') or opt('--session-id')
prompt=sys.stdin.buffer.read().decode('utf-8')
def emit(x):print(json.dumps(x),flush=True)
emit({'type':'system','subtype':'init','session_id':sid})
if 'FAIL_TEST' in prompt:
 emit({'type':'result','is_error':True,'subtype':'error','result':'[TEST] intentional failure','session_id':sid});sys.exit(1)
if 'MODE_TEST' in prompt:
 emit({'type':'assistant','message':{'content':[{'type':'text','text':'[TEST] mode: '+str(opt('--permission-mode'))}]}})
 emit({'type':'result','subtype':'success','result':'[TEST] mode: '+str(opt('--permission-mode')),'session_id':sid});sys.exit(0)
if 'RESUME_TEST' in prompt:
 emit({'type':'assistant','message':{'content':[{'type':'text','text':'[TEST] resumed: '+sid}]}})
 emit({'type':'result','subtype':'success','result':'[TEST] resumed: '+sid,'session_id':sid});sys.exit(0)
raw=opt('--mcp-config')   # inline JSON, or a file when Studio starts a .cmd (Windows npm install)
config=json.loads(raw if raw.lstrip().startswith('{') else open(raw,encoding='utf-8').read())['mcpServers']['panda_permission']
system=opt('--append-system-prompt') or open(opt('--append-system-prompt-file'),encoding='utf-8').read()
assert 'panda-questions' in system and '\n' in system
p=subprocess.Popen([config['command'],*config['args']],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env={**os.environ,**config['env']})
def rpc(i,method,params):
 p.stdin.write(json.dumps({'jsonrpc':'2.0','id':i,'method':method,'params':params})+'\n');p.stdin.flush();return json.loads(p.stdout.readline())
rpc(1,'initialize',{'protocolVersion':'2024-11-05'}); assert rpc(2,'tools/list',{})['result']['tools'][0]['name']=='approve'
emit({'type':'assistant','message':{'content':[{'type':'text','text':'[TEST] Asking for permission.'},{'type':'tool_use','name':'Write'}]}})
d=rpc(3,'tools/call',{'name':'approve','arguments':{'tool_name':'Write','input':{'file_path':'outputs/test.txt','content':'[TEST] synthetic output, not research'}}})
a=json.loads(d['result']['content'][0]['text'])['behavior'];p.terminate();p.wait()
if a=='allow':Path('outputs/test.txt').write_text('[TEST] synthetic output, not research')
emit({'type':'result','subtype':'success','result':'[TEST] decision: '+a,'session_id':sid})
'''

def mock_log():
    """What the mock CLI wrote when it crashed (shown in assertion messages)."""
    try:return open(MOCK_LOG[0],encoding='utf-8').read()
    except OSError:return ''
MOCK_LOG=['']

def windows_wrapper(script):
    """Windows cannot run a script with a #! line: wrap it in a .cmd that starts it with this Python."""
    if os.name!='nt':return script
    cmd=script.with_suffix('.cmd');cmd.write_text('@"%s" "%s" %%*\r\n'%(sys.executable,script),encoding='utf-8');return cmd

def main():
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);mock=tmp/'mock-claude';mock.write_text(MOCK, encoding="utf-8");mock.chmod(0o755);MOCK_LOG[0]=str(mock)+'.log';mock=windows_wrapper(mock)
        env={**os.environ,'PANDA_STUDIO_HOME':str(tmp/'workspace'),'PANDA_CLAUDE_BIN':str(mock)}
        server=subprocess.Popen([sys.executable,'-B',str(ROOT/'studio/server.py'),'--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env, encoding="utf-8", errors="replace")
        try:
            assert 'Studio' in server.stdout.readline();origin=server.stdout.readline().strip();assert origin.startswith('http://127.0.0.1:')
            with urllib.request.urlopen(origin) as r:html=r.read().decode()
            token=re.search(r'name="panda-token" content="([^"]+)"',html)[1]
            def call(path,body=None,auth=True):
                req=urllib.request.Request(origin+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json',**({'X-Panda-Token':token} if auth else {})})
                with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)
            def wait(run,fn):
                for i in range(160):
                    d=call('/api/run/'+run)
                    if fn(d):return d
                    time.sleep(.1)
                raise AssertionError('Timed out: '+str(d))
            try:call('/api/catalog',auth=False);raise AssertionError('Unauthorized request passed')
            except urllib.error.HTTPError as e:assert e.code==403
            cat=call('/api/catalog');assert len(cat['skills'])==len(list((ROOT/'skills').glob('*/SKILL.md'))) and len(cat['bamboo']['scenarios'])==192 and len(cat['posters']['scenarios'])==24
            proj=call('/api/projects',{'name':'[TEST] project'});pid=proj['id']
            call('/api/upload',{'pid':pid,'name':'sample.txt','data':base64.b64encode(b'example source').decode()})
            assert call('/api/project/'+pid)['files'][0]['source']
            def run(prompt):return call('/api/run',{'pid':pid,'prompt':prompt,'skill':'medical-deck','language':'English','format':'PPTX','scenario':'S002','theme':'academic'})['id']
            rid=run('TEST first run');pending=wait(rid,lambda d:d['pending'])['pending'][0]
            call('/api/decision',{'run':rid,'id':pending['id'],'decision':'allow'});r=wait(rid,lambda d:d['status']!='running');assert r['status']=='completed',r
            time.sleep(.2);d=call('/api/project/'+pid);assert d['session'] and any(f['path']=='outputs/test.txt' for f in d['files']),(d,mock_log());session=d['session']
            req=urllib.request.Request(origin+'/api/file?pid='+pid+'&path=outputs%2Ftest.txt',headers={'X-Panda-Token':token})
            with urllib.request.urlopen(req) as r:assert r.read().startswith(b'[TEST]')
            try:
                urllib.request.urlopen(urllib.request.Request(origin+'/api/file?pid='+pid+'&path=..%2Ftest.txt',headers={'X-Panda-Token':token}));raise AssertionError('Traversal passed')
            except urllib.error.HTTPError as e:assert e.code==400
            rid=run('RESUME_TEST');r=wait(rid,lambda d:d['status']!='running');assert r['status']=='completed' and r['session']==session
            rid=run('TEST deny');p=wait(rid,lambda d:d['pending'])['pending'][0];call('/api/decision',{'run':rid,'id':p['id'],'decision':'deny'});assert wait(rid,lambda d:d['status']!='running')['status']=='completed'
            # Permission modes: the choice reaches Claude Code as --permission-mode; unknown values are refused.
            base={'pid':pid,'skill':'medical-deck','language':'English','format':'PPTX'}
            for mode,flag in (('all','bypassPermissions'),('edits','acceptEdits'),('ask','default')):
                rid=call('/api/run',dict(base,prompt='MODE_TEST',permissions=mode))['id'];wait(rid,lambda d:d['status']!='running')
                msgs=call('/api/project/'+pid)['messages'];assert any(m['text']=='[TEST] mode: '+flag for m in msgs[-1:]),(mode,msgs[-3:])
            try:call('/api/run',dict(base,prompt='MODE_TEST',permissions='root'));raise AssertionError('Unknown mode accepted')
            except urllib.error.HTTPError as e:assert e.code==400
            # A saved choice (Setup or the welcome page) applies when a request carries none, and survives in settings.json.
            assert call('/api/status')['settings']=={} and call('/api/settings',{'permissions':'all'})=={'permissions':'all'}
            rid=call('/api/run',dict(base,prompt='MODE_TEST'))['id'];wait(rid,lambda d:d['status']!='running')
            assert call('/api/project/'+pid)['messages'][-1]['text']=='[TEST] mode: bypassPermissions'
            assert call('/api/status')['settings']['permissions']=='all' and (tmp/'workspace'/'_studio'/'settings.json').is_file()
            refused_settings=False
            try:call('/api/settings',{'permissions':'root'})
            except urllib.error.HTTPError as e:refused_settings=e.code==400
            assert refused_settings and call('/api/settings',{'permissions':'ask'})['permissions']=='ask'
            rid=run('FAIL_TEST');assert wait(rid,lambda d:d['status']!='running')['status']=='error'
            rid=run('TEST cancel');wait(rid,lambda d:d['pending']);call('/api/stop',{'run':rid});assert wait(rid,lambda d:d['status']!='running')['status']=='stopped'
            def refused(path,body=None):
                try:call(path,body);raise AssertionError('Accepted: '+path)
                except urllib.error.HTTPError as e:assert e.code==400,(path,e.code)
            # Results panel: finished files only; drafts, renders and checks stay in the folder.
            folder=tmp/'workspace'/'projects'/pid
            for rel in ('talk/build/deck.pptx','talk/audit/report.html','talk/figures/f1.pdf','talk/out/deck.pptx','notes.docx','outputs/test.txt'):
                (folder/rel).parent.mkdir(parents=True,exist_ok=True);(folder/rel).write_bytes(b'[TEST]')
            assert [f['path'] for f in call('/api/project/'+pid)['deliverables']]==['talk/out/deck.pptx']
            (folder/'talk/out/deck.pptx').unlink()
            assert [f['path'] for f in call('/api/project/'+pid)['deliverables']]==['notes.docx']
            # Project management: list with sizes, rename, trash, restore, purge.
            row=next(x for x in call('/api/projects?full=1') if x['id']==pid);assert row['files']>=2 and row['size']>0 and row['messages']>0 and not row['active'],row
            refused('/api/project/rename',{'pid':pid,'name':'  '});assert call('/api/project/rename',{'pid':pid,'name':'[TEST] renamed'})['name']=='[TEST] renamed'
            assert call('/api/projects')[0]['name']=='[TEST] renamed'
            rid=run('TEST busy');wait(rid,lambda d:d['pending']);assert next(x for x in call('/api/projects') if x['id']==pid)['active']
            refused('/api/project/delete',{'pid':pid});call('/api/stop',{'run':rid});wait(rid,lambda d:d['status']!='running')
            call('/api/project/delete',{'pid':pid});assert pid not in [x['id'] for x in call('/api/projects')];refused('/api/project/'+pid)
            work=tmp/'workspace';assert not (work/'projects'/pid).exists() and (work/'_studio'/'trash'/pid/'files'/'sources'/'sample.txt').is_file()
            t=call('/api/trash');assert t[0]['id']==pid and t[0]['files']>=2 and t[0]['deleted']
            call('/api/trash/restore',{'pid':pid});assert call('/api/project/'+pid)['files'] and call('/api/trash')==[]
            call('/api/project/delete',{'pid':pid});refused('/api/trash/purge',{});assert call('/api/trash/purge',{'pid':pid})['removed']==1
            assert call('/api/trash')==[] and not (work/'_studio'/'trash'/pid).exists();refused('/api/trash/restore',{'pid':pid});refused('/api/project/delete',{'pid':'../x'})
            for n in ('[TEST] a','[TEST] b'):call('/api/project/delete',{'pid':call('/api/projects',{'name':n})['id']})
            assert call('/api/trash/purge',{'all':True})['removed']==2 and call('/api/trash')==[]
            with urllib.request.urlopen(origin+'/fonts/fonts.css') as r:assert b'Source Serif 4' in r.read()
            print('PASS: all skills, 192+24 layouts, local token, source upload/download, traversal rejection, MCP one-time allow/deny, permission modes, session resume, errors, stop, rename/trash/restore/purge (mock CLI only).')
        finally:server.terminate();server.wait(timeout=10)
if __name__=='__main__':main()
