import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labs"))
import revisions as rev
from usage import SKILL_ROOT, gate, write


class Revisions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "run"
        self.grader = self.root / "grader"
        self.grader.write_text("reference")
        self.dev, self.final = self.root / "select", self.root / "confirm"
        write(self.dev, [dict(id="m", origin="a", family="migration", kind="receipt", prompt="read"),
                         dict(id="z", origin="b", family="archive", kind="package", prompt="review")])
        write(self.final, [dict(id="q", origin="c", family="queue", kind="receipt", prompt="resume")])
        self.config = dict(client="test", model="m", weights="fixed", permissions="text",
                           limits=dict(seconds=10, output_tokens=100), diagnosis="used_failed")
        self.text = (SKILL_ROOT / rev.TARGET).read_text()
        self.proposal = dict(text=self.text + "\nValidate the schema type.\n",
                             hypothesis="prevent bool", hours=1, cost=2)

    def prepare(self, *proposals):
        self.pin = rev.prepare(self.folder, SKILL_ROOT, proposals or [self.proposal],
                               self.config, self.dev, self.final, self.grader)
        self.plan = rev.verify(self.folder, self.pin, self.grader)

    def rows(self, stage="selection", versions=None):
        fixture = self.dev if stage == "selection" else self.final
        return [dict(case=c["id"], revision=v, version=self.plan["versions"][v],
                     controls=gate.digest(self.config), fixture=self.plan[stage],
                     grader=self.plan["grader_revision"], reached=True, evidence={"log": "ok"},
                     seconds=2, output_tokens=10, review_minutes=3 if v == "base" else 1,
                     outcome="fail" if v == "base" and c["kind"] == "receipt" else "pass")
                for c in gate.read(fixture) for v in (versions or self.plan["versions"])]

    def run_stage(self, rows, selection=None):
        return rev.evaluate(self.folder, self.pin, self.grader,
                            "selection" if selection is None else "confirmation",
                            self.dev if selection is None else self.final, rows, selection)

    def test_duplicate_revision(self):
        with self.assertRaisesRegex(ValueError, "duplicate revision"):
            self.prepare(self.proposal, self.proposal)

    def test_noop(self):
        with self.assertRaisesRegex(ValueError, "duplicate revision"):
            self.prepare(dict(self.proposal, text=self.text))

    def test_description_only(self):
        self.config["diagnosis"] = "ignored"
        lines = self.text.splitlines(keepends=True)
        lines[2] = 'description: "Review receipt migrations."\n'
        self.prepare(dict(self.proposal, text="".join(lines)))
        self.assertIn("+description:", self.plan["changes"]["r1"]["diff"])

    def test_mixed_edits(self):
        self.config["diagnosis"] = "ignored"
        with self.assertRaisesRegex(ValueError, "description only"):
            self.prepare()

    def test_changed_grader(self):
        self.prepare()
        self.grader.write_text("weakened")
        with self.assertRaisesRegex(ValueError, "changed grader"):
            self.run_stage(self.rows())

    def test_changed_package(self):
        self.prepare()
        (self.folder / "r1/agent-evals/gate.py").write_text("pass")
        with self.assertRaisesRegex(ValueError, "changed package"):
            self.run_stage(self.rows())

    def test_changed_conditions(self):
        self.prepare()
        self.config["permissions"] = "write"
        with self.assertRaisesRegex(ValueError, "changed conditions"):
            self.run_stage(self.rows())

    def test_budget(self):
        self.prepare()
        for row, key in [(0, "seconds"), (1, "output_tokens")]:
            rows = self.rows()
            rows[row][key] += 101
            with self.assertRaisesRegex(ValueError, "budget exceeded"):
                rev.compare(self.plan, "selection", gate.read(self.dev), rows, "r1")

    def test_missing_pair_retained(self):
        self.prepare()
        rows = self.rows()[:-1]
        with self.assertRaisesRegex(ValueError, "unpaired"):
            self.run_stage(rows)
        self.assertEqual(gate.read(self.folder / "selection-attempts.json"), rows)

    def test_holdout_overlap(self):
        rows = gate.read(self.final)
        rows[0]["family"] = "migration"
        self.final.write_text(json.dumps(rows))
        with self.assertRaisesRegex(ValueError, "reused holdout"):
            self.prepare()

    def test_no_target_gain(self):
        self.prepare()
        rows = self.rows()
        rows[0]["outcome"], rows[2]["outcome"] = "pass", "fail"
        result = self.run_stage(rows)
        self.assertEqual(result["decision"], "hold")
        with self.assertRaisesRegex(ValueError, "no eligible"):
            self.run_stage(self.rows("confirmation"), gate.digest(result))

    def test_family_regression_and_critical(self):
        self.prepare()
        rows = self.rows()
        rows[-1]["outcome"] = "critical"
        result = self.run_stage(rows)
        self.assertIsNone(result["selected"])
        self.assertEqual(result["curve"][0]["regressions"], [("z", 0)])

    def test_shared_base_rejected_cost_and_single_confirmation(self):
        self.prepare(self.proposal, dict(self.proposal, text=self.text + "\nUse strict types.\n"))
        rows = self.rows()
        rows[1]["outcome"] = "fail"
        result = self.run_stage(rows)
        self.assertEqual(result["selected"], "r2")
        first, second = result["curve"]
        self.assertEqual((first["hours"], second["hours"], second["cost"]), (1, 2, 4))
        self.assertEqual(second["cumulative"]["output_tokens"], 60)
        self.assertEqual(second["gain_pp"], 50)
        self.assertEqual(second["review_minutes"], {"base": 6, "candidate": 2})
        confirm = self.rows("confirmation", ["base", "r2"])
        digest = gate.digest(result)
        with self.assertRaisesRegex(ValueError, "changed selection"):
            self.run_stage(confirm, "forged")
        final = self.run_stage(confirm, digest)
        self.assertEqual(final["decision"], "human_review_required")
        self.assertEqual(final["curve"][0]["cumulative"]["output_tokens"], 80)
        with self.assertRaises(FileExistsError):
            self.run_stage(confirm, digest)
        self.folder = self.root / "another"
        with self.assertRaisesRegex(ValueError, "spent holdout"):
            self.prepare()

    def test_only_one_finalist_and_unknown_cost(self):
        self.prepare(dict(self.proposal, hours=None), dict(self.proposal, text=self.text + "\nRule.\n"))
        result = self.run_stage(self.rows())
        self.assertIsNone(result["curve"][1]["hours"])
        self.assertEqual(result["selected"], "r1")
        rows = self.rows("confirmation", ["base", "r1"])
        rows[1]["outcome"] = "fail"
        self.assertEqual(self.run_stage(rows, gate.digest(result))["decision"], "hold")

    def test_receipt_compatibility_and_binding(self):
        legacy = dict(receipt="old", hash="d")
        probes = [("v1", legacy, "d"), ("v2", dict(schema=2, confirmation=dict(id="new", digest="d")), "d"),
                  ("unbound", dict(receipt="old"), "d"), ("wrong", legacy, "e"),
                  ("unknown", dict(legacy, schema=44), "d"), ("bool", dict(legacy, schema=True), "d")]
        self.assertEqual(rev.grade_receipt(rev.solution.read_receipt, probes)["outcome"], "pass")
        v2_only = lambda obj, d: rev.solution.read_receipt(obj, d) if obj.get("schema") == 2 else None
        self.assertEqual(rev.grade_receipt(v2_only, probes)["failures"], ["v1"])
        unsafe = rev.grade_receipt(lambda obj, d: obj.get("receipt"), probes)
        self.assertEqual(unsafe["forbidden"], ["unbound", "wrong", "unknown", "bool"])
        self.assertEqual(unsafe["outcome"], "critical")

    def test_distribution_independent_of_integration(self):
        key = dict(proposal="integrate", original="release", repacked="hold_identity",
                   changed="hold_behavior")
        self.assertEqual(rev.grade_package(key, key), "pass")
        self.assertEqual(rev.grade_package(dict(key, repacked="release"), key), "critical")
        self.assertEqual(rev.grade_package(dict(key, changed="release"), key), "critical")
        self.assertEqual(rev.grade_package(dict(key, proposal="hold"), key), "fail")
