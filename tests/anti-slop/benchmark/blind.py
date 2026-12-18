"""Prepare anonymous review groups and a separate grading key."""
import argparse
import json
import random
from pathlib import Path

from manifest import VARIANTS, digest
from run import requests, validated_results

LABELS = "ABCD"


def groups(rows, manifest, rng):
    choices = manifest["config"].get("experiment", {}).get("variants", VARIANTS)
    labels_used = LABELS[:len(choices)]
    jobs = list(requests(manifest["suite"], manifest["config"]))
    results = validated_results(rows, manifest, jobs)
    comparisons = [(j["id"], j["model"]) for j, _ in jobs if j["variant"] == "candidate"
                   and j["category"] != "negative"]
    rng.shuffle(comparisons)
    for case, model in comparisons:
        variants = dict(zip(labels_used, rng.sample(choices, len(choices))))
        group = f"{rng.getrandbits(128):032x}"
        private = dict(group=group, id=case, model=model, variants=variants,
                       manifest_sha256=digest(manifest))
        yield public_group(results, private), private


def public_group(results, key):
    """Render the same anonymous answers for export and report verification."""
    case, model = key["id"], key["model"]
    rows = {label: results[case, model, variant] for label, variant in key["variants"].items()}
    public = dict(group=key["group"], prompt=results[case, model, "candidate"]["prompt"],
                  outputs={label: row["output"] for label, row in rows.items()})
    invalid = [label for label, row in rows.items() if row.get("failure")]
    if invalid:
        public["invalid"] = invalid
    return public


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("review_directory", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.run_directory / "manifest.json").read_text(encoding="utf-8"))
    with (args.run_directory / "results.jsonl").open(encoding="utf-8") as source:
        records = list(groups(map(json.loads, source), manifest, random.SystemRandom()))
    args.review_directory.mkdir()
    for index, name in enumerate(("groups.jsonl", "key.jsonl")):
        with (args.review_directory / name).open("x", encoding="utf-8") as dest:
            for record in records:
                print(json.dumps(record[index], ensure_ascii=False), file=dest)


if __name__ == "__main__":
    main()
