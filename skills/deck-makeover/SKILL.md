---
name: deck-makeover
description: Use when someone has an existing PowerPoint (an old lecture, a crowded hospital meeting deck, slides from a colleague) and wants it redone - cleaner, in the hospital or university template, fewer words per slide, readable figures, speaker notes - without losing or changing its content. Takes stock of every slide (text, tables, charts, pictures, notes, numbers), maps old slides to new ones for approval, rebuilds an editable PPTX through pptx-deck-building, and proves that every number of the old deck is still there.
license: MIT
compatibility: Python 3.8+ with python-pptx and Pillow; the rebuild uses pptx-deck-building's scripts.
metadata:
  version: "1.0"
  skill-author: Nguyen-Minh-Tan Phung
---

# Deck makeover

Rebuild an existing deck so it reads well, while keeping what it says. The owner already
stands behind the content; the job is form, not new claims.

## Rules that do not bend

1. **Same content, same numbers.** Do not add facts, results or references the old deck does
   not have. A number may move (to a chart, a table or the notes) but not change. `compare`
   checks it; a number dropped on purpose needs a reason in `makeover/allow.json`.
2. **The map is approved first.** Show the old → new slide map and wait for the user's
   approval before building, as with any plan in this plugin.
3. **Text moves to the notes, it is not thrown away.** When a slide is cut down, the words
   that leave the slide go into its speaker notes.
4. **Pictures keep their shape.** A stretched picture is placed at its real aspect ratio;
   a picture too small to read is flagged, not upscaled silently.
5. **Patient images are checked.** Before reusing pictures from an old clinical deck, run
   `image-deidentify` on `makeover/old/media/`.

## Workflow

1. **Inventory.** From this skill's directory:

   ```bash
   python3 scripts/makeover.py inventory old.pptx --out makeover/old
   ```

   `inventory.json` lists, per slide: title, paragraphs with their outline level, tables,
   charts with their data, pictures (saved in `media/`, with `stretched`), notes, word count,
   smallest font size and the numbers on the slide; `problems` lists crowded slides, text
   under 18 pt, stretched pictures, missing notes and too many colours.
2. **Ask only what is missing:** the template (the hospital's `.pptx`/`.potx`, or a clean
   deck), the language, the time slot (it decides how far to split), and whether the audience
   changes (a lecture for students rebuilt for a conference keeps the content but changes the
   order). Use `template-matching` when a template is given.
3. **Map old to new** in `makeover/map.md`, one line per old slide:
   `old 4 → new 5, 6 · split: two messages · table kept as table`. Actions: `keep`, `split`,
   `merge`, `to chart` (a table of numbers that shows a trend), `to diagram` (a list of steps),
   `to notes` (detail that does not need to be seen), `drop` (with the reason). Give each new
   slide an assertion title: the sentence the slide proves, not a topic. Show the map and the
   inventory's problems; wait for approval.
4. **Write `build/deck.json`** in the format of `pptx-deck-building/spec.md`: numbers copied
   from `inventory.json`, chart data from the old charts, pictures from `makeover/old/media/`,
   every slide with notes (the old notes plus the text that left the slide).
5. **Build and check:**

   ```bash
   python3 ../pptx-deck-building/scripts/check_spec.py build/deck.json
   python3 ../pptx-deck-building/scripts/pptx_from_spec.py build/deck.json out/deck.pptx
   python3 ../pptx-deck-building/scripts/check_pptx.py out/deck.pptx
   python3 scripts/makeover.py compare old.pptx out/deck.pptx --allow makeover/allow.json
   ```

   `compare` exits 1 while a number of the old deck is missing from the new one. Put it back,
   or list it in `allow.json` as `{"dropped": [{"number": "12.5", "why": "same as slide 4"}]}`
   when the user agreed to drop it. Then run `slop-audit` on the result.
6. **Deliver** `out/deck.pptx` with a short change log: slides before → after, words per
   slide before → after, what was split, merged, turned into a chart or moved to the notes,
   and any number dropped with its reason.

## Related skills

`pptx-deck-building` builds and checks the PPTX; `template-matching` reads the hospital
template; `medical-figures` redraws a chart or a diagram that was pasted as a blurry picture;
`image-deidentify` checks patient pictures; `slop-audit` reviews the finished deck.
