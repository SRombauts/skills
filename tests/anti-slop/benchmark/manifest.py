"""Bind a benchmark run to fixtures, model settings and skill revisions."""
import hashlib
import json
import re
import uuid

MODELS = ("GLM 5.2", "Qwen 4.0")
VARIANTS = ("none", "baseline", "candidate", "qiaeru")
SUITES = ("rewrite", "scenarios")
QIAERU = "a5cfc820bf6a30b91477b4f1569d2f497760a81b"


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def validate_config(config):
    if not isinstance(config, dict) or set(config) != {"agent", "models", "candidate_revision"}:
        raise ValueError("Expected agent, models and candidate_revision")
    if not isinstance(config["agent"], str) or not config["agent"].strip():
        raise ValueError("Agent name and version required")
    revision = config["candidate_revision"]
    if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Candidate revision must be a full Git SHA")
    models = config["models"]
    if not isinstance(models, dict) or set(models) != set(MODELS):
        raise ValueError("Expected both model labels")
    for model in models.values():
        if (not isinstance(model, dict) or set(model) != {"id", "settings"}
                or not isinstance(model["id"], str) or not model["id"].strip()
                or not isinstance(model["settings"], dict) or not model["settings"]):
            raise ValueError("Model ID and explicit inference settings/budgets required")


def create_manifest(config, jobs, suite="rewrite"):
    validate_config(config)
    if suite not in SUITES:
        raise ValueError("Unknown suite")
    return dict(schema=1, run_id=uuid.uuid4().hex, config=config, suite=suite,
                revisions=dict(none=None, baseline=config["candidate_revision"],
                               candidate=config["candidate_revision"], qiaeru=QIAERU),
                fixtures_sha256=digest(jobs))


def validate_manifest(manifest, jobs):
    if not isinstance(manifest, dict) or manifest.get("schema") != 1:
        raise ValueError("Unsupported manifest schema")
    config = manifest["config"]
    validate_config(config)
    expected = create_manifest(config, jobs, manifest["suite"])
    if (set(manifest) != set(expected)
            or not isinstance(manifest["run_id"], str)
            or not re.fullmatch(r"[a-f0-9]{32}", manifest["run_id"])
            or any(manifest[key] != expected[key] for key in expected if key != "run_id")):
        raise ValueError("Manifest does not match the benchmark configuration or fixtures")
    return digest(manifest)
