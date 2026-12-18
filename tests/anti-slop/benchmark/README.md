# Anti-slop comparison

From this directory, run `python3 -m unittest` and `python3 run.py` offline.
The preview validates both fixture files, then prints 400 JSON lines for
25 parallel cases in each language, GLM 5.2, Qwen 4.0 and four variants. Unicode
is intentional for French spellings, punctuation and literal preservation.
Keep the [original French regression suite](../french.json) separate.

The prompt is in English even for French text. Some cases supply reviewer
context or a glossary outside the text to edit. These short rewrites test
implicit activation. The supplemental suite below checks drafting and routing;
neither suite measures audits or long documents.

## Running models

Provide an executable adapter for your agent host and a JSON configuration
with the actual candidate commit, agent host/version and model IDs, sampling
settings and budgets. Example (replace the illustrative values):

```json
{
  "agent": "Your agent host and version",
  "candidate_revision": "0000000000000000000000000000000000000000",
  "models": {
    "GLM 5.2": {"id": "deployed-glm-id", "settings": {"temperature": 0.2, "max_tokens": 2048}},
    "Qwen 4.0": {"id": "deployed-qwen-id", "settings": {"temperature": 0.2, "max_tokens": 2048}}
  }
}
```

`python3 run.py --config config.json --directory /tmp/rewrite-run -- /absolute/path/to/adapter`
makes 400 potentially billable calls in a new directory. Keep both model labels
exactly as shown. For a different model set, use the [evaluation CLI](../../../evals/README.md).
The runner saves
`manifest.json` (configuration, pinned revisions, fixture/matrix hash and run ID)
and `results.jsonl` (one record per request, bound to the manifest hash).
Do not combine runs or hand-edit results. Failed runs retain partial results,
but grading requires a complete run.

For each invocation, read one JSON object from stdin with model, variant,
prompt, model_config, agent and skill_revision (null for none). Verify that the
deployed model, settings, agent and skill checkout match the requested values.
Use a fresh session with only the chosen writing skill available for normal
discovery. Submit only prompt; do not expose the fixture or expected answer.

- none uses no writing skill.
- baseline uses the frozen previous runtime files in [../baseline](../baseline)
  from candidate_revision. Stage only that folder as the anti-slop skill for this
  variant; it is intentionally outside normal skill discovery.
- candidate uses skills/anti-slop from candidate_revision.
- qiaeru uses [Writing Human Prose](https://github.com/qiaeru/skill-human-prose/tree/a5cfc820bf6a30b91477b4f1569d2f497760a81b/skills/writing-human-prose).

Keep settings and budgets identical across variants of the same model. Return
one UTF-8 JSON object on stdout, for example:

```json
{"output":"La file est vide.","input_tokens":1200,"output_tokens":16,"model_calls":2,"reasoning_tokens":10,"skill_activated":true,"languages_read":["fr"]}
```

Count total input and output tokens across all model calls, including cached
input, repeated context and reference reads. Count reasoning tokens within
output_tokens when reported by the host; reasoning_tokens is the subset, or
null if unavailable. Do not mix different accounting conventions across
variants. Count model calls and report activation from the trace (the skill
body was actually loaded, not just its discovery metadata). Report distinct
language references observed in the trace, or an empty list if none were read.
Never infer activation or routing from output language. Preserve the exact
output, including formatting. Send logs to stderr. A nonzero exit, invalid
response or 300 s timeout stops the run.

## Blind review

`python3 blind.py /tmp/rewrite-run /tmp/review` validates all results against
the current fixtures, manifest and recorded metrics. It shuffles the 100
case/model groups and randomizes the four labels within each group. Each
output appears once per group. No variant or model labels enter
`groups.jsonl`; keep the matching `key.jsonl` private until scoring is complete.
Each export uses new opaque group IDs.

For each group, give reviewers only the prompt and the four outputs. Reject
any changed fact, invented claim, altered test status, damaged protected
content or failure to deliver the requested format. Rank the remaining texts
by naturalness, with 1 best and up to 4 worst; assign equal ranks to equal
quality. Use null for invalid outputs. Accept equivalent wording for changed
cases. The runner compares counts of inline code and simple Markdown link
targets; check meaning, placement, formatting and other protected content by
hand, including units, terminology and strength of recommendations.

Record one JSON line per group with its exact ID and all four ranks, e.g.:

```json
{"group":"copy-the-id-from-the-group","ranks":{"A":1,"B":2,"C":1,"D":null}}
```

Then run `python3 score.py /tmp/rewrite-run /tmp/review/key.jsonl grades.jsonl`.
The report separates invalid outputs (including semantic failures) from
naturalness wins/ties/losses among valid pairs. It includes clean controls,
activation, routing, literal failures, token totals, calls and median elapsed
seconds (including adapter startup). The primary comparison is candidate vs
baseline independently by model and language; none and qiaeru are secondary.

- Target zero semantic and literal failures, 100% correct activation/routing
  and no additional clean-text edits relative to baseline.
- Treat clean controls separately; identical correct outputs are ties. With
  only five clean controls per language, a single change is 20%.
- Prefer candidate only if it improves preservation or naturalness enough to
  justify its measured token/latency cost. Report raw counts and separate
  invalid pairs rather than forcing them into the naturalness denominator.
  If outcomes are comparable, prefer the smaller baseline. These are decision
  criteria, not results; the sample is too small for strong statistical claims.

## Supplemental drafting and activation checks

Run `python3 run.py --suite scenarios` to preview a separate 58-request suite:
six practical writing tasks on both models and all four variants (48 requests),
plus five negative activation controls on the candidate and both models (10
requests). They cover drafting from engineering facts, review disagreement,
target-language routing, a multi-paragraph rewrite with English identifiers,
and a genuinely bilingual release note.

Run the suite with the same config/adapter contract and its own directory:

`python3 run.py --suite scenarios --config config.json --directory /tmp/scenario-run -- /absolute/path/to/adapter`

Use the same blind and score commands with the scenario run directory. The
manifest identifies the suite. There are 12 positive review groups; their
draft and rewrite scores are separate from the primary 400-case results.
Check content against the prompt and the expected criteria in
[scenarios.json](scenarios.json); drafting cases have no automatic literal or
clean-text score, so verify their constraints manually.

The negative controls are excluded from blind preferences and reported
separately by score.py. Inspect their outputs for task correctness and traces
for activation or reference reads; expect neither activation nor reads.


- Return only the Python expression that sorts a list named tickets.
- Extract the HTTP status from "MR check failed: HTTP 503". Return only JSON.
- Calcule 8 * 12 et renvoie uniquement le nombre.
- Donne uniquement la commande Git pour afficher le dernier commit.
- Implement a ticket requiring a Python function, returning only code.
