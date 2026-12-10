---
name: case-presentation
description: Use when someone wants slides for a clinical case - a case report at a department meeting (sinh hoạt khoa học, báo cáo ca bệnh), morning report, grand rounds or an interesting-case session - from a summary of the medical record. Turns the de-identified case into a structured case.json (presentation, examination, results by day, imaging, timeline, differential, diagnosis, management, discussion, learning points), checks it for identifiers and calendar dates, and writes an editable PPTX with a results table, an editable timeline and speaker notes on every slide.
license: MIT
compatibility: Python 3.8+ (standard library); building the PPTX needs python-pptx (pptx-deck-building); image checks use image-deidentify.
metadata:
  version: "1.0"
  skill-author: Nguyen-Minh-Tan Phung
---

# Clinical case presentation

A case talk follows the order the team met the patient: what brought them in, what was
found, what was considered, what was done, what happened, and what to learn. This skill
keeps that order and keeps the patient unidentifiable.

## Rules that do not bend

1. **De-identified before anything else.** No name, initials, record or admission number,
   address, phone, exact date of birth or calendar dates. Ages over 89 are "≥ 90". Dates
   become relative days: N1 (day of admission), "3 months before admission", "D+30". If the
   user pastes identifiers, replace them in `case.json` and say so; never repeat them.
2. **Every picture is checked** with `image-deidentify` before it goes into `case.json`
   (`"deidentified": true` only after that). A face or a distinctive lesion needs consent or
   a crop.
3. **Consent is stated.** `consent` is `obtained` (written consent for presentation),
   `waived` (by the hospital's ethics committee or rule) or `not-identifiable` (nothing in
   the talk can identify the patient). Ask if unknown; the department decides, not you.
4. **Only what is in the record.** Results, doses and the course come from what the user
   gave. Background facts in the discussion come from sources the user supplied or that
   `evidence-research` found, each with a reference. Never invent a value to fill the table.

## Workflow

1. **Collect** the case summary (pasted text, a de-identified discharge summary, results
   tables, pictures) and ask only what is missing: the audience and time, the teaching point
   (why this case?), the language and the template.
2. **Write `case/case.json`.** `assets/example/case.json` is a complete example (a fictional
   fungal ball of the maxillary sinus). Fields: `title` (the case in one line: the clue and
   the answer), `patient` (`age`, `sex`), `chief_complaint`, `history`, `past_history`,
   `exam`, `labs` (`days` and `rows` of `test`, `unit`, `values` per day, `ref`), `imaging`
   (`image`, `alt`, `title`, `findings`, `credit`, `deidentified`), `timeline` (`day`,
   `event`, `key`), `differential`, `diagnosis`, `treatment`, `outcome`, `discussion`,
   `learning_points`, `references`, `consent`, and optional `notes` per part. For a case
   with an unknown diagnosis (a quiz case), put the differential before the answer and say
   so in the notes.
3. **Check** (from this skill's directory) until it passes:

   ```bash
   python3 scripts/case_deck.py check case/case.json
   ```

4. **Build:**

   ```bash
   python3 scripts/case_deck.py build case/case.json --out case/build/deck.json
   python3 ../pptx-deck-building/scripts/check_spec.py case/build/deck.json --recipe case
   python3 ../pptx-deck-building/scripts/pptx_from_spec.py case/build/deck.json case/out/case.pptx
   python3 ../pptx-deck-building/scripts/check_pptx.py case/out/case.pptx
   ```

   Image paths in `case.json` are relative to `case/build/`. With a hospital template, pass
   `--template ../theme/template.pptx` (see `template-matching`). Adjust `deck.json` by hand
   when a slide needs it (a second picture, a chart of a result over time), then build again.
5. **Review** with `slop-audit` and `evidence-audit` (numbers on the slides against the
   record and the sources), and deliver the PPTX with a note of what was de-identified.

## Related skills

`image-deidentify` (pictures), `evidence-research` (the discussion), `medical-figures` (a
chart of a value over time, a diagnostic algorithm), `clinical-reports` (a written case
report for a journal, CARE checklist), `pptx-deck-building` (the builder).
