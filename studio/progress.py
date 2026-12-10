"""Live progress for a Studio run: what the agent is doing now and how far along it is.

Three sources, best first:
- the talk folder's STATUS.md (medical-deck writes one row per stage: todo / doing / done / blocked,
  and `doing 4/12` while it works through a list),
- the agent's own to-do list (TodoWrite or TaskCreate/TaskUpdate tool calls in the stream),
- otherwise only the step count, elapsed time and the last action.

Percent and time left are estimates. Stages are weighted by how long they usually take (TYPICAL);
within a stage the `n/m` count, or failing that the to-do list, says how far it is. Time left for
the current stage comes from its own pace once it has a count, otherwise from its typical length;
later stages use their typical length, scaled by how fast this run has been so far.
"""
from __future__ import annotations

import os
import re
import time
from pathlib import Path

DONE = re.compile(r"\bdone\b|xong|hoàn\s+thành|đã\s+(?:được\s+)?duyệt", re.I)
DOING = re.compile(r"\bdoing\b|in\s+progress|đang", re.I)
BLOCKED = re.compile(r"\bblocked\b|bị\s+chặn|chờ\s+(?:duyệt|bạn|người)", re.I)
COUNT = re.compile(r"(\d{1,4})\s*/\s*(\d{1,4})")
MAX_TEXT = 140
# Typical seconds per stage, by words in its name; the first match wins.
TYPICAL = [
    (re.compile(r"interview|grill|phỏng\s*vấn", re.I), 90),
    (re.compile(r"brief", re.I), 60),
    (re.compile(r"template|mẫu", re.I), 180),
    (re.compile(r"plan|kế\s*hoạch|dàn\s*ý", re.I), 300),
    (re.compile(r"evidence|research|bằng\s*chứng|tài\s*liệu", re.I), 600),
    (re.compile(r"figure|hình", re.I), 480),
    (re.compile(r"build|dựng|tạo\s*slide", re.I), 720),
    (re.compile(r"audit|check|kiểm\s*tra|rà\s*soát", re.I), 360),
    (re.compile(r"deliver|bàn\s*giao|giao", re.I), 60),
]
DEFAULT_STAGE = 240


def typical(name):
    for rx, sec in TYPICAL:
        if rx.search(name or ""):
            return sec
    return DEFAULT_STAGE


def _short(text, n=MAX_TEXT):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 1] + "…"


def _rel(path, root):
    try:
        return str(Path(path).resolve().relative_to(Path(root).resolve())).replace(os.sep, "/")
    except (ValueError, OSError):
        return Path(str(path)).name


def describe_tool(name, inp, root):
    """A short {kind, target} for a tool call, safe to show (no file contents, commands cut short)."""
    inp = inp if isinstance(inp, dict) else {}
    name = str(name or "Tool")
    if name in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        return {"kind": "write", "target": _rel(inp.get("file_path") or inp.get("notebook_path") or "", root)}
    if name == "Read":
        return {"kind": "read", "target": _rel(inp.get("file_path", ""), root)}
    if name in ("Bash", "PowerShell"):
        return {"kind": "run", "target": _short(inp.get("description") or inp.get("command"), 90)}
    if name in ("Grep", "Glob"):
        return {"kind": "search-files", "target": _short(inp.get("pattern"), 60)}
    if name == "Skill":
        return {"kind": "skill", "target": _short(inp.get("skill") or inp.get("name"), 60)}
    if name in ("WebSearch",):
        return {"kind": "web", "target": _short(inp.get("query"), 80)}
    if name in ("WebFetch",):
        url = str(inp.get("url", ""))
        return {"kind": "web", "target": re.sub(r"^https?://([^/]+).*$", r"\1", url)[:80]}
    if name in ("Task", "Agent"):
        return {"kind": "agent", "target": _short(inp.get("description") or inp.get("subagent_type"), 80)}
    if name in ("TodoWrite", "TaskCreate", "TaskUpdate"):
        return {"kind": "plan", "target": ""}
    if name.startswith("mcp__"):
        parts = name.split("__")
        return {"kind": "tool", "target": _short(parts[-1] if len(parts) > 2 else name, 60)}
    return {"kind": "tool", "target": _short(name, 60)}


class Tracker:
    """Collects what the stream says; Run owns one."""

    def __init__(self, root):
        self.root = root
        self.started = time.time()
        self.steps = 0
        self.last = None
        self.last_at = None
        self.todos = {}   # id or content -> {"content", "status"}
        self.recent = []  # last few actions, newest last
        self.composing = None  # the block being written right now (partial messages)
        self.stage_start = {}  # stage name -> when this run first saw it in progress
        self.stage_took = {}   # stage name -> seconds it took in this run
        self.first_percent = None
        self.deck = False  # set for slide and poster jobs: before a talk folder exists the interview is running

    def tool(self, name, inp):
        d = describe_tool(name, inp, self.root)
        d["at"] = time.time()
        self.steps += 1
        self.last, self.last_at = d, d["at"]
        self.recent = (self.recent + [d])[-8:]
        self._todos(name, inp if isinstance(inp, dict) else {})
        return d

    def activity(self):
        self.last_at = time.time()

    def stream(self, ev):
        """Partial-message events (--include-partial-messages): show a tool call while it is being
        written, which for a long slide file can take minutes before the finished call arrives."""
        self.last_at = time.time()
        if not isinstance(ev, dict):
            return
        typ = ev.get("type")
        if typ == "content_block_start":
            block = ev.get("content_block") or {}
            if block.get("type") == "tool_use":
                self.composing = {"tool": str(block.get("name", "Tool"))[:60], "target": "", "chars": 0, "head": ""}
            elif block.get("type") in ("text", "thinking"):
                self.composing = {"tool": block.get("type"), "target": "", "chars": 0, "head": ""}
        elif typ == "content_block_delta" and self.composing:
            delta = ev.get("delta") or {}
            piece = delta.get("partial_json") or delta.get("text") or delta.get("thinking") or ""
            self.composing["chars"] += len(piece)
            if delta.get("partial_json") is not None and not self.composing["target"] and len(self.composing["head"]) < 2000:
                self.composing["head"] += piece
                m = re.search(r'"(file_path|notebook_path|description|command|query|skill|pattern)"\s*:\s*"((?:[^"\\]|\\.){1,300})"',
                              self.composing["head"])
                if m:
                    value = m.group(2).replace('\\"', '"').replace("\\\\", "\\")
                    self.composing["target"] = _rel(value, self.root) if m.group(1).endswith("path") else _short(value, 90)
        elif typ in ("content_block_stop", "message_stop"):
            self.composing = None

    def _todos(self, name, inp):
        if name == "TodoWrite" and isinstance(inp.get("todos"), list):
            self.todos = {}
            for i, t in enumerate(inp["todos"]):
                if isinstance(t, dict):
                    self.todos[str(i)] = {"content": _short(t.get("content") or t.get("activeForm"), 90),
                                          "status": str(t.get("status", "pending"))}
        elif name == "TaskCreate":
            key = str(len(self.todos))
            self.todos[key] = {"content": _short(inp.get("subject") or inp.get("description"), 90), "status": "pending"}
        elif name == "TaskUpdate" and inp.get("taskId") is not None:
            key = str(int(inp["taskId"]) - 1) if str(inp["taskId"]).isdigit() else str(inp["taskId"])
            if key in self.todos and inp.get("status"):
                self.todos[key]["status"] = str(inp["status"])

    def snapshot(self, project_dir):
        now = time.time()
        out = {"elapsed": int(now - self.started), "steps": self.steps, "last": self.last,
               "idle": int(now - self.last_at) if self.last_at else int(now - self.started),
               "recent": self.recent[-5:], "percent": None,
               "composing": {k: v for k, v in self.composing.items() if k != "head"} if self.composing else None, "stage": None, "stages": [], "todos": []}
        todos = list(self.todos.values())
        todo_frac = None
        if todos:
            out["todos"] = todos[:12]
            done = sum(t["status"] == "completed" for t in todos)
            doing = sum(t["status"] == "in_progress" for t in todos)
            todo_frac = (done + 0.5 * doing) / len(todos)
        stages = talk_stages(project_dir)
        if not stages and self.deck:
            stages = [{"n": i + 1, "name": name, "state": "doing" if i == 0 else "todo"} for i, (name, _) in enumerate(ARTIFACTS)]
        if stages:
            out["stages"] = stages
            self._stage_clock(stages, now)
            cur = next((s for s in stages if s["state"] in ("doing", "blocked")), None) or \
                next((s for s in stages if s["state"] == "todo"), None)
            out["stage"] = cur
            total = sum(typical(s["name"]) for s in stages)
            got = 0.0
            for s in stages:
                f = 1.0 if s["state"] == "done" else self._fraction(s, todo_frac) if s is cur else 0.0
                got += typical(s["name"]) * f
            out["percent"] = min(99, round(100 * got / total)) if cur else 100
            if cur:
                cur["percent"] = round(100 * self._fraction(cur, todo_frac))
                out["stage_eta"], out["eta"] = self._eta(stages, cur, todo_frac, now)
        elif todo_frac is not None:
            out["percent"] = round(100 * todo_frac)
            out["eta"] = self._rate_eta(out["percent"], now)
        return out

    def _stage_clock(self, stages, now):
        for s in stages:
            if s["state"] in ("doing", "blocked") and s["name"] not in self.stage_start:
                self.stage_start[s["name"]] = now
            elif s["state"] == "done" and s["name"] in self.stage_start and s["name"] not in self.stage_took:
                self.stage_took[s["name"]] = now - self.stage_start[s["name"]]

    @staticmethod
    def _fraction(stage, todo_frac):
        if stage.get("total"):
            return min(1.0, stage["count"] / stage["total"])
        if stage["state"] == "doing" and todo_frac is not None:
            return todo_frac
        return 0.3 if stage["state"] == "doing" else 0.0

    def _eta(self, stages, cur, todo_frac, now):
        """(seconds left in the current stage, seconds left overall); None while it waits for the user."""
        if cur["state"] == "blocked":
            return None, None
        frac = self._fraction(cur, todo_frac)
        spent = now - self.stage_start.get(cur["name"], now)
        base = typical(cur["name"])
        if cur.get("total") and frac > 0 and spent >= 15:
            left = spent * (1 - frac) / frac
        else:
            left = max(base * (1 - frac) - spent, 0.2 * base)
        # Later stages at their typical length, scaled by this run's pace on finished stages.
        pace = 1.0
        # Only stages watched for a fair share of their length count: one that flipped to done seconds
        # after Studio first saw it says nothing about this run's pace.
        took = [(sec, typical(n)) for n, sec in self.stage_took.items() if sec >= 0.25 * typical(n)]
        if took:
            pace = min(3.0, max(0.5, sum(a for a, _ in took) / sum(b for _, b in took)))
        later = sum(typical(s["name"]) for s in stages if s["state"] == "todo" and s is not cur)
        return int(left), int(left + pace * later)

    def _rate_eta(self, percent, now):
        if self.first_percent is None:
            self.first_percent = percent
        gained, spent = percent - self.first_percent, now - self.started
        if gained >= 5 and spent >= 60 and percent < 100:
            return int(spent * (100 - percent) / gained)
        return None


STATE_WORD = re.compile(r"\b(?:todo|to\s*do|pending|not\s+started|doing|done|blocked|in\s+progress|skipped|n/?a)\b|"
                        r"chưa|đang|xong|hoàn\s+thành|đã\s+duyệt|bỏ\s+qua|bị\s+chặn|chờ", re.I)
LIST_ROW = re.compile(r"^\s*(?:[-*+]|\d{1,2}[.)])\s+(?:\[([ xX~/-])\]\s*)?(.+?)\s*$")
SKIPPED = re.compile(r"\bskipped\b|\bn/?a\b|bỏ\s+qua|không\s+cần", re.I)


def _state(text):
    if DONE.search(text) and not DOING.search(text):
        return "done"
    if SKIPPED.search(text):
        return "done"
    if BLOCKED.search(text):
        return "blocked"
    if DOING.search(text):
        return "doing"
    return "todo"


def _row(n, name, state_text):
    name = re.sub(r"[*_`]+", "", name).strip(" -:—–")
    if not name:
        return None
    st = _state(state_text)
    row = {"n": n, "name": _short(name, 40), "state": st}
    c = COUNT.search(state_text)
    if c and st in ("doing", "blocked") and 0 < int(c.group(2)) and int(c.group(1)) <= int(c.group(2)):
        row["count"], row["total"] = int(c.group(1)), int(c.group(2))
    return row


def parse_status(text):
    """Stage rows from STATUS.md. Accepts the table `| 3 | Plan | doing 2/5 |` with or without the
    number column and in any column order, and lists such as `- Plan: doing 2/5` or `- [x] Brief`."""
    stages = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not cells or all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells):
                continue
            num = next((c for c in cells if re.fullmatch(r"\d{1,2}\.?", c)), None)
            rest = [c for c in cells if c is not num]
            state_i = next((i for i, c in enumerate(rest) if i > 0 and STATE_WORD.search(c)), None)
            if state_i is None:
                continue
            row = _row(int(num.rstrip(".")) if num else len(stages) + 1, rest[0], rest[state_i])
        else:
            m = LIST_ROW.match(line)
            if not m:
                continue
            box, body = m.group(1), m.group(2)
            parts = re.split(r"\s*(?:[:—–|]|\s-\s)\s*", body, maxsplit=1)
            name, tail = parts[0], parts[1] if len(parts) > 1 else ""
            if box is not None:
                tail = ("done " if box in "xX" else "doing " if box in "~/-" else "todo ") + tail
            elif not STATE_WORD.search(tail):
                continue
            row = _row(len(stages) + 1, name, tail)
        if row:
            stages.append(row)
    return stages[:12]


# When STATUS.md is missing or unreadable, the files of the talk folder still say how far it is.
ARTIFACTS = [
    ("Interview", ["brief.md"]),
    ("Plan", ["plan.md"]),
    ("Evidence", ["evidence"]),
    ("Figures", ["figures/manifest.json"]),
    ("Build", ["build", "deck.json"]),
    ("Audit", ["audit"]),
    ("Deliver", ["out"]),
]


def _has(folder, rel):
    p = folder / rel
    try:
        return p.is_file() or (p.is_dir() and any(p.iterdir()))
    except OSError:
        return False


def infer_stages(folder):
    folder = Path(folder)
    reached = [any(_has(folder, r) for r in rels) for _, rels in ARTIFACTS]
    if not any(reached):
        return []
    last = max(i for i, r in enumerate(reached) if r)
    stages = []
    for i, (name, _) in enumerate(ARTIFACTS):
        # The newest artifact is the stage in progress; after the brief, the next stage (the plan) is.
        state = "done" if i < last or (i == last == 0) else "doing" if i == last else "todo"
        if last == 0 and i == 1:
            state = "doing"
        stages.append({"n": i + 1, "name": name, "state": state})
    return stages


def talk_stages(project_dir, max_depth=3):
    """Stages of the most recently changed talk folder in the project (a folder with STATUS.md,
    brief.md or plan.md): from STATUS.md when it can be read, otherwise from the folder's files."""
    best, best_t = None, 0
    root = Path(project_dir)
    if not root.is_dir():
        return []
    base = len(root.parts)
    for folder, dirs, files in os.walk(root):
        if len(Path(folder).parts) - base >= max_depth:
            dirs[:] = []
        dirs[:] = [d for d in dirs if not d.startswith((".", "_")) and d not in ("node_modules", "sources")]
        names = {f.lower() for f in files}
        if names & {"status.md", "brief.md", "plan.md"}:
            t = 0
            for f in files:
                if f.lower() in ("status.md", "brief.md", "plan.md"):
                    try:
                        t = max(t, (Path(folder) / f).stat().st_mtime)
                    except OSError:
                        pass
            if t > best_t:
                best, best_t = Path(folder), t
    if not best:
        return []
    status = next((best / f for f in os.listdir(best) if f.lower() == "status.md"), None)
    if status:
        try:
            stages = parse_status(status.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            stages = []
        if len(stages) >= 2:
            return stages
    return infer_stages(best)
