"""Summarize blind grades, hard failures and runtime costs by model and language."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from blind import LABELS, public_group
from manifest import VARIANTS, digest
from run import requests, validated_results


def score_grades(rows, manifest, keys, path):
    grades = load_lines(path)
    source = path.with_name(path.name + ".manifest.json")
    judge = json.loads(source.read_text(encoding="utf-8")) if source.exists() else None
    return summarize(rows, manifest, keys, grades, judge)


def summarize(rows, manifest, keys, grades, judge=None):
    choices = manifest["config"].get("experiment", {}).get("variants", VARIANTS)
    labels_used = LABELS[:len(choices)]
    jobs = list(requests(manifest["suite"], manifest["config"]))
    results = validated_results(rows, manifest, jobs)
    remaining = {(case, model) for (case, model, _), row in results.items()
                 if row["category"] != "negative"}
    by_group = {}
    fingerprint = digest(manifest)
    for key in keys:
        case_model = key["id"], key["model"]
        labels = key["variants"]
        group = key["group"]
        if (group in by_group or case_model not in remaining
                or key["manifest_sha256"] != fingerprint
                or set(labels) != set(labels_used) or set(labels.values()) != set(choices)):
            raise ValueError(f"Unknown, duplicate or stale key: {group}")
        remaining.remove(case_model)
        by_group[group] = key
    if remaining:
        raise ValueError("Incomplete grading key")

    if judge is not None:
        expected = [public_group(results, key) for key in by_group.values()]
        if judge["schema"] != 1 or judge["groups_sha256"] != digest(expected):
            raise ValueError("Judge inputs differ from the run and grading key")
        judge_sha = digest(judge)

    observations = defaultdict(list)
    comparisons = defaultdict(Counter)
    regressions = []
    for grade in grades:
        if judge is None:
            if {"judge", "usage", "manifest_sha256"}.intersection(grade):
                raise ValueError("Automated grades require the matching judge manifest")
        elif grade.get("manifest_sha256") != judge_sha or grade.get("judge") != judge["model"]["id"]:
            raise ValueError("Grade does not match the judge manifest")
        group = grade["group"]
        key = by_group.pop(group, None)
        ranks = grade["ranks"]
        if (key is None or not isinstance(ranks, dict) or set(ranks) != set(labels_used)
                or any(rank is not None and (type(rank) is not int or not 1 <= rank <= len(choices))
                       for rank in ranks.values())):
            raise ValueError(f"Unknown, duplicate or invalid grade: {group}")
        case, model = key["id"], key["model"]
        by_variant = {variant: ranks[label] for label, variant in key["variants"].items()}
        for variant, rank in by_variant.items():
            row = results[case, model, variant]
            if row.get("failure") and rank is not None:
                raise ValueError(f"Grade accepts incomplete response: {group}/{variant}")
            if row["literals_ok"] is False and rank is not None:
                raise ValueError(f"Grade accepts damaged literal: {group}/{variant}")
            observations[model, row["language"], variant].append((row, rank))
        candidate = by_variant["candidate"]
        row = results[case, model, "candidate"]
        partition = (row["category"] if row["category"] in ("clean", "draft")
                     else "rewrite")
        for variant in choices:
            if variant == "candidate":
                continue
            other = by_variant[variant]
            counts = comparisons[model, row["language"], partition, variant]
            if candidate is None or other is None:
                outcome = ("both_invalid" if candidate is None and other is None else
                           "candidate_invalid" if candidate is None else "other_invalid")
            else:
                outcome = "win" if candidate < other else "loss" if candidate > other else "tie"
            counts[outcome] += 1
            if outcome in ("loss", "candidate_invalid"):
                regressions.append(dict(model=model, id=case, other=variant, outcome=outcome))
    if by_group:
        raise ValueError("Incomplete grades")

    variants = []
    for (model, language, variant), records in sorted(observations.items()):
        rows = [row for row, _ in records]
        variants.append(dict(model=model, language=language, variant=variant, cases=len(rows),
                             invalid=sum(rank is None for _, rank in records),
                             incomplete=sum(bool(row.get("failure")) for row in rows),
                             literal_failures=sum(row["literals_ok"] is False for row in rows),
                             clean_controls=sum(row["clean_changed"] is not None for row in rows),
                             clean_changed=sum(row["clean_changed"] is True for row in rows),
                             activation_failures=(None if rows[0].get("direct") else
                                                  sum(not row["activation_ok"] for row in rows)),
                             routing_failures=(None if rows[0].get("direct") else
                                               sum(not row["routing_ok"] for row in rows)),
                             input_tokens=sum(row["input_tokens"] for row in rows),
                             output_tokens=sum(row["output_tokens"] for row in rows),
                             model_calls=sum(row["model_calls"] for row in rows),
                             reasoning_tokens=(sum(row["reasoning_tokens"] for row in rows)
                                               if all(row["reasoning_tokens"] is not None
                                                      for row in rows) else None),
                             median_seconds=median(row["seconds"] for row in rows)))
    outcomes = ("win", "tie", "loss", "candidate_invalid", "other_invalid", "both_invalid")
    return dict(manifest_sha256=fingerprint, suite=manifest["suite"], variants=variants,
                regressions=regressions,
                negative_checks=[dict(id=row["id"], model=row["model"], output=row["output"],
                                      activation_ok=row["activation_ok"], routing_ok=row["routing_ok"],
                                      skill_activated=row["skill_activated"],
                                      languages_read=row["languages_read"],
                                      input_tokens=row["input_tokens"], output_tokens=row["output_tokens"],
                                      model_calls=row["model_calls"], seconds=row["seconds"])
                                 for row in results.values() if row["category"] == "negative"],
                comparisons=[dict(model=m, language=lang, partition=p, other=v,
                                  **{outcome: counts[outcome] for outcome in outcomes})
                             for (m, lang, p, v), counts in sorted(comparisons.items())])


def load_lines(path):
    with path.open(encoding="utf-8") as source:
        rows = []
        for number, line in enumerate(source, 1):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as error:
                if not line.endswith("\n"):
                    raise ValueError(f"{path}:{number}: incomplete final JSONL record; "
                                     "inspect and repair before resuming") from error
                raise ValueError(f"{path}:{number}: invalid JSONL record") from error
        return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("grades", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.run_directory / "manifest.json").read_text(encoding="utf-8"))
    report = score_grades(load_lines(args.run_directory / "results.jsonl"), manifest,
                          load_lines(args.key), args.grades)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
