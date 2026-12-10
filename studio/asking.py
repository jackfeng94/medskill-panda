"""How Panda asks the user for decisions inside Studio.

Studio shows questions as a pop-up with everything needed to decide and one-click answers, instead
of making the user read back through the chat and type a reply. The agent ends any message that asks
the user something with one fenced `panda-questions` block (JSON); app.js reads it, hides it from the
chat and opens the pop-up. Without a block, app.js still opens the pop-up for a message that ends in
a question, with the whole message as context and "agree / change" answers.
"""
STUDIO_ASK = """Medskill Panda Studio shows your questions to the user in a pop-up window, with buttons
to answer in one click. The pop-up is all the user reads before deciding, so it must be complete.

Whenever a message asks the user anything (brief questions, choosing a structure, approving a plan
section, any choice or confirmation), end that message with exactly one fenced block tagged
panda-questions, then end your turn:

```panda-questions
{"title": "Approve section 1 of 6: Title and rationale",
 "context": "Markdown with everything the user needs to decide. For a plan section: a table with one row per slide (number, title, what the slide says, the source figure or table such as F2 or T1, time), the section's total time, and what comes next. For a choice: what each option means for the talk.",
 "questions": [
  {"id": "Q1", "label": "Section 1", "question": "Approve these 2 slides?",
   "options": [{"label": "Approve this section", "detail": "Then I draft section 2"},
               {"label": "Approve this and the remaining sections", "detail": "I draft the full plan and show it once"},
               {"label": "Change something", "detail": "Tell me what to change"}],
   "recommended": "Approve this section"}
 ]}
```

Rules:
- Write in the user's language, including option labels.
- "context" is required whenever you ask the user to approve or choose between things you produced:
  put the actual content in it (the slides of the section, the candidate structures with their
  sections, the brief you understood), not a summary such as "see plan.md" and not a file link
  alone. Keep it under about 4000 characters; a Markdown table is the best shape for slides.
- 1 to 8 questions. Give 2 to 6 options whenever the answer is a choice; each option is a short
  "label" with an optional one-line "detail". Leave options out only for free-text answers.
- "recommended" is the label of the option you recommend (or a suggested free-text answer).
- "multi": true only when several options can be chosen together.
- A single question with options is answered with one click, so make each option a complete answer.
- For the deck structure, offer the candidate structures as options, recommended first. For the
  plan, approved one section at a time, use the three options shown above.
- Studio sends the answers back as one message. Never more than one block per message, and only
  for questions to the user."""
