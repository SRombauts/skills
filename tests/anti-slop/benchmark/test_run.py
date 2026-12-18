"""Offline checks for the benchmark contract."""
import json
import sys
import unittest

from manifest import MODELS, VARIANTS, create_manifest, digest, validate_manifest
from run import evaluate, requests, run, validated_results


def mock_config():
    return dict(agent="mock-agent 1", candidate_revision="a" * 40,
                models={model: dict(id=model, settings=dict(temperature=0, max_tokens=1024))
                        for model in MODELS})


def mock_results(jobs, manifest):
    return [dict(evaluate(job, case, dict(output=(case["input"] if "languages" in case and "input" in case
                                                 else case["expected"]), input_tokens=42,
                                         output_tokens=7, model_calls=1, reasoning_tokens=2,
                                         skill_activated=job["variant"] != "none"
                                         and bool(case.get("languages", [job["language"]])),
                                         languages_read=[] if job["variant"] == "none"
                                         else case.get("languages", [job["language"]]))),
                 manifest_sha256=digest(manifest), seconds=1.0)
            for job, case in jobs]


class BenchmarkTests(unittest.TestCase):
    def test_legacy_models_match_preview(self):
        for suite in ("rewrite", "scenarios"):
            config = mock_config()
            config["models"] = dict(reversed(list(config["models"].items())))
            self.assertEqual(list(requests(suite, config)), list(requests(suite)))
            for names in (MODELS[:1], (*MODELS, "extra"), ("other", MODELS[1])):
                config["models"] = dict.fromkeys(names, mock_config()["models"][MODELS[0]])
                with self.assertRaises(ValueError):
                    create_manifest(config, list(requests(suite, config)), suite)

    def test_matrix(self):
        jobs = list(requests())
        self.assertEqual({job["model"] for job, _ in jobs}, set(MODELS))
        self.assertEqual({job["variant"] for job, _ in jobs}, set(VARIANTS))
        self.assertEqual(len(jobs), 400)
        self.assertEqual(len({(r["id"], r["model"], r["variant"]) for r, _ in jobs}), 400)
        for job, case in jobs:
            self.assertTrue(job["prompt"].endswith(case["input"]))
            self.assertNotIn("expected", job)
            if "context" in case:
                self.assertIn(case["context"], job["prompt"])

    def score(self, source, output, **updates):
        result = dict(output=output, input_tokens=42, output_tokens=7, model_calls=1,
                      skill_activated=True, languages_read=["fr"])
        result.update(updates)
        return evaluate(dict(language="fr", variant="candidate"),
                        dict(input=source, unchanged=True), result)

    def test_literals(self):
        source = "`x` [API](/v2) `x`"
        self.assertTrue(self.score(source, source)["literals_ok"])
        self.assertTrue(self.score(source, source.replace("API", "docs"))["literals_ok"])
        for output in ["`x` [API](/v2)", source + " `x`", source.replace("v2", "v3"),
                       source.replace("`x`", "`y`")]:
            self.assertFalse(self.score(source, output)["literals_ok"])

    def test_clean_activation_and_routing(self):
        result = self.score("OK", "Ok", languages_read=["en", "fr"])
        self.assertTrue(result["clean_changed"])
        self.assertFalse(result["routing_ok"])
        self.assertTrue(result["activation_ok"])
        result = self.score("OK", "OK", skill_activated=False)
        self.assertFalse(result["clean_changed"])
        self.assertFalse(result["activation_ok"])
        self.assertTrue(result["routing_ok"])

    def test_invalid_result(self):
        for updates in [dict(input_tokens=True), dict(output_tokens=-1),
                        dict(languages_read="fr"), dict(languages_read=["fr", "fr"]),
                        dict(languages_read=["de"]), dict(skill_activated=1),
                        dict(model_calls=0), dict(reasoning_tokens=8)]:
            with self.assertRaises(ValueError):
                self.score("OK", "OK", **updates)
        with self.assertRaises(ValueError):
            self.score("OK", " ")

    def test_manifest(self):
        jobs = list(requests())
        config = mock_config()
        manifest = create_manifest(config, jobs)
        self.assertEqual(validate_manifest(manifest, jobs), digest(manifest))
        self.assertEqual(manifest["revisions"]["baseline"], config["candidate_revision"])
        self.assertEqual(manifest["revisions"]["candidate"], config["candidate_revision"])
        with self.assertRaises(ValueError):
            validate_manifest(manifest, jobs[:-1])
        with self.assertRaises(ValueError):
            validate_manifest(dict(manifest, revisions={}), jobs)
        with self.assertRaises(ValueError):
            create_manifest(dict(config, candidate_revision="main"), jobs)
        self.assertNotEqual(digest(manifest), digest(create_manifest(config, jobs)))

    def test_result_validation(self):
        jobs = list(requests())
        manifest = create_manifest(mock_config(), jobs)
        rows = mock_results(jobs, manifest)
        self.assertEqual(len(validated_results(reversed(rows), manifest, jobs)), 400)
        for altered in [rows[:-1], rows[:-1] + rows[:1],
                        rows[:-1] + [dict(rows[-1], prompt="stale")],
                        rows[:-1] + [dict(rows[-1], output=" ")],
                        rows[:-1] + [dict(rows[-1], language="en")],
                        rows[:-1] + [dict(rows[-1], activation_ok=False)],
                        rows[:-1] + [dict(rows[-1], seconds=-1)],
                        rows[:-1] + [dict(rows[-1], manifest_sha256="stale")]]:
            with self.assertRaises(ValueError):
                validated_results(altered, manifest, jobs)

    def test_supplemental_matrix_and_routing(self):
        jobs = list(requests("scenarios"))
        self.assertEqual(len(jobs), 58)
        self.assertEqual(len({(r["id"], r["model"], r["variant"]) for r, _ in jobs}), 58)
        self.assertEqual(sum(r["category"] == "negative" for r, _ in jobs), 10)
        self.assertEqual(sum(r["language"] == "mixed" for r, _ in jobs), 8)
        manifest = create_manifest(mock_config(), jobs, "scenarios")
        rows = mock_results(jobs, manifest)
        self.assertTrue(all(r["activation_ok"] and r["routing_ok"] for r in rows))
        self.assertEqual(len(validated_results(rows, manifest, jobs)), 58)
        row = next(r for r in rows if r["language"] == "mixed" and r["variant"] == "candidate")
        self.assertEqual(set(row["languages_read"]), {"en", "fr"})
        negatives = [r for r in rows if r["category"] == "negative"]
        self.assertTrue(all(r["variant"] == "candidate" and not r["skill_activated"]
                            and not r["languages_read"] for r in negatives))
        with self.assertRaises(ValueError):
            validate_manifest(manifest, list(requests()))

    def test_adapter_payload(self):
        jobs = list(requests())
        manifest = create_manifest(mock_config(), jobs)
        job, fixture = jobs[2]
        stub = ("import json,sys; p=json.load(sys.stdin); "
                "assert set(p)=={'model','variant','prompt','model_config','agent','skill_revision'}; "
                "assert p['skill_revision']=='a'*40; "
                "print(json.dumps(dict(output='OK',input_tokens=2,output_tokens=1,"
                "model_calls=1,skill_activated=True,languages_read=['en'])))")
        result = run(job, fixture, [sys.executable, "-c", stub], manifest)
        self.assertEqual(result["manifest_sha256"], digest(manifest))
        self.assertTrue(result["activation_ok"] and result["routing_ok"])


if __name__ == "__main__":
    unittest.main()
