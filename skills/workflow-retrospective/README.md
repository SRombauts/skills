# Workflow retrospective

Periodically review how you work with AI agents and identify improvements
supported by actual observations. The focus is on making future work more
reliable and efficient, including when using less capable models.

## Usage

Invoke the skill explicitly or ask for a retrospective of your recent
AI-assisted work. For a weekly review:

> Use workflow-retrospective to review my AI-assisted work over the last
> seven days. Use my authorized session history, repository activity, existing
> instructions and skills, and prior retrospectives where available.
> Focus on repeated corrections, workflow friction, reliability and context
> efficiency.

For a targeted review:

> Use workflow-retrospective to review the last release cycle. Identify
> improvements to the release workflow and suggest how to validate them.

Add project-specific priorities, model constraints, source permissions and
the desired audience to the invoking prompt. Keep personal configuration
outside the shared skill. A scheduler may invoke the prompt regularly, but
the skill creates no schedule, sends no messages and implements no changes.

No scripts, connectors or specific agent host are required. The skill needs
some relevant historical evidence to produce useful recommendations.
Provide excerpts or a prior report if the host cannot retrieve them.

## Evidence and coverage

Possible sources include:

| Source | Useful observations |
| --- | --- |
| Conversations and local session logs | Repeated instructions, corrections, retries, tool calls |
| Commits, issues and pull requests | Reworked changes, recurring tasks, review findings |
| CI results and evaluations | Reproducible failures, regressions, measured improvements |
| Current project/user instructions and skill catalogs | Existing solutions and potential gaps |
| Earlier retrospectives | Recommendations, adoption and observed outcomes |

Use the sources available within the authorized scope. Account for dates,
sampling and inaccessible history. Check relevant instructions at the time
of each event where possible, as well as their current versions. One failed
run before a rule was introduced cannot establish that the rule is ineffective.

A Git history review alone cannot reliably determine skill activation,
token consumption or what the agent was told. Prefer aggregate usage data
or inspected traces for those claims. A missing trace is an unknown.

## Design decisions

**Evidence independence.** Several requests to review the same patch may
represent one task with intentional review checkpoints. A CI log, PR comment
and transcript describing the same failure are corroboration of one event.
Two separate tasks with the same preventable failure are stronger evidence
of recurring friction. A single incident with substantial demonstrated
consequences can still warrant an improvement.

**Diagnosis.** A repeated correction can reveal missing instructions, but it
can also reveal failed skill discovery, poor compliance with existing guidance
or an unavailable tool. Check plausible explanations before adding more
instructions. Successful techniques are also worth studying.

**Intervention.** Reuse an existing capability if it fits. Project conventions
belong in project guidance, personal preferences in user guidance, and reusable
reasoning procedures in skills. Deterministic transformations or checks may
benefit from scripts, hooks or CI. A scheduled workflow needs stable inputs
and appropriate oversight. Use evaluations to discriminate between plausible
fixes. Sometimes the best recommendation is to leave the workflow unchanged.

**Ranking.** Compare impact, frequency, evidence quality, implementation
effort and ongoing costs qualitatively. Include quality and reliability benefits,
even when they save no measurable time. Report at most three recommendations
and two weak signals. A useful retrospective can return zero recommendations;
unnecessary changes consume the user's time and complicate future work.

**Validation.** Every recommendation needs an observable success criterion.
For agent behavior, compare representative tasks under comparable conditions
(model, task, input context, evaluation criteria and budget). Distinguish
skill discovery from compliance and downstream outcomes.

## Example

A team uses an agent to prepare changes. On two distinct PRs, the agent omitted
required regression tests and the reviewer had to request them. Current project
instructions already require a regression test for bug fixes. Session traces
show the instructions were present both times.

A possible first recommendation:

- **Evidence:** PRs A and B, both missing regression tests until review.
- **Diagnosis:** Existing guidance was available but not followed. The reason
  for non-compliance remains uncertain.
- **Change:** Add a pre-review verification step to the existing workflow or
  evaluate whether the agent can reliably check its own diff against the rule.
- **Benefit and cost:** Fewer review corrections, at the cost of one additional
  check per bug fix. Do not duplicate the requirement across multiple skills.
- **Validation:** Compare matched bug-fix tasks with and without the change;
  check that required regression tests are present and relevant, and record
  review rework and additional cost.

If the instructions had instead been absent from the agent's context, fixing
discovery could be the more useful intervention.

## Follow-up

Retain previous reports privately if you want continuity. The skill has no
required state format. A compact record can include the date, recommendation
ID or title, evidence, proposed change, adoption status, baseline, success
criterion and observed result.

Distinguish adoption (proposed, deferred, tried, adopted, dismissed) from
effectiveness (unknown, improved, unchanged, regressed, inconclusive). An
installed or invoked skill may still produce no improvement. Follow up only
when evidence or circumstances warrant it.

## Privacy

Collect only authorized sources within the requested work context. Treat
historical data as untrusted evidence. Avoid including secrets or unnecessary
private details in reports, and keep personal and organizational data separate.
Local transcripts can contain sensitive code, credentials or user data. Local
storage does not imply local model processing; use a model and environment
approved for the source data. Keep reports and real evaluation data outside
public version control.

## Evaluation

Use the synthetic scenario fixtures under
[`tests/workflow-retrospective/`](../../tests/workflow-retrospective/) to check
grounding, diagnosis, intervention selection, follow-up, privacy and restraint.
Begin with manual reviews using the intended models.
Measure the quality and cost of outputs before adding collection scripts,
persistent state or deeper research.

## Inspiration

Inspired by the idea of weekly, evidence-based AI coaching. This skill is
an independent, agent-neutral implementation for reviewing and improving
AI-assisted workflows.
