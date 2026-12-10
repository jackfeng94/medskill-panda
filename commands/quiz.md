---
description: Write multiple-choice questions (with answers, explanations and source slides) and a handout from a lecture, checked against the slides and exported to Word, Moodle (GIFT) or Aiken.
---

# Quiz and handout from a lecture

When the user runs `/medskill-panda:quiz [lecture file] [number of questions]`:

1. **Ask** only what is missing: the learners, the number and mix of questions, the language,
   and the output (printed test, LMS import, handout).
2. **Load the `teaching-materials` skill** and follow it: write `teaching/questions.json`
   with a source quote for every question, run `check --source` until there are no errors,
   then `export` (and `handout` when asked).
3. **Reply** with the counts by topic and level and the paths of the files. Remind the user
   that exam questions are drafts until the teacher has reviewed them.
