# Repository guidelines

- Put each skill in `.claude/skills/<skill-name>/SKILL.md`.
- Explain what each skill does and when to use it. Document any prerequisites.
- Use generic examples so skills can be reused across projects. Keep commits focused and self-contained.

## Delegate research and keep evidence

For substantial research or source-heavy reviews, delegate a focused question to a subagent with its own context when available and permitted. Use multiple subagents only for independent questions with distinct scopes. Keep short lookups and tightly coupled reasoning in the main thread.

Give each researcher a scope, a budget, and a separate text or Markdown file in a task-specific working directory. Record key findings, direct source links, limitations, and open questions as the work progresses. Keep working notes outside version control unless they are a requested deliverable. Return the note path and the evidence behind decisive claims, keeping each result together with its conditions and caveats. Skip a separate narrative recap. If files or delegation are unavailable, use the same structure in the conversation.

The lead agent owns the synthesis. Merge duplicates, check decisive claims against primary sources, and follow up on gaps that could change the answer.
