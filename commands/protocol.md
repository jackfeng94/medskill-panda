---
description: Draft a research protocol (thesis proposal, institutional project, ethics submission) - objectives, design, sample size with its formula and sources, variables, case report form, data-entry workbook, analysis plan, consent form.
---

# Research protocol

When the user runs `/medskill-panda:protocol [question or draft]`:

1. **Ask** for what is missing: the research question, design, site and period, population,
   main outcome, the school's or ethics committee's template, and the language.
2. **Load the `research-protocol` skill** and follow it: objectives, `sample_size.py` with
   every assumed value and its source, `variables.csv` → `variables.py build` (codebook,
   case report form, data-entry workbook), then the protocol document with dummy tables.
3. **Reply** with the sample size paragraph, the files written under `protocol/`, and every
   `[CẦN BỔ SUNG]` / `[MISSING]` the user must fill in. Never choose an assumed value to reach
   a convenient sample size.
