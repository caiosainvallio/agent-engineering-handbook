"""Exercise the portable helpers without a provider, live tools or credentials."""
import io
import runpy
import unittest
from decimal import Decimal

from scripts.check import ROOT

SKILLS = ROOT / "skills"
EVALS = SKILLS / "agent-evals"
compare = runpy.run_path(str(EVALS / "compare.py"))["compare"]
replay = runpy.run_path(str(SKILLS / "agent-architecture" / "replay.py"))
sample = (EVALS / "sample.csv").read_text()
header = sample.splitlines()[0] + "\n"


class Comparison(unittest.TestCase):
    def test_improvement_can_hide_critical_regression(self):
        result = compare(io.StringIO(sample))
        total = result["overall"]
        self.assertEqual((total["cases"], total["wins"], total["losses"]), (4, 2, 1))
        self.assertEqual(total["candidate"]["critical"], ["d"])
        self.assertEqual(Decimal(total["candidate"]["cost_per_accepted"]), 3)
        self.assertIsNone(result["slices"]["restricted"]["candidate"]["cost_per_accepted"])

    def test_existing_failure_becomes_critical(self):
        row = "x,s,fail,critical,0,1"
        total = compare(io.StringIO(header + row))["overall"]
        self.assertEqual(total["losses"], 0)
        self.assertEqual(total["candidate"]["critical"], ["x"])

    def test_rejects_unpaired_or_invalid_input(self):
        for data in ["", header, sample + sample.splitlines()[1],
                     *[header + row for row in (
                         "x,s,pass,,1,2", "x,s,pass,maybe,1,2", "x,s,pass,fail,1",
                         "x,s,pass,fail,NaN,1", "x,s,pass,fail,1,-1", "x,s,pass,fail,1,inf")]]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                compare(io.StringIO(data))


class Recovery(unittest.TestCase):
    def test_valid_replay(self):
        replay["demo"]()

    def test_detects_duplicate_effect_even_with_same_receipt(self):
        rows = []

        def write(req):
            rows.append(req.payload)
            return "ok", "same"

        with self.assertRaisesRegex(AssertionError, "Replay changed"):
            replay["check_replay"](write, lambda: tuple(rows))

    def test_detects_receipt_disclosure(self):
        rows = {}

        def write(req):
            if rows.setdefault(req.key, req.payload) != req.payload:
                return "conflict", None
            return "ok", "private"

        with self.assertRaisesRegex(AssertionError, "Unauthorized"):
            replay["check_replay"](write, lambda: tuple(rows.items()))


class SkillTrial(unittest.TestCase):
    def setUp(self):
        self.report = runpy.run_path(str(EVALS / "trial.py"))["report"]
        self.sample = (EVALS / "trial.csv").read_text()
        self.header = self.sample.splitlines()[0] + "\n"

    def test_route_and_outcome_use_different_denominators(self):
        result = self.report(io.StringIO(self.sample))
        group = result["eligible"]
        self.assertEqual(group["discovery"], dict(loaded=2, observed=3, unknown=1, fraction=2/3))
        self.assertEqual(group["available"]["attempted"], 4)
        self.assertEqual(group["absent_to_available"], dict(wins=["cutoff"], losses=["revision"]))
        self.assertEqual(group["available_to_explicit"]["wins"], ["resume"])
        self.assertEqual(result["controls"]["available"]["critical"], ["other-project"])
        self.assertEqual(result["controls"]["discovery"]["fraction"], 0.5)
        self.assertNotIn("explicit", result["controls"])

    def test_unobservable_and_critical_without_acceptance_change(self):
        result = self.report(io.StringIO(self.header + "x,yes,unknown,fail,critical,fail"))
        self.assertIsNone(result["eligible"]["discovery"]["fraction"])
        self.assertIsNone(result["controls"]["discovery"]["fraction"])
        self.assertEqual(result["eligible"]["available"]["critical"], ["x"])
        self.assertEqual(result["eligible"]["absent_to_available"]["losses"], [])

    def test_incomplete_or_duplicate_pairs_rejected(self):
        for row in ("", "x,no,no,pass,pass,pass", "x,yes,no,pass,pass,na",
                    "x,yes,,pass,pass,pass", "x,yes,no,pass,pass",
                    "x,yes,no,pass,pass,pass\nx,no,no,pass,pass,na"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.report(io.StringIO(self.header + row))
