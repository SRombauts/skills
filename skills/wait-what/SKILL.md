---
name: wait-what
description: Use when the user has lost the thread and needs the last answer explained more clearly.
disable-model-invocation: true
---

Pause the task. Re-explain the last answer, addressing any specific confusion
expressed by the user.

- Use the language the user explicitly requests. Otherwise, follow the
  project's preferred language for this audience. Check project instructions,
  then relevant documentation. If unclear, use the conversation's language.
- Consult the relevant project glossary when available. Follow
  `GLOSSARY-MAP.md` to the appropriate `GLOSSARY.md` if present.
  Use established terms consistently. Explain unfamiliar ones briefly.
- Lead with the answer or current conclusion. Restore just enough context
  to explain the question and the reasoning that connects it to the answer.
- Use short, active sentences with one idea each. Cut repetition.
- Distinguish facts, assumptions and recommendations. Preserve exact
  identifiers, numbers, units, conditions, exceptions and uncertainty
  that could change the conclusion or decision. Explicitly correct any errors
  you identify.

Stop after the explanation unless the user asks you to continue.
