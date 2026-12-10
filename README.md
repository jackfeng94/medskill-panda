<div align="center">

<img src="assets/logo.png" alt="Medskill Panda" width="128">

**English** · [Tiếng Việt](README.vi.md)

# Medskill Panda

**Evidence-checked medical slides, posters and scientific writing, done by your own AI agent.**<br>
It interviews you, plans the talk with you, checks every number against its source, catches the
tells of machine-made slides, and helps you write papers, reviews, protocols and posters in
English, Vietnamese or both. Use it in Claude Code, in a local browser page, or in ChatGPT and Codex.

[![licence MIT](https://img.shields.io/badge/licence-MIT-11607a)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-c0392b)](#1-claude-code)
[![ChatGPT and Codex](https://img.shields.io/badge/ChatGPT%20%26%20Codex-skills-4a5a6a)](#3-chatgpt-and-codex)
[![version 2.3.1](https://img.shields.io/badge/version-2.3.1-4a5a6a)](CHANGELOG.md)
[![skills-37-](https://img.shields.io/badge/skills-37-11607a)](#skills)
[![tests](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml/badge.svg)](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml)
[![unit tests 110](https://img.shields.io/badge/unit%20tests-139-11607a)](tests/)
[![python 3.8+](https://img.shields.io/badge/python-3.8%2B-4a5a6a)](#hooks)

**Fastest start: Medskill Panda Studio, one command.** It installs Studio, PyMuPDF and (if no AI
is on the computer) Claude Code, then opens a welcome page that checks the connection and signs
you in with one click.

```bash
curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
```

Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"`

**New to the terminal or Claude Code? Start with the [step-by-step guide](docs/GUIDE.md).**

<img src="assets/example-slides.0215508e.png" alt="Six slides of the DEMO-CRS example HTML deck: title, trial flow, Kaplan–Meier curve, subgroup forest plot, SNOT-22 symptom score, absolute effect" width="100%">

<sub>A real deck built by the plugin from simulated data (<a href="examples/demo-crs/">examples/demo-crs</a>): assertion titles, figures drawn from the data, a source line on every slide, 0 slop findings.</sub>

</div>

---

## Why

- **No number from memory.** Every hazard ratio, percentage and confidence interval on a
  slide has a source, a locator (page, table, figure) and a verbatim quote. PMIDs, DOIs and
  NCT numbers come only from real lookups.
- **Nothing is built before you approve the plan.** In Claude Code a hook keeps `build/` and
  `out/` closed until you say yes to `plan.md`.
- **A layout chosen, not improvised.** 188 slide layouts and 24 poster layouts in 7 styles
  (Bamboo) are picked while planning; content still comes only from your sources.
- **No "AI slides".** Eyebrow labels, "click for next" cues on the slide, "recoloured"
  notes and placeholders are caught as soon as the file is saved.
- **Local and international.** Interviews, slides and manuscripts in English, Vietnamese
  or both; Vietnamese number format (`0,58`), Vietnamese Ministry of Health guidance and
  national drug formulary; your own hospital or congress template.

## Where it runs

<div align="center">
<img src="assets/platforms.de62236c.png" alt="Where Medskill Panda runs: four ways in (Claude Code, Medskill Panda Studio, ChatGPT and Codex, the Bamboo app in chat) lead to the Panda agent, which sends slides to medical-deck, posters to presentation-bamboo and papers to scientific-writing; the same checks everywhere and HTML, PPTX, PDF or DOCX files at the end" width="100%">
</div>

| Way in | What you get | Approval gates |
|--------|--------------|----------------|
| [Claude Code](#1-claude-code) (terminal, desktop app, claude.ai/code) | The full plugin: 37 skills, the Panda agent, slash commands and hooks | Enforced by hooks |
| [Medskill Panda Studio](#2-medskill-panda-studio-browser-no-terminal-work) | A local page in your browser: projects, source files, Bamboo, chat with Panda; runs Claude Code, Codex or a model on your computer | Hooks when the engine is Claude Code |
| [ChatGPT and Codex](#3-chatgpt-and-codex) | A portable package of 39 skills (`openai/plugin/`), Panda included | Written instructions only |
| [Bamboo app](#4-bamboo-layouts-only) | A layout browser inside the chat (MCP widget); read-only | Writes no files |

The skills are the same everywhere. What differs is how strictly the steps are enforced: only
Claude Code runs the hooks that physically stop a build before the plan is approved.

## Install and use, step by step

Pick one. Not sure? Start with **Medskill Panda Studio** (step 2): one command installs everything
and the browser does the rest. Claude Code on its own is the full terminal version. If you have never used a
terminal, the [beginner guide](docs/GUIDE.md) covers every click.

### 1. Claude Code

You need a paid Claude plan. Python 3.8+ makes the hooks work; without it they stay silent.

1. Install Claude Code. macOS or Linux:

   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```

   Windows (PowerShell):

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

   On Windows, if `claude` is then "not recognized", the installer has put it in
   `%USERPROFILE%\.local\bin` without adding that folder to PATH. Add it as the installer
   message says (System Properties → Environment Variables → user Path → New), or click **Add to
   PATH** in Studio's Setup page, then open a new terminal. Installing
   [Git for Windows](https://git-scm.com/downloads/win) is also recommended: Claude Code runs its
   Bash tool through Git Bash, and many skill scripts expect it.

2. Make a folder for your talk, open a terminal in it and start Claude Code. It asks you to sign
   in the first time.

   ```bash
   claude
   ```

3. Add the plugin, inside that Claude Code session:

   ```text
   /plugin marketplace add jackfeng94/medskill-panda
   ```

   ```text
   /plugin install medskill-panda@medskill-panda
   ```

   Quit (`/exit`) and run `claude` again so the plugin loads.
4. Ask for what you need, in plain words:

   ```text
   Make a 15-minute journal club in PowerPoint from trial.pdf
   ```

5. Answer the questions, read `plan.md` and approve it. The files land in `out/`, with an audit
   report of what was and was not checked.

**Check:** `/agents` lists `medskill-panda:panda`. To start a session with Panda choosing the
skills: `claude --agent medskill-panda:panda`. To update later:
`/plugin marketplace update medskill-panda`. The same plugin works in the Claude desktop app and
on claude.ai/code. To try a local copy without installing:
`claude --plugin-dir ./medskill-panda`.

### 2. Medskill Panda Studio (browser, no terminal work)

You need Python 3.9+. The command below installs Claude Code too when neither it nor the Codex CLI
is on the computer ([installing Codex](#installing-openai-codex) by hand), and Studio's welcome page
signs you in.

**macOS and Linux, one command (recommended).** Open Terminal, paste this line and press Enter:

```bash
curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
```

It downloads Studio into `~/medskill-panda`, adds **Medskill Panda Studio** to your Applications
(macOS) or applications menu (Linux) and opens it. macOS shows no "Apple could not verify" warning,
because nothing was downloaded through the browser. Next time open it from Launchpad or Spotlight.
Run the same line again to update; your projects (`~/Medskill Panda Projects`) are kept.

The command also installs PyMuPDF, which lets the agent crop figures and tables out of your PDFs.
Once Studio is installed, **Setup** shows **Update** when a newer version is out: one click
downloads it and restarts Studio. If PyMuPDF is missing, the same page has **Install now**.

**Windows, one command.** Open PowerShell (Start menu → type "PowerShell"), paste this line and
press Enter:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
```

It installs into `%USERPROFILE%\medskill-panda`, adds **Medskill Panda Studio** to the Start menu and
the desktop and starts it; the launcher offers to install Python and Git for Windows if they are
missing. Run it again to update.

**By hand (without a terminal):**

1. Download this repository: **Code → Download ZIP** on GitHub, then unzip it. Do not run it from
   inside the ZIP.
2. Start Studio from the unzipped folder: double-click `Start Medskill Panda.command` (macOS) or
   `Start Medskill Panda.bat` (Windows). On Windows the launcher finds Python even when it is not
   on PATH, offers to install Python and Git for Windows with winget when they are missing, and
   finds Claude Code in `.local\bin`. On Linux, or if the double-click is blocked, run this in
   that folder:

   ```bash
   python3 -B studio/server.py
   ```

   If macOS says "Apple could not verify 'Start Medskill Panda.command' is free of malware": files
   downloaded from the internet are blocked until you allow them once. Click **Done** (not Move to
   Trash), open **System Settings → Privacy & Security**, scroll to **Security**, click **Open
   Anyway** next to the file name, then double-click it again. Or clear the download flag for the
   whole folder once (adjust the path):

   ```bash
   xattr -dr com.apple.quarantine ~/Downloads/medskill-panda-main
   ```

   A folder fetched with `git clone` is not flagged.

   A page opens at `127.0.0.1`. Keep the terminal window open while you work.
3. The screens open in Vietnamese; click **EN** at the top right for English. Click **New project**.
4. Add your source files (PDF, DOCX, PPTX, CSV, images; de-identified), choose the workflow,
   language and format on the right, type your request and click **Send to Panda**.
   For slides and posters, Studio first asks the slide language, format, style and main colour
   in one small window, so the deck is not built in a look you did not want.
5. Answer Panda in the chat. When a tool needs to run, a box shows the exact request: **Allow once**
   or **Deny**. Allowing a tool does not approve the content.
6. The results appear under **Project files** and in `~/Medskill Panda Projects/`.

**Check:** click **Connect** at the top right. Studio runs the checks itself and shows, for
Claude Code and Codex, the installed version and whether you are signed in. If not, click
**Sign in**: the Claude or ChatGPT sign-in page opens in your browser. The same page checks a
local model server with one click.

The **Model** box follows the engine: Claude aliases (Fable, Opus, Sonnet, Haiku, each the latest
of its line) or a full name such as `claude-opus-5-5`; for Codex, any model your Codex account
offers (empty keeps the one in your Codex config). Under **Bamboo · design**, **Browse** opens a
window of layout previews; click one to fill in the layout and style.

**Optional: no paid tokens, with a model on your own computer.** Studio can run Claude Code
against a model server on your machine instead of Anthropic's servers. Any of these works:
[Ollama](https://ollama.com) 0.14 or later, [LM Studio](https://lmstudio.ai) 0.4.1 or later, or
llama.cpp's `llama-server`; for anything else that speaks the Anthropic Messages API (vLLM, a
LiteLLM proxy), use **Custom URL**.

1. Install one of them and download a model that is good at tool use, with a context of 64k
   tokens or more. With Ollama, for example:

   ```bash
   ollama pull qwen3-coder
   ```

2. Start its server (Ollama runs in the background; in LM Studio, turn on the local server).
3. In Studio's **AI engine**, choose **Local model (Ollama, LM Studio…)**, pick the server and
   click **Load list**. Choose a model and send your request as usual.

Hooks, approvals and the permission box work as before, and nothing leaves your computer. Two
things change: local models are much weaker at long, multi-step work (they may stop half-way or
copy a number wrong, so read the plan and the audit report closely), and Claude's built-in web
search is not available. Studio only connects to a server on this computer
(`127.0.0.1`/`localhost`); set `PANDA_LOCAL_LLM_ALLOW_REMOTE=1` to use one elsewhere on your network.

### 3. ChatGPT and Codex

You need the Codex CLI or the ChatGPT desktop app with plugins.

#### Installing OpenAI Codex

Codex is included with ChatGPT Plus, Pro, Business, Edu and Enterprise plans, or works with an
OpenAI API key. Install the Codex CLI once; Studio and the steps below use it.

1. Install it. macOS or Linux:

   ```bash
   curl -fsSL https://chatgpt.com/codex/install.sh | sh
   ```

   Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```

   Or with Homebrew (macOS) or npm (needs Node.js):

   ```bash
   brew install --cask codex
   ```

   ```bash
   npm install -g @openai/codex
   ```

2. Open a new terminal and start it. Choose **Sign in with ChatGPT** the first time (or use
   an API key):

   ```bash
   codex
   ```

3. **Check:** `codex --version` prints a version. In Studio, **Connect** shows Codex as signed
   in. If `codex` is "not recognized" on Windows, open a new terminal, or click **Add to PATH**
   in Studio's Setup page. If the Windows installer gives trouble, OpenAI's install notes also
   support Codex inside WSL2.

#### Adding the Medskill Panda package

1. Get this repository on your computer (Download ZIP, or `git clone`).
2. In that folder, add it as a plugin marketplace, if your Codex version has this command:

   ```bash
   codex plugin marketplace add .
   ```

3. Open the Plugins directory, choose **Medskill Panda** and install it. Restart the app if it
   does not appear.
4. Ask in plain words:

   ```text
   Use Medskill Panda to make a journal club deck from the attached paper. Show me the plan first.
   ```

There are no hooks here, so nothing stops a build before the plan is approved: ask to see the
plan first and check it yourself. This package has not yet been installed in a signed-in
ChatGPT account during testing.

### 4. Bamboo layouts only

No install: open `skills/presentation-bamboo/assets/medskill-panda-bamboo.html` in your browser,
search (for example *journal club* or *RCT*), filter by style and copy the ready prompt into any
chat.

To browse the layouts from inside Claude Code instead:

1. Start the Bamboo server from the repository folder and leave it running:

   ```bash
   python3 -B openai/mcp/server.py
   ```

2. In another terminal, connect it to Claude Code:

   ```bash
   claude mcp add --transport http bamboo http://127.0.0.1:8766/mcp
   ```

3. Start `claude` and ask: *"Use bamboo to find journal club layouts."* Claude answers with IDs
   such as *S085 Journal club five slides*.

The server only reads the catalogue: no user data, no files written, no outside requests. Its
widget for ChatGPT is a local prototype, not deployed anywhere.

## Quick start

| You want to | Type |
|-------------|------|
| Make a talk | *"Make a 20-minute grand rounds deck on chronic rhinosinusitis with nasal polyps"* |
| Pick a layout first | *"Show me Bamboo layouts for a five-slide journal club"* |
| Make a poster | *"Make an A0 poster from paper.pdf"* |
| Only settle what the talk is about | `/medskill-panda:grill-deck` |
| Check an existing deck | `/medskill-panda:audit-deck` |
| See where each talk stands | `/medskill-panda:status` |
| Set up a writing project | `/medskill-panda:scientific-writer-init` |
| Write a paper for an international journal | *"Draft a STROBE cohort paper for [journal]"* |
| Write in Vietnamese with a bilingual abstract | *"Viết bài báo gốc về [đề tài], tóm tắt song ngữ"* |
| Check a Word, LaTeX or Markdown manuscript | `/medskill-panda:audit-manuscript paper.docx` |
| Turn your paper into a talk or poster with the same numbers | `/medskill-panda:paper-to-deck` |

## Panda agent

The plugin ships one agent, **Panda** (`agents/panda.md`). It reads your request, chooses the
skills and chains them: `medical-deck` for slides, `presentation-bamboo` and the poster
builders for posters, `scientific-writing` for papers, and both for mixed work such as turning
a paper into a talk. It keeps the same approval steps (brief, plan, final text) and never
approves anything for you. It runs on the latest Opus model (`model: opus`); for another model,
copy the file to `.claude/agents/` in your project, change that line and run `claude --agent panda`.

Start a whole session as Panda:

```bash
claude --agent medskill-panda:panda
```

Or, inside a normal session, hand one task to it: type `@` and pick
`medskill-panda:panda`, or ask *"Use the panda agent to write a journal-club deck from
paper.pdf"*. `/agents` lists it. To make Panda the default in a project folder, put
`{"agent": "medskill-panda:panda"}` in `.claude/settings.json`.

The same works in the Claude desktop app and on claude.ai/code. Studio talks to Panda by
default, and the ChatGPT package carries Panda as a skill.

## How it works

<div align="center">
<img src="assets/pipeline.3ed1ed49.png" alt="How Medskill Panda works: each step saves a file (brief.md, plan.md, claims.json, figures/, out/, audit/, STATUS.md) in three parts: prepare, gather evidence, build and check. You ask, approve the outline, and receive the result; a problem found is fixed at the step that caused it" width="100%">
</div>

Slides and manuscripts share one evidence spine: the same brief, the same approved plan and
the same evidence ledger, then a slides line and a writing line that meet again at the audit.
For a talk, just say *"make a journal club deck on SINUS-52"*; `medical-deck` runs these
stages:

| # | Stage | Skill | Your part |
|---|-------|-------|-----------|
| 1 | Interview | `deck-grilling` | Answer one round of questions, confirm `brief.md` |
| 2 | Template | `template-matching` | Supply your .pptx/.potx template (optional) |
| 3 | Plan | `deck-planning` + `presentation-bamboo` | **Approve `plan.md`**, with one Bamboo layout per slide or section |
| 4 | Evidence | `evidence-research` | — |
| 5 | Figures | `medical-figures` | — |
| 6 | Build | `html-deck-building` · `pptx-deck-building` · `beamer-deck-building` | — |
| 7 | Audit | `slop-audit` + `evidence-audit` | — |
| 8 | Deliver | — | Get the file and a report of what was and was not verified |

**Three output formats:** HTML (one offline file with motion and a laser pointer),
PowerPoint (inside your template, with native editable charts) and LaTeX Beamer (PDF, for
defences and equation-heavy talks).

<div align="center">
<img src="assets/example-pptx.1f33c44d.png" alt="The same talk as an editable PowerPoint inside a branded template: title slide, native trial diagram, Kaplan–Meier curve, forest plot, native line chart, big numbers" width="100%">
</div>

## Bamboo layouts

`presentation-bamboo` is a catalogue of **188 slide layouts** (S001–S188, 60 patterns) and
**24 poster layouts** (P001–P024, 8 patterns) in **7 styles**: academic, drylab, wetlab, omics,
translational, defense and dark. Panda picks layouts while planning and writes them into
`plan.md`; a script then draws labelled, editable `.pptx` frames. A frame is never the final
deck: the content comes later, from your sources, through the same approvals.

<div align="center">
<img src="assets/bamboo.ea5601b4.png" alt="Bamboo layouts: the S085 five-slide journal club opened in the offline catalogue, with its slide frames and a ready prompt; below, the same slide in the Academic, Wet Lab and Dark styles, the P001 poster frame, and the Bamboo app inside a chat" width="100%">
</div>

Three ways to browse it:

- **In any chat:** *"Show me Bamboo layouts for a five-slide journal club"*.
- **Offline:** open `skills/presentation-bamboo/assets/medskill-panda-bamboo.html` in a browser.
  Search, filter by group or style, copy a prompt.
- **As an app:** `openai/mcp/server.py` serves the catalogue to Claude Code or a chat widget;
  see [step by step](#4-bamboo-layouts-only) and [`openai/mcp/README.md`](openai/mcp/README.md).

The frame scripts need Node.js and `pptxgenjs`.

## Medskill Panda Studio

A local page in your browser, in Vietnamese or English, for people who would rather not use a terminal. It runs on your own
computer, uses the plugin in this folder, and drives Claude Code (or Codex) for you.

<div align="center">
<img src="assets/studio.12731b0a.png" alt="Medskill Panda Studio: a project called Journal club SINUS-52 with Panda's answer, a table of three Bamboo layout options, the job settings and the source-file panel; below, the overview page with bamboo artwork, a tool-permission request with live progress, the before-start window (language, format, style, colour) and the Bamboo page" width="100%">
</div>

How to install and start it: [step by step](#2-medskill-panda-studio-browser-no-terminal-work).

Projects live in `~/Medskill Panda Projects/` (change it with `PANDA_STUDIO_HOME`). Studio listens
only on `127.0.0.1` with a per-launch token, stores no API keys and publishes nothing; do not
expose it to a network. With Codex there are no hooks and no browser permission bridge: Codex
runs in its own sandbox with network off, and the gates are instructions only. Details and
troubleshooting: [`studio/README.md`](studio/README.md).

The first page is a welcome page: who made Studio, how to use it in five steps, and a live check
of Claude Code and Codex with **Install** and **Sign in** buttons; once an AI is ready it goes on to
the overview. When Panda needs a decision (the structure, each section of the plan), a pop-up
shows everything needed to decide, such as the section's slides as a table, and each answer is
one click. While Panda works, Studio shows the current stage, the percentage done and the time
left (from the talk's `STATUS.md`, or from the files in the talk folder, or the agent's to-do
list), the elapsed time and what it is doing right now.

## The ChatGPT and Codex package

`openai/plugin/` is a portable edition built from the same skills: 37 workflows plus Panda and
`scientific-writer-init` as skills, 39 in all. It has no hooks, slash commands or Studio, so the
approval gates are written instructions that the model is asked to follow, not enforced.
`.agents/plugins/marketplace.json` points to it.

How to install it: [step by step](#3-chatgpt-and-codex).

This package is not a published ChatGPT listing and has not been installed in a signed-in
ChatGPT account during testing. Some skills call local scripts that need Python, Node.js or LaTeX
on the machine where they run.

## Scientific writing

Run `/medskill-panda:scientific-writer-init` once in your project folder. From then on, each
writing request follows the same principles as the slides:

1. **A short interview**: document type, venue, **language (English, Vietnamese or
   bilingual)**, file format (Word, LaTeX, Markdown), study design and reporting guideline.
2. **You approve the outline** before any drafting.
3. **Evidence**: free searches of PubMed, Europe PMC, OpenAlex and Crossref; each claim is
   tied to a source and a quote. Unpublished text never leaves your machine without your
   permission.
4. **Section-by-section drafting**, with numbers only from your data or from sources that
   were opened.
5. **Audit** with `/medskill-panda:audit-manuscript`: machine-made phrasing in English and
   Vietnamese, statistics without citations, placeholders, `p = 0.000`, mixed decimal
   separators, numbers that differ between the two language versions, claim–evidence
   links, reporting guideline and authorship.

<div align="center">
<img src="assets/example-manuscript.27b7f20e.png" alt="Example manuscript page with an English abstract and a Vietnamese abstract, next to the lint_prose result" width="100%">
</div>

## Charts

Figures come from data, never from memory: each chart is drawn from the numbers in the
evidence ledger or the authors' data, saved as SVG for HTML or PowerPoint decks and
manuscripts, and labelled in the deck's language (`0.75` in English, `0,75` in Vietnamese).

<div align="center">
<img src="assets/chart-gallery.ae192e7f.png" alt="Eight chart types: Kaplan–Meier curve with numbers at risk, forest plot, CONSORT flow diagram, line chart with confidence bands, grouped bars with confidence intervals, box plot with individual points, stacked bars of NYHA class, ROC curve" width="100%">
</div>

<sub>All eight are drawn from simulated data by <a href="examples/demo-crs/make_charts.py">examples/demo-crs/make_charts.py</a>; the Vietnamese versions are in <code>examples/demo-crs/out/charts/vi/</code>.</sub>

## Skills

<details open>
<summary><b>Presentations (14)</b> — one entry point: <code>medical-deck</code></summary>

| Skill | Role |
|-------|------|
| `medical-deck` | Runs the eight stages; the starting point for every slide request |
| `deck-grilling` | Interview that settles the brief: audience, duration, format, template, sources |
| `deck-planning` | Assertion-title outline, a visual for each slide, time budget |
| `presentation-bamboo` | 188 slide and 24 poster layouts in 7 styles; labelled `.pptx` frames |
| `evidence-research` | PubMed, Europe PMC, ClinicalTrials.gov, Vietnamese guidance; numbers quoted verbatim |
| `medical-figures` | Kaplan–Meier, forest plots, CONSORT/PRISMA, mechanisms, motion graphics |
| `template-matching` | Measures colours, fonts and layouts from a hospital or congress template |
| `html-deck-building` | Single-file HTML deck with motion and presenter tools |
| `pptx-deck-building` | PowerPoint in your template, native charts, speaker notes |
| `beamer-deck-building` | LaTeX Beamer → PDF; conference, seminar and defence templates |
| `slop-audit` | Catches the tells of machine-made slides |
| `evidence-audit` | Numbers against sources, references, patient-identifier scan |
| `grill-deck` | Shortcut: run only the interview |
| `audit-deck` | Shortcut: run both audits on an existing deck |

</details>

<details>
<summary><b>Writing & research (9)</b></summary>

`scientific-writing` · `literature-review` · `research-lookup` · `citation-management` ·
`peer-review` · `scientific-critical-thinking` · `hypothesis-generation` ·
`research-grants` · `venue-templates`

</details>

<details>
<summary><b>Clinical (3)</b> — research or de-identified data only</summary>

`clinical-reports` · `clinical-decision-support` · `treatment-plans`

Every output needs review by a qualified professional; not for treatment decisions.

</details>

<details>
<summary><b>Figures & posters (5)</b></summary>

`scientific-schematics` · `infographics` · `generate-image` · `latex-posters` · `pptx-posters`

</details>

<details>
<summary><b>Files & web (6)</b></summary>

`docx` · `pdf` · `pptx` · `xlsx` · `markitdown` · `parallel-web`

</details>

## Hooks

Claude Code only. Active during slide and poster work, silent everywhere else:

| Hook | What it does |
|------|--------------|
| `route_prompt.py` | A request for slides, a poster or Bamboo layouts gets a reminder of where to start: `medical-deck`, `presentation-bamboo` then the poster builders, or the Bamboo catalogue |
| `plan_gate.py` | Blocks writes to `build/`, `out/` and deck-builder commands until `plan.md` is approved |
| `slop_on_save.py` | Checks every saved HTML slide: machine-made patterns, and every number against `evidence/claims.json` |

Needs Python 3.8+. Without Python the hooks do nothing, and they never block your work
because of an error of their own. Turn the plan gate off with `MEDSKILL_PANDA_NO_GATE=1`.

## API keys (optional)

| Variable | Used by |
|----------|---------|
| `OPENROUTER_API_KEY` | `generate-image`, `scientific-schematics`, `infographics` |
| `PARALLEL_API_KEY` | `parallel-web`, `research-lookup` |

Everything else, including the whole slide workflow, Bamboo and PubMed search, needs no key.
Studio stores no keys; it uses your own Claude Code or Codex sign-in.

## What has been tested

| Part | Checked | Not checked |
|------|---------|-------------|
| Claude Code plugin | `claude plugin validate`; a real Panda session; the unit tests; the worked example | — |
| Studio with Claude Code | A real signed-in run: project, Bamboo suggestions, tool permission allowed in the browser | Windows and macOS launchers |
| Studio with Codex | Simulated Codex output (`studio/tests/test_codex.py`) | A signed-in Codex run |
| Studio with a local model | The real Claude Code CLI run through Studio against a stand-in Anthropic-compatible server: model name, address and placeholder key arrive, no real sign-in token is sent | A real Ollama, LM Studio or llama.cpp model (no GPU here) |
| ChatGPT and Codex package | Rebuilt from `skills/` and compared file by file in the tests | Installation in a ChatGPT account |
| Bamboo app | MCP over HTTP, search, the widget in a browser, a real Claude Code session using it via `claude mcp add` | A live ChatGPT host |

## Development

```bash
python -m unittest discover -s tests -v
```

The tests use the standard library; install `pypdf python-pptx python-docx reportlab requests
pyyaml` to run the PDF, PPTX and DOCX tests, the ChatGPT package check and the lookup scripts too.
After changing a skill, rebuild the portable package into a new folder, then replace
`openai/plugin/` with it:

```bash
python3 -B openai/tools/build_plugin.py --output /tmp/openai-plugin
```

`skills/` is the source; `openai/plugin/` is generated from it and the tests fail if the two drift
apart. CI runs on every push. Changes between versions are in [`CHANGELOG.md`](CHANGELOG.md).

## Licence

MIT, © Nguyen-Minh-Tan Phung ([@jackfeng94](https://github.com/jackfeng94), blog: [bstan.vn](https://bstan.vn)). Third-party
components and their licences: see [`NOTICE.md`](NOTICE.md).
