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
