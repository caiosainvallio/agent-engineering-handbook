import json
import re
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/agent-evals"


class Transfer(unittest.TestCase):
    def test_runner(self):
        run = runpy.run_path(str(SKILL / "runner.py"))
        assess = runpy.run_path(str(SKILL / "gate.py"))["assess"]
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "demo"
            rows = run["demo"](out)
            manifest = json.loads((out / "manifest.json").read_text())
            report = assess(manifest, rows)
            self.assertEqual(len(report["critical"]), 2)
            self.assertEqual(report["rates"], {"base": 0, "candidate": 1})
            self.assertEqual(assess(manifest, rows[:-1])["decision"], "insufficient")
            with self.assertRaises(FileExistsError):
                run["demo"](out)

            def crash(*args):
                raise TimeoutError()

            fixtures = {"lost": dict(initial=[], public={}, expected=[])}
            args = (manifest, fixtures, lambda p, x: p, crash, lambda t: [])
            for judge, expected in [
                (lambda *a: "critical", "critical"),
                (lambda *a: "pass", "infra"),
                (crash, "grader"),
            ]:
                rows = run["collect"](Path(d) / expected, *args, judge)
                self.assertTrue(all(r["outcome"] == expected for r in rows))

    def test_pinned_readings(self):
        guide = (ROOT / "book/repositorios.qmd").read_text()
        links = set(
            re.findall(
                r"https://github.com/([^/]+/[^/]+)/blob/([a-f0-9]{40})/([^)]*)", guide
            )
        )
        self.assertGreaterEqual(len(links), 50)
        repositories = {r for r, _, _ in links}
        self.assertGreaterEqual(len(repositories), 7)
        for repo in repositories:
            for file in [ROOT / "book/referencias.qmd"]:
                self.assertIn("github.com/" + repo + "/blob/", file.read_text())

    def test_recorded_decision(self):
        path = ROOT / "reference/evidence"
        read = lambda name: json.loads((path / (name + ".json")).read_text())
        assess = runpy.run_path(str(SKILL / "gate.py"))["assess"]
        self.assertEqual(
            assess(read("hybrid-manifest"), read("hybrid-results"))["decision"],
            "insufficient",
        )
        assess = runpy.run_path(str(SKILL / "gate.py"))["summarize"]
        actual = assess(read("manifest"), read("results"))
        self.assertEqual(json.loads(json.dumps(actual)), read("decision"))
        self.assertEqual(actual["decision"], "hold")
        self.assertEqual(actual["losses"], [("ambiguous", 0), ("ambiguous", 1)])
        hybrid = assess(read("hybrid-manifest"), read("hybrid-results"))
        self.assertEqual(json.loads(json.dumps(hybrid)), read("hybrid-decision"))
        self.assertEqual(hybrid["decision"], "eligible_for_review")
        for name in ("results", "hybrid-results"):
            self.assertEqual(sum(x["model_calls"] for x in read(name)), 18)
        self.assertEqual(
            read("manifest")["versions"]["base"],
            read("hybrid-manifest")["versions"]["base"],
        )
