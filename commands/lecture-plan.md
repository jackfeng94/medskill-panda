---
description: Plan a lecture from its learning objectives - each objective checked for a verb that can be tested, a section per objective with time and slide types to match its level - and map objectives to slides and exam questions in a test blueprint.
---

# Lecture planned from learning objectives

When the user runs `/medskill-panda:lecture-plan [objectives or lecture file]`:

1. **Ask** only what is missing: the learners, the time, the objectives (from the curriculum or
   the course outline), the language, and whether questions are wanted.
2. **Load the `teaching-materials` skill** and follow its section on learning objectives: write
   `teaching/objectives.json`, run `objectives.py check` until every objective has a testable
   verb, then `plan`; hand `plan.md` to `medical-deck` for approval and building. When
   questions exist or are written (`/medskill-panda:quiz`), give each an objective and run
   `blueprint`.
3. **Reply** with the objectives and their levels, the time per objective, any objective left
   without a slide or a question, and the paths of `plan.md` and `blueprint.html`.
