---
description: Check a manuscript against a journal's author guidelines before submission and write a readiness report (what is met, what to fix first, a revision checklist), every verdict tied to a quoted rule and to evidence in the manuscript.
---

# Check a manuscript before submission

When the user runs `/medskill-panda:submission-check [manuscript] [guidelines file, URL or journal name]`:

1. **Find the inputs.** The manuscript is the file given, otherwise the newest file in
   `drafts/` of the writing project. The guidelines are the file or URL given; if only a
   journal is named, ask for the article type when it is not obvious, then fetch that
   journal's current author guidelines. Ask only for what is missing.
2. **Load the `submission-readiness` skill** and follow its workflow from its base
   directory, writing into `submission/` next to the manuscript: save the guidelines text
   (`guidelines.txt`), run `facts`, write `checks.json`, run `check` until it passes, then
   `report --pdf`.
3. **Reply** with the verdict, the counts and the five things to fix first, and give the
   path of `submission/readiness.html` (and `.pdf`). Say which rules could not be verified
   and what file would let them be checked.
4. Do not change the manuscript. Offer to make the fixes that are text edits, and apply only
   what the user accepts, as a new draft version. Never call the manuscript accepted or
   certain to pass the journal's checks.
