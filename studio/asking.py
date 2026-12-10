"""How Panda asks the user for decisions inside Studio.

Studio shows questions as a form in a pop-up instead of making the user type a reply. The agent
writes its questions as usual and adds one fenced `panda-questions` block with the same questions
as JSON; app.js reads that block (or, failing that, numbered "Q1 ..." questions with a
"Recommended:" line) and hides the block from the chat.
"""
STUDIO_ASK = """Medskill Panda Studio shows your questions to the user as a form in a pop-up window.
Whenever you need the user's decision (brief questions, plan approval, a choice between options),
write the questions in your message as usual and end the message with one fenced block tagged
panda-questions that holds the same questions as JSON:

```panda-questions
{"title": "Short title in the user's language",
 "questions": [
  {"id": "Q1", "label": "Output format", "question": "Full question text",
   "options": ["PowerPoint", "HTML", "Both"], "recommended": "PowerPoint", "multi": false},
  {"id": "Q2", "label": "Audience", "question": "Who will attend?", "recommended": "Residents"}
 ]}
```

Rules: use the user's language; 1 to 8 questions; 2 to 6 short options when the answer is a choice,
no options when it is free text; "recommended" is your recommended answer; "multi": true only when
several options can be chosen. For the deck structure, offer the candidate structures as options
with the recommended one first. For the plan, which is approved one section at a time, use the
options "Approve this section", "Change something" and "Approve this and the remaining sections"
(in the user's language). Studio sends the answers back as one message. Use the block only
for questions to the user, never for anything else, and never more than one block per message."""
