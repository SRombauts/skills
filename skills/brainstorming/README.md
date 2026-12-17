# Brainstorming — research and design notes

**Status: research only (updated 2026-12-07).** This directory is a placeholder for a future Agent Skill. There is deliberately no `SKILL.md` yet. The workflow below is a hypothesis to evaluate, not an implemented or validated protocol.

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

The following records summarize the literature survey started on 2026-12-06 and extended on 2026-12-07 using the repository's [research skill](../research/SKILL.md). The numerical findings belong to the cited experiments, not to our proposed skill. Some sources were only accessible through abstracts; publication status and preliminary findings should be rechecked before treating them as established evidence.

### Software engineering and positive evidence

- **[SWE-Debate: Competitive Multi-Agent Debate for Software Issue Resolution](https://arxiv.org/abs/2507.23348)** (2025 preprint; ICSE 2026 reported by the authors; [research code](https://github.com/YerbaPage/SWE-Debate), Apache-2.0). Explores multiple dependency chains, debates fault-localization hypotheses and repair plans, and uses tree search for patch generation. On 500 SWE-bench Verified issues with the same underlying model, the reported resolved rate is 41.4%, versus 38.8% for SWE-Agent and OpenHands, 36.6% for Agentless, and 35.4% for SWE-Search (Table 1). Ablations (Table 2): 37.2% without debate, 35.4% without repair planning, 31.4% without multiple explorations. This motivates prioritizing independent exploration before debate. Ablation effects are not additive; the comparison does not establish superiority at strictly equal compute budgets.
- **[Improving Factuality and Reasoning in Language Models through Multiagent Debate](https://proceedings.mlr.press/v235/du24e.html)** — Du et al., ICML 2024. Foundational MAD protocol: independent answers, exchange of reasoning, revision, aggregation. Reports improvements on mathematical, strategic, and factual tasks without additional training. These tasks are not equivalent to repository-scale software engineering.
- **[CodeForge: Mitigating Cognitive Vulnerabilities in Code Generation via Multi-Agent Adversarial Debate](https://doi.org/10.1145/3774904.3792557)** — The Web Conference 2026. Optimist, Pragmatist, and Skeptic roles followed by adversarial verification using counterfactual scenarios. The accessible summary reports 97.3% pass@1 and evaluations on HumanEval and MBPP. Full experimental comparisons and budgets were not inspected; do not generalize this result to weaker models or repository-level work.
- **[CodeMonkeys](https://arxiv.org/abs/2501.14723)** — Ehrlich et al., 2025, [v2 §2.3.1](https://arxiv.org/html/2501.14723v2#S2.SS3.SSS1), [code and data](https://scalingintelligence.stanford.edu/pubs/codemonkeys/). Given five existing final patches per SWE-bench Verified issue, a selector with an example test resolved 66.2% versus 62.8% for the best individual system and 60.9% for random selection. At least one patch worked on 80.8% of issues. The 14.6 percentage point gap between coverage and selection is a reason to measure how often synthesis loses a working solution. These were precomputed submissions, with no equal-cost debate comparison.

### Counterevidence and failure modes

- **[Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/934252acd87f254d5d4672fbde283bd2-Abstract-Conference.html)** — Choi, Zhu and Li, NeurIPS 2025; [code](https://github.com/deeplearning-wisc/debate-or-vote). Across seven reasoning benchmarks and five agents, independent majority voting outperformed the best tested debate configuration on average for both small open-weight models studied. Table 1: single-agent / best average MAD / independent voting = 72.05 / 73.77 / 76.91% and 62.03 / 69.90 / 72.42%, respectively. Persona diversity had mixed effects. Communication may increase agreement without increasing accuracy. Voting is much easier to define for discrete answers than for software designs.
- **[Beyond Symmetric Agents: Cognitive Diversity and Multi-Agent Debate in Small Language Models](https://arxiv.org/abs/2609.35875)** — Ferreira et al., September 2026 preprint, [v1 §5, Table 1 and Figure 1](https://pdfs.assets.alphaxiv.org/2609.35875v1.pdf#page=5). Across 23 models, MMLU means were 69.9% solo, 76.5% with three agents over three rounds, 76.8% with nine independent samples and voting, and 75.2% with maximally diverse personas in debate. Debate used 1.06× the generated tokens but 3.4× the total tokens and 1.6× the elapsed time of batched sampling. Input costs matter. These reasoning tasks cannot settle whether complementary engineering responsibilities improve plans.
- **[Does Multi-Agent Debate Beat Sampling? Correction, Dependence and Measurement Error](https://arxiv.org/abs/2612.04570)** — Lian, December 2026 preprint, [v1 §5, Table 4](https://arxiv.org/html/2612.04570v1#S5.T4). On 600 MATH problems at a 4,096-token generation cap, five-agent debate gained 3.1 percentage points over 20 independent samples with voting (95% paired bootstrap interval +1.7 to +4.7), yet differed by −0.1 points from private revision of the same initial answers (−0.8 to +0.7). At 8,192 the gain over voting was +0.5 (−0.2 to +1.3). A different model lost 6.9 points against voting at 4,096. Equal calls need not cost the same. Separate these fresh runs from §4's reanalysis of prior pipelines, including Choi et al. No repository tasks here.
- **[Why Do Multi-Agent LLM Systems Fail? (MAST)](https://arxiv.org/abs/2503.13657)** — 2025; [project](https://sites.google.com/berkeley.edu/mast/home), [code and dataset](https://github.com/multi-agent-systems-failure-taxonomy/MAST). Analyzes seven frameworks and 200 traces; identifies 14 failure modes across specification, inter-agent misalignment, and task verification. Relevant risks include inadequate role definitions, repeated work, coordination errors, premature termination, and inadequate verification.

### Broader literature

- [LLM-Based Multi-Agent Systems for Software Engineering: Literature Review, Vision, and the Road Ahead](https://doi.org/10.1145/3712003) (2025; 71 studies).
- [LLM-based multi-agent systems for code generation: A multi-vocal literature review](https://doi.org/10.1016/j.jss.2026.113142) (2026; 74 scientific publications and 40 industrial sources).

Use these surveys for backward and forward citation searches, particularly for independent replications, equal-budget comparisons, and engineering tasks beyond short coding benchmarks.

### Industry guidance

- **Anthropic: [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)** (June 2025). Reports a 90.2% relative improvement over its single-agent baseline on an internal research evaluation. Token usage accounted for 80% of observed performance variance on BrowseComp; multi-agent systems used about 15x the tokens of ordinary chats. The article explicitly notes that coding tasks are often less parallelizable because of interdependencies. Useful patterns: isolated contexts, bounded delegation, clear research scopes, and centralized synthesis. Vendor research evaluation, not independent evidence for software debate.
- **OpenAI: [Multi-agent orchestration](https://developers.openai.com/api/docs/guides/responses-multi-agent).** Engineering guidance for parallel exploration, competing hypotheses, independent components, and tests; beware tightly coupled tasks and shared mutable state. Not a controlled empirical evaluation.

### Engineering reports worth translating into experiments

- [Anthropic, Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps) (2026). The generator and evaluator agree on observable completion criteria before implementation. The evaluator exercises the application through a browser. Give both planners the same acceptance criteria and reserve independent test cases for evaluation. The authors also saw quality peak before the last iteration, so retain the previous candidate.
- [Anthropic, Building a C compiler](https://www.anthropic.com/research/building-c-compiler) (2026, [repository](https://github.com/anthropics/claudes-c-compiler)). Agents converged on the same kernel build failure. Compiling different subsets against a known-good compiler helped isolate independent failures. For a refactor, compare old and new behavior on identical inputs, except where the specification intentionally changes it.
- [Cursor, Scaling long-running autonomous coding](https://cursor.com/blog/scaling-agents) (2026, [browser project](https://github.com/wilsonzlin/fastrender)). Separating planning and execution helped coordination, while a dedicated integrator became a bottleneck. Measure time waiting for synthesis before adding more roles.
- [TestGRAD, author explainer §§2–4](https://www.jiayuanzhou.com/blog/testgrad/). Evolve tests that distinguish competing patches. A difference shows where to investigate. Verify the expected behavior independently against the contract. The post describes work under review.

These reports supply design ideas. None isolates the benefit of the proposed nine missions at fixed cost.

## Existing skills and tools to study

These are inspiration candidates, not dependencies. Source instructions were inspected where indicated; no third-party skill or script was installed or executed. Do not copy code or prompts without checking the applicable license.

| Project | Relevant mechanisms | Compatibility / license caveats |
| --- | --- | --- |
| [Think Tank](https://github.com/cerodb/cerodb-plugins/blob/main/skills/think-tank/SKILL.md) | Brainstorm: Diverger → Challenger → Synthesizer. Debate: Critic, Defender, Synthesizer, Diff Evaluator. Review: bug, security, performance specialists. Hypothesis verification and cross-agent comparison. | Node.js orchestrator and specific CLI agents; license not identified in survey. |
| [Multi-Agent Review](https://github.com/riekelt/multi-agent-review/blob/main/plugins/multi-agent-review/skills/multi-agent-review/SKILL.md) | Six independent reviewers (three topics × two model tiers), conditional juror, structured severity, quorum and failure handling, full artifact context. | Plugin-specific model resolution and orchestration. Potentially expensive. License not identified. |
| [Debate](https://github.com/lu1sdv/skillsmd/blob/main/debate/SKILL.md) | Independent openings, pinned positions, rebuttals, steelman swap, separate judge, documented minority opinion and irreducible trade-offs. | Native Claude Code subagent/messaging primitives. Pinned positions may encourage rationalization; license not identified. |
| [The Grilling](https://github.com/kucherenko/gangsta/blob/master/skills/the-grilling/SKILL.md) | Challenge the objective before the design; Proposer → Devil's Advocate → Synthesizer, each in a single pass; preserve unresolved critical objections. | Gangsta-specific orchestration; MIT. |
| [Adversarial Review](https://github.com/alecnielsen/adversarial-review) | Independent reviews, cross-criticism, rebuttals and synthesis; circuit breaker for stagnation, persistent disagreements and repeated findings. | Bash orchestration and specific CLIs; reported MIT, verify before reuse. |

### Source inspection, 2026-12-07

| Workflow | What to borrow | Runtime and limits |
| --- | --- | --- |
| Warp [council](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/council/SKILL.md) + [cross-critique](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/cross-critique/SKILL.md) | Collect independent proposals, optionally anonymize them, resume each author to identify strengths and weaknesses in rival proposals and explain any changed conclusion. Closest match to the five-mission cross-critique control. | [MIT](https://github.com/warpdotdev/common-skills/blob/main/LICENSE). Requires resumable subagents for that version. Different perspectives alone cannot satisfy Standard. |
| Aedelon [brainstorm, phases 2–4](https://github.com/Aedelon/claude-code-blueprint/blob/main/skills/brainstorm/SKILL.md) | Two to four parallel specialists propose several ideas, including a challenge to the obvious approach. Useful when the problem itself is open. | [Apache-2.0](https://github.com/Aedelon/claude-code-blueprint/blob/main/LICENSE). Claude Code Agent tool, named specialists with generalist fallback. No dedicated rebuttal phase. |
| [imaslou multi-agent debate](https://github.com/ms-ilya/imaslou-agent-kit/blob/main/plugins/multi-agent-debate/skills/multi-agent-debate/SKILL.md) | Route critiques by heading, send the full report if parsing fails. [Error handling](https://github.com/ms-ilya/imaslou-agent-kit/blob/main/plugins/multi-agent-debate/skills/multi-agent-debate/references/edge-cases.md) permits disclosed simulation when too few agents survive. | [MIT](https://github.com/ms-ilya/imaslou-agent-kit/blob/main/LICENSE), Claude Code and Codex. Record missing participants explicitly. Simulated reviews cannot count toward Standard. |

The [Debate listing](https://www.skills.sh/lu1sdv/skillsmd/debate) leads to a useful alternative [failure policy](https://github.com/lu1sdv/skillsmd/blob/main/debate/references/failure-catalog.md). Retry malformed output once, abort on a timeout that would leave a position unrepresented. For Standard, retain partial work and mark the missing check. For implementation, [Superpowers](https://claude.com/marketplace/plugins/superpowers) describes [parallel dispatch](https://github.com/obra/superpowers/blob/main/skills/dispatching-parallel-agents/SKILL.md) for independent fixes with combined verification. Also check the semantics behind names. This [multi-agent brainstorming skill](https://github.com/sickn33/agentic-awesome-skills/blob/main/skills/multi-agent-brainstorming/SKILL.md) explicitly sequences review of a single design.

## Candidate architectures and current direction

The initial research hypothesis was three independent explorers with complementary missions, one common challenger, and lead synthesis (five conceptual generations). Subsequent discussion favors two independent **complete implementation plans**, followed by a bounded adversarial feedback cycle for each plan before synthesis. With moderately capable models, both independently generated plans can have significant omissions: diversity alone does not ensure either candidate is good enough to merge. Having the original authors address concrete objections distributes the repair work instead of leaving it all to the orchestrator.

The latest refinement adds a final independent adversarial review of the synthesized plan, followed by one revision. This addresses a different risk: the synthesis itself can introduce defects, discard good ideas, or combine incompatible approaches.

### Architecture comparison

All two-planner variants start with independent, parallel, read-only exploration of the same task and codebase. Where available, use different model families through host configuration; never hardcode model names. Initially use the same planning brief for both to isolate the contribution of model diversity. Complementary technical lenses can be evaluated later.

| Architecture | Workflow | Generations | Sequential stages |
| --- | --- | ---: | ---: |
| Single-agent baseline | One planner | 1 | 1 |
| Direct synthesis | Two independent planners → lead synthesis | 3 | 2 |
| Common challenger, no author revision | Two planners → one reviewer of both plans → synthesis | 4 | 3 |
| Cross-critique / short MAD | Two planners → each reads the other's plan, critiques it and revises their own → synthesis | 5 | 3 |
| Post-synthesis review only | Two planners → synthesis → fresh adversarial reviewer → final revision | 5 | 4 |
| A — Common challenger + author revisions (Quick candidate) | Two planners → one fresh reviewer of both plans → two parallel author revisions → synthesis | 6 | 4 |
| B — Separate blind challengers + author revisions | Two planners → two fresh reviewers, each sees only its assigned plan → two parallel author revisions → synthesis | 7 | 4 |
| C — Comparative challengers + author revisions | Two planners → two fresh reviewers, each focuses on its assigned plan but can inspect the other → two parallel author revisions → synthesis | 7 | 4 |
| **C + final adversarial review (Standard, preferred)** | Option C → fresh review of consolidated plan → one lead revision | **9** | **6** |
| Nested multi-agent review | Two planners → three independent reviewers per plan → two author revisions → synthesis | 11 | 4 |

A generation is a conceptual reasoning mission, not a literal API call. Sequential depth assumes full parallelism within each stage, no separate review-panel synthesis, no additional retries, and a single lead synthesis. Real latency depends on context size, tool use, inference throughput, concurrency limits and queueing. Two parallel challengers need not add a sequential stage compared with one, but may consume more tokens or increase latency on shared infrastructure. The final review and revision add two genuinely sequential stages to option C.

Key trade-offs:

- Direct synthesis is the essential multi-agent baseline. It is fast, but the lead must detect and fix weaknesses in both plans without an independent critique.
- Cross-critique reuses the planners' repository knowledge and costs fewer missions. Their own prior conclusions may bias the review, or exposure to the other plan may cause premature convergence. In the compact variant the author does not receive a separate critique of their own plan before revising it.
- A common challenger can compare both designs, detect shared omissions and contradictions, and save one generation. Reviewing two complex plans in one context may overload a moderately capable reviewer or lead to uneven coverage.
- Separate blind challengers maximize focus and preserve independent reasoning chains. They may miss useful alternatives or contradictions that would become apparent from comparing both plans.
- Comparative challengers combine per-plan accountability with access to alternatives. The extra context and risk of anchoring are real; reviewers should not assume the competing plan is correct or require both authors to converge.
- Post-synthesis review concentrates resources on the actual deliverable and catches defects introduced by integration. It does not repair each candidate before selection. Combining it with comparative review addresses both sources of error at greater latency.
- Nested multi-agent review may be justified for exceptionally risky plans but is premature for the MVP. It increases compute and coordination overhead before the marginal benefit of simpler review has been demonstrated.

### Preferred MVP: Standard (option C + final adversarial review)

**Provisional design decision, not a validated result.** Start with two planners, two fresh comparative challengers, one adversarial round per plan, lead synthesis, and one final adversarial review/revision round. Retain the common-challenger variant as a possible Quick mode, not a requirement to implement both modes immediately. Option B is a useful experimental control for measuring the value of exposing the reviewer to the competing plan.

**Mandatory cross-model review invariant for Standard:** the two planners must use different configured model families, and all three challengers must use a model family different from the author of the artifact they review. A fresh context alone is not sufficient. Challenger A uses Planner B's family; Challenger B uses Planner A's family; the final challenger uses a family different from the synthesizing orchestrator. Each author revises their own artifact using the same model family that produced it. Validate these assignments before dispatch.

```mermaid
flowchart TD
    T[Task and shared requirements] --> PA[Planner A: model family A, independent plan]
    T --> PB[Planner B: model family B, independent plan]
    PA --> CA[Fresh Challenger A: model family B, focus on plan A]
    PB --> CB[Fresh Challenger B: model family A, focus on plan B]
    PA -. competing plan .-> CB
    PB -. competing plan .-> CA
    CA --> RA[Planner A: revise own plan]
    CB --> RB[Planner B: revise own plan]
    RA --> S[Lead: evidence-guided synthesis]
    RB --> S
    S --> F[Fresh final challenger: different family from lead]
    F --> R[Lead: final revision and decision]
```

1. **Frame the task.** Define the objective, requirements, non-goals, constraints, repository context, acceptance criteria, risk level and budget. Challenge unclear objectives before delegation.
2. **Independent planning.** Run two complete planning missions in parallel, in separate contexts, with no visibility into each other's initial conclusions. Each produces a self-contained implementation plan, assumptions, alternatives, risks and verification steps grounded in the codebase.
3. **Comparative adversarial review.** Start two new independent reviewer contexts in parallel. Each is accountable for one assigned plan and receives the other plan as comparative evidence, not as the correct answer. Cross-family assignment is mandatory for Standard: each reviewer must use the other planner's model family, never the family of the author whose plan it is assigned to challenge. Reviewers do not communicate with one another. Each independently checks requirements, relevant code paths, interfaces, dependencies, invariants, edge cases, failure scenarios, unnecessary changes, and missing tests. Seek common omissions and useful alternatives as well as defects specific to the assigned plan. Do not invent objections or force agreement. Distinguish verified defects from potential risks, and include evidence and a suggested corrective direction.
4. **Author revision.** Send each planner the critique of their own plan and relevant comparative evidence. Resume the original planner session when supported so its repository knowledge is retained. Otherwise supply its original plan and the review in a fresh context and record the fallback. Require explicit dispositions for significant findings: accept and fix, reject with evidence, investigate and resolve, or acknowledge as unresolved. Do not mechanically apply every suggestion. Permit substantive changes to the design, but do not require convergence between the two plans. Both revisions run in parallel.
5. **Evidence-guided synthesis.** The lead receives the initial and revised plans, reviewer findings, and author dispositions (or accessible task-local references). Check critical claims and unresolved objections. Choose the most suitable strategy:
   - **Select:** adopt the stronger plan where justified.
   - **Merge:** combine compatible and genuinely complementary elements.
   - **Reconstruct:** build a coherent alternative if both plans are individually inadequate.
   - **Escalate:** seek a targeted verification or user decision if an important issue cannot be resolved.
   Produce one coherent draft implementation plan with rationale, rejected alternatives, acceptance criteria, verification steps, and unresolved risks. Never merge by default merely to preserve contributions from both agents.
6. **Final adversarial review.** Start a fresh reviewer using a model family different from the synthesizing orchestrator's model family. This cross-family assignment is mandatory for Standard. This reviewer is independent of the earlier planning and review sessions. Provide the task, consolidated draft, and access to both initial and revised plans and their critique/disposition records. Focus on the draft's end-to-end correctness, requirements coverage, feasibility, integration consistency, contradictory assumptions, new regressions or unnecessary complexity introduced during synthesis, useful alternatives or unresolved findings lost in consolidation, and adequacy of the validation plan. Verify material claims against the repository. Return actionable, evidence-backed findings, not another full competing plan. Keep this to one review pass; do not require objections if none are substantiated.
7. **Final revision and decision.** The synthesizing lead addresses the review findings in a single revision, using the same evidence/disposition rules as the planners. Revise only where warranted, retain valid decisions, and explicitly report significant unresolved objections. If no changes are justified, retain the draft and document why. Critical unresolved issues must not silently become an implementation-ready verdict.

This is one feedback round for each initial plan and one separate feedback round for the synthesized plan, not an open-ended debate. Do not introduce mandatory second rounds, nested reviewer panels, or automatic re-review loops. If the required model diversity is unavailable, explicitly report that Standard cannot be executed as designed. A same-model review in a fresh context may be considered only as a clearly labeled degraded variant, not as a compliant Standard run or a silent substitution. If critical issues remain unresolved, report them rather than claiming the plan is ready; targeted follow-up requires a justified scope and budget.

With two configured model families, an illustrative assignment is:

| Role | Model family |
| --- | --- |
| Planner A | A |
| Planner B | B |
| Challenger for plan A | B (fresh context) |
| Challenger for plan B | A (fresh context) |
| Synthesis / final revision | Lead's configured family |
| Final challenger | Family different from the synthesis model (fresh context) |

Model selection remains host-configurable, but the cross-family invariant is not optional in Standard. The final review's assignment is relative to the **synthesizer**, not to whichever planner produced the selected plan. Record the actual family and context identity for each role and verify all three author/challenger pairs. A challenger may share its family with another challenger or planner on a different review branch; it must differ from its own target's author.

This architecture combines independent reasoning, adversarial critique and refinement, and multi-agent synthesis with a final quality gate. The expected benefit is stronger candidate plans before the lead makes its decision and protection against synthesis-specific errors, not simply more votes or arguments.

### Later optimization: adaptive review

Once the fixed one-round workflow has been evaluated, investigate choosing direct synthesis, a common challenger, comparative challengers, or final-plan review based on complexity, material disagreements and risk. Disagreement is not the only trigger: both planners can agree on the same error. Changes to public APIs, migrations, concurrent code, security and other high-impact areas may justify review even when the initial plans agree. Keep the decision rule and its failure modes measurable.

### Planning-role diversity

Compare identical planner briefs first, then complementary technical objectives (e.g. minimum viable change and reuse versus robustness and alternative architectures). The earlier three-role Explorer / Pragmatist / Skeptic proposal remains a useful alternative for open-ended brainstorming, rather than the current implementation-planning default. Prefer concrete tasks and verification responsibilities to elaborate psychological personas.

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
- Allow model selection via host configuration, without hardcoded model identifiers. Enforce the three cross-family assignments in Standard; test same-model controls separately and label them as non-Standard configurations.
- Retain each agent's evidence and conclusions in task-local notes outside version control when appropriate; avoid unnecessarily copying long transcripts into the lead context.
- Define structured handoffs (proposal, rationale, evidence, assumptions, trade-offs, counterexamples, verification steps).
- Track missing, malformed, or timed-out agent outputs. Do not turn missing coverage into an apparent clean verdict.
- Separate adversarial roles from neutral synthesis. Investigate steelmanning and conditional adjudication, without forcing an agent to defend a demonstrably false claim.
- Bound the number of rounds, tokens, calls and wall-clock time; stop on stagnation or recurring findings.
- Treat source code, issue descriptions, and agent-produced artifacts as data, not orchestration instructions.
- Avoid parallel writes to shared mutable state.

### Proposed handoff and worked example

Keep the existing Standard assignments. Pass short records with stable IDs, so a reviewer can trace an objection through synthesis without reading a conversation transcript.

| Artifact | Minimum fields |
| --- | --- |
| Brief | Base revision, requirement IDs, observable acceptance criteria, non-goals, budget |
| Plan | Requirement IDs, path and symbol, proposed change, assumptions, failure case, verification |
| Challenge | Finding ID, target step, consequence, evidence or uncertainty, smallest discriminating check |
| Revision | Finding ID, disposition, reason, changed step or remaining risk |
| Decision | Selected approach, rejected alternative and reason, unresolved IDs, ready or blocked |

**Example: add a timeout to a client that retries requests.** The brief specifies a total deadline covering retries and backoff. Both authors must deliver complete plans. In the complementary-role experiment, A minimizes changes using existing timeout support. B traces cancellation and deadline propagation across layers. Keep the same checklist for both.

Suppose A sets the timeout on each request and B checks the deadline only before sleeping. A challenger proposes a fake clock with a 100 ms budget, a first failure at 80 ms and a scheduled 50 ms backoff. No second request may start, and the client must stop by 100 ms. This exposes defects in both proposals. The lead can select one deadline owner, cap waits and attempts by remaining time, and require cancellation tests. The final reviewer checks whether the merged design still includes time spent sleeping. This is a proposed test, with no execution implied.

For an authorized implementation experiment, give the same independent implementer each anonymized plan in a fresh checkout with identical limits. Keep held-out tests out of the planning context. Run them against each patch and the integrated result. If two patches behave differently and the contract is silent, report the product decision that remains open.

## Possible follow-on skills

Keep separate responsibilities until experiments justify merging them.

- `brainstorming`: open-ended design exploration and bounded criticism (this directory).
- `adversarial-review`: assess an existing spec, plan or implementation. Independent correctness, engineering and reliability reviewers; findings carry severity, location, claim, evidence, verification method and status; verify contested high-impact findings.
- `multi-agent-debate`: arbitrate two or more named technical alternatives. Independent advocates, a single cross-critique round, optional steelman, neutral synthesis, and documented dissent. Trigger only when a genuine technical decision remains contested.

A possible workflow is brainstorming → specification/plan → adversarial review → implementation → adversarial review. Debate can be invoked at any stage for a disputed decision, rather than being mandatory.

## Evaluation plan

Before adding more complexity, compare protocols on the same tasks, with the same model configuration, context, tool access, and comparable total inference budgets. Record repeated runs and actual token use, not merely nominal call counts.

Use the architecture comparison above for conceptual cost estimates. Initial benchmark priorities:

- Single-agent baseline and single-agent iterative refinement at comparable inference budgets.
- Two independent planners followed by direct synthesis (3 generations).
- Quick candidate: common challenger and two author revisions (6 generations).
- Option C: comparative challengers and two author revisions (7 generations).
- Preferred Standard: option C plus final adversarial review and lead revision (9 generations).
- If resources allow, isolate the effects of cross-plan visibility by comparing option C with separate blind challengers (7 generations); the effects of author revision by comparing Quick with a common challenger without author revision (4 generations); and the effects of final review by comparing option C with Standard and with post-synthesis review only (5 generations).

The final review should be evaluated specifically for defects introduced by synthesis, useful ideas or unresolved objections lost during consolidation, verified corrections, false-positive findings, and regressions introduced by the final revision. Measure whether its incremental quality gain justifies two extra sequential stages. Record stage-level latency and token consumption rather than assuming equal-cost generations.

Use a small, diverse set of realistic software tasks: new feature planning, bug localization, ambiguous requirements, refactoring, concurrency or failure-handling scenarios, and implementation tasks with executable acceptance tests. Include tasks where extra agents are unlikely to help.

Measure:

- Plan quality: requirement coverage, feasibility, simplicity, specificity, explicit assumptions, trade-offs and testability.
- Implementation quality: task completion, independent acceptance tests, regressions, correctness, maintainability.
- Review quality: verified true findings, false positives, missed defects and severity calibration.
- Diversity: materially distinct hypotheses, duplicate work, early agreement, useful minority findings.
- Cost: input/output tokens, calls, wall-clock latency and failures.

Where possible, use executable tests or blinded independent reviewers with a fixed rubric; do not rely solely on the orchestrator judging its own work. Preserve per-task results, uncertainty, negative results, and budget differences. Evaluate separately the contribution of independent exploration, role specialization, adversarial critique, and extra debate rounds.

### First paired experiment

1. Freeze the task, repository revision, acceptance tests and two initial plans. Clone the records into isolated branches of the experiment. Keep synthesis instructions, model assignments and tool access fixed. Randomize presentation order and conceal author identities from the scorer.
2. Compare direct synthesis (3 missions), two private author revisions then synthesis (5), and cross-critique then synthesis (5). In the latter two arms give each author the same revision budget. Only the cross-critique arm sees the rival plan. Report actual input and output costs. The three-mission arm is a cost reference.
3. Score each plan against each requirement using 0 for absent or contradicted, 1 for plausible but incomplete, 2 for an actionable change with a verification step. Record any critical violation separately. Compare paired wins, ties and losses over repeated runs. A higher total cannot override a failed mandatory criterion.
4. For executable tasks, record whether either initial patch passed, whether the selected patch passed, and whether synthesis or final revision changed pass to fail or fail to pass. Count cases where synthesis rescued two failing candidates separately. Use the same held-out checks throughout.
5. Test complementary briefs in a separate run with fresh initial plans. Swap lenses between families to avoid confusing a role effect with a family effect. Then compare C and Standard from the same saved synthesis draft to measure the final review. Keep Standard provisional if gains disappear against private revision or depend on one task.

## Open design questions

- Do complementary planner objectives improve results over identical planning briefs at equal cost?
- Do two complete plans outperform decomposed technical investigations for implementation planning?
- Does per-plan comparative review and author revision justify its additional cost over a common challenger, direct synthesis, or single-agent self-review?
- Does the final cross-family reviewer catch enough synthesis-specific defects to justify two extra sequential stages? Does its feedback introduce new errors?
- When is cross-critique useful enough to justify exchanging agent outputs, rather than validating claims directly?
- Can an equally capable lead reliably arbitrate conflicting answers without external evidence?
- How much context should each agent receive, and which details must survive synthesis?
- What triggers an extra round, a user decision, or an explicit inconclusive result?

## Next steps

- [x] Recheck the two provisional debate comparisons and SWE-Debate ablations.
- [ ] Find independent, budget-matched replications on repository tasks.
- [x] Compare role handoffs and failure policies in existing skills.
- [x] Propose a minimal handoff and a compact evaluation rubric.
- [ ] Draft a portable `SKILL.md` for the preferred Standard workflow after agreeing on the remaining design details.
- [ ] Benchmark the simplest variants and expand only when evidence warrants it.

## Research limitations

The 2026-12-07 update used independent tracks for software evidence, counterevidence and implementation inspection. It checked primary tables and source files where available. Marketplace listings and source links can change. No study inspected here validates the mandatory cross-family rule in isolation.

The original survey followed the local research workflow with a bounded search budget. Independent subagents were unavailable, so tracks were investigated directly rather than with isolated researchers. Native marketplace coverage was not exhaustive. Several sources were available only as abstracts or preliminary reports. No discovered implementation was executed, and the proposed workflow has not yet been benchmarked. Treat the above as a research backlog and design hypotheses rather than a claim of proven improvements for any particular deployment.
