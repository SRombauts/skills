# English prose

Examples are not bans.

- Cut empty phrases: "it's worth noting", "in today's fast-paced world", "here's the thing",
  "let that sink in", "whether you're a beginner or an expert" and generic calls to action.
- Prefer plain verbs and concrete mechanisms. Watch "delve", "leverage", "seamless", "pivotal",
  "robust", "landscape", "unlock", "plays a key role", "serves as" and "stands as".
  Keep literal or technical uses. Prefer "is", "has" and "uses" when they say the same thing.
- Remove trailing "-ing" clauses that merely praise or restate a fact. Keep actual consequences.
- Check empty "not just X but Y" contrasts and fake ranges. Keep both sides when informative.
- Match British or American spelling, quotation style and destination formatting. Avoid
  decorative dashes, Title Case on every heading and repeated bold-label lists.

## Examples

- "It is worth noting that requests may fail." -> "Requests may fail."
- "The cache avoids repeated queries. It is not just a cache; it is a game-changer."
  -> "The cache avoids repeated queries." (No invented performance measurement.)
- "The service uses TLS, underscoring its commitment to security."
  -> "The service uses TLS."
- "From speed to security, the tool has a range of benefits."
  -> Audit: flag missing evidence. Never invent capabilities.
- "The controller periodically reconciles the desired state. Failed requests are
  automatically retried." -> Unchanged: meaningful adverbs and passive voice.
- "Retry on HTTP 503, not on HTTP 400." -> Unchanged: real contrast and constraint.
- MR: "This exciting enhancement introduces a robust retry mechanism that should
  improve reliability. Integration tests have not yet been run."
  -> "This change adds retries, which should improve reliability. Integration tests
  have not yet been run."
