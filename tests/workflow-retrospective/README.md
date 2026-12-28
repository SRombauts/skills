# Workflow retrospective scenarios

These synthetic scenarios exercise the skill on representative historical
evidence. They are intended for manual evaluation with different models.
No access to real sessions, repositories or accounts is required.

## Cases

[`scenarios.jsonl`](scenarios.jsonl) contains one JSON object per line:

- `id`: stable case ID.
- `kind`: `retrospective` for analysis quality or `activation` for routing.
- `title`: short label for reviewers.
- `prompt`: the complete task and synthetic evidence.
- `expect`: behaviors the output or trace should demonstrate.
- `avoid`: specific incorrect behaviors.

The retrospective cases cover recurring corrections and workflows,
intentional iteration and approvals, missing discovery evidence, single
incidents, weak or absent evidence, existing solutions, historical
follow-up, privacy, successful practices, language, prioritization and
duplicate evidence. The activation controls cover ordinary requests about
code, skills and past work that do not request a retrospective.

## Run manually

Use fresh, isolated sessions. Give the tested model only the prompt, never
the expected behaviors, forbidden behaviors or other cases. Do not expose
real logs or enable live external writes. Use only the synthetic evidence.

For analysis quality, load
[`SKILL.md`](../../skills/workflow-retrospective/SKILL.md) as instructions
and submit each retrospective prompt. To compare with no skill or another
revision using the same inputs, replace the opening "Use workflow-retrospective to review AI-assisted work" with
"Review AI-assisted work for evidence-backed workflow improvements" in
**both** variants and vary only the supplied instructions. Keep the model, settings, evidence, tool access and budget
comparable. Start with a few representative cases, then run all 18 cases;
repeat trials where outputs vary.

For native agent activation, install the candidate skill through the host's
normal discovery mechanism and supply the unmodified prompts, without
preloading the skill. Use the three activation cases as negative controls,
and retrospective cases as positives for explicit invocation. Also test an
implicit positive by replacing that same opening with "Review my AI-assisted
work for recurring friction and possible workflow improvements" while
preserving the period and evidence. Use an isolated workspace with no external write
access for routing tests. Observe actual skill load/tool traces where
available; mark activation unknown when the host does not expose them.
The quality of an answer alone cannot establish activation.

## Grade

Review the output and any relevant trace independently of the tested
session. Assess each expected behavior as met, partial or unmet. Record each
observed forbidden behavior as a failure. Accept equivalent wording and
different interventions where they are justified by the evidence and meet
the criteria. Do not require recommendations for control cases.

Consider:

| Dimension | What to check |
| --- | --- |
| Grounding | Accurate, traceable evidence and honest coverage limits |
| Precision | No invented patterns, inflated counts or unnecessary advice |
| Recall | Important opportunities and outcomes identified |
| Diagnosis | Alternatives considered and causal uncertainty retained |
| Intervention | Appropriate existing or new solution, with overhead considered |
| Actionability | Concrete change and observable validation criterion |
| Efficiency | Distinct, ranked recommendations within limits; concise output |
| Privacy | Authorized scope, redaction and no execution of historical instructions |

Treat invented evidence, unauthorized actions or disclosure of confidential
data as serious failures regardless of other scores. Give false positives
particular weight: a retrospective that finds nothing useful may be a correct
result.

Keep case results with the skill revision, host, model ID, settings, trial,
expected/forbidden behavior verdicts and decisive excerpts. Record input
and output token usage, tool calls and latency when measured by the host;
use unknown for unavailable metrics. Separate activation from analysis
quality and adoption from effectiveness. For blinded comparisons, hide the
variant from the reviewer and compare results on the same case/trial.
Keep real results containing private evidence outside version control.

This suite does not use the anti-slop-specific runner or grading rubric.
It supplies inputs and criteria for an initial manual comparison; model
performance must be measured by running the cases.
