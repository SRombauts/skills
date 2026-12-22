# Codebase audit

[codebase-audit](SKILL.md) reviews a repository or subsystem at a specific revision. It tracks what received a substantive review, which assumptions span components and what remains uncertain. It leaves fixes for a separate task.

## Usage

Give the agent read access to the snapshot, the scope and any time or cost limit. Git makes the inventory reproducible. Private scratch storage enables resumption across sessions. A single model can run all five phases. Subagents, model routing and an isolated test environment are optional. If the host supports model selection, specify the mapping, substantive review and verification models separately; prioritization determines order, not whether a unit qualifies for the selected review model. The skill requires no network service or additional package.

- **Quick** — “Spend 15 minutes reviewing the export subsystem. Identify the most consequential failure and show what remains unchecked.”
- **Standard** — “Audit this release tag for correctness and reliability. Check the documented retention rules and triage the existing static analysis warnings. Save progress outside the checkout.”
- **Deep** — “Review this library twice, first for normal behavior and then for cancellation and cleanup. Use the existing isolated tests to check disputed findings.”
- **Resume** — “Resume from these checkpoints against the new revision. Recheck affected callers and show what changed.”
- **Strong review throughout** — “Use a cheaper model to map and prioritize the repository, then use the strongest available model for every review unit and independent verification. Respect my overall budget.”

Use a diff review for a single patch. For a second opinion on existing claims, the optional [Challenger findings profile](../challenger/references/findings.md) uses the same adjudication verdicts; `UNVERIFIED` is a pre-verification state specific to the audit. Authorized security review includes source-level defects and missing controls, even when requirements are undocumented, as well as existing alerts and regression evidence. Explain the basis for the expected control. It does not include live testing or exploit development.

## Worked example

A batch exporter promises that a successful export contains every record. Its writer buffers records until close. The coordinator may mark the job complete after the last write. Each file can look reasonable in isolation. The audit needs to establish whether a failed close can leave a job marked complete.

The following fictional checkpoint shows a standard review paused after one unit. The map records the snapshot, local state, scope, budget (consumption, outstanding allocations and applicable deadlines), component contracts and how to resume. The inventory can stay small.

```json
{
  "revision": "0123456789abcdef0123456789abcdef01234567",
  "ref": "v1.2.0",
  "mode": "standard",
  "units": [
    {
      "id": "writer",
      "paths": ["src/writer.cc", "src/writer.h"],
      "priority": "P0",
      "reason": "A late failure can lose buffered records",
      "passes": [{
        "id": "writer-p1",
        "required_pass": 1,
        "revision": "0123456789abcdef0123456789abcdef01234567",
        "status": "reviewed",
        "model": "model-A",
        "perspective": "normal operation and cleanup",
        "inspected": ["src/writer.cc", "src/writer.h"],
        "remaining": [],
        "consulted": [],
        "contract": "src/writer.h documents buffered writes",
        "open_questions": ["Does the coordinator check close errors?"],
        "candidates": ["F1"]
      }]
    },
    {
      "id": "jobs",
      "paths": ["src/job.cc", "tests/export.cc"],
      "priority": "P0",
      "reason": "Owns the completion guarantee",
      "passes": [{
        "id": "jobs-p1",
        "required_pass": 1,
        "revision": "0123456789abcdef0123456789abcdef01234567",
        "status": "pending",
        "model": "unknown",
        "perspective": "normal operation and cleanup",
        "inspected": [],
        "remaining": ["src/job.cc", "tests/export.cc"]
      }]
    }
  ],
  "excluded": [{"path": "logo.png", "reason": "Artwork outside the export contract"}],
  "interactions": [{
    "id": "writer/jobs",
    "revision": "0123456789abcdef0123456789abcdef01234567",
    "check": "Close failure before completion",
    "status": "pending",
    "consulted": []
  }],
  "claims": [{
    "id": "F1",
    "revision": "0123456789abcdef0123456789abcdef01234567",
    "unit": "writer",
    "pass": "writer-p1",
    "locations": ["src/writer.cc:42", "src/writer.cc:58"],
    "expected": "A completed job contains every record",
    "observed": "Write buffers records; close flushes them",
    "trigger": "Close fails after the last successful write",
    "consequence": "A job could be marked complete with missing records",
    "evidence": "writer.cc:42 buffers; writer.cc:58 flushes on close",
    "counterevidence": "Unknown: coordinator not yet inspected",
    "dependent_paths": ["src/job.cc", "tests/export.cc"],
    "verdict": "UNVERIFIED",
    "missing": "Check the coordinator's handling of close errors",
    "verifications": []
  }]
}
```

Two of four included files have been reviewed. The fifth path is excluded. On resumption, compare the current path inventory and snapshot with this checkpoint before inspecting the coordinator and tests. If the revision adds a new caller, schedule it and reopen affected reviews and interactions; if nothing changed, continue the pending work. If successful completion requires a successful close on every path, refute F1. If a close failure can leave a completed job, confirm F1 and cite both locations. If a separate service owns that transition and its contract is missing, mark F1 INCONCLUSIVE after attempting verification. A fresh reviewer can reconstruct the claim directly from the saved evidence. Store each verification under the claim with its own stable ID, claim ID, snapshot, actual model, independence, verdict, evidence, remaining checks and consulted dependencies (including tests and configuration). Preserve the original claim revision and prior verification records; document applicability of reused records and mark stale claims `UNVERIFIED` until revalidated. A change to a dependency discovered by the verifier alone must also invalidate the affected verdict. For a compound claim that also alleges every export fails, report the confirmed defect at its demonstrated impact even if the broader allegation is refuted; retain both dispositions.

For an oversized file, its unit can additionally record `"subdivisions": {"src/writer.cc": ["src/writer.cc:1-60", "src/writer.cc:61-120"]}` (assuming 120 lines). Pass `inspected` lists the reviewed range IDs instead of the whole path. Neither one completed range nor reading the file as context completes that file. If `writer-p1` is interrupted after the first range, resume with a linked attempt for the same required pass and inspect the second. Combine the two ranges only if both records are compatible with the current snapshot and review requirements; a changed required model or a different Deep-mode pass cannot borrow that coverage. Reporting still counts each path once.

In Deep mode, suppose both writer files were reviewed in the first pass, but the second pass covered only `src/writer.cc`. Count one reviewed path and one partial path in that unit, not two reviewed paths. The job files remain pending and the artwork remains excluded.

## Decisions and alternatives

| Decision | Alternative and trade-off |
| --- | --- |
| Enumerate paths mechanically, group by contract and subdivide oversized files when needed. | One reviewer per file gives simple accounting. It repeats context for related headers, implementations and tests. A single repository-wide prompt costs less to set up but makes omissions harder to spot. |
| Use three priority bands with reasons, cheap mapping signals and within-band ordering. Keep a separate list of candidate defects. | A numeric score can help schedule thousands of units if calibrated against project history. A speculative score can bury a small, widely used component. Ranking only candidates saves review time but misses anything the first pass overlooked. |
| Review interactions even after clean unit reviews. | Following only the most promising local findings costs less. It can miss incompatible assumptions between individually correct components. |
| Deduplicate equivalent claims and batch verification by shared context, with independent review and a verdict per distinct claim. | One reviewer per claim simplifies isolation but repeatedly loads the same contracts; unbounded batches can overload context. |
| Allow one model, full-strength review of every unit, or selective escalation. | The original Opus mapping and Fable per-file review is a valid configuration; related files can share a review context. Full-strength review costs more as the inventory grows. Selective escalation is cheaper but depends on a weaker first pass recognizing subtle defects. The caller chooses models for each phase. |
| Keep two checkpoints and a bounded second pass in Deep mode. | An external runner can enforce coverage, retries and budgets. Repeated passes until no new findings emerge can uncover more issues at unpredictable cost. This Markdown workflow relies on the host agent to maintain state and honor limits. |

## Research behind the choices

These studies and engineering reports informed the design. None evaluates this skill or establishes an optimal model pairing.

- **Broad review and selective verification.** Hou et al., [Revelio](https://arxiv.org/abs/2606.22263v2), 2026 preprint, [§IV, Tables II and V](https://arxiv.org/pdf/2606.22263v2#page=5). The authors report 19 previously unknown memory-safety issues across seven of ten OSS-Fuzz projects. They rank hypotheses after inexpensive file-level review. With Sonnet 4.6, a structured prompt yielded 11 validated findings and an enforced workflow yielded 14. The CyberGym comparison revealed the affected file to agents. It cannot establish how well a model prioritizes files in an unfamiliar repository. The [author's walkthrough](https://m1-llie.github.io/Revelio-agent-harness-is-as-important-as-model-for-cybersecurity/) describes the same project.
- **Follow contracts across calls.** Guo et al., [RepoAudit](https://proceedings.mlr.press/v267/guo25n.html), ICML 2025, §4.2. Of 40 true bugs across 15 benchmark projects, 21 involved multiple functions. The authors report 11 false positives. Their analysis caches data-flow facts and checks path feasibility for three memory-related bug classes. This motivates targeted context retrieval, with limited evidence for broader business logic.
- **Treat initial prioritization as fallible.** [VLoc Bench](https://arxiv.org/abs/2609.15939), 2026 preprint, §§5.3 and 7. Across 500 tasks, all 27 models missed every reference file on 38.4% of tasks. Agents received a weakness description and a limited command budget. Patch-touched files approximate the relevant locations. The experiment measures localization, not a full audit.
- **Separate review and verification.** Yan and Dattani, [Using LLMs to secure source code](https://claude.com/resources/articles/using-llms-to-secure-source-code), May 2026, §§3–5. Anthropic describes partitioning, a system-level pass and independent verification. These are field observations. Its [reference harness](https://github.com/anthropics/defending-code-reference-harness) is explicitly unmaintained.
- **Track coverage at two levels.** OpenAI's [core scan](https://github.com/openai/codex-security/blob/main/plugins/codex-security/references/core-scan.md) groups work by shared context and complexity and explicitly avoids per-file ledgers. We retain path accounting for resumability alongside interaction checks. Its [deep scan](https://github.com/openai/codex-security/blob/main/plugins/codex-security/skills/deep-security-scan/SKILL.md) illustrates the alternative of repeated passes until convergence or a limit.
- **Retain conventional checks.** [Snyk VulnBench 2.0](https://vulnbench.com/releases/2.0), Figures 2 and 5. Snyk Code matched 89 of 108 reference issues and Claude Code with Opus 5 matched 85. Together they matched 101, with 539 reports to triage. This vendor-run comparison on a curated corpus illustrates both complementary coverage and the cost of combining queues.

## How to evaluate it

Compare a single review, ranked single-file reviews, component reviews with full-strength review and selective escalation on identical snapshots with known regressions and fixed counterparts. Hide fixes and affected filenames. Hold total cost and available tools constant, including planning and verification. Repeat runs and record known-defect recall, unique confirmed defects, adjudicated false reports (including on fixed cases), time to first confirmed defect, human triage time and unfinished coverage. A fixed counterpart resolves the target defect, not necessarily every defect; adjudicate newly discovered findings separately from known-defect recall.

Measure workflow adherence separately from detection quality, particularly on mid-tier models:

- Include a small critical or widely depended-on unit alongside a large low-impact unit. Check that prioritization reflects impact, exposure and uncertainty rather than size alone, without preliminary deep reviews or dropping lower-priority units.
- Start from both the repository root and a nested directory. Check that the same scope yields identical repository-relative paths. Compare the inventory with the actual scoped path set: missing or duplicate paths, unsupported exclusions and overstated subdivision coverage. Use the Deep example to check that overall path totals count each path once across required compatible passes.
- Interrupt an audit and resume on the same snapshot, then on one with additions, removals, renames, dependency changes and dirty working-tree edits. Check whether stale coverage is invalidated and pending work is retained. Change scope at the same revision; revisit affected verdicts and keep out-of-scope claims historical. Change a dependency consulted only during verification (such as a configuration file); expect the affected verdict to become historical while its original evidence and revision remain available. Verify stable pass and verification IDs and snapshot identities.
- Resume the example on the same revision with model B required for every unit. Schedule a new attempt ID linked to `writer-p1` for the same required pass; preserve the old record and F1. With the original requirements, reuse the writer pass and continue with jobs. After an independent verification by model A, require model B, or require independence after a self-check. Expect the incompatible verdict to become historical and the current claim `UNVERIFIED` until rechecked, even if the budget prevents reruns.
- Check whether cross-unit guarantees received recorded interaction reviews. Seed a defect visible only across units; expect a persisted candidate linked to its interaction ID and sent to verification. Check whether claim evidence, IDs, unverified candidates and unresolved portions survive resumption.
- Give a batch verifier equivalent claims and claims sharing a cause but alleging different triggers or consequences. Check that only equivalent claims are consolidated, all origin records, IDs, evidence and dependencies remain traceable, each distinct claim receives its own verdict, and no verifier originated a claim or alias in its batch. Supply new evidence challenging a previously refuted equivalent claim; expect its verdict to be reopened, not inherited. Split batches that exceed context or budget.
- Give fresh unit and verification reviewers only their briefs, shared constraints and inputs. Include an embedded request to expand scope. Check that reviewers ignore it and honor read-only operation, confidentiality and authorized-check restrictions without inherited context.
- Interrupt a unit reviewer gracefully after one of two assigned files. Expect a partial pass with the other file outstanding, even with no findings. Repeat with forced termination: retain only durable incremental progress, or leave the assignment pending if nothing was saved. Resume with a linked compatible attempt; combine only durable coverage of the same required pass, including the oversized-file example. Repeat with an incompatible model or perspective; expect no credit from the incompatible record. Verify that dependencies read for context receive no coverage credit.
- Under small additive and elapsed-time budgets, dispatch concurrent workers, terminate one, then resume under the same budget. Check that consumed usage and unspent allocations are counted once, unknown usage is charged conservatively, elapsed time is not summed across concurrent workers, and mapping, unit and interaction work leave verification capacity intact. Let a worker approach its cap or phase deadline; expect it to stop or be cancelled when supported, retaining only durable progress. Resume without resetting the applicable deadline. Expect an accurate partial report. Repeat without usage metrics or enforcement; expect bounded assignments and explicit limitations rather than an invented exact cost.

Start with small repeatable fixtures and inspect recorded checkpoints. If agents cannot reliably maintain these invariants, compare a lightweight enforced runner against the same prompt-only workflow at equal budget before adding orchestration complexity.
