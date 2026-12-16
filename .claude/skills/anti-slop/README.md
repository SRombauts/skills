# Anti-slop

Compact English/French writing guidance for coding agents, including mid-tier models such as
GLM and Qwen. Supports drafting, minimal rewriting and read-only audits of professional prose.

## Design

- Keep shared preservation rules, detection priorities and workflow in SKILL.md. Load exactly
  the matching language reference for single-language prose, both only for mixed-language prose.
- Distinguish strong empty rhetoric and accidental generation artifacts from ordinary stylistic
  choices. Judge weak signals by function and repetition rather than absolute bans.
- Preserve facts, technical meaning, uncertainty, register and deliberate structure. Do not
  invent evidence or personality. Use small before/after and unchanged examples in each language.
- Load the skill and matching reference before drafting, apply the rules during generation,
  verify once, and deliver final prose. No mandatory scripts, scoring, subagents or rewrite loops.

## Runtime budget

Measured characters and estimated tokens (four characters per token, not actual GLM/Qwen
tokenization). Excludes tool-call overhead, user input and output.

| Runtime files | Characters | Estimated tokens |
| --- | ---: | ---: |
| SKILL.md | 3541 | 885 |
| references/english.md | 1829 | 457 |
| references/french.md | 4086 | 1022 |
| English invocation | 5370 | 1343 |
| French invocation | 7627 | 1907 |
| Mixed-language invocation | 9456 | 2364 |

Only prose in both languages needs both references. The README is never a runtime input.

Source files are intentionally ASCII. French examples intentionally omit
accents; output uses correct French spelling and typography where the destination permits.

## Usage

Expose the entire anti-slop folder through the target agent's skill discovery mechanism.
No prerequisites beyond SKILL.md support and the ability to read the bundled references.

- Draft a concise PR description in English from these changes.
- Rewrite this French email to remove AI writing patterns without changing the meaning.
- Audit this README for formulaic prose, but do not edit the file.

A French prompt requesting an English PR loads English only. A French email with English
identifiers, borrowed terms or quoted logs loads French only.

Routine coding, debugging and agent status messages do not need this skill.

## Sources and rationale

This is an original synthesis, not a vendored or translated upstream file. These sources were
inspected during the design discussion. Their code and catalogs are not runtime dependencies.

- [Stop-slop](https://github.com/hardikpandya/stop-slop): compact drafting and editing checklist.
- [Anti-slop-fr](https://github.com/JulienSnsnCode/anti-slop-fr): French lexical and structural
  patterns, including staged openers and repetitive conclusions.
- [Humaniseur-fr][samber]: discourse patterns and genre-specific exceptions.
- [Elithrar anti-slop][elithrar]: minimal effective editing and false-positive prevention.
- [Writing Human Prose](https://github.com/qiaeru/skill-human-prose): bilingual routing, register
  and protection against overcorrection; false friends and assistant-style formulas.
- [Avoid AI Writing](https://github.com/conorbronsdon/avoid-ai-writing): context-sensitive
  patterns and evidence-based audits.

[samber]: https://github.com/samber/cc-skills/tree/main/skills/humaniseur-fr
[elithrar]: https://github.com/elithrar/dotfiles/tree/main/.agents/skills/anti-slop

## Validation scenarios

Run in fresh agent sessions with and without the skill, using identical prompts. Measure
loaded input tokens (including reference reads), output tokens, latency, naturalness and
semantic preservation. These are expected behaviors, not recorded execution results.

- Draft an English PR from: cache TTL is 30 s; retry only on HTTP 503; no performance
  measurement. Load the skill and only the English reference before composing; produce final
  prose with exact constraints, without an unconstrained draft or separate polishing pass.
- Rewrite: "It is worth noting that requests may be retried only after the timeout."
  Remove filler but preserve "may", "only" and timing.
- Rewrite: "The controller periodically reconciles the desired state. Failed requests are
  automatically retried." Leave it unchanged.
- Polish a French email containing "faire du sens" and an exact deadline. Load only the French
  reference; preserve deadline, register and meaning; output proper French accents.
- Rewrite a French MR description with performative candor, padded verbs and a genuine
  capability expressed with "permet de". Cut the filler; preserve the capability.
- Reply to a review comment with the thread visible. Skip context already known to the
  reviewer; preserve any real disagreement and relevant supporting evidence.
- Rewrite prose with an unsupported performance claim and an unresolved placeholder. Keep the
  claim, flag missing evidence outside the deliverable and preserve legitimate template tokens.
- Polish a bilingual release note with code snippets and links. Load both references and
  preserve all protected content.
- Audit a README with a command, link and redundant introduction; do not edit. Report only
  material findings with evidence and suggested fixes.
- Fix a race condition in a worker; no prose deliverable requested. Do not invoke the skill.

Compare against the previous version and a no-skill baseline with blind human review.
Treat any changed fact, technical constraint or uncertainty as a failure. Track unnecessary
edits to clean prose and failure to load the correct reference separately.

## French regression cases

[French fixtures](../../../tests/anti-slop/french.json) contain intentional Unicode test data
to check accent restoration, register and literal preservation. Never load them at runtime.
In a fresh session per case, request a minimal French rewrite of `input` only. Compare with
`expected` afterward. Accept equivalent wording for edits. Require exact text for unchanged
cases and exact protected literals throughout. Reject changes to technical meaning.

## Bilingual benchmark

See the [50-case comparison](../../../tests/anti-slop/benchmark/README.md)
for the model matrix, adapter contract and blind review criteria.
