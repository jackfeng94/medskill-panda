#!/usr/bin/env python3
"""Create an optional MCP submission copy after deploying the public read-only catalog."""
import argparse,json,shutil
from pathlib import Path
from urllib.parse import urlsplit
ap=argparse.ArgumentParser();ap.add_argument('--url',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();u=urlsplit(a.url)
if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment or u.hostname in ('localhost','127.0.0.1','example.com') or '.' not in u.hostname or u.path!='/mcp':raise SystemExit('Provide the real public HTTPS /mcp endpoint.')
root=Path(__file__).resolve().parents[1]/'plugin';shutil.copytree(root,a.output)
(a.output/'mcp.json').write_text(json.dumps({'$schema':'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json','mcpServers':{'bamboo':{'type':'streamable-http','url':a.url,'extensions':{'com.openai':{'auth':{'type':'none'}}}}}},indent=2)+'\n', encoding="utf-8")
print('Created a package folder. Verify the live MCP endpoint and UI before zipping/submitting.')
