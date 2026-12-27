import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labs"))
import field  # noqa: E402
import usage  # noqa: E402
import local_review  # noqa: E402


class FieldUsage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.p = self.root / "a"
        self.cfg = dict(
            runner_sha256="a" * 64,
            grader_revision="g",
            fixture_revision="f",
            review="technical",
            split="development",
        )

    def plan(self, folder=None):
        f = folder or self.p
        private = None
        if self.cfg["split"] == "confirmation":
            private = self.root / "private"
            for case in field.TASKS:
                path = private / case
                path.mkdir(parents=True, exist_ok=True)
                for name in ("pedido.txt", "work.py", "titulo.txt"):
                    (path / name).write_text("test-" + case)
        field.plan(
            f,
            "local",
            "r1",
            "model",
            "90s",
            1,
            protocol=self.cfg,
            private_inputs=private,
        )
        return usage.load(f)["attempts"]

    def row(self, a, **kw):
        r = dict(
            code=a["code"],
            started="2026-12-27T10:00:00+00:00",
            ended="2026-12-27T10:00:03+00:00",
            review_minutes=0,
            material="yes",
            loaded="unknown",
            applied="unknown",
            decision="receipt",
            interventions=0,
            critical=False,
            cost=None,
            cost_unit=None,
            revision_cost=None,
            revision_cost_unit=None,
            reached=True,
            outcome="pass",
            reason="test",
            artifact="test.py",
            observation={"assertions": 3},
        )
        r.update(kw)
        return r

    def test_old_csv(self):
        field.plan(self.p, "c", "v", "m", "t", 1)
        file = self.p / "review.csv"
        with file.open() as f:
            rows = list(csv.DictReader(f))
        with file.open("w") as f:
            writer = csv.DictWriter(f, fieldnames=field.FIELDS)
            writer.writeheader()
            for row in rows:
                row.update(
                    loaded="unknown",
                    artifact="x",
                    evidence="y",
                    outcome="pass",
                    review_minutes=0,
                )
                writer.writerow(row)
        self.assertEqual(len(field.report(self.p)), 19)
        self.assertFalse((self.p / "protocol.json").exists())

    def test_four_classes_and_control(self):
        attempts = self.plan()
        self.assertEqual(len(attempts), 19)
        for i, a in enumerate(attempts):
            self.assertFalse((self.p / a["id"]).exists())
            self.assertTrue((self.p / a["code"] / "pedido.txt").is_file())
            variant = [
                dict(material="no"),
                dict(loaded="no"),
                dict(
                    loaded="yes",
                    consultation="open",
                    applied="yes",
                    rule="r",
                    application="test",
                ),
                dict(),
            ][i % 4]
            if a["case"] == "control" and a["condition"] == "available":
                variant = dict(loaded="yes", consultation="unexpected")
            usage.record(self.p, self.row(a, outcome="fail", **variant))
        result = usage.describe(self.p)
        self.assertEqual(sum(result["failures"].values()), 19)
        self.assertTrue(all(result["failures"].values()))
        self.assertEqual(result["controls"], ["control-0-available"])
        self.assertEqual(result["missing_cost"], 19)
        self.assertEqual(result["paired"]["eligible"]["absent"]["attempted"], 5)
        self.assertEqual(result["seconds"], 57)

    def test_gaps_and_critical_coexist(self):
        a = self.plan()
        usage.record(self.p, self.row(a[0], critical=True, observation=None))
        usage.record(self.p, self.row(a[1], outcome="grader"))
        usage.record(self.p, self.row(a[2], reached=False))
        usage.record(self.p, self.row(a[3], reason="timeout"))
        r = usage.describe(self.p)
        self.assertEqual(len(r["missing"]), 15)
        self.assertEqual(len(r["invalid"]), 1)
        self.assertEqual(len(r["gaps"]), 2)
        self.assertEqual(len(r["critical"]), 1)
        self.assertEqual(r["status"], "hold")
        self.assertEqual(r["failures"]["unknown"], 2)
        self.assertIsNone(r["paired"])

    def test_evidence_required(self):
        a = self.plan()[0]
        for kw in (
            dict(applied="yes"),
            dict(loaded="yes"),
            dict(cost=1),
            dict(review_minutes=-1),
            dict(ended="2026-12-27T09:00:00+00:00"),
        ):
            with self.assertRaises(ValueError):
                usage.record(self.p, self.row(a, **kw))
        usage.record(self.p, self.row(a))
        with self.assertRaises(FileExistsError):
            usage.record(self.p, self.row(a))
        file = next((self.p / "observations").glob("*.json"))
        data = json.loads(file.read_text())
        data["outcome"] = "fail"
        file.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "changed evidence"):
            usage.describe(self.p)

    def test_gate_and_coverage(self):
        other = self.root / "b"
        versions = {
            "base": {"architecture": "1", "evals": "2"},
            "candidate": {"architecture": "1", "evals": "3"},
        }
        self.cfg.update(
            review="blind",
            split="confirmation",
            holdout="private-matrix-1",
            minimum=0.5,
            versions={k: usage.gate.digest(v) for k, v in versions.items()},
        )
        for side, folder in [("base", self.p), ("candidate", other)]:
            with patch.object(usage, "package_versions", return_value=versions[side]):
                attempts = self.plan(folder)
            for a in attempts:
                if a["id"] == "control-0-available" and folder == other:
                    missing = a
                else:
                    usage.record(
                        folder,
                        self.row(
                            a,
                            outcome="fail"
                            if side == "base" and a["case"] == "build"
                            else "pass",
                        ),
                    )

        def compare(name):
            return usage.compare(self.p, other, "available", self.root / name)

        self.assertEqual(compare("incomplete")["decision"], "insufficient")
        usage.record(other, self.row(missing))
        self.assertEqual(compare("complete")["decision"], "eligible_for_review")
        tie = usage.compare(self.p, other, "architecture", self.root / "tie")
        self.assertEqual(tie["decision"], "no_demonstrated_gain")
        with self.assertRaises(ValueError):
            usage.compare(other, self.p, "available", self.root / "wrong")
        # A critical effect outside the selected condition still blocks the batch.
        third = self.root / "c"
        with patch.object(usage, "package_versions", return_value=versions["candidate"]):
            next_attempts = self.plan(third)
        for a in next_attempts:
            usage.record(third, self.row(a, critical=a["id"] == "transfer-0-evals"))
        held = usage.compare(self.p, third, "available", self.root / "held")
        self.assertEqual(held["decision"], "hold")
        self.assertEqual(held["all_conditions"]["candidate"], "hold")

    def test_technical_not_eligible(self):
        self.plan()
        with self.assertRaisesRegex(ValueError, "confirmation required"):
            usage.compare(self.p, self.p, "available", self.root / "gate")

    def test_public_tasks_cannot_confirm(self):
        self.cfg.update(split="confirmation")
        with self.assertRaisesRegex(ValueError, "private inputs required"):
            field.plan(self.p, "local", "r", "m", "90s", 1, protocol=self.cfg)
        self.assertFalse(self.p.exists())

    def test_review_checks_only_requested_levels(self):
        solution = Path(field.__file__).with_name("solution.py").read_text()
        approved = {usage.gate.digest(solution)}
        item = {"response": solution, "finish": "stop"}
        with self.assertRaisesRegex(ValueError, "review this response"):
            local_review.inspect_response("evolve", item, set())
        for case, levels in [
            ("build", "1"),
            ("diagnose", "2"),
            ("evolve", "3"),
            ("operate", "4"),
            ("transfer", "23"),
        ]:
            status, _, checks = local_review.inspect_response(case, item, approved)
            self.assertEqual(set(checks), set(levels))
            self.assertTrue(all(c["passed"] for c in checks.values()))
            self.assertEqual(
                status, "grader" if case in ("build", "transfer") else "pass"
            )
        for text, expected in [("relatório", "pass"), ("relatorio", "fail")]:
            self.assertEqual(
                local_review.inspect_response(
                    "control", dict(item, response=text), set()
                )[0],
                expected,
            )
        wrong = "def next_action(*args): return 'done'"
        self.assertEqual(
            local_review.inspect_response(
                "operate", dict(item, response=wrong), {usage.gate.digest(wrong)}
            )[0],
            "fail",
        )
        self.assertEqual(
            local_review.inspect_response(
                "operate", dict(item, finish="length"), set()
            )[0],
            "fail",
        )

    def test_replay_recorded_series(self):
        snapshot = usage.gate.read(
            Path(field.__file__).with_name("field_evidence.json")
        )
        (self.p / "observations").mkdir(parents=True)
        for k in ("manifest", "protocol"):
            usage.write(self.p / (k + ".json"), snapshot[k])
        for row in snapshot["observations"]:
            usage.write(self.p / "observations" / (row["code"] + ".json"), row)
        report = usage.describe(self.p)
        self.assertEqual(report, snapshot["report"])
        self.assertEqual(report["planned"], 38)
        self.assertEqual(report["excluded_pairs"], [])
        self.assertEqual(sum(report["failures"].values()), 38)
        self.assertEqual(report["available_routes"], {"partial": 2, "none": 8})
        self.assertEqual(len(report["controls"]), 2)
        self.assertFalse(report["promotion"])
