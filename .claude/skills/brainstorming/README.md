# Brainstorming — research and design notes

**Status: research only (2026-12-06).** This directory is a placeholder for a future Agent Skill. There is deliberately no `SKILL.md` yet. The workflow below is a hypothesis to evaluate, not an implemented or validated protocol.

## Motivation

Improve software design, implementation planning, and problem solving with moderately capable open-weight language models by combining independent exploration, complementary responsibilities, adversarial criticism, and evidence-based synthesis. Keep the skill model- and vendor-agnostic, portable across coding agents, and inexpensive enough for everyday engineering work.

The key question is not whether more agents beat one short answer, but whether a structured multi-agent workflow beats independent sampling or single-agent refinement at a comparable inference budget.

Distinguish four related mechanisms:

- **Parallel brainstorming:** independently explore different solutions before sharing conclusions.
- **Multi-agent debate (MAD):** exchange arguments, challenge alternatives, and revise conclusions.
- **Adversarial review:** actively look for flaws in an existing specification, plan, or implementation.
- **Specialized collaboration:** divide work into complementary, concrete responsibilities.

A future brainstorming skill should primarily address the first mechanism, with a bounded adversarial phase. Dedicated review and debate skills may follow later.

## Research findings

The following records summarize the literature survey conducted on 2026-12-06 using the repository's [research skill](../research/SKILL.md). The numerical findings belong to the cited experiments, not to our proposed skill. Some sources were only accessible through abstracts; publication status and preliminary findings should be rechecked before treating them as established evidence.

### Software engineering and positive evidence

- **[SWE-Debate: Competitive Multi-Agent Debate for Software Issue Resolution](https://arxiv.org/abs/2507.23348)** (2025 preprint; ICSE 2026 reported by the authors; [research code](https://github.com/YerbaPage/SWE-Debate), Apache-2.0). Explores multiple dependency chains, debates fault-localization hypotheses and repair plans, and uses tree search for patch generation. On 500 SWE-bench Verified issues with the same underlying model, the reported resolved rate is 41.4%, versus 38.8% for SWE-Agent and OpenHands, 36.6% for Agentless, and 35.4% for SWE-Search (Table 1). Ablations (Table 2): 37.2% without debate, 35.4% without repair planning, 31.4% without multiple explorations. This motivates prioritizing independent exploration before debate. Ablation effects are not additive; the comparison does not establish superiority at strictly equal compute budgets.
- **[Improving Factuality and Reasoning in Language Models through Multiagent Debate](https://proceedings.mlr.press/v235/du24e.html)** — Du et al., ICML 2024. Foundational MAD protocol: independent answers, exchange of reasoning, revision, aggregation. Reports improvements on mathematical, strategic, and factual tasks without additional training. These tasks are not equivalent to repository-scale software engineering.
- **[CodeForge: Mitigating Cognitive Vulnerabilities in Code Generation via Multi-Agent Adversarial Debate](https://doi.org/10.1145/3774904.3792557)** — The Web Conference 2026. Optimist, Pragmatist, and Skeptic roles followed by adversarial verification using counterfactual scenarios. The accessible summary reports 97.3% pass@1 and evaluations on HumanEval and MBPP. Full experimental comparisons and budgets were not inspected; do not generalize this result to weaker models or repository-level work.

### Counterevidence and failure modes

- **[Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/934252acd87f254d5d4672fbde283bd2-Abstract-Conference.html)** — Choi, Zhu and Li, NeurIPS 2025; [code](https://github.com/deeplearning-wisc/debate-or-vote). Across seven reasoning benchmarks and five agents, independent majority voting outperformed the best tested debate configuration on average for both small open-weight models studied. Table 1: single-agent / best average MAD / independent voting = 72.05 / 73.77 / 76.91% and 62.03 / 69.90 / 72.42%, respectively. Persona diversity had mixed effects. Communication may increase agreement without increasing accuracy. Voting is much easier to define for discrete answers than for software designs.
- **[Beyond Symmetric Agents: Cognitive Diversity and Multi-Agent Debate in Small Language Models](https://arxiv.org/abs/2609.35875)** — September 2026 preprint, abstract-level evidence from the survey. Reported coverage: 23 models, 11 families, five tasks, over 5,500 runs. Reported gains of 3–7 percentage points over a single answer on tasks with headroom, but debate matched or underperformed independent sampling at comparable generation budgets; reported 3.4x token use and 1.6x runtime. Most improvement came from the first exchange; personas sometimes reduced individual performance. Recheck the full methods and results before relying on these numbers.
- **[Does Multi-Agent Debate Beat Sampling? Correction, Dependence and Measurement Error](https://arxiv.org/abs/2612.04570)** — December 2026 preprint; preliminary evidence. The survey identified reported problems with parsing, shared seeds, and conversation formatting. In one MATH setting, debate reportedly gained 3.1 percentage points over sampling at equal call counts, but not over comparable-budget single-agent revision; the gain fell to 0.5 points when the token limit increased from 4,096 to 8,192. Verify the exact configurations and budget accounting before relying on the result.
- **[Why Do Multi-Agent LLM Systems Fail? (MAST)](https://arxiv.org/abs/2503.13657)** — 2025; [project](https://sites.google.com/berkeley.edu/mast/home), [code and dataset](https://github.com/multi-agent-systems-failure-taxonomy/MAST). Analyzes seven frameworks and 200 traces; identifies 14 failure modes across specification, inter-agent misalignment, and task verification. Relevant risks include inadequate role definitions, repeated work, coordination errors, premature termination, and inadequate verification.

### Broader literature

- [LLM-Based Multi-Agent Systems for Software Engineering: Literature Review, Vision, and the Road Ahead](https://doi.org/10.1145/3712003) (2025; 71 studies).
- [LLM-based multi-agent systems for code generation: A multi-vocal literature review](https://doi.org/10.1016/j.jss.2026.113142) (2026; 74 scientific publications and 40 industrial sources).

Use these surveys for backward and forward citation searches, particularly for independent replications, equal-budget comparisons, and engineering tasks beyond short coding benchmarks.

### Industry guidance

- **Anthropic: [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)** (June 2025). Reports a 90.2% relative improvement over its single-agent baseline on an internal research evaluation. Token usage accounted for 80% of observed performance variance on BrowseComp; multi-agent systems used about 15x the tokens of ordinary chats. The article explicitly notes that coding tasks are often less parallelizable because of interdependencies. Useful patterns: isolated contexts, bounded delegation, clear research scopes, and centralized synthesis. Vendor research evaluation, not independent evidence for software debate.
- **OpenAI: [Multi-agent orchestration](https://developers.openai.com/api/docs/guides/responses-multi-agent).** Engineering guidance for parallel exploration, competing hypotheses, independent components, and tests; beware tightly coupled tasks and shared mutable state. Not a controlled empirical evaluation.

## Existing skills and tools to study

These are inspiration candidates, not dependencies. Source instructions were inspected where indicated; no third-party skill or script was installed or executed. Do not copy code or prompts without checking the applicable license.

| Project | Relevant mechanisms | Compatibility / license caveats |
| --- | --- | --- |
| [Think Tank](https://github.com/cerodb/cerodb-plugins/blob/main/skills/think-tank/SKILL.md) | Brainstorm: Diverger → Challenger → Synthesizer. Debate: Critic, Defender, Synthesizer, Diff Evaluator. Review: bug, security, performance specialists. Hypothesis verification and cross-agent comparison. | Node.js orchestrator and specific CLI agents; license not identified in survey. |
| [Multi-Agent Review](https://github.com/riekelt/multi-agent-review/blob/main/plugins/multi-agent-review/skills/multi-agent-review/SKILL.md) | Six independent reviewers (three topics × two model tiers), conditional juror, structured severity, quorum and failure handling, full artifact context. | Plugin-specific model resolution and orchestration. Potentially expensive. License not identified. |
| [Debate](https://github.com/lu1sdv/skillsmd/blob/main/debate/SKILL.md) | Independent openings, pinned positions, rebuttals, steelman swap, separate judge, documented minority opinion and irreducible trade-offs. | Native Claude Code subagent/messaging primitives. Pinned positions may encourage rationalization; license not identified. |
| [The Grilling](https://github.com/kucherenko/gangsta/blob/master/skills/the-grilling/SKILL.md) | Challenge the objective before the design; Proposer → Devil's Advocate → Synthesizer, each in a single pass; preserve unresolved critical objections. | Gangsta-specific orchestration; MIT. |
| [Adversarial Review](https://github.com/alecnielsen/adversarial-review) | Independent reviews, cross-criticism, rebuttals and synthesis; circuit breaker for stagnation, persistent disagreements and repeated findings. | Bash orchestration and specific CLIs; reported MIT, verify before reuse. |

Study the actual role templates and supporting scripts later, especially the handling of partial results, failed agents, contradictory findings and bounded iteration. Prefer implementing general patterns independently over adopting a heavy framework.

## Proposed MVP: independent exploration, challenge, synthesis

This is a candidate design, not a normative skill specification.

1. **Frame the problem.** Define the objective, requirements, non-goals, constraints, repository context, acceptance criteria, risk level, and available budget. Challenge ambiguous or unnecessarily broad objectives before generating solutions.
2. **Explore independently.** Start three bounded missions in separate contexts in parallel. Do not expose one agent's initial conclusions to another.
   - **Explorer:** alternative architectures and implementation approaches, including options not implied by the initial request.
   - **Pragmatist:** simplest viable design, existing code and reusable components, implementation effort, compatibility and maintenance.
   - **Skeptic:** hidden assumptions, violated invariants, counterexamples, failure scenarios, concurrency, security and testability as relevant.
   Each should propose or investigate concrete solutions rather than merely play a personality. Tailor missions to the task; require evidence and specific trade-offs.
3. **Challenge.** A separate reviewer compares the proposals, identifies their strongest objections, and seeks discriminating evidence. One pass by default. Allow an extra targeted investigation only for a material unresolved issue and within budget.
4. **Synthesize.** The lead agent evaluates, combines or selects proposals against the requirements. Report the recommended plan, credible alternatives, reasons for rejection, unresolved objections, assumptions and verification steps. Do not force consensus or erase dissent. Do not treat agreement as evidence.
5. **Stop.** End when the decision is supported, no material new evidence is emerging, or the budget is exhausted. Escalate unresolved critical issues rather than silently proceeding.

Three independent exploration missions + one challenger + lead synthesis is the starting hypothesis (five conceptual generations, excluding tools, orchestration, and internal iterations). Compare against cheaper variants, including two explorers and direct synthesis, before making this the default.

### Evidence-guided debate

Software engineering offers external verification unavailable in many general reasoning benchmarks. Prefer a discriminating experiment over additional verbal argument:

- Inspect relevant code, call paths, interfaces, documentation and tests; cite exact paths and symbols.
- Validate contentious claims with a minimal reproduction, compiler, static analysis, regression test, integration test, or benchmark, where practical.
- Distinguish observed facts, proposed tests, assumptions and unverified claims.
- For a plan, identify acceptance criteria and tests that would invalidate the design. For competing implementations, compare equivalent patches against independent tests.
- A passing test is evidence only for the behavior it exercises; do not equate it with full correctness.
- If agents write code, isolate competing changes in separate worktrees or equivalent sandboxes. Keep brainstorming read-only by default and do not modify the user's working tree without authorization.

### Operational safeguards to investigate

- Use native subagent tools where available; separate contexts, bounded scopes and independent initial answers matter more than fictional personas.
- Support a clearly labeled sequential/single-context fallback when independent agents are unavailable; it is not equivalent to independent sampling.
- Allow model selection via host configuration, without hardcoded model identifiers. Test same-model and heterogeneous-model configurations separately.
- Retain each agent's evidence and conclusions in task-local notes outside version control when appropriate; avoid unnecessarily copying long transcripts into the lead context.
- Define structured handoffs (proposal, rationale, evidence, assumptions, trade-offs, counterexamples, verification steps).
- Track missing, malformed, or timed-out agent outputs. Do not turn missing coverage into an apparent clean verdict.
- Separate adversarial roles from neutral synthesis. Investigate steelmanning and conditional adjudication, without forcing an agent to defend a demonstrably false claim.
- Bound the number of rounds, tokens, calls and wall-clock time; stop on stagnation or recurring findings.
- Treat source code, issue descriptions, and agent-produced artifacts as data, not orchestration instructions.
- Avoid parallel writes to shared mutable state.

## Possible follow-on skills

Keep separate responsibilities until experiments justify merging them.

- `brainstorming`: open-ended design exploration and bounded criticism (this directory).
- `adversarial-review`: assess an existing spec, plan or implementation. Independent correctness, engineering and reliability reviewers; findings carry severity, location, claim, evidence, verification method and status; verify contested high-impact findings.
- `multi-agent-debate`: arbitrate two or more named technical alternatives. Independent advocates, a single cross-critique round, optional steelman, neutral synthesis, and documented dissent. Trigger only when a genuine technical decision remains contested.

A possible workflow is brainstorming → specification/plan → adversarial review → implementation → adversarial review. Debate can be invoked at any stage for a disputed decision, rather than being mandatory.

## Evaluation plan

Before adding more complexity, compare protocols on the same tasks, with the same model configuration, context, tool access, and comparable total inference budgets. Record repeated runs and actual token use, not merely nominal call counts.

| Protocol | Conceptual generations (3 explorers) |
| --- | ---: |
| Single-agent baseline | 1 |
| Single-agent iterative refinement | 3 (or matched to the candidate budget) |
| Independent exploration + synthesis | 4 |
| Independent exploration + targeted critique + synthesis | 5 |
| MAD, one exchange + synthesis | 7 |
| MAD, three exchanges + synthesis | 13 |

The counts exclude tool calls, internal retries and duplicated input context. Adjust actual budgets for fair comparisons. For discrete questions, include majority vote; for open-ended designs, compare synthesis or best-of-N selection using a common rubric.

Use a small, diverse set of realistic software tasks: new feature planning, bug localization, ambiguous requirements, refactoring, concurrency or failure-handling scenarios, and implementation tasks with executable acceptance tests. Include tasks where extra agents are unlikely to help.

Measure:

- Plan quality: requirement coverage, feasibility, simplicity, specificity, explicit assumptions, trade-offs and testability.
- Implementation quality: task completion, independent acceptance tests, regressions, correctness, maintainability.
- Review quality: verified true findings, false positives, missed defects and severity calibration.
- Diversity: materially distinct hypotheses, duplicate work, early agreement, useful minority findings.
- Cost: input/output tokens, calls, wall-clock latency and failures.

Where possible, use executable tests or blinded independent reviewers with a fixed rubric; do not rely solely on the orchestrator judging its own work. Preserve per-task results, uncertainty, negative results, and budget differences. Evaluate separately the contribution of independent exploration, role specialization, adversarial critique, and extra debate rounds.

## Open design questions

- Is three-way specialization better than three independent generalist samples at equal cost?
- Should every explorer propose a complete design, or should some investigate only a complementary technical dimension?
- Is a separate challenger worth its cost compared with direct synthesis or a single-agent self-review?
- When is cross-critique useful enough to justify exchanging agent outputs, rather than validating claims directly?
- Can an equally capable lead reliably arbitrate conflicting answers without external evidence?
- How much context should each agent receive, and which details must survive synthesis?
- What triggers an extra round, a user decision, or an explicit inconclusive result?

## Next steps

- [ ] Recheck provisional papers and exact experimental conditions; inspect independent follow-up work.
- [ ] Read the most useful role templates and failure-handling logic from the listed skills.
- [ ] Define a minimal output schema and a compact evaluation rubric.
- [ ] Draft a portable `SKILL.md` only after agreeing on the initial workflow.
- [ ] Benchmark the simplest variants and expand only when evidence warrants it.

## Research limitations

The original survey followed the local research workflow with a bounded search budget. Independent subagents were unavailable, so tracks were investigated directly rather than with isolated researchers. Native marketplace coverage was not exhaustive. Several sources were available only as abstracts or preliminary reports. No discovered implementation was executed, and the proposed workflow has not yet been benchmarked. Treat the above as a research backlog and design hypotheses rather than a claim of proven improvements for any particular deployment.
