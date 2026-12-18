"""Offline CLI integration tests with a loopback provider and a mock agent."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path



class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append(body)
        index = len(self.server.calls)
        if index in self.server.http_errors:
            self.send_error(503)
            return
        truncated = index in self.server.truncations
        prompt = body["messages"][-1]["content"]
        answer = prompt.split("Text to edit:\n")[-1]
        if body["model"] == "judge":
            inputs = json.loads(prompt)
            ranks = dict.fromkeys(inputs["outputs"], 1)
            ranks.update(dict.fromkeys(inputs.get("invalid", [])))
            answer = json.dumps(ranks)
        if index in self.server.bad_grades:
            answer = "not valid JSON"
        if truncated:
            answer = "Partial answer" if self.path == "/messages" else None
        if self.path == "/messages":
            data = dict(stop_reason="max_tokens" if truncated else "end_turn", content=[dict(type="text", text=answer)],
                        usage=dict(input_tokens=10, cache_read_input_tokens=2, output_tokens=7))
        else:
            data = dict(choices=[dict(finish_reason="length" if truncated else "stop", message=dict(content=answer))],
                        usage=dict(prompt_tokens=0 if index in self.server.bad_usage else 10,
                                   completion_tokens=7))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())


class EvalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.server = HTTPServer(("127.0.0.1", 0), Stub)
        self.server.calls = []
        self.server.truncations = set()
        self.server.http_errors = set()
        self.server.bad_grades = set()
        self.server.bad_usage = set()
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(self.server.shutdown)
        url = f"http://127.0.0.1:{self.server.server_port}/"
        models = {name: dict(id=name, settings=dict(protocol=protocol, endpoint=url + protocol,
                                                   key_env="STUB_KEY", max_tokens=50))
                  for name, protocol in [("a", "messages"), ("b", "chat"), ("judge", "chat")]}
        self.config = root / "models.json"
        self.config.write_text(json.dumps(dict(agent="stub 1", models=models)))
        self.folder, self.review, self.grades = root / "run", root / "blind", root / "grades"
        self.base = ["run", "--config", self.config, "--models", "a", "b"]
        self.paid = ["--execute", "--directory", self.folder, "--limit", "30"]

    def cli(self, *args, fail=False):
        result = subprocess.run([sys.executable, "-B", "-m", "evals", *args],
                                capture_output=True, text=True, env=dict(os.environ, STUB_KEY="fake",
                                no_proxy="127.0.0.1", NO_PROXY="127.0.0.1"))
        self.assertEqual(result.returncode == 0, not fail, result.stderr)
        return result.stdout.splitlines()

    def test_preview_and_guards(self):
        self.assertEqual(len(self.cli(*self.base)), 20)
        self.assertEqual(len(self.cli(*self.base, "--profile", "pr")), 120)
        self.assertEqual(len(self.cli(*self.base, "--profile", "full")), 900)
        self.assertEqual(len(self.cli(*self.base, "--suite", "scenarios")), 24)
        self.assertEqual(len(self.cli(*self.base, "--suite", "scenarios", "--mode", "agent")), 34)
        for args in [["--limit", "1"], ["--repeat", "0"], ["--cases", "unknown"],
                     ["--variants", "none", "baseline"]]:
            self.cli(*self.base, *self.paid, *args, fail=True)
        self.assertFalse(self.folder.exists())
        self.assertFalse(self.server.calls)

    def test_direct_resume_blind_judge_report(self):
        args = [*self.base, *self.paid, "--cases", "fr-19", "en-24", "--repeat", "2",
                "--variants", "none", "baseline", "candidate"]
        self.cli(*args)
        calls = self.server.calls
        self.assertEqual(len(calls), 24)
        self.assertNotIn("system", calls[0])
        self.assertNotEqual(calls[1]["system"], calls[2]["system"])
        self.assertIn("references/french.md", calls[2]["system"])
        self.assertEqual(len(calls[3]["messages"]), 1)
        self.assertEqual(calls[4]["messages"][0]["role"], "system")
        results = self.folder / "results.jsonl"
        lines = results.read_text().splitlines()
        self.assertEqual(json.loads(lines[0])["input_tokens"], 12)
        results.write_text("\n".join(lines[:-1]) + "\n")
        self.cli("blind", self.folder, self.review, fail=True)
        self.cli(*args, "--resume", "--repeat", "1", fail=True)
        self.cli(*args, "--resume")
        self.assertEqual(len(calls), 25)
        self.assertIn("24 requests", self.cli("check", self.folder)[-1])
        self.cli("blind", self.folder, self.review)
        self.cli("judge", self.review / "groups.jsonl", self.grades, "--config", self.config,
                 "--model", "judge", "--limit", "8", "--execute")
        self.assertEqual(set(json.loads(calls[-1]["messages"][-1]["content"])), {"prompt", "outputs"})
        report = ["report", self.folder, self.review, self.grades]
        data = json.loads("\n".join(self.cli(*report, "--json")))
        self.assertEqual(sum(r["tie"] for r in data["comparisons"]), 16)
        self.assertTrue(all(r["activation_failures"] is None for r in data["variants"]))
        self.assertIn("n/a", "\n".join(self.cli(*report)))

    def test_resume_jsonl_boundary(self):
        args = [*self.base, *self.paid, "--cases", "en-1"]
        self.cli(*args)
        results = self.folder / "results.jsonl"
        initial = results.read_text().splitlines()
        partial = "\n".join(initial[:-1])
        malformed = partial + "\n{"
        results.write_text(malformed)
        self.cli(*args, "--resume", fail=True)
        self.assertEqual(len(self.server.calls), 4)
        self.assertEqual(results.read_text(), malformed)
        results.write_text(partial)
        self.cli(*args, "--resume")
        self.assertEqual(len(self.server.calls), 5)
        self.assertEqual(len(results.read_text().splitlines()), 4)
        self.assertEqual(results.read_text().splitlines()[:3], initial[:3])
        self.cli("check", self.folder)

    def test_agent(self):
        stub = """import json, sys
p = json.load(sys.stdin)
assert p['skill_path'] == 'skills/anti-slop'
assert 'expected' not in p
print(json.dumps(dict(output='OK', input_tokens=8, output_tokens=1, model_calls=1,
                      skill_activated=True, languages_read=['fr'])))"""
        self.cli(*self.base, *self.paid, "--mode", "agent", "--cases", "fr-1",
                 "--baseline", "HEAD", "--", sys.executable, "-c", stub)
        rows = (self.folder / "results.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(json.loads(r)["routing_ok"] for r in rows))

    def test_agent_resume_checks_adapter_identity(self):
        adapter = self.config.with_name("adapter")
        adapter.write_text(
            "#!/usr/bin/env python3\n"
            "import json,sys\n"
            "json.load(sys.stdin)\n"
            "print(json.dumps(dict(output='OK',input_tokens=8,output_tokens=1,"
            "model_calls=1,skill_activated=True,languages_read=['fr'])))\n")
        adapter.chmod(0o700)
        args = [*self.base, *self.paid, "--mode", "agent", "--cases", "fr-1"]
        self.cli(*args, "--", adapter)
        manifest = json.loads((self.folder / "manifest.json").read_text())
        self.assertRegex(manifest["config"]["experiment"]["adapter_sha256"], r"^[a-f0-9]{64}$")
        results = self.folder / "results.jsonl"
        initial = results.read_text().splitlines()
        results.write_text("\n".join(initial[:-1]) + "\n")
        self.cli(*args, "--resume", "--", adapter, "changed", fail=True)
        original = adapter.read_text()
        adapter.write_text(original + "# changed\n")
        self.cli(*args, "--resume", "--", adapter, fail=True)
        self.assertEqual(len(results.read_text().splitlines()), 3)
        adapter.write_text(original)
        self.cli(*args, "--resume", "--", adapter)
        self.assertEqual(len(results.read_text().splitlines()), 4)
        self.cli("check", self.folder)

    def test_truncation(self):
        args = [*self.base, *self.paid, "--cases", "en-1"]
        self.server.truncations.update([1, 4])
        self.cli(*args)
        results = self.folder / "results.jsonl"
        rows = [json.loads(line) for line in results.read_text().splitlines()]
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["failure"], "max_tokens")
        self.assertEqual(rows[0]["output"], "Partial answer")
        self.assertEqual(rows[0]["input_tokens"], 12)
        self.assertEqual(rows[3]["failure"], "length")
        self.assertEqual(rows[3]["output"], "")
        self.assertEqual(rows[3]["output_tokens"], 7)
        self.cli(*args, "--resume")
        self.assertEqual(len(self.server.calls), 4)
        self.assertIn("incomplete: length", "\n".join(self.cli("check", self.folder)))
        self.cli("blind", self.folder, self.review)
        groups = [json.loads(line) for line in (self.review / "groups.jsonl").read_text().splitlines()]
        self.assertTrue(all(len(group["invalid"]) == 1 for group in groups))
        self.cli("judge", self.review / "groups.jsonl", self.grades, "--config", self.config,
                 "--model", "judge", "--limit", "2", "--execute")
        report = ["report", self.folder, self.review, self.grades]
        data = json.loads("\n".join(self.cli(*report, "--json")))
        self.assertEqual(sum(r["incomplete"] for r in data["variants"]), 2)
        self.assertEqual(sum(r["candidate_invalid"] for r in data["comparisons"]), 1)
        self.assertEqual(sum(r["other_invalid"] for r in data["comparisons"]), 1)
        grades = [dict(group=g["group"], ranks=dict.fromkeys(g["outputs"], 1)) for g in groups]
        self.grades.write_text("".join(json.dumps(g) + "\n" for g in grades))
        self.cli(*report, fail=True)

    def test_judge_rejects_bad_usage_before_append(self):
        self.cli(*self.base, *self.paid, "--cases", "en-1")
        self.cli("blind", self.folder, self.review)
        args = ["judge", self.review / "groups.jsonl", self.grades, "--config", self.config,
                "--model", "judge", "--limit", "2", "--execute"]
        self.server.bad_usage.add(6)
        self.cli(*args, fail=True)
        self.assertEqual(len(self.grades.read_text().splitlines()), 1)
        self.cli(*args, "--resume")
        self.cli(*args, "--resume")
        self.assertEqual(len(self.server.calls), 7)
        self.assertEqual(len(self.grades.read_text().splitlines()), 2)

    def test_report_verifies_judged_answers(self):
        self.cli(*self.base, *self.paid, "--cases", "en-1")
        self.cli("blind", self.folder, self.review)
        groups = self.review / "groups.jsonl"
        altered = list(map(json.loads, groups.read_text().splitlines()))
        altered[0]["outputs"]["A"] = "Unrelated answer"
        other = self.review / "other.jsonl"
        other.write_text("".join(json.dumps(g) + "\n" for g in altered))
        args = ["--config", self.config, "--model", "judge", "--limit", "2", "--execute"]
        report = ["report", self.folder, self.review]
        stale = self.review / "stale.jsonl"
        self.cli("judge", other, stale, *args)
        self.cli(*report, stale, fail=True)

        self.cli("judge", groups, self.grades, *args)
        self.cli(*report, self.grades)
        grades = list(map(json.loads, self.grades.read_text().splitlines()))
        original = self.grades.read_text()
        grades[0]["manifest_sha256"] = "0" * 64
        self.grades.write_text("".join(json.dumps(g) + "\n" for g in grades))
        self.cli(*report, self.grades, fail=True)
        self.grades.write_text(original)
        self.grades.with_name(self.grades.name + ".manifest.json").unlink()
        self.cli(*report, self.grades, fail=True)
        manual = [dict(group=g["group"], ranks=g["ranks"]) for g in grades]
        self.grades.write_text("".join(json.dumps(g) + "\n" for g in manual))
        self.cli(*report, self.grades)

    def test_judge_resume(self):
        self.cli(*self.base, *self.paid, "--cases", "en-1", "fr-1")
        self.cli("blind", self.folder, self.review)
        groups = self.review / "groups.jsonl"
        args = ["judge", groups, self.grades, "--config", self.config,
                "--model", "judge", "--limit", "4", "--execute"]
        self.server.bad_grades.add(10)
        self.cli(*args, fail=True)
        self.assertEqual(len(self.server.calls), 10)
        original = self.grades.read_text()
        self.assertEqual(len(original.splitlines()), 1)
        self.cli(*args, fail=True)
        original_groups = groups.read_text()
        groups.write_text(original_groups.replace('"prompt":', '"prompt": "changed", "old_prompt":', 1))
        self.cli(*args, "--resume", fail=True)
        groups.write_text(original_groups)
        self.cli(*args, "--model", "b", "--resume", fail=True)
        self.grades.write_text(original + original)
        self.cli(*args, "--resume", fail=True)
        malformed = original + "{"
        self.grades.write_text(malformed)
        self.cli(*args, "--resume", fail=True)
        self.assertEqual(self.grades.read_text(), malformed)
        self.grades.write_text(original.rstrip("\n"))
        self.assertEqual(len(self.server.calls), 10)
        self.cli(*args, "--resume")
        self.assertEqual(len(self.server.calls), 13)
        self.assertTrue(self.grades.read_text().startswith(original))
        self.assertEqual(len(self.grades.read_text().splitlines()), 4)
        self.cli(*args, "--resume")
        self.assertEqual(len(self.server.calls), 13)
        self.cli("report", self.folder, self.review, self.grades)

    def test_transport_error_stops_run(self):
        args = [*self.base, *self.paid, "--cases", "en-1"]
        self.server.http_errors.add(2)
        self.cli(*args, fail=True)
        self.assertEqual(len(self.server.calls), 2)
        self.assertEqual(len((self.folder / "results.jsonl").read_text().splitlines()), 1)
        self.cli(*args, "--resume")
        self.assertEqual(len(self.server.calls), 5)
