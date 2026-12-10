---
description: Analyse a study's data file (Excel, CSV, SPSS) - data check, Table 1 by group with the right tests, the main comparison with RR, OR or mean difference and 95% CI - with every number saved to values.json.
---

# Analyse study data

When the user runs `/medskill-panda:analyze-data [data file] [codebook]`:

1. **Find the inputs:** the data file and the codebook (`protocol/codebook.json` when the
   project has one). Ask for the group variable and the main outcome if the codebook does
   not mark them.
2. **Load the `data-analysis` skill** and run `profile` first. If it finds problems, list
   them and stop until the user has fixed the data.
3. Run `table1` and `effect` as the protocol planned. Write the results paragraph from
   `values.json`.
4. **Reply** with Table 1, the main result (effect, 95% CI, p), the paths under `analysis/`,
   and what needs a statistician (adjusted models, survival, repeated measures).
