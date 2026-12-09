#!/usr/bin/env python3
"""Minimal stdio MCP tool: ask the local Studio for an explicit allow/deny.
Never grants on errors/timeouts. Does not execute the requested tool.
"""
import json, os, sys, urllib.request

TOOL = {"name":"approve", "description":"Request one explicit local user permission decision for a Claude Code tool call. Never auto-approve.", "inputSchema":{"type":"object","properties":{"tool_name":{"type":"string"},"input":{"type":"object"}},"required":["tool_name","input"],"additionalProperties":True}}

def decide(args):
    deny={"behavior":"deny","message":"No explicit approval received from Medskill Panda Studio."}
    try:
        url=os.environ['PANDA_PERMISSION_URL']; secret=os.environ['PANDA_PERMISSION_SECRET']
        if not url.startswith('http://127.0.0.1:'): return deny
        req=urllib.request.Request(url, data=json.dumps(args,ensure_ascii=False).encode(), headers={'Content-Type':'application/json','X-Panda-Bridge':secret}, method='POST')
        with urllib.request.urlopen(req,timeout=125) as r: result=json.load(r)
        return {"behavior":"allow"} if result.get('behavior')=='allow' else deny
    except Exception:
        return deny

def reply(obj):
    print(json.dumps(obj,ensure_ascii=False),flush=True)

for line in sys.stdin:
    try:
        q=json.loads(line); method=q.get('method'); rid=q.get('id'); p=q.get('params') or {}
        if rid is None: continue
        if method=='initialize':
            version=p.get('protocolVersion','2024-11-05')
            result={'protocolVersion':version,'capabilities':{'tools':{}},'serverInfo':{'name':'panda-permission','version':'1.0.0'}}
        elif method=='tools/list': result={'tools':[TOOL]}
        elif method=='ping': result={}
        elif method=='tools/call' and p.get('name')=='approve':
            d=decide(p.get('arguments') or {})
            result={'content':[{'type':'text','text':json.dumps(d)}]}
        else:
            reply({'jsonrpc':'2.0','id':rid,'error':{'code':-32601,'message':'Unsupported method'}});continue
        reply({'jsonrpc':'2.0','id':rid,'result':result})
    except Exception as e:
        print('Permission bridge: invalid request',file=sys.stderr,flush=True)
