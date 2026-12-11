#!/usr/bin/env python3
"""Rule-based Bamboo suggestions: no model, no network.

The catalogue is organised in three layers (references/bamboo.json):
  talks     what is being presented (journal club, research report, lecture, case, proposal, lab meeting)
  jobs      what one slide has to say; each of the 60 slide types (patterns) belongs to one job
  scenarios recipes (several slides, a whole-talk skeleton) and examples (one slide type with its own advice)

suggest() ranks scenarios for a talk, an optional job and optional search words, and says why each
one was picked. studio/web/app.js and openai/mcp/widget.html use the same rules.
"""
from __future__ import annotations

import json
import pathlib
import re
import unicodedata

REFS = pathlib.Path(__file__).resolve().parents[1] / "references"


def load(path=None):
    return json.loads(pathlib.Path(path or REFS / "bamboo.json").read_text(encoding="utf-8"))


def norm(s):
    s = unicodedata.normalize("NFD", str(s).casefold().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def tokens(q):
    return re.findall(r"[\w-]+", norm(q or ""))


def text_of(s, patterns):
    """Title words, and body words (group, advice, slide types with their labels)."""
    labels = " ".join(patterns[p].get("label", "") + " " + patterns[p].get("vi", "") for p in s["sequence"])
    return norm(s["vi"] + " " + s["en"]), norm(s["group"] + " " + s["guidance"] + " " + " ".join(s["sequence"]) + " " + labels)


def word_in(t, text):
    return re.search(r"(?<![\w])" + re.escape(t), text) is not None


def uses(bamboo, pid):
    """How many scenarios use a slide type: a rough measure of how common it is."""
    return sum(pid in s["sequence"] for s in bamboo["scenarios"])


def score(s, bamboo, talk=None, job=None, q=""):
    """(points, reasons) for one scenario, or None when it does not fit."""
    pats = bamboo["patterns"]
    pts, why = 0, []
    if talk:
        if talk not in s.get("talk", []):
            return None
        pts += 4
    if job:
        in_job = [p for p in s["sequence"] if pats[p]["job"] == job]
        if not in_job:
            return None
        if s["kind"] == "example":
            pts += 6
        else:
            pts += 2 + min(len(in_job), 3)
        # common slide types first: a forest plot before a waterfall plot when both fit
        pts += min(uses(bamboo, in_job[0]), 20) / 10
        why.append(("type", in_job[0]))
    elif s["kind"] == "recipe":
        # a whole-talk skeleton: opens or closes like a talk, and longer ones cover more of it
        pts += 3 + (2 if {"cover", "summary"} & set(s["sequence"]) else 0) + min(s["slides"], 6) / 3
    words = tokens(q)
    if words:
        title, body = text_of(s, pats)
        hit = [t for t in words if word_in(t, title) or word_in(t, body)]
        if not hit:
            return None
        pts += sum(5 if word_in(t, title) else 1 for t in hit)
        why.append(("words", " ".join(hit)))
    if s["kind"] == "recipe":
        why.append(("slides", s["slides"]))
    return pts, why


def suggest(bamboo, talk=None, job=None, q="", n=3):
    """Top n scenarios with reasons. Falls back to other talks when the chosen one has too few."""
    def ranked(t):
        out = []
        for s in bamboo["scenarios"]:
            r = score(s, bamboo, t, job, q)
            if r:
                out.append((r[0], s, r[1]))
        out.sort(key=lambda x: (-x[0], x[1]["id"]))
        return out

    picked, seen = [], set()
    for t in ([talk, None] if talk else [None]):
        for pts, s, why in ranked(t):
            key = tuple(s["sequence"])
            if s["id"] in {p["id"] for p in picked} or key in seen:
                continue
            seen.add(key)
            reasons = ([("talk", talk)] if t and talk else []) + why
            picked.append({"id": s["id"], "vi": s["vi"], "en": s["en"], "kind": s["kind"], "slides": s["slides"],
                           "sequence": s["sequence"], "score": pts, "reasons": reasons})
            if len(picked) >= n:
                return picked
    return picked


def reason_text(reasons, bamboo, lang="vi"):
    talks = {t["id"]: t for t in bamboo["talks"]}
    out = []
    for kind, v in reasons:
        if kind == "talk":
            out.append(("hợp với " if lang == "vi" else "fits ") + talks[v][lang])
        elif kind == "type":
            p = bamboo["patterns"][v]
            out.append(("kiểu slide: " + p["vi"]) if lang == "vi" else ("slide type: " + p["label"]))
        elif kind == "words":
            out.append(("khớp: " if lang == "vi" else "matches: ") + v)
        elif kind == "slides":
            out.append((f"bộ khung {v} slide") if lang == "vi" else (f"{v}-slide skeleton"))
    return "; ".join(out)
