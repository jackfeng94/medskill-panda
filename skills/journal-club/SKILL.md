---
name: journal-club
description: Use when someone presents a paper at a journal club (đọc báo, sinh hoạt journal club) or needs to appraise one - from the PDF of a trial, cohort, case-control, cross-sectional, diagnostic-accuracy study, systematic review or qualitative study. Picks the appraisal checklist that fits the design (RoB 2, ROBINS-I, QUADAS-2, AMSTAR 2 and CASP domains), ties every answer to words in the paper, rates the certainty, and writes an appraisal worksheet plus an editable PowerPoint in the classic journal-club order with speaker notes.
license: MIT
compatibility: Python 3.8+ (standard library); reading a PDF needs pypdf or PyMuPDF; building the PPTX needs python-pptx (pptx-deck-building).
metadata:
  version: "1.0"
  skill-author: Nguyen-Minh-Tan Phung
---

# Journal club: appraise one paper and present it

A journal club is two jobs: understand what the paper did and found, then judge how far to
believe it and whether it changes practice. This skill keeps the two apart: the paper's own
words for the first, a checklist answered with evidence for the second.

## Rules that do not bend

1. **The paper's words, not memory.** Every "yes" in the checklist and every result quotes
   the paper (`quote`), and the script refuses a quote it cannot find in the file. A number
   on a slide is in its quote. What the paper does not say is "no" or "unclear" with a
   comment, never a guess.
2. **The checklist fits the design.** Choose it from what the authors actually did, not from
   what they call it (a "prospective study" without a control group is not a cohort
   comparison). `references/choose-checklist.md` lists the designs and tools.
3. **The authors' view and ours stay apart.** The discussion slide says what the authors
   concluded; strengths, limitations, certainty and critique are the presenter's appraisal.
4. **Certainty is argued.** Randomised trials start high and observational studies low
   (GRADE); moving down or up needs a reason the group can discuss.
5. **Only the full text.** Appraise from the full paper (and its supplement when the
   methods are there). From an abstract alone, say so on the title slide and in the notes.

## Workflow

1. **Get the paper** (PDF, Word or text) and ask only what is missing: audience, time
   (15–45 minutes), language, template, and why this paper was chosen.
2. **Start the worksheet** (from this skill's directory):

   ```bash
   python3 scripts/appraise.py checklist --design rct --lang vi --out jc/appraisal.json
   ```

   Designs: `rct`, `cohort`, `case-control`, `cross-sectional`, `diagnostic`,
   `systematic-review`, `qualitative`.
3. **Fill it from the paper:** citation, why, background, the question (PICO or the framework
   that fits), the design (population, allocation, arms with n, primary endpoint), the main
   results with quotes, each checklist answer with its quote and where it is, certainty with
   reasons, strengths, limitations, the authors' discussion, the bottom line in one sentence,
   the presenter's critique and applicability. `assets/example/appraisal.json` is a complete
   example for the fictional trial in `assets/example/paper.md`.
4. **Check** until it passes:

   ```bash
   python3 scripts/appraise.py check jc/appraisal.json --paper paper.pdf
   ```

5. **Worksheet** to hand out or keep:

   ```bash
   python3 scripts/appraise.py report jc/appraisal.json --paper paper.pdf --out jc/appraisal.md
   ```

   Writes `appraisal.md` and `appraisal.html` (question, answer, the paper's words, comment).
6. **Slides:**

   ```bash
   python3 scripts/appraise.py deck jc/appraisal.json --out jc/build/deck.json [--template ../template.pptx]
   python3 ../pptx-deck-building/scripts/check_spec.py jc/build/deck.json --recipe jc-classic
   python3 ../pptx-deck-building/scripts/pptx_from_spec.py jc/build/deck.json jc/out/journal-club.pptx
   python3 ../pptx-deck-building/scripts/check_pptx.py jc/out/journal-club.pptx
   python3 ../slop-audit/scripts/lint_slop.py jc/out/journal-club.pptx --lang vi
   ```

   For a figure from the paper (Kaplan–Meier, forest plot), hand off to `medical-figures`
   and add a `figure-text` slide with the credit; for a deck in HTML or with a custom plan,
   hand the worksheet to `medical-deck` as the evidence.

## Related skills

`medical-deck` (a full talk with plan approval), `evidence-research` (other trials and
guidelines for the discussion), `scientific-critical-thinking` (biases and GRADE in depth),
`medical-figures` (figures from the PDF), `evidence-audit` (numbers on slides against sources).
