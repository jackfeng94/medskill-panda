"""The 'Where it runs' figure: four ways in, one Panda agent, three kinds of work.

Top row: where you start, the command or folder it needs, and how the approval steps are held
(filled square: hooks stop the build; open square: instructions only). All four lead to Panda,
which hands the job to one of three lanes. Short labels in large type: the README shows this
figure at about half size. Flat, like swimlane.py: thin rules, no rounded boxes, shadows or
gradients. Used by make_art.py.
"""
from pathlib import Path

from swimlane import (AMBER, BLUE, GREEN, INK, MONO, MUTE, PAPER, PLUM, RED, RULE, SERIF, TEAL,
                      arrow, text)

# skills in the ChatGPT/Codex package, counted so the figure never goes stale
N_OPENAI = sum(1 for p in (Path(__file__).resolve().parents[2] / "openai" / "plugin" / "skills").glob("*/SKILL.md"))

ICON = {  # 32 x 32 line icons
 "terminal": '<rect x="3" y="6" width="26" height="20"/><path d="M8 13l4 3-4 3M15 20h8"/>',
 "browser": '<rect x="3" y="5" width="26" height="22"/><path d="M3 11h26"/><path d="M7 8h1M10 8h1M13 8h1"/><path d="M9 16h14M9 20h9"/>',
 "chat": '<path d="M4 6h20v13H12l-5 5v-5H4z"/><path d="M9 11h10M9 14.5h6"/><path d="M26 11h2v12h-3v3l-4-3h-6"/>',
 "grid": '<rect x="4" y="4" width="24" height="24"/><path d="M4 11h24M14 11v17M14 19h14"/>',
 "panda": '<circle cx="16" cy="17" r="10"/><circle cx="8" cy="8" r="3.5"/><circle cx="24" cy="8" r="3.5"/>'
          '<ellipse cx="12" cy="16" rx="2.2" ry="3"/><ellipse cx="20" cy="16" rx="2.2" ry="3"/><path d="M14 22h4"/>',
 "deck": '<rect x="4" y="5" width="24" height="16"/><path d="M8 17l4-4 3 2 6-6"/><path d="M16 21v5M11 27h10"/>',
 "poster": '<rect x="7" y="3" width="18" height="26"/><path d="M10 7h12M10 11h5v6h-5zM17 11h5M17 14h5M10 21h12M10 24h8"/>',
 "paper": '<path d="M8 4h13l5 5v19H8z"/><path d="M21 4v5h5"/><path d="M12 14h10M12 18h10M12 22h6"/>',
}

# entry: icon, name, where, command or folder, approval line, hooks enforce it?
S = {
 "en": dict(
  title="Where Medskill Panda runs",
  sub="Four ways in, one set of skills.",
  entries=[
   ("terminal", "Claude Code", "terminal, desktop app, web", "claude --agent medskill-panda:panda", "Hooks block the build", True),
   ("browser", "Studio", "a page on your own computer", "python3 -B studio/server.py", "Hooks, via Claude Code", True),
   ("chat", "ChatGPT · Codex", f"{N_OPENAI} skills, no hooks", "openai/plugin", "Approval by instruction", False),
   ("grid", "Bamboo app", "layout picker in the chat", "openai/mcp/server.py", "Read-only", False)],
  hub="Panda", hub_sub="picks the skills; you approve the brief, the plan and the final text",
  lanes=[("deck", RED, "Slides", "medical-deck", ["Bamboo layout S001–S192", "HTML · PPTX · Beamer"]),
         ("poster", PLUM, "Posters", "presentation-bamboo", ["Bamboo layout P001–P024", "PPTX · LaTeX"]),
         ("paper", BLUE, "Papers", "scientific-writing", ["IMRaD, every claim sourced", "Word · LaTeX · Markdown"])],
  checks="Checked by", check_items="evidence-audit · slop-audit · lint_prose",
 ),
 "vi": dict(
  title="Dùng Medskill Panda ở đâu",
  sub="Bốn lối vào, một bộ skill.",
  entries=[
   ("terminal", "Claude Code", "terminal, ứng dụng, web", "claude --agent medskill-panda:panda", "Hook chặn dựng khi chưa duyệt", True),
   ("browser", "Studio", "trang web chạy trên máy bạn", "python3 -B studio/server.py", "Có hook, qua Claude Code", True),
   ("chat", "ChatGPT · Codex", f"{N_OPENAI} skill, không có hook", "openai/plugin", "Duyệt theo hướng dẫn", False),
   ("grid", "Ứng dụng Bamboo", "chọn bố cục ngay trong chat", "openai/mcp/server.py", "Chỉ đọc", False)],
  hub="Panda", hub_sub="chọn skill; bạn duyệt brief, kế hoạch và bản cuối",
  lanes=[("deck", RED, "Slide", "medical-deck", ["Bố cục Bamboo S001–S192", "HTML · PPTX · Beamer"]),
         ("poster", PLUM, "Poster", "presentation-bamboo", ["Bố cục Bamboo P001–P024", "PPTX · LaTeX"]),
         ("paper", BLUE, "Bài báo", "scientific-writing", ["IMRaD, mỗi ý đều có nguồn", "Word · LaTeX · Markdown"])],
  checks="Kiểm tra bằng", check_items="evidence-audit · slop-audit · lint_prose",
 ),
}
ENTRY_COLOR = [TEAL, GREEN, "#4F5F73", AMBER]


def icon(name, x, y, color, size=30):
    k = size / 32
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})" fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linejoin="round" stroke-linecap="round">{ICON[name]}</g>')


def platforms(L):
    t = S[L]
    W, x0, x1 = 1680, 40, 1640
    # vertical layout, top to bottom
    top, eh = 150, 220                  # entry cards
    hub_y, hub_h = top + eh + 64, 84    # Panda band
    ly, lh = hub_y + hub_h + 64, 170    # lanes
    by = ly + lh + 70                   # bottom strip baseline
    H = by + 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<defs><marker id="ah-{INK[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" '
           f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>',
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           text(x0, 72, t["title"], 42, "bold", font=SERIF),
           f'<rect x="{x0}" y="92" width="{x1-x0}" height="1.5" fill="{INK}"/>',
           text(x0, 126, t["sub"], 22, color=MUTE)]

    n, gap = 4, 28
    ew = (x1 - x0 - gap * (n - 1)) / n
    for k, (ic, name, where, cmd, gate, hooked) in enumerate(t["entries"]):
        ex, c = x0 + k * (ew + gap), ENTRY_COLOR[k]
        gy = top + eh - 26
        out += [f'<rect x="{ex:.1f}" y="{top}" width="{ew:.1f}" height="{eh}" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>',
                f'<rect x="{ex:.1f}" y="{top}" width="{ew:.1f}" height="6" fill="{c}"/>',
                icon(ic, ex + 22, top + 28, c, 34),
                text(ex + 70, top + 55, name, 27, "bold", INK, font=SERIF),
                text(ex + 22, top + 96, where, 19, color=MUTE),
                f'<rect x="{ex+22:.1f}" y="{top+112}" width="{ew-44:.1f}" height="36" fill="#EFEBE3"/>',
                text(ex + 32, top + 136, cmd, 14.5, "normal", INK, font=MONO),
                f'<rect x="{ex+22:.1f}" y="{gy-15}" width="15" height="15" fill="{AMBER if hooked else "#FFFFFF"}" '
                f'stroke="{AMBER if hooked else MUTE}" stroke-width="1.8"/>',
                text(ex + 48, gy, gate, 19, "bold", AMBER if hooked else MUTE),
                arrow(ex + ew / 2, top + eh, ex + ew / 2, hub_y - 4, INK, 2)]

    out += [f'<rect x="{x0}" y="{hub_y}" width="{x1-x0}" height="{hub_h}" fill="{INK}"/>',
            icon("panda", x0 + 26, hub_y + 23, "#FFFFFF", 38),
            text(x0 + 82, hub_y + 54, t["hub"], 30, "bold", "#FFFFFF", font=SERIF),
            text(x0 + 220, hub_y + 52, t["hub_sub"], 21, color="#D5DEE5"),
            text(x1 - 26, hub_y + 51, "agents/panda.md", 17, color="#D5DEE5", anchor="end", font=MONO)]

    lgap = 28
    lw = (x1 - x0 - 2 * lgap) / 3
    for k, (ic, c, name, skill, rows) in enumerate(t["lanes"]):
        lx = x0 + k * (lw + lgap)
        out += [arrow(lx + lw / 2, hub_y + hub_h, lx + lw / 2, ly - 4, INK, 2),
                f'<rect x="{lx:.1f}" y="{ly}" width="{lw:.1f}" height="{lh}" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>',
                f'<rect x="{lx:.1f}" y="{ly}" width="6" height="{lh}" fill="{c}"/>',
                icon(ic, lx + 26, ly + 24, c, 34),
                text(lx + 74, ly + 52, name, 27, "bold", INK, font=SERIF),
                text(lx + lw - 22, ly + 50, skill, 17, "bold", c, "end", font=MONO),
                f'<line x1="{lx+26:.1f}" y1="{ly+76}" x2="{lx+lw-22:.1f}" y2="{ly+76}" stroke="{RULE}" stroke-width="1"/>',
                text(lx + 26, ly + 114, rows[0], 21, color=INK),
                text(lx + 26, ly + 148, rows[1], 21, "bold", INK)]

    out += [f'<line x1="{x0}" y1="{by-36}" x2="{x1}" y2="{by-36}" stroke="{INK}" stroke-width="1.2"/>',
            text(x0, by, t["checks"], 22, "bold", INK, font=SERIF),
            text(x0 + 190, by - 1, t["check_items"], 19, color=MUTE, font=MONO),
            text(x1, by - 1, ".html  .pptx  .pdf  .docx", 19, "bold", GREEN, "end", font=MONO)]
    out.append("</svg>")
    return f'<div id="platforms" style="width:{W}px;background:{PAPER}">' + "".join(out) + "</div>"
