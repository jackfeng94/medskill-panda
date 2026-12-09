"""The 'Where it runs' figure: four ways in, one Panda agent, three kinds of work, one set of checks.

Top row: the places you can start (Claude Code, Studio, ChatGPT/Codex, the Bamboo app in chat),
each with the command or folder it needs and whether the approval gates are enforced by hooks or
only by instructions. They meet in the Panda agent, which hands the job to one of three lanes.
Flat, like swimlane.py: thin rules, no rounded boxes, shadows or gradients. Used by make_art.py.
"""
from swimlane import (AMBER, BLUE, GREEN, INK, MONO, MUTE, PAPER, PLUM, RED, RULE, SANS, SERIF, TEAL,
                      arrow, lines, text, wrap)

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

S = {
 "en": dict(
  title="Where Medskill Panda runs",
  sub="Four ways in, the same skills behind them. Panda picks the workflow and stops whenever you need to decide.",
  entries=[
   ("terminal", "Claude Code", "terminal, desktop app, claude.ai/code", "claude --agent medskill-panda:panda",
    "The full plugin: 37 skills, slash commands and hooks.", "Gates enforced by hooks", True),
   ("browser", "Medskill Panda Studio", "a local page in your browser", "python3 -B studio/server.py",
    "Projects, source files, Bamboo; runs Claude Code or Codex. Tool requests shown for you to allow.", "Hooks with Claude Code", True),
   ("chat", "ChatGPT and Codex", "OpenAI plugin, skills only", "openai/plugin",
    "39 portable skills, Panda included. Same steps, written as instructions.", "Gates by instruction only", False),
   ("grid", "Bamboo app in chat", "MCP server with a widget", "openai/mcp/server.py",
    "Browse 188 slide and 24 poster layouts and send one to the chat. Read-only prototype.", "Writes no files", False)],
  hub="Panda agent", hub_sub="reads the request, loads the skills it needs, never approves for you",
  lanes=[("deck", RED, "Slides", "medical-deck",
          ["brief → plan.md with Bamboo layouts", "S001–S188, one of 7 styles", "→ evidence → HTML, PPTX or Beamer"]),
         ("poster", PLUM, "Posters", "presentation-bamboo",
          ["layout P001–P024, exact size", "→ pptx-posters or latex-posters", "author-approved manifest"]),
         ("paper", BLUE, "Papers", "scientific-writing",
          ["IMRaD with an evidence ledger", "→ audit-manuscript, lint_prose", "→ paper-to-deck for the talk"])],
  checks="Same checks everywhere", check_items="evidence-audit · slop-audit · lint_prose · STATUS.md",
  out="You receive", out_files=".html  .pptx  .pdf  .docx",
 ),
 "vi": dict(
  title="Dùng Medskill Panda ở đâu",
  sub="Bốn cách vào, cùng một bộ skill phía sau. Panda chọn quy trình và dừng lại mỗi khi cần bạn quyết định.",
  entries=[
   ("terminal", "Claude Code", "terminal, ứng dụng máy tính, claude.ai/code", "claude --agent medskill-panda:panda",
    "Plugin đầy đủ: 37 skill, lệnh gạch chéo và hook.", "Hook bắt buộc các bước duyệt", True),
   ("browser", "Medskill Panda Studio", "trang chạy trên máy, mở bằng trình duyệt", "python3 -B studio/server.py",
    "Dự án, tài liệu nguồn, Bamboo; chạy Claude Code hoặc Codex. Mỗi yêu cầu dùng công cụ hiện ra để bạn cho phép.", "Có hook khi dùng Claude Code", True),
   ("chat", "ChatGPT và Codex", "plugin OpenAI, chỉ gồm skill", "openai/plugin",
    "39 skill dùng được ngoài Claude, có cả Panda. Cùng các bước, viết thành hướng dẫn.", "Bước duyệt chỉ bằng hướng dẫn", False),
   ("grid", "Ứng dụng Bamboo trong chat", "MCP server có widget", "openai/mcp/server.py",
    "Xem 188 bố cục slide và 24 poster, gửi lựa chọn vào cuộc trò chuyện. Bản thử, chỉ đọc.", "Không ghi file", False)],
  hub="Agent Panda", hub_sub="đọc yêu cầu, nạp đúng skill cần dùng, không bao giờ duyệt thay bạn",
  lanes=[("deck", RED, "Slide", "medical-deck",
          ["brief → plan.md kèm bố cục Bamboo", "S001–S188, chọn 1 trong 7 style", "→ bằng chứng → HTML, PPTX, Beamer"]),
         ("poster", PLUM, "Poster", "presentation-bamboo",
          ["bố cục P001–P024, đúng khổ giấy", "→ pptx-posters hoặc latex-posters", "manifest do tác giả duyệt"]),
         ("paper", BLUE, "Bài báo", "scientific-writing",
          ["IMRaD kèm sổ bằng chứng", "→ audit-manuscript, lint_prose", "→ paper-to-deck ra bài nói"])],
  checks="Cùng một bộ kiểm tra", check_items="evidence-audit · slop-audit · lint_prose · STATUS.md",
  out="Bạn nhận", out_files=".html  .pptx  .pdf  .docx",
 ),
}
ENTRY_COLOR = [TEAL, GREEN, "#4F5F73", AMBER]


def icon(name, x, y, color, size=30):
    k = size / 32
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})" fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linejoin="round" stroke-linecap="round">{ICON[name]}</g>')


def platforms(L):
    t = S[L]
    W, H = 1680, 900
    x0, x1 = 40, 1640
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           "<defs>" + "".join(f'<marker id="ah-{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" '
                              f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>' for c in (INK,)) + "</defs>",
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           text(x0, 70, t["title"], 34, "bold", font=SERIF),
           f'<rect x="{x0}" y="88" width="{x1-x0}" height="1.5" fill="{INK}"/>',
           text(x0, 120, t["sub"], 17.5, color=MUTE)]
    # row 1: four ways in
    n, gap, top, eh = 4, 24, 160, 238
    ew = (x1 - x0 - gap * (n - 1)) / n
    hub_y, hub_h = 470, 74
    for k, (ic, name, where, cmd, body, gate, hooked) in enumerate(t["entries"]):
        ex = x0 + k * (ew + gap)
        c = ENTRY_COLOR[k]
        out += [f'<rect x="{ex:.1f}" y="{top}" width="{ew:.1f}" height="{eh}" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>',
                f'<rect x="{ex:.1f}" y="{top}" width="{ew:.1f}" height="5" fill="{c}"/>',
                icon(ic, ex + 20, top + 24, c, 30),
                text(ex + 62, top + 44, name, 19, "bold", INK, font=SERIF),
                text(ex + 20, top + 78, where, 13.5, color=MUTE),
                f'<rect x="{ex+20:.1f}" y="{top+92}" width="{ew-40:.1f}" height="30" fill="#EFEBE3"/>',
                text(ex + 30, top + 112, cmd, 13, "normal", INK, font=MONO),
                lines(ex + 20, top + 150, wrap(body, 44), 14, 19, color=INK)]
        # gate line: filled square = enforced by hooks, open square = by instruction
        gy = top + eh - 22
        out.append(f'<line x1="{ex+20:.1f}" y1="{gy-20}" x2="{ex+ew-20:.1f}" y2="{gy-20}" stroke="{RULE}" stroke-width="1"/>')
        out.append(f'<rect x="{ex+20:.1f}" y="{gy-10}" width="11" height="11" fill="{AMBER if hooked else "#FFFFFF"}" '
                   f'stroke="{AMBER}" stroke-width="1.6"/>')
        out.append(text(ex + 40, gy, gate, 13.5, "bold", AMBER if hooked else MUTE))
        # down to the hub
        cx = ex + ew / 2
        out.append(f'<line x1="{cx:.1f}" y1="{top+eh}" x2="{cx:.1f}" y2="{hub_y-4}" stroke="{INK}" stroke-width="2" '
                   f'marker-end="url(#ah-{INK[1:]})"/>')
    # the hub: one band across
    out += [f'<rect x="{x0}" y="{hub_y}" width="{x1-x0}" height="{hub_h}" fill="{INK}"/>',
            icon("panda", x0 + 24, hub_y + 21, "#FFFFFF", 32),
            text(x0 + 72, hub_y + 46, t["hub"], 23, "bold", "#FFFFFF", font=SERIF),
            text(x0 + 290, hub_y + 45, t["hub_sub"], 16, color="#D5DEE5"),
            text(x1 - 24, hub_y + 45, "agents/panda.md", 14, color="#D5DEE5", anchor="end", font=MONO)]
    # row 3: three lanes
    ly, lh, lgap = 600, 196, 24
    lw = (x1 - x0 - 2 * lgap) / 3
    for k, (ic, c, name, skill, rows) in enumerate(t["lanes"]):
        lx = x0 + k * (lw + lgap)
        cx = lx + lw / 2
        out += [arrow(cx, hub_y + hub_h, cx, ly - 4, INK, 2),
                f'<rect x="{lx:.1f}" y="{ly}" width="{lw:.1f}" height="{lh}" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>',
                f'<rect x="{lx:.1f}" y="{ly}" width="5" height="{lh}" fill="{c}"/>',
                icon(ic, lx + 24, ly + 22, c, 30),
                text(lx + 66, ly + 44, name, 20, "bold", INK, font=SERIF),
                text(lx + lw - 20, ly + 43, skill, 14, "bold", c, "end", font=MONO),
                f'<line x1="{lx+24:.1f}" y1="{ly+66}" x2="{lx+lw-20:.1f}" y2="{ly+66}" stroke="{RULE}" stroke-width="1"/>',
                lines(lx + 24, ly + 100, rows, 15, 26, color=INK)]
    # bottom strip: shared checks and what you get
    by = 850
    out += [f'<line x1="{x0}" y1="{by-22}" x2="{x1}" y2="{by-22}" stroke="{INK}" stroke-width="1.2"/>',
            text(x0, by + 8, t["checks"], 18, "bold", INK, font=SERIF),
            text(x0 + 270, by + 7, t["check_items"], 15, color=MUTE, font=MONO),
            text(x1 - 260, by + 8, t["out"], 18, "bold", INK, "end", font=SERIF),
            text(x1, by + 7, t["out_files"], 15, "bold", GREEN, "end", font=MONO)]
    out.append("</svg>")
    return f'<div id="platforms" style="width:{W}px;background:{PAPER}">' + "".join(out) + "</div>"
