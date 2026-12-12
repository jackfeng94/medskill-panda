<div align="center">

<img src="assets/logo.png" alt="Medskill Panda" width="128">

**English** · [Tiếng Việt](README.vi.md)

# Medskill Panda

**Evidence-checked medical slides, posters and scientific writing, done by your own AI agent.**<br>
Panda interviews you, plans the talk with you, checks every number against its source and writes
in English, Vietnamese or both. The easiest way to use it is **Medskill Panda Studio**, a page in
your browser that runs on your own computer.

[![licence MIT](https://img.shields.io/badge/licence-MIT-11607a)](LICENSE)
[![version 2.15.0](https://img.shields.io/badge/version-2.15.0-4a5a6a)](CHANGELOG.md)
[![skills-48-](https://img.shields.io/badge/skills-48-11607a)](#skills)
[![tests](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml/badge.svg)](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml)
[![unit tests 189](https://img.shields.io/badge/unit%20tests-189-11607a)](tests/)

<img src="assets/studio.52d3cbee.png" alt="Medskill Panda Studio: a project called Journal club SINUS-52 with Panda's answer, a table of three Bamboo layout options, the next-step buttons and the source-file panel; below, the overview page, a tool-permission request with live progress, the before-start window (language, format, style, colour) and the projects page with its trash" width="100%">

</div>

## 1. Install Studio

You need a paid Claude plan (or ChatGPT with Codex) and Python 3.9 or later.

**macOS and Linux:** open Terminal, paste this line and press Enter.

```bash
curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
```

**Windows:** open PowerShell (Start menu → type "PowerShell"), paste this line and press Enter.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
```

The command installs Studio into `~/medskill-panda` (`%USERPROFILE%\medskill-panda` on Windows),
adds **Medskill Panda Studio** to Applications, the Start menu or the applications menu, installs
PyMuPDF and, if the computer has no AI yet, Claude Code. Then it opens Studio. Next time, open
Studio from Launchpad, Spotlight or the Start menu. Your projects are kept in
`~/Medskill Panda Projects`.

<details>
<summary>Without a terminal (Download ZIP)</summary>

1. On GitHub, click **Code → Download ZIP** and unzip it. Do not run it from inside the ZIP.
2. Double-click `Start Medskill Panda.command` (macOS) or `Start Medskill Panda.bat` (Windows).
   The Windows launcher offers to install Python and Git for Windows if they are missing. On Linux
   run `python3 -B studio/server.py` in that folder.
3. If macOS says "Apple could not verify…", click **Done**, open **System Settings → Privacy &
   Security** and click **Open Anyway**, or clear the download flag once:

   ```bash
   xattr -dr com.apple.quarantine ~/Downloads/medskill-panda-main
   ```

</details>

New to all this? The [step-by-step guide](docs/GUIDE.md) covers every click.

## 2. Use Studio

1. **Connect an AI.** The welcome page checks Claude Code and Codex. Click **Install** if one is
   missing, then **Sign in**: the Claude or ChatGPT sign-in page opens in your browser. One AI is
   enough. Studio stores no password or API key. The same page asks once whether Panda should ask
   before running commands.
2. **Create a project.** Click **New project** and add your sources: PDF, DOCX, PPTX, CSV or images,
   de-identified.
3. **Say what you need.** Type your request, or start from a workflow on the overview page
   (journal club, lecture, manuscript, poster…), and click **Send to Panda**. There is no settings
   panel: for slides and posters Studio asks the slide language, format, style and main colour once,
   in one small window, before the run starts.
4. **Answer and approve.** Panda asks its questions in a pop-up: one click approves the structure
   and each section of the plan. When a tool needs to run, a box shows the exact request: **Allow
   once** or **Deny**, or turn these boxes off under **Tool permissions** on the Setup page.
   Allowing a tool does not approve the content.
5. **Get the result.** A bar above the chat shows the current stage, the percentage done, the time
   left and what Panda is doing now. When the turn ends, **Next step** buttons suggest the next job
   (check numbers and citations, shorten slides, change the language, format or style…); a click
   puts the request in the chat box to read, edit and send. The **Results** panel shows only the
   files you asked for (PowerPoint, Word, PDF…); **Open folder** opens the project folder with the
   drafts, figures and the audit report of what was and was not checked.

The interface opens in Vietnamese; click **EN** at the top right for English.

**Projects** in the sidebar lists every project with when it was last used, its number of files and
its size. Search and sort them, rename one, open its folder, or delete it. A deleted project goes to
the trash on the same page and can be restored; **Delete for good** removes its folder from the
computer.

**Bamboo styles** in the sidebar is the layout library, arranged so you rarely need to browse it.
Pick the kind of talk (journal club, research report, lecture, clinical case, proposal, lab meeting)
and what the slide has to say, and Panda suggests three layouts with the reason for each. To look
around yourself: 60 slide types grouped into 8 jobs, 108 skeletons for a whole talk, 24 poster
layouts and 7 styles. Open one to see each slide, change the style and send it to Panda with one
click.

<img src="assets/bamboo.c612d6e6.png" alt="Bamboo layouts: the offline catalogue with Journal club and Clinical results chosen, and the three suggested layouts with their reasons; below, a slide in the Academic, Wet Lab and Dark styles, the P001 poster frame, and the Bamboo app inside a chat" width="100%">

## 3. Setup & connection page

**Setup & connection** (bottom of the sidebar) has everything about this computer. A strip at the
top shows the Studio version, Python and the projects folder; below it come four numbered steps:
connect an AI, choose the AI for Panda Agent, permissions and security, helper tools.

- **Update.** When a new version is out, the button shows what is new and installs it with one
  click; Studio restarts and your projects are kept.
- **AI connection.** Check, install and sign in to Claude Code and Codex. On Windows, **Add to
  PATH** fixes "claude is not recognized".
- **AI for Panda Agent.** Claude Code, Codex or a model on this computer, and which model. It is
  used when a project starts a new session; the Agent page shows the current choice at the top of
  the chat.
- **Tool permissions** (Claude Code). *Ask every time* (the default) shows a box for each tool
  request; *Allow creating and editing files in the project* stops asking for file edits; *Allow
  everything, never ask* runs without any box. The welcome page asks once at first start, and the
  choice is saved in Studio, so another browser keeps it. The plan gate and the slide checks still
  run in every mode. Codex always works in its project sandbox and never asks.
- **Helper tools for the skills.** Some steps need more programs: Node.js and pptxgenjs (Bamboo
  frames, PowerPoint drafts), PyMuPDF (crops figures and tables out of source PDFs), LibreOffice
  (PDF and images of the slides for the checks), Pandoc (Markdown and Word), LaTeX (Beamer, LaTeX
  posters), Tesseract (reads text on clinical images to cover patient identifiers), Git (Claude Code
  on Windows) and the Python packages the skills use. Studio shows which are there and installs a
  missing one with the official installer: winget on Windows, Homebrew on macOS, pip and npm for
  your own user. Where that needs an administrator password (Linux, LaTeX on macOS), it gives the
  command to copy and the download page.
- **A model on your own computer.** Studio can run Claude Code against [Ollama](https://ollama.com),
  [LM Studio](https://lmstudio.ai) or llama.cpp's `llama-server` instead of Anthropic's servers: no
  paid tokens and nothing leaves the computer. Pull a model good at tool use (for example `ollama
  pull qwen3-coder`), choose **Local model** under **AI for Panda Agent** on the Setup page and
  click **Load list**. Local models are much weaker at long work; read the plan and the audit report
  closely.

Studio listens only on `127.0.0.1` with a per-launch token and publishes nothing. Details and
troubleshooting: [`studio/README.md`](studio/README.md).

## What you get

- **No number from memory.** Every hazard ratio, percentage and confidence interval has a source,
  a locator (page, table, figure) and a verbatim quote. PMIDs, DOIs and NCT numbers come only from
  real lookups.
- **Nothing is built before you approve the plan.** With Claude Code, a hook keeps `build/` and
  `out/` closed until you approve `plan.md`.
- **No "AI slides".** Eyebrow labels, "click for next" cues, placeholders and other tells of
  machine-made slides are caught when the file is saved.
- **Ready to submit?** **Check before submitting** compares the manuscript with the journal's
  author guidelines rule by rule: every rule quoted, every verdict tied to evidence in the
  manuscript, then what to fix first and a revision checklist (HTML and PDF).
- **The everyday work too.** Redo an old deck without losing a number, cover names and record
  numbers printed on scans and screenshots, build a case-report talk from a case summary, write
  the protocol with a cited sample size, case report form and data-entry workbook, analyse the
  data into Table 1 and effect sizes, check a thesis against the school's formatting rules, and
  turn a lecture into quiz questions and a handout.
- **The academic year too.** Appraise a paper for journal club with the checklist for its design,
  every answer quoted from the paper; check a conference abstract against the call and the
  study's numbers, in Vietnamese and English; answer reviewers point by point with every change
  checked in the revised file; plan a lecture from testable learning objectives and map them to
  slides and questions.
- **Three formats.** HTML (one offline file with a laser pointer), PowerPoint in your own template
  with editable charts, and LaTeX Beamer.
- **Local and international.** Vietnamese number format (`0,58`), Ministry of Health guidance and
  the national drug formulary, or any international venue.

<img src="assets/example-slides.0215508e.png" alt="Six slides of the DEMO-CRS example HTML deck: title, trial flow, Kaplan–Meier curve, subgroup forest plot, SNOT-22 symptom score, absolute effect" width="100%">

<sub>A deck built by the plugin from simulated data (<a href="examples/demo-crs/">examples/demo-crs</a>). The guide shows the PowerPoint version, the manuscript and the charts.</sub>

<img src="assets/example-study.8e1da581.png" alt="DEMO-STUDY from protocol to talk: the case report form, Table 1 by group, the abstract check against the call and the analysis (0 errors, the same numbers in both languages), and five slides of the conference talk built from values.json" width="100%">

<sub>One simulated study from protocol to talk (<a href="examples/demo-study/">examples/demo-study</a>): every number on the slides and in the abstract comes from the analysis.</sub>

<img src="assets/practice-tools.a127e8da.png" alt="Six everyday tools on their fictional examples: a journal-club appraisal worksheet with quotes from the paper, a response-to-reviewers table, a thesis formatting report, a blueprint of learning objectives against questions, a screenshot with identifiers covered, and a case-talk timeline" width="100%">

## What to ask

| You want to | Type |
|-------------|------|
| Make a talk | *"Make a 20-minute grand rounds deck on chronic rhinosinusitis with nasal polyps"* |
| Pick a layout first | *"Show me Bamboo layouts for a five-slide journal club"* |
| Make a poster | *"Make an A0 poster from paper.pdf"* |
| Write a paper | *"Draft a STROBE cohort paper for [journal]"* |
| Write in Vietnamese with a bilingual abstract | *"Viết bài báo gốc về [đề tài], tóm tắt song ngữ"* |
| Only settle what the talk is about | `/medskill-panda:grill-deck` |
| Check an existing deck | `/medskill-panda:audit-deck` |
| See where each talk stands | `/medskill-panda:status` |
| Set up a writing project | `/medskill-panda:scientific-writer-init` |
| Check a Word, LaTeX or Markdown manuscript | `/medskill-panda:audit-manuscript paper.docx` |
| Check a manuscript against a journal's author guidelines before submitting | `/medskill-panda:submission-check paper.docx guidelines.pdf` |
| Turn your paper into a talk or poster with the same numbers | `/medskill-panda:paper-to-deck` |
| Redo an old PowerPoint in the hospital template, keeping every number | `/medskill-panda:makeover old.pptx template.pptx` |
| Cover patient names and IDs printed on images | `/medskill-panda:deidentify deck.pptx` |
| Make a case-report talk from a de-identified case summary | `/medskill-panda:case-report case.docx` |
| Write a protocol: sample size, variables, case report form | `/medskill-panda:protocol` |
| Analyse study data: data check, Table 1, RR or OR with 95% CI | `/medskill-panda:analyze-data data.xlsx` |
| Check a thesis against the university's formatting rules | `/medskill-panda:thesis-check thesis.docx regulation.pdf` |
| Multiple-choice questions and a handout from a lecture | `/medskill-panda:quiz lecture.pptx 20` |
| Plan a lecture from learning objectives, with a blueprint of objectives against questions | `/medskill-panda:lecture-plan objectives.docx` |
| Appraise a paper and build the journal-club deck | `/medskill-panda:journal-club paper.pdf` |
| Check a conference abstract against the call and the results | `/medskill-panda:abstract abstract.docx call.pdf` |
| Answer the reviewers point by point | `/medskill-panda:reviewer-response decision.pdf revised.docx` |

In Studio, type the request in the chat. The `/medskill-panda:…` commands work in Claude Code.

## Other ways to use it

**Claude Code** (terminal, desktop app, claude.ai/code) gets the full plugin with hooks. Inside a
Claude Code session:

```text
/plugin marketplace add jackfeng94/medskill-panda
```

```text
/plugin install medskill-panda@medskill-panda
```

Restart `claude`, then ask in plain words. `claude --agent medskill-panda:panda` starts a session
with Panda choosing the skills. Update with `/plugin marketplace update medskill-panda`.

**ChatGPT and Codex:** `openai/plugin/` is a portable package of the same skills, Panda included.
In this folder run `codex plugin marketplace add .`, then install **Medskill Panda** from the
Plugins directory. There are no hooks there, so ask to see the plan first.

**Bamboo app:** `python3 -B openai/mcp/server.py`, then
`claude mcp add --transport http bamboo http://127.0.0.1:8766/mcp`. It only reads the layout
catalogue. See [`openai/mcp/README.md`](openai/mcp/README.md).

## Skills

48 skills. Panda (`agents/panda.md`) picks them for you; `medical-deck` is the entry point for slides.

| Group | Skills |
|-------|--------|
| Presentations | `medical-deck` · `deck-grilling` · `deck-planning` · `presentation-bamboo` · `evidence-research` · `medical-figures` · `template-matching` · `html-deck-building` · `pptx-deck-building` · `beamer-deck-building` · `slop-audit` · `evidence-audit` · `grill-deck` · `audit-deck` |
| Everyday practice | `journal-club` · `deck-makeover` · `case-presentation` · `teaching-materials` · `image-deidentify` |
| Research projects and theses | `research-protocol` · `data-analysis` · `thesis-format` |
| Writing and research | `scientific-writing` · `conference-abstract` · `submission-readiness` · `reviewer-response` · `literature-review` · `research-lookup` · `citation-management` · `peer-review` · `scientific-critical-thinking` · `hypothesis-generation` · `research-grants` · `venue-templates` |
| Clinical (research or de-identified data only) | `clinical-reports` · `clinical-decision-support` · `treatment-plans` |
| Figures and posters | `scientific-schematics` · `infographics` · `generate-image` · `latex-posters` · `pptx-posters` |
| Files and web | `docx` · `pdf` · `pptx` · `xlsx` · `markitdown` · `parallel-web` |

Optional keys: `OPENROUTER_API_KEY` for `generate-image`, `scientific-schematics` and
`infographics`; `PARALLEL_API_KEY` for `parallel-web` and `research-lookup`. Everything else,
including the whole slide workflow and PubMed search, needs no key.

Clinical outputs need review by a qualified professional and are not for treatment decisions.
Never put patient identifiers in your sources.

## Development

```bash
python -m unittest discover -s tests -v
```

`skills/` is the source; `openai/plugin/` is generated from it by `openai/tools/build_plugin.py`.
CI runs on Linux and Windows. Changes between versions are in [`CHANGELOG.md`](CHANGELOG.md).

## Licence

MIT, © Nguyen-Minh-Tan Phung ([@jackfeng94](https://github.com/jackfeng94), blog: [bstan.vn](https://bstan.vn)). Third-party
components and their licences: see [`NOTICE.md`](NOTICE.md).
