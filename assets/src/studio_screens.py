"""Screenshots of Medskill Panda Studio for the README artwork (plate 05).

    python assets/src/studio_screens.py

Starts Studio on a scratch workspace with a simulated command-line AI (no model is called: it
prints a fixed answer and asks for one tool permission), fills in a few example projects and runs
assets/src/studio_screens.js, which writes studio-home, studio-projects, studio-brief,
studio-permission and studio-answer to assets/src/screens/ at 1250 x 781, scale 1.6 (2000 x 1250 pixels).
Needs Node with Playwright. Project names and the answer are examples, not research.
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "src" / "screens"

ANSWER = """Tôi chưa tạo file hay thư mục nào. Thư mục `sources/` hiện đang trống.

## Gợi ý bố cục Bamboo

Chị/anh đã chọn PowerPoint, 5 slide, tiếng Việt và style `wetlab`, màu xanh tre. Bamboo gợi ý ba phương án cho journal club, phần kết quả lâm sàng:

| Phương án | Trình tự | Khi nào hợp |
|---|---|---|
| **S085 · Journal club 5 slide** (đề xuất) | cover → pico → design → result → summary | Khớp đúng 5 slide: câu hỏi PICO, thiết kế, kết quả chính, rồi thẩm định phê bình. |
| **S012 · RCT trong 4 slide** + bìa | cover → pico → flow → result → safety | Khi muốn có riêng slide CONSORT flow và slide an toàn. |
| **S004 + forest plot** | cover → design → result → forest → summary | Khi bài có nhiều phân nhóm cần một forest plot. |

Trả lời "đồng ý" để dùng S085, hoặc chọn phương án khác."""

# A stand-in for the Claude Code command line: fixed text, one permission request, no model.
MOCK = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
from pathlib import Path
args = sys.argv[1:]
if '--print' not in args:  # version and sign-in checks
    print('2.1.0 (Claude Code)'); sys.exit(0)
def opt(name): return args[args.index(name) + 1] if name in args else None
sid = opt('--resume') or opt('--session-id')
sys.stdin.buffer.read()
def emit(x): print(json.dumps(x, ensure_ascii=False), flush=True)
emit({'type': 'system', 'subtype': 'init', 'session_id': sid})
talk = Path('talk'); talk.mkdir(exist_ok=True)
(talk / 'STATUS.md').write_text('| # | Stage | State |\n|---|---|---|\n| 1 | Brief | done |\n| 2 | Plan | done |\n| 3 | Evidence | doing 1/3 |\n| 4 | Figures | todo |\n| 5 | Build | todo |\n| 6 | Audit | todo |\n', encoding='utf-8')
text = json.loads(os.environ['MOCK_ANSWER'])
emit({'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': text}]}})
raw = opt('--mcp-config')
config = json.loads(raw if raw.lstrip().startswith('{') else open(raw, encoding='utf-8').read())['mcpServers']['panda_permission']
p = subprocess.Popen([config['command'], *config['args']], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={**os.environ, **config['env']})
def rpc(i, method, params):
    p.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': i, 'method': method, 'params': params}) + '\n'); p.stdin.flush()
    return json.loads(p.stdout.readline())
rpc(1, 'initialize', {'protocolVersion': '2024-11-05'}); rpc(2, 'tools/list', {})
emit({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'python3 find-layout.py --suggest', 'description': 'Suggest Bamboo layouts for a journal club'}}]}})
rpc(3, 'tools/call', {'name': 'approve', 'arguments': {'tool_name': 'Bash', 'input': {
    'command': 'cd skills/presentation-bamboo && python3 scripts/find-layout.py --suggest --talk journal-club --job clinical',
    'description': 'Suggest Bamboo layouts for a journal club'}}})
p.terminate(); p.wait()
emit({'type': 'result', 'subtype': 'success', 'result': text, 'session_id': sid})
'''


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        mock = tmp / "mock-claude"
        mock.write_text(MOCK, encoding="utf-8")
        mock.chmod(0o755)
        if os.name == "nt":
            cmd = mock.with_suffix(".cmd")
            cmd.write_text('@"%s" "%s" %%*\r\n' % (sys.executable, mock), encoding="utf-8")
            mock = cmd
        env = dict(os.environ, PANDA_STUDIO_HOME=str(tmp / "workspace"), PANDA_CLAUDE_BIN=str(mock),
                   MOCK_ANSWER=json.dumps(ANSWER), PYTHONDONTWRITEBYTECODE="1")
        server = subprocess.Popen([sys.executable, "-B", str(ROOT / "studio/server.py"), "--no-browser"], env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
        try:
            server.stdout.readline()
            origin = server.stdout.readline().strip()
            with urllib.request.urlopen(origin) as r:
                token = re.search(r'name="panda-token" content="([^"]+)"', r.read().decode())[1]

            def call(path, body):
                req = urllib.request.Request(origin + path, data=json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json", "X-Panda-Token": token})
                with urllib.request.urlopen(req) as r:
                    return json.load(r)

            def project(name, files=()):
                pid = call("/api/projects", {"name": name})["id"]
                for fname, size in files:
                    call("/api/upload", {"pid": pid, "name": fname, "data": base64.b64encode(b"x" * size).decode()})
                return pid

            old = project("Bản nháp đề cương cũ", [("notes.txt", 4000)])
            call("/api/project/delete", {"pid": old})
            project("Luận văn thạc sĩ: viêm mũi xoang mạn", [("data.csv", 380000), ("protocol.docx", 92000), ("refs.bib", 21000)])
            project("Poster hội nghị TMH 2026", [("figure-1.png", 640000), ("abstract.docx", 31000)])
            project("Bài giảng hen phế quản cho sinh viên Y4", [("guideline.pdf", 2400000)])
            project("Journal club SINUS-52")
            OUT.mkdir(parents=True, exist_ok=True)
            subprocess.run(["node", str(ROOT / "assets/src/studio_screens.js"), origin, str(OUT)], check=True)
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    main()
