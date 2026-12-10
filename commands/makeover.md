---
description: Redo an existing PowerPoint - same content and numbers, rebuilt cleaner (in the hospital template, fewer words per slide, readable figures, speaker notes), with a check that no number was lost.
---

# Redo an old deck

When the user runs `/medskill-panda:makeover [deck.pptx] [template]`:

1. **Find the deck:** the file given, otherwise ask. The template is the file given, or a
   clean deck when there is none.
2. **Load the `deck-makeover` skill** and follow it from its base directory: `inventory`,
   then the old → new slide map, and **wait for the user's approval of the map**.
3. Build with `pptx-deck-building`, then run `makeover.py compare` until no number of the
   old deck is missing, and `slop-audit` on the result.
4. **Reply** with the path of the new deck and the change log (slides and words per slide
   before → after, what was split, merged, charted or moved to the notes). The old file is
   never overwritten.
