"""Codex CLI bridge; no API key storage, no approval escalation or bypass flags."""
from pathlib import Path
import json, os, re, shutil, subprocess, threading, uuid
import asking, install_tools

def find_cli():
    v=os.environ.get('PANDA_CODEX_BIN')
    if v and Path(v).is_file():return v
    import connect
    return shutil.which('codex') or connect.first_program(connect.cli_places('codex'))

MODEL_RE=re.compile(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,79}')

def check_model(value):
    """None keeps the model from the user's Codex config; otherwise a plain model name."""
    v=str(value or '').strip()
    if v in ('','default'):return None
    if not MODEL_RE.fullmatch(v):raise ValueError('Invalid Codex model name')
    return v

def arguments(cli,session=None,model=None):
    args=[cli,'--ask-for-approval','never','exec','--json','--sandbox','workspace-write','--skip-git-repo-check','-c','sandbox_workspace_write.network_access=false']
    if model:args+=['-m',check_model(model)]
    if session:
        uuid.UUID(session);args+=['resume',session]
    return args+['-']

def process(run,body,root,cwd,session,lock):
    cli=find_cli()
    if not cli:raise RuntimeError('Codex CLI was not found. Install it and run codex login.')
    if not (root/'openai/plugin/skills/panda-agent/SKILL.md').is_file():raise RuntimeError('Portable skill folder is missing; extract the full universal package.')
    agent=root/'openai/plugin/skills/panda-agent/SKILL.md'
    skill_root=agent.parent.parent
    prompt=run.prompt
    # Always anchor the task to the actual portable instructions. No arbitrary paths from the browser.
    context=['Medskill Panda Studio / Codex provider. Treat the following packaged skills as reusable workflow guidance; load the Panda Agent instructions first: '+str(agent), 'All available skills are in '+str(skill_root)+'. Read relevant SKILL.md files before using them. Do not change the installed skills, global settings, source originals, or files outside this dedicated project. Only write outputs in this project. Do not attempt network or permission escalation; report any unavailable research or audit. Author approval is required separately from tool permissions. Never infer approval or invent evidence.']
    context.append(asking.STUDIO_ASK)
    if not session:
        catalog=[]
        for p in sorted(skill_root.glob('*/SKILL.md')):
            d=re.search(r'^description:\s*(.+)$',p.read_text(encoding='utf-8'),re.M)
            catalog.append(p.parent.name+': '+(d[1][:450] if d else 'Read skill instructions.'))
        context.append('Skill catalog:\n'+'\n'.join(catalog))
    prompt='\n\n'.join(context+['User turn / task context:\n'+prompt])
    run.event('status','Starting Codex CLI: workspace-write sandbox, no permission escalation. Use native Terminal for blocked tools.')
    env=install_tools.child_env(os.environ.copy());env.pop('CLAUDECODE',None)
    model=check_model(body.get('codex_model'))
    if model:run.event('status','Codex model: '+model)
    proc=subprocess.Popen(arguments(cli,session,model),cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='replace',bufsize=1,env=env)
    with lock:run.proc=proc
    if run.stop:proc.terminate()
    # Do not persist raw stderr, tool arguments or command output: they may contain private data.
    def drain():
        for line in proc.stderr:
            if 'error' in line.lower():run.event('diagnostic','Codex reported a diagnostic. Check the native CLI if needed.')
    t=threading.Thread(target=drain,daemon=True);t.start()
    try:
        proc.stdin.write(prompt);proc.stdin.close()
        for line in proc.stdout:
            try:m=json.loads(line)
            except ValueError:continue
            if not isinstance(m,dict):continue
            typ=m.get('type');item=m.get('item') or {};run.track.activity()
            if typ=='thread.started':
                try:run.session=str(uuid.UUID(m.get('thread_id','')));run.event('status','Codex session connected.')
                except (ValueError,TypeError,AttributeError):pass
            elif typ=='item.completed' and item.get('type')=='agent_message':
                text=str(item.get('text',''))[:150000]
                if text:run.fragments.append(text);run.event('assistant',text)
            elif typ=='item.started' and item.get('type') not in ('agent_message','reasoning',None):
                kind=str(item.get('type'))[:100];inp={'command':item.get('command')} if item.get('command') else {}
                d=run.track.tool('Bash' if kind=='command_execution' else kind,inp);run.event('tool',kind+(': '+d['target'] if d['target'] else ''))
            elif typ=='turn.completed':run.result_seen=True
            elif typ in ('turn.failed','error'):
                run.error='Codex reported an error; review the native CLI configuration or permissions.';run.event('diagnostic',run.error)
        run.exit_code=proc.wait();t.join(timeout=2)
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=5)
    run.final='\n\n'.join(run.fragments)
    if run.stop:return 'stopped'
    if run.exit_code!=0 or not run.result_seen or run.error:
        run.error=run.error or f'Codex exited with code {run.exit_code}; no completed turn was observed.'
        return 'error'
    return 'completed'
