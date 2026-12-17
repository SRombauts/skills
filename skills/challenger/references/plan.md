# Challenge a plan

Trace each mandatory outcome to a step and an observable acceptance check. Inspect real interfaces, dependencies and existing tests where available.

- Walk the steps in order. Check prerequisites, intermediate states, ownership and compatibility between components.
- Try an interruption at the most consequential boundary. Can the next step safely resume, retry or undo the previous one?
- Identify unneeded work only when a simpler path meets the same constraints. Distinguish a missing step from a step that cannot work.
- For a synthesized plan, check that assumptions from different proposals remain compatible and earlier objections have dispositions.

Example: a schema migration drops a field before older readers retire. Check reader versions and the rollout sequence. If overlap is possible, propose a compatibility window and a mixed-version test.
