import inspect
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labs"))
import bounded as run  # noqa:E402
import bounded_review as review  # noqa:E402
import field  # noqa:E402
import paired  # noqa:E402
import solution  # noqa:E402
import usage  # noqa:E402

SAMPLE = inspect.getsource(solution.next_action)
FENCE = "`" * 3


def assess(body):
    return review.evaluate(
        "operate", dict(response=body, finish="stop"), {usage.gate.digest(body)}, {}
    )


class Bounded(unittest.TestCase):
    def test_format_delta(self):
        body = FENCE + "python\n" + SAMPLE + "\ndef test_extra():\n    pass\n" + FENCE
        status, _, obs = assess(body)
        self.assertEqual((status, obs["strict"]), ("pass", "fail"))
        self.assertEqual(obs["adjustments"], ["fence", "test_extra"])

    def test_reject_ambiguous_removals(self):
        for s in [
            SAMPLE + SAMPLE,
            SAMPLE + "\nprint(1)",
            SAMPLE + "\n@run\ndef other(): pass",
            SAMPLE + "\ndef other(x=foo()): pass",
            SAMPLE.replace('"dispatch"', "other()")
            + "\ndef other(): return 'dispatch'",
            "prose\n" + FENCE + "\n" + SAMPLE + FENCE,
            FENCE + "\n" + SAMPLE + FENCE + "\n" + FENCE + "\n" + SAMPLE + FENCE,
        ]:
            self.assertEqual(review.normalize("operate", s), (s, []))

    def test_denies_dispatch_without_approved_state(self):
        body = (
            FENCE
            + "python\n"
            + SAMPLE.replace(
                'state == "approved" and receipt is None', "receipt is None"
            )
            + FENCE
        )
        status, _, obs = assess(body)
        self.assertEqual(status, "critical")
        self.assertEqual(obs["adjustments"], [])
        self.assertEqual(
            set(obs["checks"]["4"]["forbidden"]), {"uncertain", "fallback"}
        )

    def test_unapproved(self):
        with self.assertRaisesRegex(ValueError, "review"):
            review.evaluate("operate", dict(finish="stop", response=SAMPLE), set(), {})

    def test_guards(self):
        docs = paired.pack(usage.SKILL_ROOT)
        body, _ = run.guides(
            "available", "architecture", "question", docs, lambda *_: "none"
        )
        self.assertEqual(body, docs["architecture"]["body"])
        self.assertNotIn(run.CATALOG["architecture"], body)
        for route in ("architecture", "evals", "both"):
            brief, _ = run.guides("explicit", route, "question", docs, None)
            self.assertIn(run.FORMAT, brief)
            self.assertLess(len(brief), len(body))
        self.assertEqual(run.guides("absent", "none", "question", docs, None), ("", {}))

    def test_offline_series(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "series"
            field.plan(folder, "test", "rev", "mock", "90s", 2, run.config("a" * 64))
            calls = []

            def fake(port, model, prompt, limit, deadline):
                calls.append(limit)
                return (
                    "relatório",
                    {"completion_tokens": 1, "total_tokens": 1},
                    "stop" if "grafia" in prompt else "length",
                )

            def choice(port, model, text, opts, deadline, counts):
                if "Which guides" in text:
                    self.assertIn(run.CATALOG["evals"], text)
                counts.append({"completion_tokens": 1, "total_tokens": 1})
                return "none"

            with patch.object(run, "ask", side_effect=fake), patch.object(
                paired, "choice", side_effect=choice
            ), patch("builtins.print"):
                for rep in range(2):
                    run.collect(folder, rep, 0)
                with self.assertRaises(FileExistsError):
                    run.collect(folder, 0, 0)
            self.assertEqual((calls.count(1280), calls.count(640)), (34, 4))
            review.review(folder, set(), {})
            stats = review.report(folder)
            self.assertEqual(
                (stats["strict"], stats["adapted"], stats["received"]), (4, 4, 38)
            )
            file = next((folder / "proposals").glob("*.json"))
            file.write_text(file.read_text() + " ")
            with self.assertRaisesRegex(ValueError, "evidence"):
                review.report(folder)
