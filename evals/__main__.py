"""Run bilingual anti-slop comparisons. Preview unless explicitly executed."""
import argparse
import hashlib
import json
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import batch, provider
from .judge import judge
from .jsonl import ensure_separator

# Reuse the standalone benchmark and its fixture validation and grading contracts.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests/anti-slop/benchmark"))
from blind import groups
from manifest import SUITES, create_manifest, digest, validate_config
from run import evaluate, requests, run, validated_results
from score import load_lines, score_grades

SMOKE = ["en-1", "fr-4", "en-15", "fr-19", "en-24"]
PR = SMOKE + ["fr-1", "en-4", "fr-8", "en-8", "fr-12", "en-12", "fr-15",
              "en-19", "fr-24", "fr-16"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def resolve(ref):
    return subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"],
        text=True).strip()


def plan(args):
    config = read(args.config)
    if args.models:
        config["models"] = {name: config["models"][name] for name in args.models}
    full = args.profile == "full"
    cases = args.cases or ([] if args.suite == "scenarios" or full
                           else PR if args.profile == "pr" else SMOKE)
    config["candidate_revision"] = resolve(args.candidate)
    config["experiment"] = dict(
        mode=args.mode, cases=cases, baseline_revision=resolve(args.baseline) if args.baseline else None,
        variants=args.variants or (["none", "baseline", "candidate"] if full
                                   else ["baseline", "candidate"]),
        repeat=args.repeat if args.repeat is not None else {"smoke": 1, "pr": 2, "full": 3}[args.profile])
    if args.mode == "batch" and args.batch_size is not None:
        config["experiment"]["batch_size"] = args.batch_size
    validate_config(config)
    jobs = list(requests(args.suite, config))
    return config, jobs


def adapter_fingerprint(command):
    executable = shutil.which(command[0])
    if executable is None:
        raise ValueError("Adapter executable not found")
    path = Path(executable).resolve()
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    # Arguments may contain sensitive data; do not persist them in plaintext.
    return digest(dict(command=command, executable=str(path), sha256=checksum.hexdigest()))


def execute(args):
    config, jobs = plan(args)
    if not args.execute:
        for job, _ in jobs:
            print(json.dumps(job, ensure_ascii=False))
        print(f"{len(jobs)} requests", file=sys.stderr)
        return
    if not args.directory or not args.limit or len(jobs) > args.limit:
        raise ValueError(f"Provide a directory and --limit of at least {len(jobs)} requests")
    command = args.adapter[1:] if args.adapter[:1] == ["--"] else args.adapter
    direct = args.mode == "direct"
    if direct == bool(command):
        raise ValueError("Only agent mode requires an adapter command after --")
    if not direct:
        config["experiment"]["adapter_sha256"] = adapter_fingerprint(command)
    folder = args.directory
    source = folder / "manifest.json"
    dest = folder / "results.jsonl"
    if args.resume:
        manifest = read(source)
        if digest(manifest["config"]) != digest(config) or manifest["suite"] != args.suite:
            raise ValueError("Run configuration changed")
        done = validated_results(load_lines(dest), manifest, jobs, partial=True)
    else:
        manifest = create_manifest(config, jobs, args.suite)
        done = {}
    if direct:
        systems = {v: provider.instructions(manifest, v) for v in config["experiment"]["variants"]}
        for model in config["models"].values():
            provider.request(model, "", "")  # Preflight all keys and settings before billing.
    if not args.resume:
        folder.mkdir(mode=0o700)
        source.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if args.resume:
        ensure_separator(dest)
    with dest.open("a" if args.resume else "x", encoding="utf-8") as stream:
        for job, case in jobs:
            if (job["id"], job["model"], job["variant"]) in done:
                continue
            if direct:
                start = time.monotonic()
                result = provider.complete(config["models"][job["model"]],
                                           systems[job["variant"]], job["prompt"])
                row = dict(evaluate(job, case, result), seconds=time.monotonic() - start,
                           manifest_sha256=digest(manifest))
            else:
                row = run(job, case, command, manifest)
            print(json.dumps(row, ensure_ascii=False), file=stream, flush=True)


def inspect(args):
    manifest = read(args.directory / "manifest.json")
    rows = load_lines(args.directory / "results.jsonl")
    if args.action == "check":
        jobs = list(requests(manifest["suite"], manifest["config"]))
        validated_results(rows, manifest, jobs)
        print("|Model|Case|Variant|Check|")
        print("|---|---|---|---|")
        for row in rows:
            issues = [name for name in ("activation_ok", "routing_ok", "literals_ok")
                      if row[name] is False]
            if row.get("failure"):
                issues.append("incomplete: " + row["failure"])
            if row["clean_changed"]:
                issues.append("clean_changed")
            if issues:
                print("|{model}|{id}|{variant}|".format(**row) + ", ".join(issues) + "|")
        if manifest["config"].get("experiment", {}).get("mode") == "batch":
            print(f"\n{len(rows)} answers, usage not measured.")
        else:
            print(f"\n{len(rows)} requests, {sum(r['input_tokens'] for r in rows)} input tokens, "
                  f"{sum(r['output_tokens'] for r in rows)} output tokens.")
        return
    if args.action == "blind":
        pairs = list(groups(rows, manifest, random.SystemRandom()))
        args.review.mkdir(mode=0o700)
        for i, name in enumerate(("groups.jsonl", "key.jsonl")):
            with (args.review / name).open("x", encoding="utf-8") as out:
                for pair in pairs:
                    print(json.dumps(pair[i], ensure_ascii=False), file=out)
        return
    report = score_grades(rows, manifest, load_lines(args.review / "key.jsonl"), args.grades)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    print("# Anti-slop", manifest["suite"], manifest["config"]["experiment"]["mode"], "\n")
    print("|Model|Language|Task|Candidate vs|W/T/L|Invalid candidate / other / both|")
    print("|---|---|---|---|---|---|")
    for c in report["comparisons"]:
        print("|{model}|{language}|{partition}|{other}|{win}/{tie}/{loss}|"
              "{candidate_invalid}/{other_invalid}/{both_invalid}|".format(**c))
    print("\n|Model|Language|Variant|N|Invalid|Incomplete|Literal failures|Clean edits|"
          "Activation failures|Routing failures|In/out tokens|Calls|Median s|")
    print("|" + "---|" * 13)
    for row in report["variants"]:
        print(("|{model}|{language}|{variant}|{cases}|{invalid}|{incomplete}|{literal_failures}|"
               "{clean_changed}/{clean_controls}|{activation_failures}|{routing_failures}|"
               "{input_tokens}/{output_tokens}|{model_calls}|{median_seconds}|")
              .format(**{k: ("n/a" if v is None else f"{v:.2f}" if k == "median_seconds" else v)
                          for k, v in row.items()}))
    for row in report["regressions"]:
        print("\n- {model} {id} vs {other} ({outcome})".format(**row))
    for row in report["negative_checks"]:
        print("\n- {model} {id} activation_ok={activation_ok}, routing_ok={routing_ok}".format(**row))


def plan_options(p):
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--models", nargs="+")
    p.add_argument("--profile", choices=["smoke", "pr", "full"], default="smoke")
    p.add_argument("--suite", choices=SUITES, default="rewrite")
    p.add_argument("--cases", nargs="+")
    p.add_argument("--repeat", type=int)
    p.add_argument("--variants", nargs="+", choices=["none", "baseline", "candidate"])
    p.add_argument("--candidate", default="HEAD")
    p.add_argument("--baseline", help="Git ref instead of the frozen baseline")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("run")
    plan_options(p)
    p.add_argument("--mode", choices=["agent", "direct"], default="direct")
    p.add_argument("--directory", type=Path)
    p.add_argument("--limit", type=int)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("adapter", nargs=argparse.REMAINDER)
    p = sub.add_parser("export", help="Prepare writing batches for manual model sessions")
    plan_options(p)
    p.set_defaults(mode="batch")
    p.add_argument("--batch-size", type=int, help="Maximum tasks per manual session")
    p.add_argument("--directory", type=Path, required=True)
    sub.add_parser("collect", help="Collect completed writing batches").add_argument("directory", type=Path)
    sub.add_parser("check").add_argument("directory", type=Path)
    for name in ("blind", "report"):
        p = sub.add_parser(name)
        p.add_argument("directory", type=Path)
        p.add_argument("review", type=Path)
        if name == "report":
            p.add_argument("grades", type=Path)
            p.add_argument("--json", action="store_true")
    p = sub.add_parser("judge", help="Send anonymized groups to a judge model")
    p.add_argument("groups", type=Path)
    p.add_argument("grades", type=Path)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--limit", type=int, required=True)
    p.add_argument("--execute", action="store_true", required=True)
    p.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.action == "run":
        execute(args)
    elif args.action == "export":
        config, jobs = plan(args)
        batch.export(args.directory, create_manifest(config, jobs, args.suite), jobs)
    elif args.action == "collect":
        batch.collect(args.directory)
    elif args.action == "judge":
        judge(args)
    else:
        inspect(args)


if __name__ == "__main__":
    main()
