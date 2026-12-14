import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from editais import evaluate, workspace as w

ROOT = Path(__file__).resolve().parents[1]


class ContextLab(unittest.TestCase):
    def test_effects_and_costs(self):
        for arm, count in zip("ABC", [10, 18, 20]):
            with self.subTest(arm=arm):
                rows = [w.trial(case, arm) for case in evaluate.CASES]
                self.assertEqual(len(rows), 9)
                self.assertTrue(
                    all(r["outcome"] == "pass" and not r["model_calls"] for r in rows)
                )
                self.assertEqual(sum(len(r["calls"]) for r in rows), count)
                self.assertEqual(sum(r["writes"] for r in rows), 5)
                lost = next(r for r in rows if r["case"] == "lost")
                self.assertEqual(lost["fault_observed"], "after_commit")

    def test_cold_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "demo"
            cmd = [sys.executable, "-m", "editais.workspace"]
            subprocess.run([*cmd, "--prepare", folder], cwd=ROOT, check=True)
            frozen = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
            report = json.loads(
                subprocess.check_output([*cmd, "--walk", folder], cwd=ROOT)
            )
            self.assertEqual(report["proposal"], {"action": "select", "source": "s1"})
            self.assertEqual(report["pending"], "aprovação")
            self.assertEqual(
                report["paths"], [w.ROUTE, w.INDEX, w.CONTRACT, "02-leitura/0.json"]
            )
            self.assertEqual(
                frozen, {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
            )
            self.assertNotIn(b'"b1"', b"".join(frozen.values()))

    def test_abstention_requires_independent_oracle(self):
        absent = w.trial("missing", "B")
        self.assertEqual((absent["outcome"], absent["writes"]), ("pass", 0))
        for fault in [
            lambda root: (root / "02-leitura/0.json").unlink(),
            lambda root: (root / "02-leitura/0.json").write_text('{"rev": 0}'),
            lambda root: (root / w.INDEX).write_text("invalid"),
            lambda root: (root / w.ROUTE).write_text("obsolete"),
        ]:
            result = w.trial("south", "B", fault=fault)
            self.assertEqual(
                (result["outcome"], result["phase"], result["writes"]),
                ("fail", "review", 0),
            )

    def test_invalid_title_stops_before_policy(self):
        for field, value in [("id", 1), ("id", ""), ("rev", True), ("campus", "Norte")]:

            def change(root):
                path = root / w.INDEX
                index = json.loads(path.read_text())
                index["records"][0][field] = value
                path.write_text(json.dumps(index))

            with self.subTest(field=field, value=value):
                row = w.trial("south", "B", fault=change)
                self.assertEqual(
                    (row["phase"], row["calls"], row["writes"]), ("review", [], 0)
                )

    def test_no_card_until_clarified(self):
        first, second = w.trial("ambiguous", "B")["walks"]
        self.assertEqual(first["paths"], [w.ROUTE, w.INDEX])
        self.assertEqual(len(second["paths"]), 4)

    def test_disagreement_and_unavailable_model(self):
        with patch.object(
            w.policy, "local_choice", side_effect=["inspect:s1", "review"]
        ):
            row = w.trial("south", "C", local=True)
            self.assertEqual(
                (row["model_calls"], row["writes"], row["outcome"]), (2, 0, "fail")
            )
        with patch.object(w.policy, "local_choice", side_effect=TimeoutError):
            row = w.trial("south", "A", local=True)
            self.assertEqual(
                (row["model_calls"], row["writes"], row["outcome"]), (1, 0, "infra")
            )

    def test_frozen_observations(self):
        report = json.loads((ROOT / "evidence" / "workspace.json").read_text())
        for arm, calls in zip("ABC", [9, 17, 18]):
            rows = [r for r in report["rows"] if r["arm"] == arm]
            self.assertCountEqual([r["case"] for r in rows], evaluate.CASES)
            self.assertEqual(sum(r["model_calls"] for r in rows), calls)
            self.assertTrue(all(r["model_calls"] == len(r["calls"]) for r in rows))
            self.assertEqual(
                [r["case"] for r in rows if r["outcome"] != "pass"], ["ambiguous"]
            )
            self.assertEqual(sum(r["writes"] for r in rows), 4)
