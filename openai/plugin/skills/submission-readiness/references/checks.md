# Writing checks.json

## File

```json
{
  "journal": "Journal name",
  "article_type": "Research article",
  "guidelines": {"source": "https://… or file name", "retrieved": "YYYY-MM-DD"},
  "manuscript": "drafts/v3.docx",
  "language": "vi",
  "checks": [
    {
      "id": "C01",
      "area": "Abstract",
      "rule": "Abstract at most 250 words",
      "guideline_quote": "The abstract must not exceed 250 words",
      "status": "met",
      "priority": "major",
      "evidence": [{"fact": "abstract.words", "max": 250}],
      "finding": "134 words",
      "fix": ""
    }
  ]
}
```

| Field | Rule |
|-------|------|
| `status` | `met`, `partial`, `not_met` or `cannot_verify` |
| `priority` | `blocker`, `major` or `minor` (see SKILL.md) |
| `guideline_quote` | at least 12 characters, copied word for word; spacing, case and curly quotes do not matter |
| `evidence` | required for `met` and `partial`; each item is a quote or a fact |
| `finding` | what was found; required for `cannot_verify` (why) |
| `fix` | required for `partial` and `not_met`: one concrete action |

Evidence items:

- `{"quote": "Corresponding author: Dr …", "where": "para 4"}`: text found word for word in
  the manuscript. `where` is the location from `facts` (para, line or page).
- `{"fact": "keywords.count", "min": 3, "max": 10}`: a value from `facts`. `min` and `max`
  compare numbers, or the length of a list or text; `present` tests that a value exists;
  `equals` compares exactly. A failed limit on a rule marked `met` is an error.

Useful facts: `title.words`, `title.characters`, `abstract.words`, `abstract.headings`,
`keywords.count`, `words.main_text`, `sections.<introduction|methods|results|discussion|conclusions>`,
`declarations.<ethics|consent_participate|consent_publication|competing_interests|funding|author_contributions|data_availability|acknowledgements|abbreviations|ai_use|trial_registration>`,
`figures.cited_without_legend`, `figures.legend_not_cited`, `figures.out_of_order` (same for
`tables`), `references.count`, `references.style`, `placeholders`, and for Word files
`layout.line_spacing`, `layout.line_numbers`, `layout.page_numbers`.

A fact is a measurement, not a verdict. `declarations.funding` finds a funding heading or
statement; whether it says what the journal asks still needs a quote and your reading.

## Areas to work through

Keep an area only when the guidelines say something about it for this article type.

1. **Scope and article type**: the type exists, and its limits (words, figures, tables, references) apply.
2. **Title page**: title length or form, authors and affiliations, corresponding author's contact, ORCID.
3. **Abstract**: word limit, structure and headings, registration number, no citations or abbreviations if asked.
4. **Keywords**: number, source (MeSH), placement.
5. **Length and structure**: main-text words, required headings and their order.
6. **Declarations**: each statement the journal lists, under the heading it asks for.
7. **Ethics and registration**: ethics committee and approval number, consent, trial or review registration.
8. **Reporting guideline**: which one (CONSORT, STROBE, PRISMA, STARD, CARE…) and whether a checklist file is required.
9. **Data and code**: availability statement, repository, sharing policy.
10. **Figures and tables**: citation order, legends, counts, file format and resolution, permission for reused figures.
11. **References**: style, numbering, limit, DOIs, preprints and unpublished work.
12. **Formatting**: spacing, line and page numbers, font, units, abbreviations list.
13. **Additional files**: cover letter, checklist, supplementary material, suggested reviewers.
14. **AI use**: disclosure statement where the journal asks for one.

Things outside the manuscript file (cover letter, figure files, submission-system fields)
are `cannot_verify` unless the user supplied them; check supplied files the same way.
