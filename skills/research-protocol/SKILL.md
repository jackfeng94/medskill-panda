---
name: research-protocol
description: Use when someone is writing a research protocol - a master's, residency (BSNT, CKI, CKII) or PhD thesis proposal (đề cương luận văn), an institutional research project (đề tài cấp cơ sở), or a submission to an ethics committee - or needs one part of it - the sample size with its formula and source, the variable table, the case report form, the data-entry spreadsheet, dummy result tables, or the consent form. Calculates sample size for the common designs (one proportion or mean, two groups, correlation, diagnostic accuracy, survival) with every assumption cited, and turns one variable list into a codebook, a Word case report form and an Excel data-entry workbook with drop-down lists and range checks.
license: MIT
compatibility: Python 3.8+ (standard library) for sample_size.py; variables.py build needs python-docx and openpyxl.
metadata:
  version: "1.0"
  skill-author: Nguyen-Minh-Tan Phung
---

# Research protocol

A protocol is a promise made before the data exist: who will be studied, how many, what will
be measured, and how it will be analysed. This skill writes that promise so that the ethics
committee, the thesis board and later the paper can check it.

## Rules that do not bend

1. **The school's form wins.** If the user has the university's or the ethics committee's
   template or regulation, follow its headings, order and wording. `references/protocol-outline.md`
   is the fallback when nothing is given.
2. **Every assumed value has a source.** The proportion, SD, effect size or prevalence used
   for the sample size comes from a cited study (with the reference), a pilot, or a clinical
   judgement the user states. Never pick a value to reach a convenient number; if the number
   is too large for the site, say so and show what changes it (precision, power, design).
3. **Objectives, variables, analysis and result tables match one to one.** Each objective
   has its variables, its statistical test and its dummy table.
4. **The analysis is planned now.** Name the tests per objective before data collection.
5. **No patient identifiers on forms.** The case report form carries a study code; the key
   that links codes to patients is kept separately by the investigator.
6. **Do not invent references.** Use `evidence-research` or `literature-review` for the
   background, and `citation-management` for the list.

## Workflow

1. **Ask** for what is missing: the question, the design (or help choose it), the site and
   period, the population, the main outcome, the school or committee form, and the language.
2. **Objectives:** 1–3, each with a verb that fits the design (see the outline).
3. **Sample size** (from this skill's directory). Examples:

   ```bash
   python3 scripts/sample_size.py proportion --p 0.30 --d 0.05 --dropout 0.1 --source "Tỷ lệ 30% theo Nguyen et al. 2021"
   python3 scripts/sample_size.py two-proportions --p1 0.40 --p2 0.25 --power 0.8 --source "Smith 2019 (40%) and pilot (25%)"
   python3 scripts/sample_size.py two-means --sd 10 --diff 5
   python3 scripts/sample_size.py diagnostic --se 0.85 --sp 0.90 --prev 0.20 --d 0.07
   python3 scripts/sample_size.py survival --hr 0.70 --p-event 0.40
   ```

   Each prints a paragraph for the protocol: the result, the formula, the inputs, the
   adjustment (`--deff`, `--dropout`, `--population`) and the formula's source. Add `--md`
   to save it, `--lang en` for English. A missing `--source` is printed as a warning in the
   text: fix it before the protocol leaves your hands.
4. **Variables:** write `protocol/variables.csv` (one row per variable: name, label, type,
   unit, codes, range, required, section, role; see the script's help and
   `assets/example/variables.csv`). Then:

   ```bash
   python3 scripts/variables.py check protocol/variables.csv
   python3 scripts/variables.py build protocol/variables.csv --out protocol/
   ```

   It writes `codebook.json` (read by `data-analysis`), `crf.docx` (the paper form) and
   `data-entry.xlsx` (drop-down lists for codes, range checks, a codebook sheet).
5. **Write the protocol** (`protocol/protocol.docx` through the `docx` skill, or Markdown):
   the sections of the outline, the sample-size paragraph, the variable table, a dummy table
   per objective, the analysis plan, the bias section, ethics, and the consent form and
   information sheet in plain language. Mark what the user must fill in with
   `[CẦN BỔ SUNG: …]` / `[MISSING: …]`.
6. **Check** the draft against the reporting guideline that matches the design (STROBE,
   CONSORT/SPIRIT, STARD…) and list what is still missing.

## Related skills

`data-analysis` analyses the data collected with this codebook; `literature-review` and
`evidence-research` build the background; `citation-management` formats the references;
`research-grants` for funded proposals; `thesis-format` checks the finished thesis against
the school's formatting rules; `hypothesis-generation` sharpens the question.
