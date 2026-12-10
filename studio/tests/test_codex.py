#!/usr/bin/env python3
"""Test the Codex adapter with a synthetic CLI. No network/model access."""
import json,os,re,subprocess,sys,tempfile,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MOCK=r'''#!/usr/bin/env python3
import sys as _s, traceback as _t
_s.excepthook=lambda *e:(open(_s.argv[0]+'.log','a',encoding='utf-8').write(''.join(_t.format_exception(*e))),_s.__excepthook__(*e))
import sys,json,uuid
from pathlib import Path
a=sys.argv[1:];p=sys.stdin.buffer.read().decode('utf-8')  # Studio writes UTF-8; Windows would decode as cp1252;sid=a[a.index('resume')+1] if 'resume' in a else str(uuid.uuid4())
assert '--sandbox' in a and a[a.index('--sandbox')+1]=='workspace-write'
assert '--ask-for-approval' in a and a[a.index('--ask-for-approval')+1]=='never'
assert 'sandbox_workspace_write.network_access=false' in a
assert 'panda-agent/SKILL.md' in p
assert not any('dangerously' in x for x in a)
def emit(x):print(json.dumps(x),flush=True)
emit({'type':'thread.started','thread_id':sid})
if 'FAIL_TEST' in p:emit({'type':'turn.failed','error':{'message':'Synthetic failure'}});sys.exit(1)
Path('outputs/codex-test.txt').write_text('[TEST] synthetic file')
emit({'type':'item.completed','item':{'type':'agent_message','text':'[TEST] Codex response '+sid}})
emit({'type':'turn.completed'})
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

with tempfile.TemporaryDirectory() as td:
 tmp=Path(td);mock=tmp/'mock-codex';mock.write_text(MOCK, encoding="utf-8");mock.chmod(0o755);MOCK_LOG[0]=str(mock)+'.log';mock=windows_wrapper(mock)
 server=subprocess.Popen([sys.executable,'-B',str(ROOT/'studio/server.py'),'--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'PANDA_STUDIO_HOME':str(tmp/'workspace'),'PANDA_CODEX_BIN':str(mock)}, encoding="utf-8", errors="replace")
 try:
  assert 'Studio' in server.stdout.readline();origin=server.stdout.readline().strip();token=re.search(r'name="panda-token" content="([^"]+)"',urllib.request.urlopen(origin).read().decode())[1]
  def call(path,body=None):
   req=urllib.request.Request(origin+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','X-Panda-Token':token});return json.load(urllib.request.urlopen(req,timeout=10))
  def wait(id):
   for _ in range(120):
    r=call('/api/run/'+id)
    if r['status']!='running':return r
    time.sleep(.1)
   raise AssertionError('Timed out')
  pid=call('/api/projects',{'name':'[TEST] Codex project'})['id'];assert call('/api/status')['codex']
  d={'pid':pid,'provider':'codex','prompt':'Test','skill':'medical-deck','scenario':'S002'}
  r=wait(call('/api/run',d)['id']);assert r['status']=='completed',(r,mock_log());sid=r['session'];p=call('/api/project/'+pid);assert p['provider']=='codex' and p['session']==sid and p['files'][0]['path']=='outputs/codex-test.txt'
  assert wait(call('/api/run',{**d,'prompt':'Continue'})['id'])['session']==sid
  try:call('/api/run',{**d,'provider':'claude'});raise AssertionError('Mixed providers accepted')
  except urllib.error.HTTPError as e:assert e.code==400
  assert wait(call('/api/run',{**d,'prompt':'FAIL_TEST'})['id'])['status']=='error'
  call('/api/reset',{'pid':pid});assert call('/api/project/'+pid)['provider'] is None
  print('PASS: Codex mock run, output, session resume, provider separation, failure, reset, sandbox arguments')
 finally:server.terminate();server.wait(timeout=10)
