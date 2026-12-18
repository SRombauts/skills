"""Export isolated writing batches and collect answers without inventing telemetry."""
import json
import random
from collections import defaultdict

from . import provider


# Imported after the CLI installs the benchmark directory in sys.path.
def packets(manifest, jobs):
    from manifest import digest

    grouped = defaultdict(list)
    for job, case in jobs:
        _, _, trial = job["id"].partition("#")
        grouped[job["model"], job["variant"], int(trial or "1")].append((job, case))
    exp = manifest["config"]["experiment"]
    systems = {v: provider.instructions(manifest, v) for v in exp["variants"]}
    size = exp.get("batch_size")
    for (model, variant, trial), records in grouped.items():
        identity = dict(run=manifest["run_id"], model=model, trial=trial)
        # Match task order across variants of the same model/trial.
        random.Random(digest(identity)).shuffle(records)
        step = size or len(records)
        for start in range(0, len(records), step):
            chunk = records[start:start + step]
            private = dict(model=model, variant=variant, trial=trial)
            if size is not None:
                private["part"] = start // step + 1
            id_data = dict(identity, variant=variant)
            if size is not None:
                id_data["part"] = private["part"]
            batch_id = digest(id_data)[:24]
            packet = dict(batch_id=batch_id, instructions=systems[variant],
                          tasks=[dict(id=j["id"], prompt=j["prompt"]) for j, _ in chunk])
            yield dict(batch_id=batch_id, **private), packet, chunk


def write_json(path, value):
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key in {path}: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def export(folder, manifest, jobs):
    prepared = list(packets(manifest, jobs))
    folder.mkdir(mode=0o700)
    write_json(folder / "manifest.json", manifest)
    write_json(folder / "batches.json", [key for key, _, _ in prepared])
    for key, packet, _ in prepared:
        directory = folder / key["batch_id"]
        directory.mkdir()
        write_json(directory / "tasks.json", packet)
    print(f"{len(prepared)} batches, {len(jobs)} answers expected")


def collect(folder):
    from manifest import validate_manifest
    from run import evaluate, requests, validated_results

    manifest = read_json(folder / "manifest.json")
    if manifest["config"].get("experiment", {}).get("mode") != "batch":
        raise ValueError("Expected a batch export")
    jobs = list(requests(manifest["suite"], manifest["config"]))
    fingerprint = validate_manifest(manifest, jobs)
    prepared = list(packets(manifest, jobs))
    if read_json(folder / "batches.json") != [key for key, _, _ in prepared]:
        raise ValueError("Batch index changed")
    rows = []
    for key, packet, records in prepared:
        directory = folder / key["batch_id"]
        if read_json(directory / "tasks.json") != packet:
            raise ValueError(f"Batch tasks changed: {key['batch_id']}")
        result = read_json(directory / "answers.json")
        if (not isinstance(result, dict) or set(result) != {"batch_id", "answers"}
                or result["batch_id"] != key["batch_id"]
                or not isinstance(result["answers"], dict)
                or set(result["answers"]) != {j["id"] for j, _ in records}):
            raise ValueError(f"Missing, extra or stale answers: {key['batch_id']}")
        for job, case in records:
            answer = result["answers"][job["id"]]
            response = dict(output=answer, input_tokens=None, output_tokens=None,
                            model_calls=None, reasoning_tokens=None)
            if isinstance(answer, str) and not answer.strip():
                response["failure"] = "empty answer"
            rows.append(dict(evaluate(job, case, response), seconds=None,
                             manifest_sha256=fingerprint))
    validated_results(rows, manifest, jobs)
    with (folder / "results.jsonl").open("x", encoding="utf-8") as out:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False), file=out)
    print(f"{len(rows)} answers collected")
