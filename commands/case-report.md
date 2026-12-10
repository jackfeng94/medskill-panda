---
description: Turn a de-identified case summary into a clinical case presentation - history, examination, results by day, imaging, timeline, differential, management, discussion, learning points - as an editable PPTX.
---

# Clinical case presentation

When the user runs `/medskill-panda:case-report [case summary file]`:

1. **Collect** the case summary and pictures, then ask only what is missing: audience and
   time, the teaching point, consent status, language, template.
2. **Load the `case-presentation` skill** and follow it: remove any identifier from what the
   user gave (and say so), run `image-deidentify` on the pictures, write `case/case.json`,
   `check` until it passes, then `build` and the PPTX checks.
3. **Reply** with the path of the deck, the slide list, and what was de-identified or is
   still missing (a reference for the discussion, a result the record did not give).
