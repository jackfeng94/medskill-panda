---
description: Check a thesis in Word against the university's formatting regulation - margins, font, line spacing, indents, heading numbering, table and figure captions, page numbers, length, reference order - and list what to change.
---

# Check thesis formatting

When the user runs `/medskill-panda:thesis-check [thesis.docx] [regulation]`:

1. **Find the inputs:** the thesis (`.docx`) and the school's regulation (a file, or text the
   user pastes). Without a regulation, ask for it; do not check against rules from memory.
2. **Load the `thesis-format` skill** and follow it: save the regulation as text, `measure`,
   write `rules.json` with a word-for-word quote for each rule, then `check`.
3. **Reply** with the counts, the changes in the order they are made in Word, the rules to
   check by eye, and the path of `thesis-check/report.html`. Do not change the thesis unless
   the user asks; then work on a copy.
