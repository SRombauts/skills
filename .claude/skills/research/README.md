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
| Isolate long searches and return a short, sourced summary. | Anthropic’s [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) describes separate context windows and external notes. [Xue et al., ACL 2026](https://aclanthology.org/2026.acl-long.160/) found that newly retrieved documents can distract search agents. Their experiments evaluated context refinement, so the case for delegation here is an engineering inference. |
| Split broad questions into independent tracks. | Anthropic’s [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) reports a 90.2% relative improvement on an internal evaluation. The team also reports substantial token costs. Keeping the lead’s context small can increase total token use across agents. |
| Keep sequential work together and budget for coordination. | [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296) and the [Google Research overview](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) show that coordination depends on the task. On BrowseComp-Plus, decentralized coordination gained 9.2% relative to a single agent while centralized coordination gained 0.2%. Sequential planning suffered in their tests. |
| Track missing evidence and follow up selectively. | [Zhang et al., Argus](https://arxiv.org/abs/2605.16217) use a trained navigator and an evidence graph. The average gain over their raw searcher rose from 5.5 points with one searcher to 12.7 with eight across eight benchmarks. This skill borrows the gap-checking step using simple notes. Those scores apply to their trained system. |

## Implementations that informed the design

- [Google Gemini DemoLab — deep-research](https://github.com/google-gemini/demolab/blob/main/skills/deep-research/SKILL.md) inspired the orientation search, bounded work per researcher, and fallback for agents without delegation.
- [samber/cc-skills — deep-research](https://github.com/samber/cc-skills/blob/main/skills/deep-research/SKILL.md) inspired one Markdown file per research track. The lead can revisit a disputed detail without loading every search result.
- [Parallel — parallel-deep-research](https://github.com/parallel-web/parallel-agent-skills/blob/main/skills/parallel-deep-research/SKILL.md) illustrates asynchronous research and file-based handoff through an external service. This skill uses the host's existing tools and has no Parallel dependency.

## How to evaluate the defaults

Two or three initial researchers and eight search queries per track are starting heuristics. To test them, repeat the same questions with direct search, one delegated researcher, and several independent researchers. Hold the model, available tools, and total budget constant. Compare verified unique findings, citation accuracy, missed counterexamples, elapsed time, peak lead context, and total tokens across agents. Record unavailable metrics as unknown.
