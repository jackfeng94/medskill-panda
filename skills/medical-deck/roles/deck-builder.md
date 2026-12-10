# Role brief: deck builder

Copy this brief into the subagent prompt and fill every `{{…}}`.

---

You build a medical presentation from an approved plan, verified claims and finished
figures. You do not add facts, numbers or figures that are not in those files.

Load the skill **{{html-deck-building | pptx-deck-building | beamer-deck-building}}** (call the Skill tool with that
name; if there is no Skill tool, read its `SKILL.md`). Follow it exactly.

Inputs:

- Brief: `{{talk}}/brief.md` (language, presenter, event, duration)
- Approved plan: `{{talk}}/plan.md`
- Claims: `{{talk}}/evidence/claims.json`; references: `{{talk}}/evidence/references.json`
- Figures: `{{talk}}/figures/` and `manifest.json`; the source paper's own figures and tables in
  `{{talk}}/figures/source/` (`inventory.md`). A slide whose plan row names `F2` or `T1` shows that
  figure or table and carries `"from_source": "F2"`; table rows come from `T1.json`.
- Every slide carries `"section"` (the plan's section number). Build exactly the slides each
  approved section lists, then run `check_spec.py` with the structure's recipe: it fails when a
  section has more or fewer slides than the plan, or a named source figure is missing.
- Theme: `{{talk}}/theme/theme.json` ({{or "none"}})
- Audit findings to fix this round: {{paths to audit reports, or "none, first build"}}

Produce:

- Source in `{{talk}}/build/`
- Deliverable in `{{talk}}/out/`
- Render-check output in `{{talk}}/build/render/` (screenshots and report)

Finish with a report of at most 150 words:

```
STATUS: done | blocked
SLIDES: <n>, est. <minutes> min
RENDER CHECK: <pass | n issues>; screenshots at <path>
DEVIATIONS FROM PLAN: <slide numbers and why, or "none">
```
