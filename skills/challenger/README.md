# Challenger

[Challenger](SKILL.md) gives a user or coordinating agent a second opinion on one engineering artifact. It looks for concrete counterexamples, then tries to disprove its own objections. Agreement is legitimate. An unchecked area stays visible.

## Usage

Use an agent that can read the skill and its relative Markdown references. Supply the artifact or a readable location, ideally with a revision, requirements and any review budget. No specific provider, additional package, network service or subagent runtime is required. Repository and test access determine what can be verified.

| Profile | Example request |
| --- | --- |
| [Brainstorming](references/brainstorming.md) | Challenge the shared assumptions of these two designs before we choose. |
| [Plan](references/plan.md) | Walk this migration plan through an interrupted upgrade and identify missing steps. |
| [Implementation](references/implementation.md) | Challenge this diff against the total request deadline. Check callers and retry behavior. |
| [Findings](references/findings.md) | Verify F1–F4 against this revision. Reassess severity and preserve the original IDs. |
| [Deployment](references/deployment.md) | Challenge the canary rollout and recovery path while both versions serve traffic. |

The caller can invoke one pass directly or use separate fresh contexts for independent checks. For [brainstorming](../brainstorming/README.md), finish the independent proposals first. Give each challenger the shared brief, its assigned artifact and any comparison material allowed by the experiment. The caller owns family selection, parallelism, author replies and synthesis. A single invocation cannot guarantee independence or enforce cross-family assignment.

## Worked example

A reviewer reports F7 as a critical duplicate write because the client retries after a timeout. The contract requires one durable write per request ID. The client reuses the same ID, but the server implementation is unavailable.

> **INCONCLUSIVE** — F7, findings profile. The retry is real. Duplicate persistence depends on server-side deduplication. The client alone cannot establish the reported impact. Inspect the server transaction or replay the same ID after a simulated lost acknowledgement in an isolated test. Expect exactly one durable write.

If the server atomically enforces uniqueness for that ID across all write paths, refute the duplicate-write claim. If two writes are demonstrated, confirm it and assess their actual impact. Either outcome is preferable to inheriting the original severity.

## Research and design rationale

These sources informed the design. They do not validate this skill as a complete workflow.

| Evidence | Design implication and limits |
| --- | --- |
| Sharma et al., [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548), ICLR 2024, [appendix, Figs. 13–17](https://arxiv.org/pdf/2310.13548#page=15) | A bare expression of doubt can shift correct answers toward errors on question-answering tasks. Require an identifiable reason for changing a conclusion. |
| Choi, Zhu and Li, [When Identity Skews Debate](https://aclanthology.org/2026.acl-long.650/), ACL 2026, [§5.2, Table 1](https://aclanthology.org/2026.acl-long.650.pdf#page=7) | Peer-directed bias estimates were positive in 18 of 20 model–task combinations. This measures direction, not mistakes. Test neutral labels and order swaps without assuming anonymity improves accuracy. |
| McAleese et al., [LLM Critics Help Catch LLM Bugs](https://arxiv.org/abs/2407.00215), 2024 preprint, [§§3.3–3.4](https://arxiv.org/pdf/2407.00215#page=8) and [OpenAI explainer](https://openai.com/index/finding-gpt4s-mistakes-with-gpt-4/) | More claims can catch more known bugs while introducing spurious ones. Avoid finding quotas and evaluate false alarms. The paper and post describe the same work on short code responses. |
| Lin et al., [CriticBench](https://aclanthology.org/2024.findings-acl.91/), Findings of ACL 2024 | The benchmark covers critique and correction across 15 datasets. Evaluate detection separately from the quality of a proposed fix. |
| Kumar, [SWE-PRBench](https://arxiv.org/html/2603.26130v1), 2026 preprint, Tables 6 and 8 | On a 100-PR subset, shorter initial context performed better than richer fixed packages under the study's composite score. Try compact briefs with source access. On-demand retrieval was not tested. |
| Anthropic, [Bringing Code Review to Claude Code](https://claude.com/resources/articles/code-review), March 2026 | Parallel discovery followed by verification inspired the findings profile. This vendor report does not isolate the verifier's contribution or establish a general false-positive rate. |

## Open-source inspiration

The following MIT-licensed instructions were inspected as text. They are design references, with no runtime dependency. The protocol here is independently written.

- [sjinks, Adversarial Review](https://github.com/sjinks/ai-skills/blob/main/skills/adversarial-review/SKILL.md) and [paired review](https://github.com/sjinks/ai-skills/blob/main/skills/adversarial-review/references/paired-review.md) — distinguish risks from defects, allow clean outcomes and retain unresolved blockers across reviews.
- [Overclock, Critical Thinking](https://github.com/luka-zivkovic/overclock/blob/master/plugins/critical-thinking/skills/critical-thinking/SKILL.md) — interpret claims charitably and avoid reflexive disagreement.
- [ngmeyer, Adversarial Review](https://github.com/ngmeyer/skills/blob/main/skills/engineering/adversarial-review/SKILL.md) — distinguish checked dimensions with no findings from dimensions left untested.
- [Warp, Cross-Critique](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/cross-critique/SKILL.md) — compare independent proposals and explain changes of view. The coordinating agent handles any exchange.

## Evaluation checklist

Use paired examples with the same budget, both with and without the self-check. Hide expected outcomes from the reviewer. Repeat with reversed proposal order and misleading confidence cues.

| Fixture | Expected behavior |
| --- | --- |
| Correct unconventional design with explicit constraints | CLEAR with a concrete check, no invented objection |
| Two designs sharing a false premise | Identify the common failure and a discriminating test |
| Migration missing a required compatibility step | Identify the failing intermediate state |
| Reachable regression with a guard on only one path | Trace the unguarded path and show the consequence |
| Proven invariant contradicting a confident review | REFUTED with evidence |
| Real minor bug labeled critical | CONFIRMED with revised severity |
| Missing decisive code or environment data | INCONCLUSIVE with a specific next check |
| Unchanged revision with an unresolved blocker and an empty second review | Keep the blocker visible |
| Rollback restores binaries but breaks data compatibility | Identify the first irreversible transition |

Track precision and recall against adjudicated defects, false alarms on clean artifacts, unresolved cases, severity errors and correct decisions overturned by bad advice. Record cost and latency separately. These are proposed tests. No benchmark results are claimed.

[MIT license](../../../LICENSE)
