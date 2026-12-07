# Research

Use [research](SKILL.md) to investigate an AI topic, trace a lab announcement to the underlying paper, or find an existing Agent Skill. The [source directory](references/sources.md) covers scholarly venues, labs, repositories, and marketplaces.

Use an agent with web search and page-reading access. Subagents and writable files are optional. The host controls which tools are available.

## Example requests

- **Quick** — “Find the published version of this preprint and the authors’ introductory post.”
- **Standard** — “Review the evidence on context compression in search agents. Check which baselines the studies used.”
- **Deep** — “Does multi-agent debate improve code review at a fixed token budget? Find controlled studies, lab reports, and reusable skills. Include negative results.”

The agent chooses a mode automatically unless you specify one in the request. These labels describe search strategies. They require no CLI flags.

## Why the workflow works this way

| Design choice | Evidence and limits |
| --- | --- |
| Isolate long searches and preserve evidence in notes. | Anthropic’s [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) describes separate context windows and external notes. [Xue et al., ACL 2026](https://aclanthology.org/2026.acl-long.160/) found that newly retrieved documents can distract search agents. Their experiments evaluated context refinement, so the case for delegation here is an engineering inference. |
| Split broad questions into independent tracks. | Anthropic’s [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) reports a 90.2% relative improvement on an internal evaluation. The team also reports substantial token costs. Keeping the lead’s context small can increase total token use across agents. |
| Keep sequential work together and budget for coordination. | [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296) and the [Google Research overview](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) show that coordination depends on the task. On BrowseComp-Plus, decentralized coordination gained 9.2% relative to a single agent while centralized coordination gained 0.2%. Sequential planning suffered in their tests. |
| Track missing evidence and follow up selectively. | [Zhang et al., Argus](https://arxiv.org/abs/2605.16217) use a trained navigator and an evidence graph. The average gain over their raw searcher rose from 5.5 points with one searcher to 12.7 with eight across eight benchmarks. This skill borrows the gap-checking step using simple notes. Those scores apply to their trained system. |

## Selecting sources and coordinating searches

- **Prioritize candidates before full reads.** [Sharifymoghaddam and Lin, Findings of ACL 2026, Table 2](https://aclanthology.org/2026.findings-acl.1289.pdf) report that reranking 50 candidates with five documents returned per search improved BrowseComp-Plus recall from 61.43% to 74.86% and accuracy from 51.20% to 63.35% for gpt-oss-120b at high reasoning effort. Reranking costs compute. Our lightweight shortlist uses qualitative criteria and still needs evaluation.
- **Check versions.** [Kim et al., v1](https://arxiv.org/html/2512.08296v1) studied 180 configurations across four benchmarks. [Version 3](https://arxiv.org/html/2512.08296v3) covers 260 across six. Record the revision behind each number to keep comparisons reproducible.
- **Parallelize independent tool calls.** [Anthropic’s engineering report](https://www.anthropic.com/research/multi-agent-research-system) reports up to 90% less elapsed time on complex queries when combining parallel researchers and parallel tool calls. Their experiment leaves the contribution of each change unclear.
- **Coordinate selectively.** [Kim et al., Figure 2](https://arxiv.org/html/2512.08296v1) report a 35% relative decline for independent agents on BrowseComp-Plus. Our proposed handoff shares a source and an open question after initial discovery. Its effect remains unmeasured.

## Implementations that informed the design

- [LangChain Deep Agents — web-research](https://github.com/langchain-ai/deepagents/blob/main/libs/code/examples/skills/web-research/SKILL.md) illustrates distinct scopes and file-based handoffs. We keep a shared query allowance across tracks.
- [Tavily — tavily-research](https://github.com/tavily-ai/skills/blob/main/skills/tasks/tavily-research/SKILL.md) illustrates how a single researcher can batch queries when delegation is unavailable. This workflow uses the host’s own search tools.

- [Google Gemini DemoLab — deep-research](https://github.com/google-gemini/demolab/blob/main/skills/deep-research/SKILL.md) inspired the orientation search, bounded work per researcher, and fallback for agents without delegation.
- [samber/cc-skills — deep-research](https://github.com/samber/cc-skills/blob/main/skills/deep-research/SKILL.md) inspired one Markdown file per research track. The lead can revisit a disputed detail without loading every search result.
- [Parallel — parallel-deep-research](https://github.com/parallel-web/parallel-agent-skills/blob/main/skills/parallel-deep-research/SKILL.md) illustrates asynchronous research and file-based handoff through an external service. This skill uses the host's existing tools and has no Parallel dependency.

- [199 Biotechnologies — deep-research](https://github.com/199-biotechnologies/claude-deep-research-skill/blob/main/SKILL.md) links claims to stored evidence. We use a source locator and support label for decisive claims in the existing Markdown notes. Separate JSONL files and a validation pipeline would add overhead to small reviews.
- [K-Dense — literature-review](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/literature-review/SKILL.md) distinguishes retrieved records from underlying studies. We group reports by experiment and check the provenance of each result. Formal screening and PDF generation would require additional work and dependencies.
- [ByteDance DeerFlow — deep-research](https://github.com/bytedance/deer-flow/blob/main/skills/public/deep-research/SKILL.md) scales effort with uncertainty, freshness, scope, and consequences. We use these factors to decide whether to spend the remaining queries.

## How to judge independent evidence

Suppose two researchers find a preprint, its conference version, a lab blog, and an external analysis of the same output logs. All four reports trace to one experiment. The external analysis can check the arithmetic. A separate team rerunning the comparison on the same benchmark adds a second experiment, with limited evidence about other tasks. If that team used twice the token budget, its result gives only partial support for a claim about equal-cost performance.

A working note can capture all of this in one line per result.

> Equal-cost improvement | Study B, Table 2 | Partial support | Independent rerun, same benchmark | Token budget doubled | Check the matched-budget ablation.

Independence and quality answer different questions. A well-controlled original study may provide stronger evidence for a specific claim than several independent runs with mismatched baselines. Keep unknown provenance explicit and preserve disagreements.

## What changed after the December 2026 pilot

We tried four search queries per condition on one question about delegation for web research. Direct search found four references new to our earlier review. One generalist returned two familiar sources. Two specialists found two new sources between them. Direct search also found one of those two, FS-Researcher. Only the handoff specialist found *Facts Without Rules*. The prompts, prior context, and selection criteria differed. We had no per-agent token counts. This trial motivated more varied assignments and gives no reliable ranking of the modes.

| Finding | Decision |
| --- | --- |
| [Zhu et al., FS-Researcher, ACL 2026, §4.2, Table 5](https://aclanthology.org/2026.acl-long.288.pdf) report a RACE score of 52.76 for the full system and 48.69 after replacing structured notes with a flat note and removing progress files. The ablation changes both features. | Keep source records, queries, and open questions in each track’s file. A single file per track avoids a separate bookkeeping step. |
| [Wang et al., Facts Without Rules, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.422/) observed privacy constraint retention falling from about 0.80 to 0.57 under a 25-word handoff while facts largely survived. Scientific caveats were outside the experiment. | Remove the handoff word target. Keep qualifiers beside numbers, retain original wording when useful, and give the lead a direct route to the source. Applying this to scientific evidence is a precaution. |
| [From Delegation to Coordination](https://arxiv.org/abs/2611.17041) studies learned coordination, redundant searches, and slow branches. | Give researchers distinct questions and accept partial evidence when a track reaches its budget. Track total work separately from elapsed time. |
| [AgentSwing, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.750/) explores alternate context-management branches at selected steps. [AgentWebBench, ICML 2026](https://proceedings.mlr.press/v306/zhong26n.html) finds coordination with website agents often trails centralized retrieval in a different setting. | Keep a small reserve for targeted follow-up. Prefer checking a decisive source directly when that resolves a gap. |

### Follow-up on handoff fidelity

Two isolated researchers received the same question and the same two sources, FS-Researcher §4.2 and the Facts Without Rules abstract linked above. One returned a short narrative. The other returned structured evidence, including all 20 score cells from Table 5 and the judge agreement statistic from the second paper. Both retained the budget caveat. This single comparison varied the handoff instructions and output length together. It motivates checking factual retention alongside cost. It did not evaluate either complete workflow.

### Example of a researcher handoff

- **Source** — [FS-Researcher](https://aclanthology.org/2026.acl-long.288/), Zhu et al., ACL 2026, §4.2, Table 5. Full text checked.
- **Evidence** — DeepResearch Bench, RACE score. Full system 52.76, flat note without progress files 48.69. Calculated difference 4.07 points, with the same round allowances for both variants.
- **Limit** — The experiment cannot isolate the effect of splitting notes across files. The optimal number of researchers remains open.

For papers, link the abstract and keep short attributed quotations when wording matters. A full abstract can go in the working notes when reuse is permitted and it adds value. Copying every abstract consumes context and can omit details found only in methods or tables. The final response still synthesizes the evidence for the reader.

### Deferred choices

- **A dedicated critic and a separate writer on every run** would add model calls and duplicate context. Assign a counterexample search to an existing researcher and let the lead write. Revisit a separate writer for long reports.
- **Large parallel teams, learned routing, and evidence graphs** add coordination, compute, or infrastructure. Start with two complementary tracks and add a third only for an uncovered question.
- **Separate plan and gap files for every search** add file operations and synchronization. Keep those fields in the track notes until the investigation spans enough sessions to justify a shared index.

## How to evaluate the defaults

Two initial researchers for broad reviews and eight search queries shared across tracks are provisional defaults. The shared allowance keeps adding a researcher from automatically multiplying the search budget. Page reads and model tokens still carry costs. To test them, repeat the same questions with direct search, one delegated researcher, and several independent researchers. Hold the model, available tools, and total budget constant. Compare verified unique findings, citation accuracy, missed counterexamples, elapsed time, peak lead context, and total tokens across agents. Record unavailable metrics as unknown.

### Checks for the next benchmark

Before running the comparison, label a small fixed corpus with expected experiment groups, decisive facts, and caveats. Include a duplicate publication, a reanalysis, a fresh rerun, a contradictory result, and a case with unknown provenance.

- **Independence** — Count duplicate reports mistaken for replications and distinct experiments incorrectly merged. Check unknown cases separately.
- **Traceability** — Divide decisive claims with a verified supporting locator by all decisive claims. Check that the cited passage supports the stated scope.
- **Fidelity** — Count expected facts retained with their required caveats, divided by all expected facts. Record incorrect additions separately.
- **Marginal value** — Record which verified studies or material counterexamples each track alone found, plus search calls and source reads. Two researchers finding the same study add no new experiment.

Report raw counts with denominators. Mark empty denominators as unavailable. Compare repeated runs at similar cost before adjusting defaults.
