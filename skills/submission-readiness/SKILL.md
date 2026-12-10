---
name: submission-readiness
description: Use when a manuscript is about to be submitted to a journal and someone wants to know what still breaks the journal's author guidelines - word limits, abstract structure, keywords, declarations, trial registration, reporting checklist, figures, references, formatting. Checks the draft against the guidelines the user supplies or names, quotes each rule word for word, ties every verdict to evidence in the manuscript, and writes a readiness report (HTML, Markdown, optional PDF) with what to fix first and a revision checklist.
license: MIT
compatibility: The script needs Python 3.8+ and the standard library; reading a PDF manuscript needs PyMuPDF or pypdf; --pdf needs Chrome, Edge or Chromium.
metadata:
  version: "1.0"
  skill-author: Nguyen-Minh-Tan Phung
---

# Submission readiness

Check a manuscript against **one journal's own author guidelines** and say, rule by rule,
what is met, partly met, not met or cannot be verified from the files at hand. The result is
a report the authors can work through before they submit.

The report measures how closely the document follows the guidelines. It never predicts
acceptance, and it never calls a manuscript ready on its own: "every rule checked here is
met" is the strongest thing it can say.

## Rules that do not bend

1. **Only the supplied guidelines.** Every check comes from the guidelines text the user gave
   or the page you fetched and saved. Do not add rules from memory, from another journal or
   from "common practice". General advice can go in your reply, never into the report.
2. **Quote the rule.** `guideline_quote` is copied word for word from the guidelines text;
   the script refuses a quote it cannot find there.
3. **No "met" without evidence.** A rule is met or partly met only with evidence: a quote
   found in the manuscript, or a measured fact from `facts`. Where a fact has a limit
   (`max`, `min`, `present`, `equals`), write it down so the script can test it.
4. **Say what cannot be checked.** Figure resolution without the figure files, a cover
   letter that was not supplied, a checklist kept in another file, the journal's
   submission-system fields: mark these `cannot_verify` with the reason. Never guess.
5. **Local by default.** The unpublished manuscript stays on the computer. Fetching the
   journal's public guidelines page is fine; sending the manuscript anywhere is not.
6. **Do not change the manuscript.** Offer the fixes; apply only those the user accepts,
   as a new draft version.

## Workflow

1. **Inputs.** The manuscript (`.docx`, `.md`, `.tex`, `.txt` or `.pdf`) and the guidelines:
   a file the user attached, or the journal and article type they named. In that case
   fetch the journal's current author guidelines for that article type, save the text to
   `submission/guidelines.txt` and note the URL and date in `checks.json`. Ask only if the
   journal or the article type is unknown.
2. **Measure.** From this skill's directory:

   ```bash
   python3 scripts/submission_check.py facts <manuscript> > submission/facts.json
   ```

   It reports title and abstract length, abstract headings, keywords, main-text words,
   sections, each declaration, figure and table citations against their legends,
   reference count and style, placeholders, and for Word files line numbers, line spacing
   and page numbers. Read it before writing checks; the field names are the `fact` keys.
3. **Write the checks** to `submission/checks.json`, one per rule that applies to this
   article type. Work through the areas in `references/checks.md` and keep only those the
   guidelines actually address. Write `rule`, `finding` and `fix` in the user's language
   (`language`: `vi` or `en`); keep `guideline_quote` in the guidelines' own language.
   `assets/example/checks.json` is a complete worked example against
   `assets/example/guidelines.txt` (a fictional journal).
4. **Validate** until it passes:

   ```bash
   python3 scripts/submission_check.py check submission/checks.json --guidelines submission/guidelines.txt --manuscript <manuscript>
   ```

   S02 (quote not in the guidelines), S03 (met without evidence), S04 (evidence quote not in
   the manuscript), S05 (unknown fact), S06 (unmet rule without a fix), S07 (cannot verify
   without a reason) and S08 (a fact's limit contradicts the status) are errors: correct the
   check, never the guidelines text.
5. **Report:**

   ```bash
   python3 scripts/submission_check.py report submission/checks.json --guidelines submission/guidelines.txt --manuscript <manuscript> --out submission/readiness.html --pdf
   ```

   It writes `readiness.html` (and `readiness.pdf` when a Chromium-family browser is
   installed) and `readiness.md`: the verdict, the counts, the compliance figure, what to fix
   first, a revision checklist grouped as blocking, major and minor, the rules that could not
   be verified, and every check with its evidence.
6. **Reply** with the Markdown summary and the path of the report. Then offer to fix what
   can be fixed in the text (declarations, abstract headings, keywords), each as a new draft.

## Priorities

- `blocker`: the journal would return the manuscript unread (a required section, statement,
  registration number or file is missing; a hard limit is exceeded).
- `major`: an editor or reviewer would ask for it (structure, reporting checklist content,
  figure and table requirements).
- `minor`: formatting and style the production team would fix or ask about.

The verdict follows the priorities: any blocker gives "not ready"; anything else unmet gives
"revise before submitting".

## Related skills

`scientific-writing` drafts and audits the text (`/medskill-panda:audit-manuscript`);
`venue-templates` holds LaTeX templates and venue notes; `citation-management` fixes a
reference style; `peer-review` reviews the science, which this skill does not judge.
