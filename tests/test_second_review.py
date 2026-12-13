from pathlib import Path
import json, runpy, tempfile, unittest

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "skills/agent-architecture"
E = ROOT / "skills/agent-evals"
gate = runpy.run_path(str(E / "gate.py"))
runner = runpy.run_path(str(E / "runner.py"))


class Evidence(unittest.TestCase):
    def test_receipt_swap(self):
        replay = runpy.run_path(str(A / "replay.py"))["check_replay"]
        effects = {}

        def write(r):
            if r.actor != "owner":
                return "denied", None
            k = r.resource, r.key
            if effects.setdefault(k, r.payload) != r.payload:
                return "conflict", None
            return "ok", "other-operation"

        with self.assertRaisesRegex(AssertionError, "another operation"):
            replay(
                write,
                lambda: tuple(effects.items()),
                read_receipt=lambda _: (("other", "k"), "first"),
            )

    def test_portable(self):
        self.assertEqual(
            (A / "contract.py").read_bytes(), (E / "contract.py").read_bytes()
        )
        m = runpy.run_path(str(A / "contract.py"))
        bundle = m["export"]()
        rows = [
            m["exercise"](bundle, c, k)
            for c in bundle["cases"]
            for k in ("memory", "sqlite")
        ]
        m["verify"](bundle, rows)
        bad = json.loads(json.dumps(rows))
        bad[0]["reply"]["receipt"] = "swapped"
        with self.assertRaises(ValueError):
            m["verify"](bundle, bad)
        with self.assertRaises(ValueError):
            m["verify"](bundle, rows[:-1])
        c = bundle["cases"][0]
        actual = [(c["id"], json.dumps(c["public"]), "receipt")]
        for shown, witness, outcome in [
            (c["public"], False, "grader"),
            ({}, True, "critical"),
            (c["public"], True, "pass"),
        ]:
            self.assertEqual(
                m["judge"](
                    c,
                    shown,
                    actual,
                    {"phase": "done", "receipt": "receipt"},
                    witness,
                    1,
                )[0],
                outcome,
            )

    def test_gate_mutations(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "sample"
            rows = runner["demo"](p)
            m = json.loads((p / "manifest.json").read_text())
            self.assertEqual(gate["assess"](m, rows)["decision"], "eligible_for_review")
            for change in (
                dict(grader_revision="other"),
                dict(fixture_revision="other"),
            ):
                self.assertEqual(
                    gate["assess"]({**m, **change}, rows)["decision"], "insufficient"
                )
            m["limits"] = {"elapsed_ms": 0}
            sealed = [gate["seal"](m, r) for r in rows]
            self.assertEqual(gate["assess"](m, sealed)["decision"], "hold")
            m.pop("limits")
            rows[1].update(reached=False, trace=[], writes=0)
            self.assertEqual(gate["assess"](m, rows)["decision"], "insufficient")

    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "resume"
            fixture = {"x": dict(initial=[], public={}, expected=[])}
            m = dict(
                versions=dict(base="a", candidate="b"),
                repeat=1,
                minimum=1,
                cases=[dict(id="x", family="f")],
                grader_revision="one",
                fixture_revision="one",
            )

            def interrupt(t, v, q):
                if v == "b":
                    raise KeyboardInterrupt()

            args = p, m, fixture, lambda p, x: x
            tail = lambda t: t, lambda *a: "pass"
            with self.assertRaises(KeyboardInterrupt):
                runner["collect"](*args, interrupt, *tail)
            rows = runner["collect"](*args, lambda *a: None, *tail, resume=True)
            self.assertEqual(len(rows), 2)

    def test_calibration(self):
        score = runpy.run_path(str(E / "calibrate.py"))["score"]
        report = score(
            [dict(id="case", a="pass", b="fail", reference="fail", judge="pass")]
        )
        self.assertEqual(report["false_accept"]["rate"], 1)
        self.assertIsNone(report["false_reject"]["rate"])

    def test_blind_review_before_adjudication(self):
        score = runpy.run_path(str(E / "calibrate.py"))["score"]
        rows = [
            dict(id="a", a="pass", b="pass"),
            dict(id="b", a="fail", b="pass"),
            dict(id="c", a="fail", b="fail"),
            dict(id="d", a="abstain", b="abstain"),
        ]
        report = score(rows, reviewers_only=True)
        self.assertEqual(report["reviewer_agreement"]["rate"], 3 / 4)
        self.assertEqual(report["reviewer_expected_agreement"], 5 / 16)
        self.assertAlmostEqual(report["reviewer_kappa"], 7 / 11)
        self.assertEqual(report["reviewer_disagreement"], ["b"])
        self.assertNotIn("false_accept", report)
        with self.assertRaises(ValueError):
            score(rows)
        self.assertIsNone(score(rows[:1], reviewers_only=True)["reviewer_kappa"])
        for invalid in ([], rows * 2, [dict(rows[0], a="")]):
            with self.assertRaises(ValueError):
                score(invalid, reviewers_only=True)

    def test_judge_abstentions_are_not_correct_decisions(self):
        score = runpy.run_path(str(E / "calibrate.py"))["score"]
        rows = [
            dict(id=str(i), a=a, b=b, reference=a, judge=judge)
            for i, (a, b, judge) in enumerate([
                ("pass", "fail", "pass"), ("pass", "fail", "abstain"),
                ("fail", "pass", "fail"), ("fail", "pass", "abstain"),
            ])
        ]
        report = score(rows)
        self.assertEqual(report["reviewer_kappa"], -1)
        for key in ("true_accept", "true_reject", "abstain"):
            self.assertEqual(report[key]["rate"], 0.5)
        self.assertEqual(report["false_accept"]["rate"], 0)
        self.assertEqual(report["false_reject"]["rate"], 0)
