# Anti-slop versus no skill (pilot)

This experiment measures the incremental benefit of loading anti-slop on two
smaller models. It is an exploratory manual batch run, not a provider API or
agent discovery benchmark.

## Setup

- Candidate: [4e5347b](https://github.com/SRombauts/skills/commit/4e5347b11bc50a24b6f55b7fd059ed482dc0d9ad)
  (unchanged anti-slop runtime files).
- Models: GPT-6.1 Terra and GPT-6 Luna, low reasoning effort, ChatGPT Work Mode.
- Eight English and eight French cases, including four clean controls.
- Two trials, eight fresh model sessions, 16 tasks per session. Matched task
  order across variants within each trial.
- Neither condition received the reference answers. The candidate received
  SKILL.md and both language references; the control received the same task
  prompts without anti-slop.
- An independent reviewer graded 64 anonymized pairs with the evaluation rubric.
  All 128 answers passed the mechanical checks.

Example config:

```json
{
  "agent": "ChatGPT Work Mode isolated manual model sessions (batch pilot)",
  "models": {
    "terra": {"id": "gpt-6.1-terra", "settings": {"reasoning_effort": "low"}},
    "luna": {"id": "gpt-6-luna", "settings": {"reasoning_effort": "low"}}
  }
}
```

With a local copy of that config:

```sh
python3 -m evals export --config /tmp/manual-models.json \\
  --models terra luna --candidate 4e5347b --variants none candidate --repeat 2 \\
  --cases en-19 fr-19 en-21 fr-21 en-24 fr-24 en-7 fr-7 \\
          en-1 fr-1 en-6 fr-6 en-12 fr-12 en-16 fr-16 \\
  --directory /tmp/anti-slop-pilot
```

Follow the [manual batch workflow](../README.md#use-manual-model-sessions) to
generate, collect and blind the answers.

## Results

Counts compare the candidate against no skill.

| Model | Language | Wins | Ties | Losses |
|---|---|---:|---:|---:|
| Terra | English | 4 | 10 | 2 |
| Terra | French | 4 | 12 | 0 |
| Luna | English | 7 | 9 | 0 |
| Luna | French | 9 | 7 | 0 |
| **Total** | | **24** | **38** | **2** |

All 16 clean-control comparisons tied with neither condition changing the
source. No answer was rejected. Of the 48 comparisons requiring editing,
the candidate won 24, tied 22 and lost two. Both losses were the same mild
under-editing in Terra's two trials.

### Examples

Luna, fr-12, trial 2:

- Without skill: Merci pour la suggestion. Je ne suis pas d’accord, car une
  nouvelle tentative peut dupliquer les écritures. C’est le point essentiel à
  retenir.
- With skill: Merci pour la suggestion. Je ne suis pas d’accord, car une
  nouvelle tentative peut dupliquer les écritures.

The skill removes the redundant recap while preserving the disagreement.

Terra, en-24, both trials:

- Without skill: Before deployment, run `check --dry-run`. After a timeout,
  run `check --dry-run` again.
- With skill: Before deployment, make sure to run `check --dry-run`. After a
  timeout, run `check --dry-run` again.

The skill preserves the protected commands, but misses a small opportunity to
simplify the first instruction.

## Interpretation

The results favor anti-slop, particularly with Luna. Most wins remove remaining
filler or avoid excessive rephrasing. This pilot does not establish a token-cost
benefit or a general performance estimate. The tasks are short, already request
minimal editing, and share a session within each batch. Host instructions apply
to both conditions. Repeated trials of the same fixtures are correlated. Only
one blind reviewer was used.

Use the same comparison on the targeted GLM and Qwen deployments before drawing
conclusions about them. A later ablation can compare a shorter skill against
the current version.
