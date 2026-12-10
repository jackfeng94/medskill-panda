---
name: data-analysis
description: Use when someone has the data of their own clinical study (an Excel, CSV or SPSS file) and needs the analysis for a thesis, a paper or a talk - checking the data for entry errors, the baseline table (Table 1) by group with the right tests, comparisons of outcomes between groups, risk ratios, odds ratios or mean differences with confidence intervals, and a results paragraph. Every number is computed by script and saved to values.json, so the slides and the manuscript use the computed values and nothing is typed by hand.
license: MIT
compatibility: Python 3.8+; openpyxl for .xlsx, python-docx for the Word table, pyreadstat for .sav (optional). The tests run in the standard library (no scipy or SPSS needed).
metadata:
  version: "1.0"
  skill-author: Nguyen-Minh-Tan Phung
---

# Study data analysis

From the data file to Table 1, the main comparison and the results paragraph, with the
numbers kept in one place (`analysis/values.json`) for the slides and the paper.

## Rules that do not bend

1. **Numbers come from the script.** Every number in a table, a sentence or on a slide is
   read from `results.json` or `values.json`. Never compute in your head, never retype.
2. **Check the data first.** Run `profile` before any analysis; values out of range, unknown
   codes and duplicate study codes are fixed in the data (by the user, from the forms), not
   silently dropped. Say how many rows and which variables have missing values.
3. **The analysis follows the protocol.** Use the tests the protocol planned. An analysis
   that was not planned is labelled exploratory. Do not run test after test until one is
   significant; report the effect size and its confidence interval, not only p.
4. **Fit the test to the data.** The script chooses between mean ± SD and median [IQR] from
   the skewness and uses Fisher's exact test when expected counts are small; when the design
   needs more (paired data, adjustment for confounders, survival, repeated measures), say so
   and do it with the user's statistical software or a statistician. Do not force it into
   these tests.
5. **The data stay on the computer.** No patient-level data are uploaded or pasted into a
   web service. The file has study codes, never names or record numbers.

## Workflow

1. **Inputs:** the data file and, best, the codebook from `research-protocol`
   (`codebook.json`: names, labels, types, codes, ranges, roles). Without one, ask for the
   group variable and the outcome; the script guesses the types.
2. **Check the data** (from this skill's directory):

   ```bash
   python3 scripts/analyze.py profile data.xlsx --codebook codebook.json --out analysis/
   ```

   Show `analysis/profile.md`. Exit 1 means something needs cleaning; list it for the user.
3. **Table 1:**

   ```bash
   python3 scripts/analyze.py table1 data.xlsx --codebook codebook.json --by nhom --out analysis/
   ```

   `--vars tuoi,gioi,hen` to choose and order the rows; `--summary mean|median` to override
   the automatic choice; `--lang en` for English. Writes `table1.md`, `table1.docx` (Times
   New Roman, test footnotes, missing data) and fills `results.json` and `values.json`.
4. **Main comparison:**

   ```bash
   python3 scripts/analyze.py effect data.xlsx --codebook codebook.json --outcome tai_phat --exposure nhom --exposed 1 --out analysis/
   ```

   A yes/no outcome gives the risk in each group, RR, OR and the risk difference with 95% CI;
   a numeric outcome gives the mean difference (Welch) with 95% CI and the medians.
5. **Results paragraph:** write it from `values.json` and `effect.md`: the number analysed,
   the baseline balance, the main result as effect size, CI and p, in the user's language
   (decimal comma in Vietnamese). Mark the analyses that were not planned as exploratory.
6. **Charts:** hand `values.json` to `medical-figures` (bars with CI, box plots, forest
   plots); for slides, `pptx-deck-building` chart slides read the same values.

`assets/example/` holds a simulated dataset (`data.csv`, 160 rows, no real patients) with
its `codebook.json`, built from `research-protocol/assets/example/variables.csv`.

## Related skills

`research-protocol` (codebook, case report form, data-entry workbook), `medical-figures`
(charts), `scientific-writing` (the Results and Methods text), `evidence-audit` (checks that
numbers on the slides match `values.json`).
