# Deck structures

A structure is the deck's skeleton: its sections, in order, and what each section must show.
The visual layout of each slide (Bamboo pattern, PPTX slide type) is chosen afterwards, per slide.
No structure is the default for every talk. Choose one from three inputs, in this order of weight:

1. **What the user asked for.** A structure the user named, a department's house outline, or a
   supplied template's section slides wins. Ask when it is not stated (see "Asking" below).
2. **The talk type** in `brief.md` (journal club, conference, lecture, case, guideline…).
3. **The source**: what kind of study the main paper is, and which figures and tables it has
   (`figures/source/inventory.md`, from `medical-figures/scripts/source_inventory.py`). A
   basic-science paper is told figure by figure; a diagnostic study needs its 2×2 table; a
   meta-analysis needs its forest plot.

Write the chosen structure ID and the reason in one line at the top of `plan.md`.

## Catalogue

Slide counts are for the middle of each section's range; scale them to the time budget (about
one content slide per minute). Sections in [brackets] are dropped first when time is short.

### `jc-classic`: journal club, paper presentation (default for most journal clubs)

| # | Section | What it shows | Slides | Typical layouts |
|---|---------|---------------|--------|-----------------|
| 1 | Title page | Paper title, authors, journal, year, impact factor if the department asks for it; presenter and supervisor | 1 | `title` / Bamboo `cover` |
| 2 | Why this paper? | The reason for choosing it: practice question, new evidence, controversy | 1 | `bullets`, `big-number` / `hero` |
| 3 | Background | What was known, the gap, the rationale, the hypothesis and the aims | 1–2 | `bullets`, `figure-text`; question framework slide if useful (below) / `cards`, `pico` |
| 4 | Materials and methods | Design, setting, participants, intervention or exposure, outcomes, statistics | 2–3 | `diagram` (schema, flow), `table` / `design`, `flow` |
| 5 | Results | The paper's own figures and tables, one main result per slide | 2–4 | `figure`, `figure-text`, `table`, `chart` / `figure`, `result`, `forest` |
| 6 | Summary of results | The main results on one slide, with numbers | 1 | `big-number`, `table` / `metrics`, `summary` |
| 7 | Discussion | What the results mean, compared with other studies | 1–2 | `two-column`, `bullets` / `compare` |
| 8 | Strengths and limitations | Both, side by side | 1 | `two-column` / `compare` |
| 9 | Conclusion | The take-home message in one sentence | 1 | `key-message` / `summary` |
| 10 | Critique | The presenter's own view: validity, applicability, what would change practice | 1 | `bullets`, `two-column` / `cards` |
| – | References | | 1 | `references` |

`check_spec.py --recipe jc-classic` checks that every section above has a slide.

### `jc-appraisal`: journal club that appraises (critique-heavy, EBM teaching)

Clinical question in the framework that fits the design → what was known → design schema →
flow (CONSORT, STROBE flow) → baseline characteristics → primary outcome → secondary outcomes
and safety → [subgroups] → internal validity (RoB 2, ROBINS-I, QUADAS-2, CASP) →
applicability → bottom line and discussion questions. Recipe `journal-club`.

### `jc-report`: short journal club (8–10 min)

Title → question → design → flow → main result → secondary results → strengths and
limitations → bottom line. Recipe `journal-club-report`.

### `research`: conference talk or seminar on original research (IMRaD)

Title → gap (one slide) → aim or hypothesis → methods (design visual) → population →
main result → secondary results → [sensitivity analyses] → limitations → conclusion and
implication → acknowledgements and disclosures. Recipe `conference`.

### `evidence-synthesis`: systematic review or meta-analysis

Question (PICO or PECO) → search and selection (PRISMA flow) → included studies (table) →
pooled estimate (forest plot) → heterogeneity and sensitivity → certainty (GRADE table) →
conclusion. Recipe `evidence-synthesis`.

### `diagnostic`: diagnostic accuracy study

Clinical problem → question (PIRD) → design and flow (STARD) → reference standard →
2×2 table → sensitivity, specificity, predictive values (with CI) → ROC curve → risk of bias
(QUADAS-2) → how the test fits the pathway. Recipe `research`.

### `basic-science`: wet-lab, dry-lab or translational paper

Title → biological question and why it matters → model or system → approach (pipeline or
assay schema) → one slide per main figure of the paper, in the paper's order, each titled
with its finding → mechanism summary → limitations (model, sample size, replication) →
what it means for patients, if anything. No clinical question framework: state the hypothesis.
Recipe `basic-science`.

### `lecture`: teaching lecture or grand rounds

Title → learning objectives → hook case or question → concept blocks (principle → clinical
consequence → check question) → recap every 10–12 min → summary that restates the objectives
→ references. Recipe `lecture`.

### `guideline-update`

Title → which guideline and versions → grading method → one slide per major change (old vs
new, class and level, the trial behind it) → what did not change but is misapplied →
implications for our hospital → summary table. Recipe `guideline`.

### `clinical-case` and `mm`

Case: title → presentation (de-identified) → examination and first tests → differential →
key investigations (timeline) → diagnosis → management and course → 2–3 teaching points with
evidence → take-home. Recipe `case`.

M&M: case summary (timeline) → what happened vs what should have happened → contributing
factors (systems) → evidence or guideline → actions agreed. Recipe `case`.

### `thesis-defence` and `grant-pitch`

Defence: the `research` structure with objectives stated at the start and answered one by one
at the end. Grant pitch: problem → gap → aims → approach per aim → feasibility and team →
timeline → expected impact.

## Question frameworks: pick by study design, never by default

The `pico` slide type (Bamboo `pico`) takes any rows. Use the framework that matches the paper:

| Study design | Framework | Rows |
|--------------|-----------|------|
| Randomised or non-randomised intervention study | PICO(T) | Population, Intervention, Comparator, Outcome, (Time) |
| Cohort, case-control, cross-sectional (exposure) | PECO | Population, Exposure, Comparator, Outcome |
| Diagnostic accuracy | PIRD | Population, Index test, Reference standard, Diagnosis |
| Prognosis | PFO | Population, Prognostic factor, Outcome |
| Qualitative study | SPIDER | Sample, Phenomenon of interest, Design, Evaluation, Research type |
| Scoping review | PCC | Population, Concept, Context |
| Basic science, case report, lecture | none | State the hypothesis or the learning objective instead |

In `jc-classic` the framework, if used, sits inside Background; it is not a section of its own.

## Choosing: rules of thumb

- Journal club with no further instruction: `jc-classic`. The purpose "appraise / teach EBM"
  moves it to `jc-appraisal`; under 10 minutes to `jc-report`.
- The main source is a meta-analysis: `evidence-synthesis` content inside the journal-club
  structure the user chose (its Results section holds the forest plot and GRADE table).
- The main source is a basic-science paper: `basic-science`, whatever the talk type, unless
  the user names another structure.
- The source has more main figures than the Results section has slides: merge minor panels,
  or move them to backup slides; never drop the primary outcome figure.
- Two structures fit equally: offer both, with a recommendation (below).

## Asking

At the start of stage 3, before writing slides, send one round with:

1. the structure (2–3 candidates from the catalogue, the recommended one first, with one line
   each on why);
2. the sections of the recommended structure with slide counts and minutes, as a list the user
   can approve or change;
3. which source figures and tables go on slides (from the inventory: `F2 · Figure 2, Kaplan–Meier
   of the primary outcome`), when the source has any.

In Medskill Panda Studio these questions go in a `panda-questions` block, so they appear as a
form. Then plan the slides one section at a time (see `SKILL.md`, "Section by section").
