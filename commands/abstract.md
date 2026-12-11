---
description: Check a conference abstract against the call for abstracts - word or character limit counted the call's way, title, required headings, no references, abbreviations, keywords - with every number checked against the study's values.json and the Vietnamese and English versions compared.
---

# Conference abstract

When the user runs `/medskill-panda:abstract [abstract file] [call for abstracts]`:

1. **Find the inputs:** the abstract (or the results to write it from), the call for abstracts
   (a saved page, PDF or pasted text) and, when the study was analysed with `data-analysis`,
   its `values.json`. Without the call, ask for it; do not use limits from memory.
2. **Load the `conference-abstract` skill** and follow it: write `rules.json` with a quote from
   the call for each limit, draft or edit `abstract.md`, run `check --call --values` until it
   passes, and `compare` the two language versions when both exist.
3. **Reply** with the counts against each limit, what was cut or changed and why, and the
   paths of the files. Offer the poster or the short talk as the next step.
