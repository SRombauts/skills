# Anti-slop evaluations

Run from the repository root with Git and Python 3.10+ (standard library).
The runner uses the [existing bilingual benchmark](../tests/anti-slop/benchmark/README.md).
Its original scripts and four-way comparison remain available.

## Quick start with GLM (internal endpoint)

On a machine with access to your GLM deployment, start with a single-model
smoke test. The internal gateway must expose a Chat Completions-compatible
endpoint and return token usage. Get the exact model ID, endpoint (including
the completion path), and authentication requirements from your administrators.

From a checkout of this repository, create a local config:

```sh
work=$(mktemp -d)
cp evals/example.json "$work/models.json"
```

Edit only the `glm` entry in that copy: replace the example model ID and
endpoint with those of your deployment. Keep `"protocol": "chat"`, set a supported
output-token limit (`max_tokens` or `max_completion_tokens`), and export your
existing internal API token as `GLM_API_KEY`. Never put credentials in the
JSON file. Use only endpoints approved for your environment.

Preview the default five bilingual cases (10 requests), then run them:

```sh
python3 -m evals run --config "$work/models.json" --models glm
python3 -m evals run --config "$work/models.json" --models glm \
  --directory "$work/run" --execute --limit 10
python3 -m evals check "$work/run"
python3 -m evals blind "$work/run" "$work/review"
```

The smoke test compares the frozen anti-slop baseline with the skill at HEAD.
To compare against no skill instead, add `--variants none candidate` to both
run commands. For a different committed skill revision, see the baseline and
candidate options below. If interrupted, repeat the execution command with
`--resume` and the same revisions.

Review the five anonymous groups in `$work/review/groups.jsonl` using the
grading instructions below. Save the grades locally and generate the report:

```sh
python3 -m evals report "$work/run" "$work/review" "$work/grades.jsonl"
```

Increase to `--profile pr --limit 60` with a fresh run directory if the smoke
test is useful. This direct mode tests the model's writing with the skill
loaded, not whether Cursor or another coding agent discovers and uses the
skill correctly. Use agent mode for that separate question.

## Preview

```sh
python3 -m evals run --config evals/example.json --models glm qwen
python3 -m evals run --config evals/example.json --models claude --suite scenarios
```

Preview validates the selected suite and prints one JSON request per line.
It needs no keys. The following counts are **per model** for the rewrite suite.

| Profile | Cases | Variants | Trials | Requests |
|---|---:|---|---:|---:|
| smoke (default) | 5 | baseline, candidate | 1 | 10 |
| pr | 15 | baseline, candidate | 2 | 60 |
| full | 50 | none, baseline, candidate | 3 | 450 |

Use `--cases fr-19 en-24`, `--repeat 2` or `--variants none candidate` to override
the defaults. Trial numbers appear after # in repeated case IDs.
`--suite scenarios` uses all six drafting and rewriting tasks plus five
candidate-only negative controls in agent mode. Profiles still select variants and trials.
Use separate directories for the two suites.

## Run a model directly

Copy [example.json](example.json) outside the repository. Set the exact model IDs,
trusted endpoints and generation settings for your deployments. Export the keys in
the named environment variables. Only put variable names in the config, which is
saved in full with results. Select models explicitly or run every configured model.

- `chat` expects a Chat Completions endpoint with usage counts, e.g. OpenAI or
  a compatible GLM or Qwen gateway.
- `messages` expects Anthropic Messages with usage counts. Set `max_tokens`.
- Use HTTPS or loopback HTTP. Keep the output cap appropriate to the model's
  reasoning budget. Incomplete model responses (including truncation) retain their
  partial text, failure reason and token usage and count as invalid, without
  stopping the run. Transport or malformed API responses still stop the run.

```sh
python3 -m evals run --config /tmp/models.json --models glm qwen \
  --profile pr --baseline origin/main --candidate HEAD \
  --directory /tmp/compare --execute --limit 120
python3 -m evals check /tmp/compare
```

Only committed files are evaluated. The candidate uses `skills/anti-slop` at HEAD
by default. The baseline uses the frozen copy under `tests/anti-slop/baseline` at
the candidate revision unless you pass a ref containing `skills/anti-slop`.
Compare an ablation by committing it on a branch and passing the two refs.
`none` sends just the user prompt. Direct comparisons supply SKILL.md and both
references in the system prompt. This measures writing with the full context.
Activation and routing are unavailable, and actual agent costs may differ.

Execution sends prompts and selected skill text to configured endpoints.
`--limit` caps the planned request count, including completed requests on resume.
It is not a monetary cap. Calls run serially. After an interruption repeat the
same command with `--resume`. The runner checks the manifest, fixtures and saved
rows before skipping completed jobs. An interrupted, unrecorded call may be
billed again. A complete final JSONL record without a newline is safe to resume.
An incomplete or malformed record stops resume before any requests; inspect and
repair the file rather than silently dropping data. Keep results and local
settings outside version control.

## Run a coding agent

Use `--mode agent` for discovery, reference reads and tool costs. Supply a
host-specific executable implementing the [JSON contract](../tests/anti-slop/benchmark/README.md#running-models).
Set `agent` to the host and adapter versions and replace each model's settings with
the adapter's settings. The manifest binds the adapter command and resolved
executable contents by hash. Update the version in `agent` whenever scripts,
modules or dependencies behind that executable change; the runner cannot fingerprint
the adapter's entire environment. Resume rejects different fingerprints or config. For example, with your own adapter installed:

```sh
python3 -m evals run --mode agent --config /tmp/agent.json --models codex \
  --suite scenarios --directory /tmp/scenarios --execute --limit 17 \
  -- /absolute/path/to/adapter
```

Each invocation receives an additional `skill_path` relative to `skill_revision`
(null for none). Stage that directory alone in a fresh workspace using the
host's native discovery mechanism. Give the agent only the prompt. Keep fixtures,
expected answers, repository instructions and prior sessions out of reach.
Report observed loads and total usage across all calls. A host without traces
cannot reliably measure activation. The adapter owns isolation and model selection.

## Use manual model sessions

Use batch export when you can access a model through a chat interface or a host
without a compatible API or evaluation adapter. Export and collection make no
model calls. Create a local JSON config with the actual host, model IDs and
settings, for example:

```json
{
  "agent": "Your chat or agent host and version",
  "models": {
    "small": {"id": "deployed-model-id", "settings": {"reasoning_effort": "low"}}
  }
}
```

Compare the current skill against no skill on five smoke cases, twice:

```sh
python3 -m evals export --config /tmp/manual-models.json --models small \
  --variants none candidate --repeat 2 --directory /tmp/manual-run
```

The export uses the same suite, cases, revisions and variants as `run`.
It produces four batches and expects 20 answers in this example. The private
`batches.json` maps each opaque directory ID to model, variant and trial.
Use `--batch-size 1` for one task per fresh session or a larger limit for
shorter batches. By default, each model, variant and trial has one batch.
Each directory contains a `tasks.json` packet with only the batch ID, writing
instructions and prompts. No skill is represented by empty instructions.
Both language references are included with the skill, as in direct mode.

Use a fresh session per batch with the specified model and settings. Give it
only its packet, using the same wrapper for every variant:

> Apply the instructions (if empty, use only each prompt) to each task separately.
> Return only the requested prose per case. Provide a JSON object with the
> original batch ID and answers mapping each task ID to its exact answer.

Save the response as `answers.json` beside its `tasks.json`. Example shape:

```json
{"batch_id":"copy-exact-batch-id","answers":{"en-1#1":"The queue is empty."}}
```

Include every task ID exactly once, with a string answer (an empty string counts
as invalid). Do not expose the index, other variants, expected answers or results
to the writing model. The same model and trial use matching randomized task order.
When all packets have answers, collect and review:

```sh
python3 -m evals collect /tmp/manual-run
python3 -m evals check /tmp/manual-run
python3 -m evals blind /tmp/manual-run /tmp/manual-review
```

Collection verifies the manifests, packets and complete answer sets before
writing results. Preserve the Git revisions and all batch files. Resume manual
generation by filling only unfinished packets. Collection does not overwrite
existing results. Continue with the usual manual or automated grading and report.

Manual batches measure writing under the chosen host's instructions; the host
and model settings are recorded as declared, without independent verification.
Tasks within one session are correlated and may influence later answers. For
independent requests use direct mode or a fresh manual session per task. Use
agent mode for skill discovery and
routing. Batch mode excludes negative activation controls and records token
usage, call count, latency and activation metrics as unavailable (`null` in JSON,
`n/a` in Markdown).

## Review and compare

`check` lists damaged literals, edits to clean controls and failed trace checks.
It cannot verify semantic preservation. For a blind review, run:

```sh
python3 -m evals blind /tmp/compare /tmp/review
```

Give a human or an independent agent only `groups.jsonl` and the
[rubric](judge.py). Keep the key and unblinded checks private.

For manual grading, use a separate file without a judge manifest. Record one
JSON line per group with its original group ID and one rank per letter, e.g.
`{"group":"copy-id","ranks":{"A":1,"B":null}}`. Rank 1 is best, ties are allowed,
and null rejects invalid answers. Always assign null to letters in an optional
`invalid` list (incomplete responses). Alternatively, send the anonymous groups to a
separate model (one paid request per group):

```sh
python3 -m evals judge /tmp/review/groups.jsonl /tmp/grades.jsonl \
  --config /tmp/models.json --model claude --execute --limit 60
python3 -m evals report /tmp/compare /tmp/review /tmp/grades.jsonl
```

Each judge response must include positive integer input and output token counts.
Invalid usage stops grading before that grade is saved. After fixing the cause,
rerun the same judge command with `--resume`. Resume validates and skips saved
grades. The request limit still covers the full set of groups. An unrecorded
request may be billed again.

Keep `grades.jsonl.manifest.json` alongside the automated grades for both resume
and reporting. It records the judge settings and hashes of the rubric and groups.
Preserve the original group and key order. The report reconstructs the prompts,
labeled answers and incomplete flags from the run and key, checks them against
the judge manifest, and verifies each grade against that manifest. Manual grades
rely on the reviewer matching the group IDs.

Check automated rankings by hand, especially for French and factual changes.
The report rejects grades that accept damaged literals. You can correct ranks
without changing the judge metadata. Use `--json` for machine-readable results
and negative control outputs. Judge usage is recorded separately in the grades.

Compare wins, ties and losses only among valid pairs. Inspect invalid counts,
clean edits and individual regressions alongside cost for each model and language.
Repeated trials of one case do not represent independent tasks.

## Experiments

- [Anti-slop versus no skill](experiments/no-skill-pilot.md): a bilingual,
  two-model manual batch pilot with two trials.

## Offline tests

```sh
python3 -m unittest discover -s tests/anti-slop/benchmark
python3 -m unittest evals.test_evals
```

The integration tests use a loopback HTTP stub and a subprocess stub.
