"""Preview requests or run an isolated agent adapter for each rewrite."""
import argparse
import json
import math
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

from manifest import MODELS, SUITES, VARIANTS, create_manifest, digest, validate_manifest

COUNTS = dict(filler=3, MR=4, task=4, reply=3, meaning=4, clean=5, literal=2)
GENRES = {"MR": "merge request description", "reply": "review reply", "task": "task"}


def literals(text):
    """Count inline code and link targets in the fixtures' simple Markdown subset."""
    return Counter(re.findall(r"(`[^`\n]+`)|\[[^\]\n]*\]\(([^)\n]+)\)", text))


def cases(lang):
    path = Path(__file__).with_name(lang + ".json")
    rows = json.loads(path.read_text(encoding="utf-8"))
    counts = Counter(row["category"] for row in rows)
    if counts != COUNTS:
        raise ValueError(f"{path}: unexpected categories {counts}")
    for index, row in enumerate(rows, 1):
        source, expected = row["input"], row["expected"]
        clean = row["category"] == "clean"
        if (not source.strip() or not expected.strip() or row["unchanged"] is not clean
                or clean != (source == expected)):
            raise ValueError(f"{path}:{index}: inconsistent rewrite")
        if literals(source) != literals(expected) or (
                row["category"] == "literal" and not literals(source)):
            raise ValueError(f"{path}:{index}: inconsistent protected literals")
        yield f"{lang}-{index}", row


def scenario_requests(models, variants):
    path = Path(__file__).with_name("scenarios.json")
    cases = json.loads(path.read_text(encoding="utf-8"))
    seen = set()
    for case in cases:
        case_id, category, languages = case["id"], case["category"], case["languages"]
        if (case_id in seen or not isinstance(case_id, str)
                or category not in ("draft", "rewrite", "negative")
                or not isinstance(languages, list)
                or (category == "negative") != (not languages)
                or not all(lang in ("en", "fr") for lang in languages)
                or len(languages) != len(set(languages))
                or not case["prompt"].strip() or not case["expected"].strip()
                or (category == "rewrite" and not case["prompt"].endswith(case["input"]))):
            raise ValueError(f"Invalid scenario: {case_id}")
        seen.add(case_id)
        language = "mixed" if len(languages) == 2 else languages[0] if languages else "none"
        for model in models:
            for variant in ("candidate",) if category == "negative" else variants:
                yield dict(id=case_id, model=model, variant=variant, language=language,
                           category=category, prompt=case["prompt"]), case


def requests(suite="rewrite", config=None):
    config = config or {}
    exp = config.get("experiment", {})
    selected = set(exp.get("cases", []))
    models = config.get("models", MODELS)
    if not exp:
        models = MODELS  # Preserve original manifest order even for reversed config keys.
    jobs = list(matrix(suite, models, exp.get("variants", VARIANTS)))
    if exp.get("mode") in ("direct", "batch"):
        jobs = [(j, c) for j, c in jobs if j["category"] != "negative"]
    if selected:
        jobs = [(j, c) for j, c in jobs if j["id"] in selected]
        missing = selected - {j["id"] for j, _ in jobs}
        if missing:
            raise ValueError(f"Unknown or unavailable cases: {sorted(missing)}")
    for trial in range(1, exp.get("repeat", 1) + 1):
        for job, case in jobs:
            if exp.get("repeat", 1) > 1:
                job = dict(job, id=f"{job['id']}#{trial}")
            if exp.get("mode") in ("direct", "batch"):
                job = dict(job, direct=True)
            if exp.get("mode") == "batch":
                job = dict(job, batch=True)
            yield job, case


def matrix(suite, models, variants):
    if suite == "scenarios":
        yield from scenario_requests(models, variants)
        return
    if suite != "rewrite":
        raise ValueError("Unknown suite")
    for lang in ("en", "fr"):
        for case_id, case in cases(lang):
            genre = GENRES.get(case["category"], "text")
            prompt = (f"Polish this {genre} with minimal edits. Keep the original language. "
                      "Return only the edited text.")
            if "context" in case:
                prompt += "\nContext only: " + case["context"]
            prompt += "\nText to edit:\n" + case["input"]
            for model in models:
                for variant in variants:
                    yield dict(id=case_id, model=model, variant=variant, language=lang,
                               category=case["category"], prompt=prompt), case


def evaluate(request, case, result):
    output = result["output"]
    failure = result.get("failure")
    if "failure" in result and (not request.get("direct") or not isinstance(failure, str)
                                or not failure.strip()):
        raise ValueError("Invalid completion failure")
    if not isinstance(output, str) or (not failure and not output.strip()):
        raise ValueError("Missing output")
    for key in ("input_tokens", "output_tokens", "model_calls"):
        minimum = 0 if failure and key == "output_tokens" else 1
        if request.get("batch"):
            if key not in result or result[key] is not None:
                raise ValueError(f"Unmeasured batch metric: {key}")
        elif type(result[key]) is not int or result[key] < minimum:
            raise ValueError(key)
    reasoning = result.get("reasoning_tokens")
    if reasoning is not None and (request.get("batch") or type(reasoning) is not int
                                  or not 0 <= reasoning <= result["output_tokens"]):
        raise ValueError("reasoning_tokens")
    if request.get("direct"):
        reads = activated = activation_ok = routing_ok = None
    else:
        reads = result["languages_read"]
        if (not isinstance(reads, list) or not all(x in ("en", "fr") for x in reads)
                or len(reads) != len(set(reads))):
            raise ValueError("languages_read must contain distinct language codes")
        activated = result["skill_activated"]
        if type(activated) is not bool:
            raise ValueError("skill_activated")
        expected = [] if request["variant"] == "none" else case.get("languages", [request["language"]])
        activation_ok = activated == bool(expected)
        routing_ok = set(reads) == set(expected)
    row = dict(request, output=output, languages_read=reads, skill_activated=activated,
                input_tokens=result["input_tokens"], output_tokens=result["output_tokens"],
                model_calls=result["model_calls"], reasoning_tokens=reasoning,
                activation_ok=activation_ok, routing_ok=routing_ok,
                clean_changed=output != case["input"] if case.get("unchanged") else None,
                literals_ok=literals(output) == literals(case["input"]) if "input" in case else None)
    if failure:
        row["failure"] = failure
    return row


def run(request, case, command, manifest):
    payload = {key: request[key] for key in ("model", "variant", "prompt")}
    payload.update(model_config=manifest["config"]["models"][request["model"]],
                   agent=manifest["config"]["agent"],
                   skill_revision=manifest["revisions"][request["variant"]])
    exp = manifest["config"].get("experiment")
    if exp:
        frozen = request["variant"] == "baseline" and not exp["baseline_revision"]
        payload["skill_path"] = ("tests/anti-slop/baseline" if frozen else
                                 "skills/anti-slop" if payload["skill_revision"] else None)
    start = time.monotonic()
    process = subprocess.run(command, input=json.dumps(payload), encoding="utf-8",
                             stdout=subprocess.PIPE, check=True, timeout=300)
    elapsed = time.monotonic() - start
    return dict(evaluate(request, case, json.loads(process.stdout)), seconds=elapsed,
                manifest_sha256=digest(manifest))


def validated_results(rows, manifest, jobs, *, partial=False):
    """Reject incomplete, mixed, stale or inconsistent runs before grading."""
    fingerprint = validate_manifest(manifest, jobs)
    pending = {(j["id"], j["model"], j["variant"]): (j, c) for j, c in jobs}
    results = {}
    for row in rows:
        key = row["id"], row["model"], row["variant"]
        job = pending.pop(key, None)
        if job is None or row.get("manifest_sha256") != fingerprint:
            raise ValueError(f"Unknown, duplicate or stale result: {key}")
        checked = evaluate(*job, row)
        elapsed = row["seconds"]
        elapsed_ok = (elapsed is None if job[0].get("batch") else
                      type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0)
        if any(row.get(k) != v for k, v in checked.items()) or not elapsed_ok:
            raise ValueError(f"Inconsistent result: {key}")
        results[key] = row
    if pending and not partial:
        raise ValueError(f"Missing {len(pending)} results")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=SUITES, default="rewrite")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--directory", type=Path)
    parser.add_argument("adapter", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    jobs = list(requests(args.suite))  # Validate all fixtures before any paid requests.
    if not args.adapter:
        if args.config or args.directory:
            parser.error("Provide an adapter or omit config and directory for preview")
        for job, _ in jobs:
            print(json.dumps(job))
        return
    command = args.adapter[1:] if args.adapter[0] == "--" else args.adapter
    if not command or not args.config or not args.directory:
        parser.error("Paid runs require --config, --directory and an adapter")
    config = json.loads(args.config.read_text(encoding="utf-8"))
    if "experiment" in config:
        parser.error("Use python -m evals for experiments")
    jobs = list(requests(args.suite, config))
    manifest = create_manifest(config, jobs, args.suite)
    args.directory.mkdir()
    with (args.directory / "manifest.json").open("x", encoding="utf-8") as dest:
        json.dump(manifest, dest, ensure_ascii=False, indent=2, allow_nan=False)
        dest.write("\n")
    with (args.directory / "results.jsonl").open("x", encoding="utf-8") as dest:
        for job, case in jobs:
            print(json.dumps(run(job, case, command, manifest)), file=dest, flush=True)


if __name__ == "__main__":
    main()
