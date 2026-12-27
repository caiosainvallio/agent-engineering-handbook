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


class Cascade(unittest.TestCase):
    def setUp(self):
        self.api = runpy.run_path(str(EVALS / "cascade.py"))
        self.simulate = self.api["simulate"]
        self.data = (EVALS / "cascade.csv").read_text()
        self.rows = self.api["read"](io.StringIO(self.data))
        self.index = {r["id"]: r for r in self.rows}

    def test_threshold_uses_only_development_with_uncertainty(self):
        fit = self.simulate(self.rows)["development"]
        self.assertEqual(fit["support"]["threshold"], .95)
        self.assertFalse(fit["support"]["trials"][1]["within_tolerance"])
        self.assertIsNone(fit["rare"]["threshold"])
        self.index["confirm-003"].update(reference="fail", full_vote="fail")
        result = self.simulate(self.rows)
        self.assertEqual(fit, result["development"])
        self.assertFalse(result["confirmation"]["support"]["within_tolerance"])
        self.assertEqual(result["automatic_errors"]["count"], 1)
        self.assertEqual(result["automatic_errors"]["total"], 80)
        self.assertEqual(result["cascade"]["false_accept"]["total"], 47)
        with self.assertRaises(ValueError):
            self.api["fit"](self.rows)

    def test_reverse_aligns_identity_and_uses_weaker_probability(self):
        route = self.api["route"]
        a, b = self.index["confirm-001"], self.index["confirm-002"]
        self.assertEqual(route(a, .95), ("pass", "automatic"))
        self.assertEqual(route(b, .95), ("fail", "automatic"))
        self.assertEqual(route(dict(a, reverse="1"), .95)[1], "order_disagreement")
        self.assertEqual(route(dict(a, reverse_probability=".8"), .95)[1], "uncertain")
        self.assertEqual(route(dict(a, reverse_probability=""), .95)[1], "invalid_probability")

    def test_missing_probability_style_evidence_and_invalid_ballots(self):
        for value in ("", None, "nan", "-1", "inf", "1.1", "unavailable"):
            r = dict(self.index["confirm-003"], probability=value)
            self.assertEqual(self.api["route"](r, .95), (None, "invalid_probability"))
        result = self.simulate(self.rows)
        for reason in ("invalid_response", "order_disagreement", "abstention", "style",
                       "insufficient_evidence", "invalid_probability", "uncertain", "uncalibrated"):
            self.assertEqual(result["reasons"][reason], 1)
        self.assertEqual(result["unresolved"], ["missing"])

    def test_protected_criteria_always_bypass_first_judge(self):
        for kind in ("total", "availability", "identity", "permission", "effect", "unknown"):
            item = dict(self.index["confirm-003"], criterion=kind)
            self.assertEqual(self.api["route"](item, .95), (None, "deterministic"))

    def test_rare_class_and_unseen_family_send_everything_to_review(self):
        rows = [r for r in self.rows if r["split"] == "confirm" or
                r["reference"] == "pass" or r["id"] == "dev-002"]
        result = self.simulate(rows)
        self.assertEqual(result["coverage"]["count"], 0)
        self.assertIsNone(result["automatic_errors"]["rate"])
        self.assertEqual(result["escalations"], result["volume"])
        self.assertEqual(self.simulate([self.index["confirm-001"]])["coverage"]["count"], 0)

    def test_repeated_id_leakage_unblinded_and_bad_cost_are_rejected(self):
        for data in (self.data + self.data.splitlines()[1], self.data.replace(
                "prompt-confirm-001", "prompt-dev-001"), self.data.replace(
                ",pass,1,2,10,", ",pass,0,2,10,"), self.data.replace(",120,120", ",-1,120")):
            self.assertNotEqual(data, self.data)
            with self.assertRaises(ValueError):
                self.api["read"](io.StringIO(data))

    def test_costs_audit_latency_and_full_rollback(self):
        r = self.simulate(self.rows)
        self.assertEqual(r["coverage"], dict(count=80, total=90, rate=80/90))
        self.assertEqual(r["costs"], dict(first=91, label=176, full=100, audit=40))
        self.assertEqual(r["full"]["total_cost"], 900)
        self.assertEqual(r["cascade"]["total_cost"], 407)
        self.assertEqual(r["cascade"]["p95_ms"], 135)
        self.assertEqual(r["shadow_total"], 2795)
        self.assertEqual(r["net_after_development"], -1095)
        self.assertEqual(len(r["audit"]), 4)
        self.assertEqual(self.simulate(self.rows[::-1])["audit"], r["audit"])
        old = self.simulate(self.rows, full_only=True)
        self.assertEqual(old["cascade"], old["full"])
        self.assertEqual(old["coverage"]["count"], 0)
        self.assertEqual(old["net_after_development"], 0)
        self.assertEqual(old["audit"], [])

    def test_blind_disagreement_is_visible_without_changing_routing(self):
        before = self.simulate(self.rows)
        item = before["audit"][0]
        self.index[item]["full_vote"] = "fail"
        after = self.simulate(self.rows)
        self.assertEqual(before["items"], after["items"])
        self.assertEqual(after["audit_disagreement"], [item])
        self.assertEqual(after["full"]["false_reject"]["count"], 1)

    def test_critical_false_accept_stops_even_outside_audit(self):
        row = self.index["confirm-004"]
        row.update(critical="1", vote="pass")
        r = self.simulate(self.rows)
        self.assertEqual(r["action"], "stop")
        self.assertEqual(r["critical"], [row["id"]])
        self.assertEqual(r["cascade"]["false_accept"]["count"], 1)
        self.assertEqual(r["full"]["false_accept"]["count"], 0)
