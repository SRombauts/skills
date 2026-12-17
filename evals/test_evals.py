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

from .provider import parse


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append(body)
        prompt = body["messages"][-1]["content"]
        answer = prompt.split("Text to edit:\n")[-1]
        if body["model"] == "judge":
            answer = json.dumps(dict.fromkeys(json.loads(prompt)["outputs"], 1))
        if self.path == "/messages":
            data = dict(stop_reason="end_turn", content=[dict(type="text", text=answer)],
                        usage=dict(input_tokens=10, cache_read_input_tokens=2, output_tokens=7))
        else:
            data = dict(choices=[dict(finish_reason="stop", message=dict(content=answer))],
                        usage=dict(prompt_tokens=10, completion_tokens=7))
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

    def test_truncation(self):
        with self.assertRaises(ValueError):
            parse("chat", dict(usage={}, choices=[dict(finish_reason="length")]))
        with self.assertRaises(ValueError):
            parse("messages", dict(usage={}, stop_reason="max_tokens"))
