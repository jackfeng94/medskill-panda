<div align="center">

<img src="assets/logo.png" alt="Medskill Panda" width="128">

**English** · [Tiếng Việt](README.vi.md)

# Medskill Panda

**Evidence-checked medical slides and scientific writing, done by your own coding agent.**<br>
A Claude Code plugin that interviews you, plans the talk, checks every number against its
source, catches the tells of machine-made slides, and helps you write papers, reviews,
protocols and posters in English, Vietnamese or both.

[![licence MIT](https://img.shields.io/badge/licence-MIT-11607a)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-c0392b)](#install)
[![version 1.3.0](https://img.shields.io/badge/version-1.3.0-4a5a6a)](CHANGELOG.md)
[![skills-36-](https://img.shields.io/badge/skills-36-11607a)](#skills)
[![tests](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml/badge.svg)](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml)
[![unit tests 77](https://img.shields.io/badge/unit%20tests-77-11607a)](tests/)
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
- **Nothing is built before you approve the plan.** A hook keeps `build/` and `out/` closed
  until you say yes to `plan.md`.
- **No "AI slides".** Eyebrow labels, "click for next" cues on the slide, "recoloured"
  notes and placeholders are caught as soon as the file is saved.
- **Local and international.** Interviews, slides and manuscripts in English, Vietnamese
  or both; Vietnamese number format (`0,58`), Vietnamese Ministry of Health guidance and
  national drug formulary; your own hospital or congress template.

## How it works

<div align="center">
<img src="assets/pipeline.7d473381.png" alt="How Medskill Panda works: each step saves a file (brief.md, plan.md, claims.json, figures/, out/, audit/, STATUS.md) in three parts: prepare, gather evidence, build and check. You ask, approve the outline, and receive the result; a problem found is fixed at the step that caused it" width="100%">
</div>

Slides and manuscripts share one evidence spine: the same brief, the same approved plan and
the same evidence ledger, then a slides line and a writing line that meet again at the audit.
For a talk, just say *"make a journal club deck on SINUS-52"*; `medical-deck` runs these
stages:

| # | Stage | Skill | Your part |
|---|-------|-------|-----------|
| 1 | Interview | `deck-grilling` | Answer one round of questions, confirm `brief.md` |
| 2 | Template | `template-matching` | Supply your .pptx/.potx template (optional) |
| 3 | Plan | `deck-planning` | **Approve `plan.md`** |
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

## Install

First time? The [step-by-step guide](docs/GUIDE.md) walks you through installing Claude Code,
signing in and making your first talk.

In Claude Code:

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
| Only settle what the talk is about | `/medskill-panda:grill-deck` |
| Check an existing deck | `/medskill-panda:audit-deck` |
| See where each talk stands | `/medskill-panda:status` |
| Set up a writing project | `/medskill-panda:scientific-writer-init` |
| Write a paper for an international journal | *"Draft a STROBE cohort paper for [journal]"* |
| Write in Vietnamese with a bilingual abstract | *"Viết bài báo gốc về [đề tài], tóm tắt song ngữ"* |
| Check a Word, LaTeX or Markdown manuscript | `/medskill-panda:audit-manuscript paper.docx` |
| Turn your paper into a talk or poster with the same numbers | `/medskill-panda:paper-to-deck` |

## Panda agent

The plugin ships one agent, **Panda** (`agents/panda.md`). It knows every skill and chooses
which to run: `medical-deck` for slides, `scientific-writing` for papers, the poster skills
for posters, and it chains them for mixed work such as turning a paper into a talk. It keeps the
same approval steps (brief, plan, final text) and never approves anything for you. It runs on
the latest Opus model (`model: opus`); for another model, copy the file to `.claude/agents/` in
your project, change that line and run `claude --agent panda`.

Start a whole session as Panda:

```bash
claude --agent medskill-panda:panda
```

Or, inside a normal session, hand one task to it: type `@` and pick
`medskill-panda:panda`, or ask *"Use the panda agent to write a journal-club deck from
paper.pdf"*. `/agents` lists it. To make Panda the default in a project folder, put
`{"agent": "medskill-panda:panda"}` in `.claude/settings.json`.

The same works in the Claude desktop app and on claude.ai/code, where plugins and agents are
available in Claude Code sessions.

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
<summary><b>Presentations (13)</b> — one entry point: <code>medical-deck</code></summary>

| Skill | Role |
|-------|------|
| `medical-deck` | Runs the eight stages; the starting point for every slide request |
| `deck-grilling` | Interview that settles the brief: audience, duration, format, template, sources |
| `deck-planning` | Assertion-title outline, a visual for each slide, time budget |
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

Active only during slide work, silent everywhere else:

| Hook | What it does |
|------|--------------|
| `route_prompt.py` | Prompts that mention "slides", "presentation", "journal club"… are reminded to start from `medical-deck` |
| `plan_gate.py` | Blocks writes to `build/`, `out/` and deck-builder commands until `plan.md` is approved |
| `slop_on_save.py` | Checks every saved HTML slide: machine-made patterns, and every number against `evidence/claims.json` |

Needs Python 3.8+. Without Python the hooks do nothing, and they never block your work
because of an error of their own. Turn the plan gate off with `MEDSKILL_PANDA_NO_GATE=1`.

## API keys (optional)

| Variable | Used by |
|----------|---------|
| `OPENROUTER_API_KEY` | `generate-image`, `scientific-schematics`, `infographics` |
| `PARALLEL_API_KEY` | `parallel-web`, `research-lookup` |

Everything else, including the whole slide workflow and PubMed search, needs no key.

## Development

```bash
python -m unittest discover -s tests -v
```

The tests use the standard library; install `pypdf python-pptx python-docx reportlab requests`
to run the PDF, PPTX and DOCX tests and the lookup scripts too. CI runs on every push.
Changes between versions are in [`CHANGELOG.md`](CHANGELOG.md).

## Licence

MIT, © Nguyen-Minh-Tan Phung ([@jackfeng94](https://github.com/jackfeng94)). Third-party
components and their licences: see [`NOTICE.md`](NOTICE.md).
