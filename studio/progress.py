"""Live progress for a Studio run: what the agent is doing now and how far along it is.

Three sources, best first:
- the talk folder's STATUS.md (medical-deck writes one row per stage: todo / doing / done / blocked),
- the agent's own to-do list (TodoWrite or TaskCreate/TaskUpdate tool calls in the stream),
- otherwise only the step count, elapsed time and the last action.
"""
from __future__ import annotations

import os
import re
import time
from pathlib import Path

ROW = re.compile(r"^\s*\|\s*(\d{1,2})\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|")
DONE = re.compile(r"\bdone\b|xong|hoàn\s+thành|đã\s+(?:được\s+)?duyệt", re.I)
DOING = re.compile(r"\bdoing\b|in\s+progress|đang", re.I)
BLOCKED = re.compile(r"\bblocked\b|bị\s+chặn|chờ\s+(?:duyệt|bạn|người)", re.I)
MAX_TEXT = 140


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
        stages = talk_stages(project_dir)
        if stages:
            done = sum(s["state"] == "done" for s in stages)
            doing = sum(s["state"] == "doing" for s in stages)
            out["stages"] = stages
            out["percent"] = round(100 * (done + 0.5 * doing) / len(stages))
            cur = next((s for s in stages if s["state"] in ("doing", "blocked")), None) or \
                next((s for s in stages if s["state"] == "todo"), None)
            out["stage"] = cur
        if self.todos:
            todos = list(self.todos.values())
            out["todos"] = todos[:12]
            if out["percent"] is None:
                done = sum(t["status"] == "completed" for t in todos)
                doing = sum(t["status"] == "in_progress" for t in todos)
                out["percent"] = round(100 * (done + 0.5 * doing) / len(todos))
        return out


def talk_stages(project_dir, max_depth=3):
    """Stages from the most recently changed STATUS.md that sits next to a brief.md in the project."""
    best, best_t = None, 0
    root = Path(project_dir)
    if not root.is_dir():
        return []
    base = len(root.parts)
    for folder, dirs, files in os.walk(root):
        if len(Path(folder).parts) - base >= max_depth:
            dirs[:] = []
        dirs[:] = [d for d in dirs if not d.startswith((".", "_")) and d not in ("node_modules", "sources")]
        if "STATUS.md" in files and "brief.md" in files:
            p = Path(folder) / "STATUS.md"
            try:
                t = p.stat().st_mtime
            except OSError:
                continue
            if t > best_t:
                best, best_t = p, t
    if not best:
        return []
    stages = []
    try:
        lines = best.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    for line in lines:
        m = ROW.match(line)
        if not m:
            continue
        state = m.group(3)
        st = "done" if DONE.search(state) and not DOING.search(state) else \
            "blocked" if BLOCKED.search(state) else "doing" if DOING.search(state) else "todo"
        stages.append({"n": int(m.group(1)), "name": _short(m.group(2), 40), "state": st})
    return stages[:12]
