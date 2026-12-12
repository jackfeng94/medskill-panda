# Medskill Panda from A to Z

**English** · [Tiếng Việt](HUONG-DAN.md)

This guide is for people who have **never used a terminal or Claude Code**. Follow it from
top to bottom; each step says how to check that it worked. The first run takes 20–30 minutes.

**Contents**

1. [What Medskill Panda does](#1-what-medskill-panda-does)
2. [What you need](#2-what-you-need)
3. [Open a terminal](#3-open-a-terminal)
4. [Install Claude Code](#4-install-claude-code)
5. [Create a working folder and sign in](#5-create-a-working-folder-and-sign-in)
6. [Install the Medskill Panda plugin](#6-install-the-medskill-panda-plugin)
7. [Make your first talk](#7-make-your-first-talk)
8. [Check an existing deck](#8-check-an-existing-deck)
9. [Write a paper, thesis or protocol](#9-write-a-paper-thesis-or-protocol)
10. [Carry on the next day](#10-carry-on-the-next-day)
11. [Let the Panda agent choose for you](#11-let-the-panda-agent-choose-for-you)
12. [Without a terminal: Studio, ChatGPT and Codex](#12-without-a-terminal-studio-chatgpt-and-codex)
13. [Update the plugin](#13-update-the-plugin)
14. [Troubleshooting](#14-troubleshooting)
15. [Data and responsibility](#15-data-and-responsibility)
16. [Glossary](#16-glossary)

---

## 1. What Medskill Panda does

Medskill Panda is a **plugin** for **Claude Code**, an AI assistant that runs on your
computer. Once installed, you type a request in plain English or Vietnamese, for example
*"Make a 15-minute journal club deck on the SINUS-52 trial"*, and the plugin:

1. asks you one round of questions (audience, duration, language, format…);
2. plans every slide, with a layout from the Bamboo catalogue, and **waits for your approval**;
3. searches PubMed, ClinicalTrials.gov and others, and records the source and quote for every number;
4. draws charts from data and builds HTML, PowerPoint or PDF slides;
5. checks its own work: numbers against sources, machine-made patterns, patient identifiers;
6. delivers the files with a report of what was and was not verified.

Papers, theses and protocols follow the same steps, producing Word, LaTeX or Markdown in
English, Vietnamese or both. This guide uses Claude Code in a terminal; to work in a browser
instead, or in ChatGPT and Codex, see [section 12](#12-without-a-terminal-studio-chatgpt-and-codex).

![How it works](../assets/pipeline.3ed1ed49.png)

## 2. What you need

| You need | Notes |
|----------|-------|
| A Mac, a Windows 10/11 PC or Linux | With an internet connection |
| A **paid** Claude plan (Pro, Max, Team or Enterprise) or a Claude Console account | Claude Code does not run on the free plan |
| Python 3.8 or newer | For the automatic checks. Usually present on macOS and Linux; on Windows install it from python.org and **tick "Add python.exe to PATH"** |
| PowerPoint, Word or LibreOffice | Only to open the `.pptx` and `.docx` results |

You do not need to program. You only paste the commands shown here.

## 3. Open a terminal

A terminal is a window where you type commands.

- **macOS:** press `Cmd + Space`, type `Terminal`, press Enter.
- **Windows:** press the Windows key, type `PowerShell`, choose **Windows PowerShell**.
- **Linux:** press `Ctrl + Alt + T`.

Whenever this guide shows a command box, **copy the whole box**, paste it into the terminal
and press Enter. On Windows, paste with a right-click or `Ctrl + V`.

## 4. Install Claude Code

Pick **one** command for your computer.

**macOS or Linux:**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows, in PowerShell:**

```powershell
irm https://claude.ai/install.ps1 | iex
```

**Windows, if you use Command Prompt (CMD) instead of PowerShell:**

```bat
curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd
```

**Check:** close the terminal, open it again and type:

```bash
claude --version
```

A version number means it worked. If you see *"claude is not recognized"* or *"command not
found"*, see [Troubleshooting](#14-troubleshooting).

> The install commands come from the official Claude Code documentation,
> [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup). If they fail,
> check that page in case they have changed.

## 5. Create a working folder and sign in

Give every talk or paper its own folder. Create one called `talks` in Documents:

**macOS or Linux:**

```bash
mkdir -p ~/Documents/talks && cd ~/Documents/talks
```

**Windows (PowerShell):**

```powershell
mkdir $HOME\Documents\talks; cd $HOME\Documents\talks
```

Start Claude Code in that folder:

```bash
claude
```

The first time, Claude Code opens your browser so you can **sign in** to Claude. When you are
back in the terminal and see the `>` prompt, it is ready.

## 6. Install the Medskill Panda plugin

At the Claude Code prompt (not the plain terminal), type these two commands, pressing Enter
after each:

```text
/plugin marketplace add jackfeng94/medskill-panda
```

```text
/plugin install medskill-panda@medskill-panda
```

Follow any prompts. Then **quit Claude Code** (type `/exit` or press `Ctrl + C` twice) and run
`claude` again so the plugin loads.

**Check:** type `/plugin` and look for `medskill-panda` among the installed plugins, or type
`/medskill-panda:status`; a reply saying there are no talks yet means the plugin is working.

## 7. Make your first talk

### 7.1. Gather your material (optional)

If you have paper PDFs, guidelines or your hospital's PowerPoint template, copy them into the
`talks` folder first. The plugin uses them as the main sources and searches for the rest.

### 7.2. Type your request

At the Claude Code prompt, just ask. For example:

```text
Make a 15-minute journal club deck on the SINUS-52 paper in sinus-52.pdf, for residents
```

### 7.3. Answer the questions

The first reply **only asks; nothing is built yet**. You get 6–8 numbered questions, each
with a recommended answer. Short answers are fine:

```text
1 agree; 2 15 min + 5 min Q&A; 3 English; 4 PowerPoint; 5 use template hospital.pptx;
6 presenter: Dr Jane Doe, Cardiology
```

The plugin summarises this in `brief.md` and asks you to confirm. Reply *"Yes"* or correct it.

### 7.4. Approve the plan

The plugin writes `plan.md`: each slide's title (a full-sentence conclusion), its figure, the
numbers it needs, and its timing. Read it, then:

- to accept: type *"Approve the plan"*;
- to change it: say what, e.g. *"Merge slides 4 and 5 and add a slide on adverse events"*.

**Nothing is built before you approve.** This is deliberate: an automatic guard (a *hook*)
blocks writing to the `build/` and `out/` folders until the plan is approved.

### 7.5. Let it work

The plugin searches, draws figures, builds the slides and audits them. This takes from a few
minutes to half an hour depending on length; progress is shown on screen. If Claude Code asks
permission to run a command or write a file, read it and choose **Yes**.

### 7.6. Open the results

Everything is in a sub-folder named after the talk, e.g. `talks/sinus-52/`:

| File | What it is |
|------|------------|
| `out/<name>.html` | The HTML deck. Open it in Chrome, Edge, Safari or Firefox |
| `out/<name>.pptx` | The PowerPoint deck (if you chose PowerPoint). All text, diagrams and charts are editable |
| `audit/` | Audit reports: numbers, sources, machine-made patterns |
| `brief.md`, `plan.md` | The talk's details and the plan you approved |
| `evidence/` | The source, quote and location of every number |
| `STATUS.md` | Progress of every step |

Open the folder from the terminal: macOS `open .`, Windows `explorer .`.

![Example HTML deck](../assets/example-slides.0215508e.png)

*An HTML deck built by the plugin from simulated data (folder `examples/demo-crs`).*

![Example PowerPoint deck](../assets/example-pptx.1f33c44d.png)

*The same trial as a complete 12-slide journal club in PowerPoint, inside a template: agenda, PICO question, trial schema, figures with a takeaway, effect sizes, strengths and limitations, bottom line, references. Diagrams and charts stay editable.*

**Presenting the HTML deck:**

| Key | Does |
|-----|------|
| `→`, `Space`, `Enter` | Next slide / next step |
| `←` | Previous slide |
| `F` | Full screen |
| `N` | Speaker notes |
| `L` | Laser pointer |
| `P` | Pen; `C` circle; `Z` undo; `E` erase this slide's ink |
| `Esc` | Back to the normal pointer |
| `1`–`9` | Jump to that slide |

### 7.7. Change things afterwards

Just say it: *"Slide 6 has too much text, cut it to three points"*, *"Turn the bar chart into a
forest plot"*, *"Add a references slide"*. The plugin redoes only the affected step and checks
again.

The chart types the plugin draws from data, which you can name when asking for a change:

![Chart types](../assets/chart-gallery.ae192e7f.png)

### 7.8. A journal club from one article (PDF)

Put the article's PDF in your folder and ask, for example:

```text
Make a 15-minute journal club in PowerPoint from trial.pdf, in English
```

After the usual questions and your approval of the plan, the plugin reads the whole PDF, records
every number with its page and quote, lifts the figures (Kaplan–Meier curve, forest plot) from
the PDF, and builds a complete deck: title with the paper's citation, agenda, the question as
PICO, the trial schema, results with a one-line takeaway, effect sizes, strengths and
limitations, bottom line, references and a closing slide, with speaker notes on every slide.
Before building, it checks that none of these parts is missing.

### 7.9. Choose a layout first (Bamboo)

While planning, the plugin picks a layout for each slide or section from the Bamboo catalogue
and writes the choice into `plan.md`. The catalogue has 60 slide types grouped into 8 jobs (opening,
design, process, clinical results, charts, diagnosis and models, images and experiments, omics),
108 skeletons for a whole talk, 24 poster layouts and 7 styles. In Studio, **Bamboo → Suggestions**
asks what you are presenting and what the slide has to say, then shows three layouts with the
reason for each. You can also look first:

```text
Show me Bamboo layouts for a five-slide journal club, wetlab style
```

You get a short list such as *S085 Journal club 5 slide* with the order of slides and when each
option suits. Say which one you want, or open the catalogue yourself in a browser:
`skills/presentation-bamboo/assets/medskill-panda-bamboo.html` in the plugin folder. A layout is
an empty, labelled frame: the content still comes from your sources and your approved plan.

### 7.10. Redo an old deck

Have last year's lecture, crowded and in an old template? Keep the content and let Panda rebuild it:

```text
/medskill-panda:makeover old.pptx hospital-template.pptx
```

In Studio, choose **Redo an old deck**. Panda lists every slide (text, tables, charts, pictures,
notes, numbers) and what makes it hard to read (too many words, text under 18 pt, stretched
pictures), then shows a map from old slides to new ones: kept, split, merged, turned into a chart
or moved to the speaker notes. Nothing is built until you approve the map. When the new deck is
built, a check compares the two files and stops while any number of the old deck is missing.

### 7.11. A clinical case talk

Paste or attach a de-identified case summary (history, examination, results, imaging, course):

```text
/medskill-panda:case-report case-summary.docx
```

In Studio, choose **Clinical case report**. Panda writes `case/case.json` in the classic order
(presentation, examination, results by day, imaging, timeline, differential, diagnosis,
management, discussion, learning points), refuses names, record numbers and calendar dates
(the timeline uses N1, "3 months before admission"), asks about consent, and builds an editable
PowerPoint with a results table and a timeline you can edit.

### 7.12. Cover patient identifiers in images

Scans, endoscopy captures and screenshots of the hospital system often still show the patient's
name, ID or date of birth. Before a deck or poster is shown:

```text
/medskill-panda:deidentify deck.pptx
```

In Studio, choose **Cover identifiers in images**. Panda reads the text in every picture with
Tesseract OCR (install it once from the Setup page), flags names, IDs, dates and phone numbers,
and writes a clean copy with those areas covered in solid black and the metadata removed. Look at
`review.html` yourself: OCR does not see faces, tattoos or handwriting.

### 7.13. Quiz questions and a handout from a lecture

```text
/medskill-panda:quiz lecture.pptx 20
```

In Studio, choose **Quiz questions from a lecture**. Every question names its slide and the words
it tests; a check refuses a question whose answer is not in the lecture and flags the usual
faults ("all of the above", a giveaway answer, answers bunched on one letter). You get a Word test
with an answer key, a Moodle (GIFT) or Aiken file for your learning system, and a one-page handout.

### 7.14. Appraise a paper for journal club

```text
/medskill-panda:journal-club paper.pdf
```

In Studio, choose **Journal club from a paper**. Panda decides the design from what the authors
did (a randomised trial, a cohort, a diagnostic accuracy study, a systematic review…) and uses the
checklist for that design. Every "yes" quotes the paper and gives the page or section; the check
refuses a quote that is not in the PDF, and a number on a slide that is not in its quote. What the
paper does not say is "unclear", with a comment. You get the appraisal worksheet (HTML and
Markdown) and a PowerPoint in the classic order: why this paper, background, question, design,
results, summary, the authors' discussion, strengths and limitations, bottom line, your critique,
references. For a full talk with plan approval and figures from the PDF, use 7.8 instead.

<img src="../assets/practice-tools.a127e8da.png" alt="Six everyday tools on their fictional examples: a journal-club appraisal worksheet with quotes from the paper, a response-to-reviewers table, a thesis formatting report, a blueprint of learning objectives against questions, a screenshot with identifiers covered, and a case-talk timeline" width="100%">

### 7.15. A lecture planned from learning objectives

```text
/medskill-panda:lecture-plan objectives.docx
```

In Studio, choose **Lecture from learning objectives**. Each objective must start with a verb that
can be tested (list, describe, diagnose, manage, distinguish, evaluate, plan); "understand" and
"know" are refused. Panda gives each objective a part of the lecture in proportion to its weight,
with slide types that fit its level (a short case and a question for "diagnose", a comparison for
"distinguish"), and hands the plan to the usual slide workflow. With quiz questions (7.13), the
blueprint shows which questions and slides cover each objective, and flags an objective with no
question or tested only below its level.

## 8. Check an existing deck

Copy the `.pptx` or `.html` file into your working folder and type:

```text
/medskill-panda:audit-deck
```

The plugin asks for the file and the source papers (if you have them), then reports numbers
that are wrong or unsourced, references that do not resolve, patient identifiers and
machine-made patterns, blocking problems first.

## 9. Write a paper, thesis or protocol

### 9.1. Set up a writing project (once per folder)

Create a new folder, e.g. `paper`, run `claude` in it and type:

```text
/medskill-panda:scientific-writer-init
```

This creates `CLAUDE.md` and `AGENTS.md`, the instructions Claude follows for evidence-checked
writing.

### 9.2. Ask for the document

For example:

```text
Draft a STROBE-compliant cohort paper in English for an international journal from data/results.csv
```

```text
Viết bài báo gốc về nghiên cứu cắt ngang tỷ lệ suy yếu ở người cao tuổi nằm viện,
dữ liệu trong data/ket-qua.xlsx, gửi Tạp chí Y học Việt Nam, tóm tắt song ngữ
```

As with slides, the plugin asks first (document type, venue, **language: English, Vietnamese
or bilingual**, Word/LaTeX/Markdown, study design), then writes an outline and **waits for
your approval** before drafting.

Put your data and result tables in `data/` and the papers you already have in `sources/`. The
plugin takes numbers only from there or from sources it looked up; it never makes them up.

### 9.3. Audit the draft

```text
/medskill-panda:audit-manuscript drafts/v2_paper.docx
```

The report in `audit/` lists machine-made phrasing, overstatement, statistics without
citations, `p = 0.000`, mixed decimal separators and numbers that differ between the English
and Vietnamese versions. The plugin does not change your draft on its own; it proposes fixes
and applies only those you accept, as a new version.

Anything marked `[MISSING: …]` is information **only you can supply** (an ethics approval
number, for instance). The plugin leaves it visible on purpose instead of inventing it.

![Example manuscript](../assets/example-manuscript.27b7f20e.png)

*A sample manuscript: English and Vietnamese abstracts, a table from the data, and the `[MISSING]` gap the audit points out.*

### 9.4. Check against the journal's guidelines before submitting

When the draft is close to final, compare it with the author guidelines of the journal you are
aiming for. Attach the guidelines (PDF or text) or give their web address:

```text
/medskill-panda:submission-check paper.docx guidelines.pdf
```

In Studio, choose **Check before submitting** on the overview page. The plugin measures what can
be measured (abstract length and headings, keywords, word count, declarations, figure and table
citations, reference style, line and page numbers in Word), turns each rule of the guidelines into
a check that quotes the rule word for word, and ties every "met" to evidence in the manuscript.
What cannot be checked from the files (figure resolution, the cover letter) is listed as such.
You get `submission/readiness.html` (and a PDF): what to fix first, a revision checklist and every
check. The figure on the report measures how closely the manuscript follows the guidelines, not
the chance of acceptance.

### 9.5. From paper to talk or poster

When the paper is drafted, turn it into slides or a poster that use **the same numbers**:

```text
/medskill-panda:paper-to-deck
```

The plugin reads the paper's evidence ledger, asks only what a talk adds (event, audience,
duration, format), and imports every claim with its source and quote. A number on a slide that
is not in the paper is flagged the moment the slide is saved.

### 9.6. Protocol and sample size

```text
/medskill-panda:protocol
```

In Studio, choose **Protocol and sample size**. Panda follows your school's or ethics committee's
template when you give one. The sample size is computed by script for the common designs (one
proportion or mean, two groups, correlation, diagnostic accuracy, survival), with the formula, its
source, every input and the adjustment for loss to follow-up, written as a paragraph for the
protocol. Each assumed value (a proportion, an SD) needs its own source: a cited study, a pilot or
your stated judgement. From one table of variables you also get the codebook, a Word case report
form with tick boxes and an Excel data-entry workbook with drop-down lists and range checks.

### 9.7. Analyse your data

```text
/medskill-panda:analyze-data data.xlsx
```

In Studio, choose **Analyse study data**. Panda first checks the data (values out of range, codes
the codebook does not know, duplicate study codes, missing values) and stops until they are fixed.
Then it writes Table 1 by group with the right test for each row (Word and Markdown) and the main
comparison: risk ratio, odds ratio and risk difference, or a mean difference, with 95% confidence
intervals. Every number goes to `analysis/values.json`, which the slides and the manuscript read.
Analyses that need adjustment, survival models or repeated measures are named as such, for your
statistics software or a statistician.

### 9.8. Check thesis formatting

```text
/medskill-panda:thesis-check thesis.docx regulation.pdf
```

In Studio, choose **Check thesis formatting**. Give the university's current regulation: Panda
does not check against rules from memory. It measures the Word file (margins, font and size, line
spacing, indent, alignment, heading depth, table and figure captions and whether the text cites
them, page numbers, length, reference order) and writes `thesis-check/report.html`: what to
change, in the order you would change it in Word, and what to check by eye.

### 9.9. A conference abstract

```text
/medskill-panda:abstract abstract.docx call.pdf
```

In Studio, choose **Conference abstract**. Give the call for abstracts: the limits are taken from
it with a quote, never from memory, and counted the way the call counts (body only or with the
title, words or characters). The check covers the title, the required headings and their order,
references (usually none allowed), abbreviations defined at first use, keywords, and placeholders
left in. With `values.json` from 9.7, every number in the abstract must be one the analysis
produced; with a Vietnamese and an English version, both must carry the same numbers.

### 9.10. Answer the reviewers

```text
/medskill-panda:reviewer-response decision.pdf revised.docx
```

In Studio, choose **Response to reviewers**. Panda cuts the letter into numbered comments in the
reviewers' own words (E1, R1.1, R1.2…), and for each you decide with Panda: changed, explained or
not changed. A "changed" answer quotes the new text from the revised manuscript and says where it
is; the check refuses a quote that is not in the revised file or that was already in the
submitted one, a declined point without a reason, and a comment left without an answer. The
letter comes out as a Word table: comment, response, change and where to find it. It works the
same for a thesis committee's comments.

### 9.11. From protocol to talk: the whole chain

`examples/demo-study/` runs one simulated study through 9.6, 9.7, 9.9 and the slide builder:
sample size and case report form, the data check, Table 1 and the main comparison, the abstract
checked against a call and the numbers, and a conference talk in Vietnamese and English. Every
number on the slides and in the abstract comes from `analysis/values.json`. Run it with
`sh examples/demo-study/check.sh`.

<img src="../assets/example-study.8e1da581.png" alt="DEMO-STUDY from protocol to talk: the case report form, Table 1 by group, the abstract check against the call and the analysis (0 errors, the same numbers in both languages), and five slides of the conference talk built from values.json" width="100%">

## 10. Carry on the next day

Open a terminal, go back to the same folder and start `claude`:

```bash
cd ~/Documents/talks
```

```bash
claude
```

Then type:

```text
/medskill-panda:status
```

The plugin reads `STATUS.md` and tells you where each talk stands and what comes next. Type
*"Continue the sinus-52 talk"* to resume.

## 11. Let the Panda agent choose for you

Medskill Panda comes with an agent called **Panda**. Instead of remembering which skill or
command to use, you describe the job and Panda picks the skills, in the right order. It still
stops to ask you at each approval step (brief, plan, final text) and never approves anything on
your behalf.

Start Claude Code as Panda from your working folder:

```bash
claude --agent medskill-panda:panda
```

Then type what you want in plain words, for example:

```text
From article.pdf, make a 15-minute journal club in PowerPoint, then a one-page summary in Word.
```

Other ways to use it:

- In a normal `claude` session, type `@`, pick `medskill-panda:panda` and add your request, or
  write *"Use the panda agent to …"*.
- Type `/agents` to see it among the installed agents.
- To start every session in a folder as Panda, create `.claude/settings.json` in that folder
  with `{"agent": "medskill-panda:panda"}`.
- In the Claude desktop app or on claude.ai/code, open a Claude Code session with the plugin
  installed and use `@` the same way.

Panda runs on the latest Opus model. For a faster or cheaper model, copy
[`agents/panda.md`](https://github.com/jackfeng94/medskill-panda/blob/main/agents/panda.md) into
`.claude/agents/panda.md` in your working folder, change `model: opus` to `sonnet` (or `inherit`
to use your session's model) and start with `claude --agent panda`. Do not edit the installed
plugin's copy: updates replace it.

**Check:** type `/agents`; `medskill-panda:panda` should be listed.

## 12. Without a terminal: Studio, ChatGPT and Codex

![Where Medskill Panda runs](../assets/platforms.dd3684aa.png)

**Medskill Panda Studio** is a page in your browser that runs on your own computer. You need
Python 3.9+; the command below also installs Claude Code when the computer has no AI program yet,
and Studio's welcome page checks the connection and signs you in with one click (sections 4 and 5
do the same by hand). After that you work in the browser.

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
downloads it and restarts Studio. If PyMuPDF is missing, it has an **Install** button under **Helper tools for the skills**.
The same page lists the helper tools some steps need (Node.js, LibreOffice, Pandoc, LaTeX, Tesseract,
Git, Python packages) with an **Install** button for each one that is missing.

**Windows, one command.** Open PowerShell (Start menu → type "PowerShell"), paste this line and
press Enter:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
```

It installs into `%USERPROFILE%\medskill-panda`, adds **Medskill Panda Studio** to the Start menu and
the desktop and starts it; the launcher offers to install Python and Git for Windows if they are
missing. Run it again to update.

**By hand (without a terminal):**

1. Download the plugin folder: on the GitHub page, **Code → Download ZIP**, then unzip it. Do not
   run it from inside the ZIP.
2. Double-click `Start Medskill Panda.command` (macOS) or `Start Medskill Panda.bat` (Windows).
   On Linux, or if the double-click is blocked, open a terminal in the plugin folder and run:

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

   Your browser opens a page at `127.0.0.1`. Keep the terminal window open while you work.
3. The screens open in Vietnamese; click **EN** at the top right for English. Click **New
   project**, add your source files (PDF, DOCX, PPTX, CSV, images; de-identified) on the right,
   type your request and click **Send to Panda**. For slides and posters, Studio first asks the
   slide language, format, style and main colour, once.
4. Panda answers in the chat. When it needs a tool (writing a file, running a script), a box
   shows the exact request: click **Allow once** or **Deny**
   (to stop these boxes, choose another mode under **Tool permissions** on **Setup & connection**). Allowing a tool does not approve the
   content; you still approve the brief and the plan in the chat. The bar above the chat shows
   the stage, the percentage and the time left. When the turn ends, click one of the **Next step**
   buttons to put the next request in the chat box, then edit it and send.
5. **Results** shows only the files you asked for; **Open folder** opens the project folder in
   `~/Medskill Panda Projects/` with the drafts, figures and check reports.
6. **Projects** in the sidebar renames, opens the folder of or deletes a project. A deleted project
   goes to the trash and can be restored; only **Delete for good** removes its folder.

**No paid tokens:** Studio can also use a model on your own computer through Ollama, LM Studio or
llama.cpp. Install one, download a model (for example `ollama pull qwen3-coder`), start its
server, then on **Setup & connection**, under **AI for Panda Agent**, choose **Local model (Ollama, LM
Studio…)** and click **Load list**. Local models are slower and make more mistakes on long jobs: read the plan and the audit
report carefully. See the README for details.

![Medskill Panda Studio](../assets/studio.52d3cbee.png)

**ChatGPT and Codex.** The folder `openai/plugin/` holds the same skills for OpenAI's apps. With
Codex installed, run `codex plugin marketplace add .` in the plugin folder (if your Codex version
has this command), then install *Medskill Panda* from the Plugins directory and ask in plain
words: *"Use Medskill Panda to make a journal club deck from the attached paper."* There are no
hooks there, so nothing physically stops a build before the plan is approved: say *"show me the
plan first"* and check it yourself. This package has not yet been tested in a signed-in ChatGPT
account.

**Check:** in Studio, the top right shows **Claude CLI** with a green dot.

## 13. Update the plugin

In Claude Code:

```text
/plugin marketplace update medskill-panda
```

Quit and restart `claude`. For writing projects set up earlier, run
`/medskill-panda:scientific-writer-init` again and choose **Back up** to get the new
instructions (the old file is kept as `CLAUDE.md.bak`).

## 14. Troubleshooting

| Problem | Fix |
|---------|-----|
| `claude is not recognized` / `command not found` after installing | Close **all** terminal windows and open a new one. On Windows the installer may leave `%USERPROFILE%\.local\bin` off PATH: add it (or click **Add to PATH** in Studio's Setup page), then open a new window |
| Windows: Claude says a hook blocks writing files, or that `sh` is missing | Update the plugin (hooks now also run in PowerShell). Installing Git for Windows is still recommended |
| Windows: `python is not recognized` when starting Studio | Use the updated `Start Medskill Panda.bat`: it finds Python or offers to install it. Or install Python from python.org and tick *Add python.exe to PATH* |
| `irm is not recognized` | You are in CMD; open **PowerShell** or use the CMD install command |
| Parameter error when pasting `curl … \| bash` on Windows | That command is for macOS/Linux; use the PowerShell one |
| Cannot sign in | Make sure your Claude plan is a paid one; run `claude` again and sign in in the browser |
| `/medskill-panda:…` is not a known command | The plugin did not load: quit and restart `claude`; type `/plugin` to check it is installed |
| *"plan gate: build/ and out/ stay closed…"* | The plan has not been approved. Read `plan.md` and type *"Approve the plan"* |
| It only asks questions and builds nothing | By design: the first reply is always the interview. Answering continues the work |
| The automatic checks never run | Python 3.8+ is missing. Install it (Windows: tick *Add to PATH*) and reopen the terminal |
| Fonts look wrong in the `.pptx` | The template's font is not installed; install it, or choose an installed font when asked |
| `--agent medskill-panda:panda` is not found | Update Claude Code (`claude update`) and the plugin (section 13), then restart `claude` |
| Studio says Claude CLI is not found | Check `claude --version` in a terminal, sign in with `claude auth login`, then restart Studio |
| A Studio tool request disappeared | Requests expire after about two minutes; send your message again and answer the box sooner |
| You want to stop mid-way | Press `Esc` to interrupt; work already written to files is kept |

Still stuck? Open an issue at
[github.com/jackfeng94/medskill-panda/issues](https://github.com/jackfeng94/medskill-panda/issues)
with what you did and the error message.

## 15. Data and responsibility

- **Do not put patient identifiers** (names, record numbers, dates of birth, facial photos)
  in the working folder. The plugin scans for them, but a scan is not de-identification.
- **You remain responsible** for what you present and submit. Read the audit report,
  especially the "not verified" part, before presenting or submitting.
- Unpublished drafts are processed on your computer; the plugin does not send their content to
  outside search services unless you allow it. Only search terms are sent.
- The clinical skills (case reports, treatment plans) are for research or de-identified
  material only, never for treatment decisions.

## 16. Glossary

| Term | Meaning |
|------|---------|
| Terminal | The command window (Terminal on macOS, PowerShell on Windows) |
| Working folder | The folder you are in when you start `claude`; all files are created there |
| Claude Code | Anthropic's AI assistant that runs in the terminal and reads and writes files on your computer |
| Plugin | An add-on installed into Claude Code; Medskill Panda is one |
| Agent | A Claude with its own role and instructions; Panda is the plugin's agent that chooses the skills |
| Bamboo | The layout catalogue: 60 slide types in 8 jobs, 108 talk skeletons, 24 poster layouts, 7 styles (`presentation-bamboo`) |
| Studio | The local browser page for working with Panda without a terminal (`studio/server.py`) |
| Skill | A specialised set of instructions in the plugin, e.g. `medical-deck`, `scientific-writing` |
| `/…` command | A command typed at the Claude Code prompt, starting with `/` |
| Hook | A part that runs automatically, e.g. the guard that blocks building before the plan is approved |
| Brief | The summary of your talk after the interview (`brief.md`) |
| Plan / outline | The slide-by-slide or section-by-section plan you approve before anything is built |
| Evidence ledger | The list of numbers and claims with their source, location and quote |
| Slop | Signs of machine-made content: needless labels, stock phrases, "click next" cues on slides… |
| Markdown (`.md`) | A simple text format any text editor can open |
