<div align="center">

<img src="assets/logo.png" alt="Medskill Panda" width="128">

**English** · [Tiếng Việt](README.vi.md)

# Medskill Panda

**Evidence-checked medical slides, posters and scientific writing, done by your own AI agent.**<br>
It interviews you, plans the talk with you, checks every number against its source, catches the
tells of machine-made slides, and helps you write papers, reviews, protocols and posters in
English, Vietnamese or both. Use it in Claude Code, in a local browser page, or in ChatGPT and Codex.

[![licence MIT](https://img.shields.io/badge/licence-MIT-11607a)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-c0392b)](#install-in-claude-code)
[![ChatGPT and Codex](https://img.shields.io/badge/ChatGPT%20%26%20Codex-skills-4a5a6a)](#chatgpt-and-codex)
[![version 2.0.0](https://img.shields.io/badge/version-2.0.0-4a5a6a)](CHANGELOG.md)
[![skills-37-](https://img.shields.io/badge/skills-37-11607a)](#skills)
[![tests](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml/badge.svg)](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml)
[![unit tests 86](https://img.shields.io/badge/unit%20tests-86-11607a)](tests/)
[![python 3.8+](https://img.shields.io/badge/python-3.8%2B-4a5a6a)](#hooks)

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
<img src="assets/platforms.40e23b68.png" alt="Where Medskill Panda runs: four ways in (Claude Code, Medskill Panda Studio, ChatGPT and Codex, the Bamboo app in chat) lead to the Panda agent, which sends slides to medical-deck, posters to presentation-bamboo and papers to scientific-writing; the same checks everywhere and HTML, PPTX, PDF or DOCX files at the end" width="100%">
</div>

| Way in | What you get | Approval gates |
|--------|--------------|----------------|
| [Claude Code](#install-in-claude-code) (terminal, desktop app, claude.ai/code) | The full plugin: 37 skills, the Panda agent, slash commands and hooks | Enforced by hooks |
| [Medskill Panda Studio](#medskill-panda-studio) | A local page in your browser: projects, source files, Bamboo, chat with Panda; runs Claude Code or Codex for you | Hooks when the engine is Claude Code |
| [ChatGPT and Codex](#chatgpt-and-codex) | A portable package of 39 skills (`openai/plugin/`), Panda included | Written instructions only |
| [Bamboo app](#bamboo-layouts) | A layout browser inside the chat (MCP widget); read-only | Writes no files |

The skills are the same everywhere. What differs is how strictly the steps are enforced: only
Claude Code runs the hooks that physically stop a build before the plan is approved.

## Install in Claude Code

First time? The [step-by-step guide](docs/GUIDE.md) walks you through installing Claude Code,
signing in and making your first talk.

```bash
claude plugin marketplace add jackfeng94/medskill-panda
```

```bash
claude plugin install medskill-panda@medskill-panda
```

Or, inside a Claude Code session: `/plugin marketplace add jackfeng94/medskill-panda`, then
`/plugin install medskill-panda@medskill-panda`.

Update to the latest version:

```bash
claude plugin marketplace update medskill-panda
```

Try it from a clone:

```bash
git clone https://github.com/jackfeng94/medskill-panda.git
```

```bash
claude --plugin-dir ./medskill-panda
```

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
<img src="assets/bamboo.1dce2570.png" alt="Bamboo layouts: the S085 five-slide journal club opened in the offline catalogue, with its slide frames and a ready prompt; below, the same slide in the Academic, Wet Lab and Dark styles, the P001 poster frame, and the Bamboo app inside a chat" width="100%">
</div>

Three ways to browse it:

- **In any chat:** *"Show me Bamboo layouts for a five-slide journal club"*.
- **Offline:** open `skills/presentation-bamboo/assets/medskill-panda-bamboo.html` in a browser.
  Search, filter by group or style, copy a prompt.
- **As an app in the chat:** `openai/mcp/server.py` is a small MCP server
  (`http://127.0.0.1:8766/mcp`) with two tools, `browse_bamboo` and `get_bamboo_layout`, and a
  widget. It holds no user data, writes no files and makes no outside requests. It is a local
  prototype: it is not deployed anywhere, and the widget's *Use in conversation* button only
  works when the chat host answers its handshake; otherwise use *Copy selection*. See
  [`openai/mcp/README.md`](openai/mcp/README.md).

The frame scripts need Node.js and `pptxgenjs`.

## Medskill Panda Studio

A local page in your browser, in Vietnamese, for people who would rather not use a terminal. It runs on your own
computer, uses the plugin in this folder, and drives Claude Code (or Codex) for you.

<div align="center">
<img src="assets/studio.d3ee62cb.png" alt="Medskill Panda Studio: a project called Journal club SINUS-52 with Panda's answer, a table of three Bamboo layout options, the job settings and the source-file panel; below, the overview page, a tool-permission request, the brief questions and the Bamboo page" width="100%">
</div>

1. Install Python 3.9+ and Claude Code, and sign in once in a terminal (`claude auth login`).
   For Codex instead: install the Codex CLI and run `codex login`.
2. Start Studio from the plugin folder: double-click `Start Medskill Panda.command` (macOS) or
   `Start Medskill Panda.bat` (Windows), or run:

   ```bash
   python3 -B studio/server.py
   ```

   On Linux, `sh start-studio.sh` does the same. Studio prints a `127.0.0.1` address and opens it.
3. Create a project, add permitted, de-identified source files, choose a workflow, language and
   format, tick the data-use box and send your request.
4. Answer Panda's questions. When Claude needs a tool (writing a file, running a script), Studio
   shows the exact request and you allow it once or deny it. **Allowing a tool is not approving
   the content**: the brief, plan and final text are still approved in the chat.

Projects live in `~/Medskill Panda Projects/` (change it with `PANDA_STUDIO_HOME`). Studio listens
only on `127.0.0.1` with a per-launch token, stores no API keys and publishes nothing; do not
expose it to a network. With Codex there are no hooks and no browser permission bridge: Codex
runs in its own sandbox with network off, and the gates are instructions only. Details and
troubleshooting: [`studio/README.md`](studio/README.md).

## ChatGPT and Codex

`openai/plugin/` is a portable edition built from the same skills: 37 workflows plus Panda and
`scientific-writer-init` as skills, 39 in all. It has no hooks, slash commands or Studio, so the
approval gates are written instructions that the model is asked to follow, not enforced.
`.agents/plugins/marketplace.json` points to it.

- **Codex or the ChatGPT desktop app:** from a clone of this repository, add it as a plugin
  marketplace (`codex plugin marketplace add .` where your Codex version supports it), then
  install *Medskill Panda* from the Plugins directory.
- **Then ask in plain words:** *"Use Medskill Panda to plan a scientific poster from the attached
  paper."*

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
| ChatGPT and Codex package | Rebuilt from `skills/` and compared file by file in the tests | Installation in a ChatGPT account |
| Bamboo app | MCP JSON-RPC over HTTP, search, the widget in a browser | A live ChatGPT host |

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

MIT, © Nguyen-Minh-Tan Phung ([@jackfeng94](https://github.com/jackfeng94)). Third-party
components and their licences: see [`NOTICE.md`](NOTICE.md).
