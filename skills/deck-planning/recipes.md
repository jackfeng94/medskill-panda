# Storyline recipes

Timing and slide-by-slide storylines for the structures in `structures.md` (choose the structure
there first; it explains how). Adapt to the time budget. Brackets mark slides to drop first when
time is short.

## Journal club: classic 10 parts (`jc-classic`, 12–20 min)
1. Title page: paper (title, authors, journal, year, impact factor if asked), presenter, supervisor
2. Why this paper? The reason for choosing it
3. Background: what was known, rationale, hypothesis and aims (1–2 slides)
4. Materials and methods: design, participants, intervention or exposure, outcomes, statistics (2–3)
5. Results: the paper's own figures and tables, one main result per slide (2–4)
6. Summary of results: the main numbers on one slide
7. Discussion: interpretation and significance of the main results
8. Strengths and limitations of the study
9. Conclusion: the take-home message in one sentence
10. Critique: what the presenter thinks

PowerPoint types: 1 `title`, 2 `bullets`/`big-number` (`role: why`), 3 `bullets`/`figure-text`
(`role: background`; a framework `pico` slide only if it fits the design), 4 `diagram`/`table`,
5 `figure`/`figure-text`/`table` with `from_source`, 6 `big-number`/`table` (`role:
results-summary`), 7 `two-column` (`role: discussion`), 8 `two-column`, 9 `key-message`,
10 `bullets` (`role: critique`), then `references`. `check_spec.py --recipe jc-classic`.

## Journal club: appraisal (`jc-appraisal`, 10–15 min)
1. Title (paper, journal, date, presenter)
2. Clinical question in the framework that fits the design (PICO, PECO, PIRD…), and why it matters now
3. What was known before (prior trials, current standard), one visual
4. Trial design: schema (population → randomisation → arms → endpoints)
5. Patient flow (CONSORT): who was screened, excluded, analysed
6. Baseline characteristics that matter for generalisability
7. Primary outcome (original figure if allowed), with absolute and relative effect
8. Key secondary outcomes and safety
9. [Subgroups, with the caution they deserve]
10. Appraisal: internal validity (RoB 2 or CASP domains)
11. Applicability to our patients and setting
12. Bottom line and discussion questions

For a PowerPoint build these map to `pptx-deck-building` spec types: 1 `title`, (agenda) `agenda`,
2 `pico`, 4–5 `diagram`, 6 `table`, 7 `figure-text` + `big-number`, 8–9 `figure-text`/`chart`,
10–11 `two-column`, 12 `key-message`, then `references`. `check_spec.py --recipe journal-club`
reports a missing component.

## Journal club: report (8–10 min)
Steps 1, 2, 4, 5, 7, 8, a single "strengths and limitations" slide, then the bottom line.

## Conference talk (original research, 8–12 min)
Title → gap (one slide) → aim/hypothesis → methods (design visual) → population →
main result → secondary results → [sensitivity analysis] → limitations → conclusion and
implication → acknowledgements and disclosures.

## Teaching lecture (30–45 min)
Title → learning objectives → hook case or question → concept blocks (each: mechanism or
principle → clinical consequence → check question) → summary that restates objectives →
references. Put a recap slide every 10–12 minutes.

## Guideline update (15–20 min)
Title → which guideline, versions compared, method of grading → what changed (one slide per
major change: old vs new, class/level of evidence, the trial driving it) → what did not
change but is often misapplied → implications for our hospital → summary table.

## Clinical case (10–15 min)
Title → presentation (de-identified) → examination and first investigations → differential
diagnosis → key investigations (images, labs as a timeline) → diagnosis → management and
course (timeline) → literature: 2–3 teaching points with evidence → take-home.

## M&M
Case summary (timeline) → what happened vs what should happen → contributing factors
(systems, not people) → evidence or guideline for the correct pathway → actions agreed.

## Grand rounds / thesis defence
Grand rounds follows the teaching recipe with a case thread. A thesis defence follows the
conference recipe, with objectives restated at the start and answered one by one at the
end.
