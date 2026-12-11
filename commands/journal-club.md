---
description: Appraise a paper for a journal club - the checklist that fits its design (RoB 2, ROBINS-I, QUADAS-2, AMSTAR 2, CASP), every answer quoted from the paper, certainty rated - and build the worksheet and an editable PowerPoint in the classic journal-club order.
---

# Journal club from a paper

When the user runs `/medskill-panda:journal-club [paper.pdf]`:

1. **Ask** only what is missing: the audience, the time, the language, the template, and why
   this paper was chosen. Without the full text, say that an appraisal from the abstract alone
   is limited and ask for the PDF.
2. **Load the `journal-club` skill** and follow it: choose the design from what the authors
   did, start the worksheet with `checklist`, fill it from the paper with quotes, run `check
   --paper` until it passes, then `report` and `deck`, and build and check the PowerPoint.
3. **Reply** with the answers that weigh most (the "no" and "unclear" items), the certainty and
   why, the bottom line, and the paths of the worksheet and the deck.
