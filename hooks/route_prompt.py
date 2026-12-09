#!/usr/bin/env python3
"""UserPromptSubmit hook: send slide, poster and Bamboo requests to the right skill.

With many plugins installed, Claude Code drops the descriptions of rarely used skills from
the skill list, so a request such as "make 5 slides on drug X" may go straight to a
builder skill. When the prompt asks for slides, a deck or a presentation, this hook adds a
short reminder: start from medskill-panda:medical-deck, and make the first reply the
interview. A request to make a poster is sent to presentation-bamboo and the poster builders;
a request to browse Bamboo layouts or get an empty wireframe, to presentation-bamboo. Silent
for every other prompt, and on any error of its own.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from talk import emit, read_event  # noqa: E402

DECK_WORDS = re.compile(
    r"\b(?:slides?|slide\s*deck|decks?|presentations?|power\s?point|pptx|keynote|journal\s+club|"
    r"grand\s+rounds|poster\s+talk)\b"
    r"|trình\s+chiếu|thuyết\s+trình|bài\s+trình\s+bày|bài\s+giảng|báo\s+cáo\s+(?:ca|chuyên\s+đề)|"
    r"sinh\s+hoạt\s+khoa\s+học",
    re.I)

POSTER_WORDS = re.compile(r"\b(?:e[- ]?posters?|posters?)\b|áp\s+phích", re.I)
POSTER_TALK = re.compile(
    r"\bposter\s+(?:talk|oral\s+presentation)\b|oral\s+poster\s+presentation|thuyết\s+trình\s+poster", re.I)
BAMBOO_WORDS = re.compile(
    r"\b(?:medskill\s+panda\s+bamboo|presentation-bamboo|bamboo|wireframes?)\b"
    r"|(?:xem|chọn|tìm|browse|preview|choose)\s+(?:các\s+)?(?:layout|bố\s+cục|bamboo)"
    r"|(?:empty|blank)\s+(?:poster|slide)\s+template|khung\s+(?:mẫu|trống)",
    re.I)
BAMBOO_BROWSE = re.compile(
    r"\b(?:browse|preview|choose|show|find|wireframes?|empty|blank)\b|xem|chọn|tìm|khung\s+(?:mẫu|trống)", re.I)
CREATE_WORDS = re.compile(
    r"\b(?:create|make|design|build|generate|redesign|convert|prepare|draft|edit|audit|format|export|"
    r"layout|template|print|pptx|powerpoint|latex)\b|tạo|thiết\s+kế|làm|dựng|soạn|chỉnh\s+sửa|xuất|bố\s+cục|in\s+poster",
    re.I)

DECK_REMINDER = (
    "Medskill Panda: this prompt asks for slides or a presentation. If the topic is medical, "
    "health-science or research (dry, wet or hybrid lab included), call the Skill tool with "
    "medskill-panda:medical-deck before anything else, and use medskill-panda:presentation-bamboo "
    "for layouts during planning; do not start from html-deck-building, pptx-deck-building or "
    "beamer-deck-building. Unless a talk folder with a "
    "brief the user has confirmed already exists, this turn's reply is the deck-grilling "
    "interview: one round of numbered questions, each with a recommended answer. Then end the "
    "turn and wait for the answers: no talk folder, files, literature searches or slides yet."
)

POSTER_REMINDER = (
    "Medskill Panda: for a scientific or medical poster or e-poster, start with "
    "medskill-panda:presentation-bamboo. Confirm venue, exact size and orientation, content, approved "
    "source assets and output format. An editable PPTX poster goes through medskill-panda:pptx-posters "
    "with its manifest, approval and safety gates; LaTeX/PDF through medskill-panda:latex-posters. A "
    "Bamboo wireframe is a labelled draft only. If oral slides are asked for too, run medical-deck for them."
)

BAMBOO_REMINDER = (
    "Medskill Panda: to browse Bamboo layouts or get a layout-only wireframe, start with "
    "medskill-panda:presentation-bamboo. Filled slides or posters still go through medical-deck or the "
    "poster builders with their approval and evidence steps; a wireframe is never the final file."
)


def wants_deck(prompt: str) -> bool:
    p = prompt.strip()
    return bool(p) and not p.startswith("/") and bool(DECK_WORDS.search(p))


def route(prompt: str) -> str | None:
    """The reminder for this prompt, or None."""
    p = prompt.strip()
    if not p or p.startswith("/"):
        return None
    if BAMBOO_WORDS.search(p) and BAMBOO_BROWSE.search(p):
        return BAMBOO_REMINDER
    if POSTER_WORDS.search(p) and not POSTER_TALK.search(p) and CREATE_WORDS.search(p):
        return POSTER_REMINDER
    if wants_deck(p):
        return DECK_REMINDER
    return None


def main() -> int:
    try:
        message = route(read_event().get("prompt") or "")
        if message:
            emit({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                         "additionalContext": message}})
    except Exception:  # fail open
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
