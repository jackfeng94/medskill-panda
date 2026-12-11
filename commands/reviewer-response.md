---
description: Answer a journal's decision letter or a thesis committee's comments point by point - the letter cut into numbered comments, a response to each, every claimed change checked against the revised manuscript - and write the response letter as a Word table.
---

# Response to reviewers

When the user runs `/medskill-panda:reviewer-response [decision letter] [manuscript]`:

1. **Find the inputs:** the decision letter, the submitted manuscript and, if it exists, the
   revised one. Ask whether the journal wants a marked copy and line numbers.
2. **Load the `reviewer-response` skill** and follow it: `split` the letter, agree with the
   authors on changed / explained / declined for each point, make the changes in a new version
   of the manuscript, quote each change, run `check --letter --revised --original` until it
   passes, then `export`.
3. **Reply** with the count of comments by reviewer and by action, the points that need the
   authors' decision, and the paths of the response letter and the revised manuscript.
