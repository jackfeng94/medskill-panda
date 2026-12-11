# DEMO-STUDY: one study from protocol to talk

A simulated study taken through the plugin end to end, so you can see what each step
writes and how the numbers travel without being typed twice. **All data are simulated
(160 rows, seed 11); there are no real patients.**

The question: after endoscopic sinus surgery for nasal polyps, is structured follow-up care
(scheduled endoscopy, irrigation coaching, steroid adherence review) linked to fewer
recurrences and better symptoms at 12 months than routine care?

| Step | Skill | Input | Output (this folder) |
|---|---|---|---|
| 1. Sample size | `research-protocol` | assumed recurrence 35% vs 15%, 8% loss | `protocol/sample-size.md` (formula, source, 80 per group) |
| 2. Variables, CRF, data entry | `research-protocol` | `skills/research-protocol/assets/example/variables.csv` | `protocol/codebook.json`, `crf.docx`, `data-entry.xlsx` |
| 3. Data check | `data-analysis` | `skills/data-analysis/assets/example/data.csv` | `analysis/profile.md` (no entry errors) |
| 4. Table 1 and comparisons | `data-analysis` | the data and the codebook | `analysis/table1.md`, `table1.docx`, `effect.md`, `values.json` |
| 5. Abstract | `conference-abstract` | `skills/conference-abstract/assets/example/` (a fictional call, abstracts in English and Vietnamese) | checked: limits, headings, every number in `values.json`, the same numbers in both languages |
| 6. Talk | `pptx-deck-building` | `values.json`, `results.json` (via `make_deck.py`) | `deck/vi/out/demo-study.pptx`, `deck/en/out/demo-study.pptx` |

Run everything and every check:

```bash
sh examples/demo-study/check.sh
```

It needs python-docx, python-pptx and openpyxl, and stops at the first finding: an entry
error in the data, an abstract over the limit or with a number that is not in
`values.json`, a deck that misses a part of the conference structure, overflowing text or a
missing speaker note.

What to notice:

- The sample size states its formula, its source and every assumption; the assumptions here
  are marked as illustrative.
- The case report form, the data-entry workbook and the analysis share one codebook, so
  codes and ranges cannot drift apart.
- Table 1 picks mean ± SD or median [IQR] from the data, and the test to match.
- Recurrence was lower with structured care (RR 0.65) but the interval includes 1; the
  abstract and the last slide say so instead of claiming a benefit.
- Every number on the slides is read from `analysis/values.json` by `make_deck.py`.
