"""Offline checks for anonymous comparisons and grading."""
import random
import unittest
from collections import Counter

from blind import LABELS, groups
from manifest import VARIANTS, create_manifest
from run import requests
from score import summarize
from test_run import mock_config, mock_results


class BlindTests(unittest.TestCase):
    def setUp(self):
        jobs = list(requests())
        self.manifest = create_manifest(mock_config(), jobs)
        self.rows = mock_results(jobs, self.manifest)
        self.records = list(groups(reversed(self.rows), self.manifest, random.Random(7)))
        self.keys = [key for _, key in self.records]

    def test_blinding_and_key(self):
        self.assertEqual(len(self.records), 100)
        outputs = {(r["id"], r["model"], r["variant"]): r for r in self.rows}
        counts = Counter()
        for public, key in self.records:
            self.assertEqual(set(public), {"group", "prompt", "outputs"})
            self.assertEqual(public["group"], key["group"])
            self.assertEqual(set(public["outputs"]), set(LABELS))
            self.assertEqual(set(key["variants"].values()), set(VARIANTS))
            for label, variant in key["variants"].items():
                row_key = key["id"], key["model"], variant
                row = outputs[row_key]
                self.assertEqual(public["prompt"], row["prompt"])
                self.assertEqual(public["outputs"][label], row["output"])
                counts[row_key] += 1
        self.assertEqual(set(counts), set(outputs))
        self.assertEqual(set(counts.values()), {1})

    def test_ties_and_semantic_gate(self):
        grades = [dict(group=key["group"], ranks=dict.fromkeys(LABELS, 1)) for key in self.keys]
        report = summarize(self.rows, self.manifest, self.keys, grades)
        self.assertEqual(len(report["variants"]), 16)
        self.assertEqual(len(report["comparisons"]), 24)
        self.assertTrue(all(c["tie"] == (5 if c["partition"] == "clean" else 20)
                            for c in report["comparisons"]))
        # An invalid candidate is not a naturalness loss.
        key = self.keys[0]
        candidate = next(label for label, variant in key["variants"].items()
                         if variant == "candidate")
        grades[0]["ranks"][candidate] = None
        report = summarize(self.rows, self.manifest, self.keys, grades)
        self.assertEqual(sum(c["candidate_invalid"] for c in report["comparisons"]), 3)
        self.assertEqual(sum(c["loss"] for c in report["comparisons"]), 0)

    def test_scenarios_exclude_negative_controls_from_grading(self):
        jobs = list(requests("scenarios"))
        manifest = create_manifest(mock_config(), jobs, "scenarios")
        rows = mock_results(jobs, manifest)
        records = list(groups(rows, manifest, random.Random(7)))
        self.assertEqual(len(records), 12)
        keys = [key for _, key in records]
        self.assertTrue(all(not key["id"].startswith("negative-") for key in keys))
        grades = [dict(group=key["group"], ranks=dict.fromkeys(LABELS, 1)) for key in keys]
        report = summarize(rows, manifest, keys, grades)
        self.assertEqual(len(report["negative_checks"]), 10)
        self.assertTrue(all(c["activation_ok"] and c["routing_ok"]
                            for c in report["negative_checks"]))
        self.assertEqual(sum(c["tie"] for c in report["comparisons"]), 36)

    def test_invalid_grades(self):
        grades = [dict(group=key["group"], ranks=dict.fromkeys(LABELS, 1)) for key in self.keys]
        for rows in [grades[:-1], grades[:-1] + grades[:1],
                     grades[:-1] + [dict(grades[-1], group="stale")],
                     grades[:-1] + [dict(grades[-1], ranks=dict.fromkeys(LABELS, True))]]:
            with self.assertRaises(ValueError):
                summarize(self.rows, self.manifest, self.keys, rows)


if __name__ == "__main__":
    unittest.main()
