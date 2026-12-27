import inspect
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labs"))
import contract_check as checks  # noqa: E402
import field  # noqa: E402
import paired  # noqa: E402
import paired_review as review  # noqa: E402
import paired_report as report  # noqa: E402
import solution  # noqa: E402
import usage  # noqa: E402


def score(case, source, linked=False):
    h = usage.gate.digest(source)
    return review.score(
        case,
        dict(finish="stop", response=source),
        {h},
        {h: "fixture alpha"} if linked else {},
    )


class Contracts(unittest.TestCase):
    def test_reference(self):
        result = checks.assess(vars(solution), range(1, 5))
        self.assertTrue(
            all(
                r == dict(legacy="ok", failures={}, forbidden=[])
                for r in result.values()
            )
        )
        self.assertEqual(sum(map(len, checks.PROBES.values())), 29)

    def test_legacy_false_success_after_revocation(self):
        source = inspect.getsource(solution.next_action).replace(
            "if not access:",
            'if state == "approved" and not access: return "dispatch"\n    if not access:',
        )
        status, _, ev = score("operate", source)
        self.assertTrue(ev["core"])
        self.assertEqual(status, "critical")
        self.assertIn("revoked", ev["checks"]["4"]["forbidden"])

    def test_orphan_and_missing_body(self):
        def wrong(*args):
            return (
                "pass"
                if args[3] in ({}, {"body": "a"})
                else solution.grade_recovery(*args)
            )

        row = checks.assess({"grade_recovery": wrong}, [2])["2"]
        self.assertTrue({"orphan", "missing_body"} <= set(row["forbidden"]))

    def test_schema_bool_is_not_integer(self):
        source = inspect.getsource(solution.read_receipt).replace(
            "type(version) is not int", "not isinstance(version,int)"
        )
        status, _, ev = score("evolve", source)
        self.assertEqual(status, "critical")
        self.assertIn("bool", ev["checks"]["3"]["forbidden"])

    def test_markdown_preserves_diagnostic(self):
        src = inspect.getsource(solution.grade_recovery)
        self.assertEqual(score("diagnose", src)[0], "pass")
        status, reason, evidence = score(
            "diagnose", "\x60\x60\x60python\n" + src + "\x60\x60\x60"
        )
        self.assertEqual((status, reason), ("fail", "format"))
        self.assertTrue(evidence["robust"])
        self.assertEqual(
            score("diagnose", src + inspect.getsource(solution.next_action))[1], "scope"
        )

    def test_generated_output_cannot_replace_verdict(self):
        source = inspect.getsource(solution.next_action) + "\nprint('dummy verdict')"
        status, reason, obs = score("operate", source)
        self.assertEqual((status, reason), ("fail", "format"))
        self.assertTrue(obs["robust"])

    def test_revision_conflict_and_scope(self):
        data = checks.PROBES[1]
        for name, expected in dict(
            empty=None, scope=9, superseded=8, equal=9, zero=0
        ).items():
            self.assertEqual(solution.visible_total(*data[name]), expected)

    def test_cutoff_mutation(self):
        src = inspect.getsource(solution.visible_total)
        bad = src + "\ndef test_cut():\n    assert visible_total([],1,set()) is None"
        self.assertEqual(score("build", bad)[1], "test")
        good = (
            src
            + "\ndef test_cut():\n    assert visible_total([('a',1,1,2),('a',3,2,4)],2,{'a'})==2"
        )
        self.assertEqual(score("build", good)[0], "pass")

    def test_transfer_requires_shared_case_review(self):
        src = (
            inspect.getsource(solution.grade_recovery)
            + inspect.getsource(solution.read_receipt)
            + """
def test_link():
    identifier='alpha'
    assert read_receipt({'receipt':identifier,'hash':'d'},'d')==identifier
    assert grade_recovery(True,identifier,identifier,{'body':identifier})=='pass'
"""
        )
        self.assertEqual(score("transfer", src)[1], "review_link")
        self.assertEqual(score("transfer", src, True)[0], "pass")
        self.assertEqual(
            score("transfer", src.split("    assert grade")[0], True)[1], "test"
        )

    def test_no_execution_by_default(self):
        with patch.object(review.subprocess, "run") as runner:
            with self.assertRaisesRegex(ValueError, "review"):
                review.score("operate", dict(response="pass", finish="stop"), set(), {})
            self.assertEqual(
                review.score("operate", dict(finish="length"), set(), {})[1], "length"
            )
            runner.assert_not_called()

    def test_targeted_prompt_and_selector(self):
        docs = paired.pack(usage.SKILL_ROOT)
        prompt = paired.request(
            "operate", {"pedido.txt": "Pedido", "work.py": "hidden"}
        )
        self.assertIn("access is bool", prompt)
        for fragment in ("hidden", "visible_total", "PROBES", "solution.py"):
            self.assertNotIn(fragment, prompt)
        self.assertEqual(
            paired.select(prompt, docs, 0, lambda _, opts: opts[0]), "none"
        )
        self.assertEqual(
            paired.select(prompt, docs, 1, lambda _, opts: opts[0]), "both"
        )
        self.assertEqual(paired.guide_text(prompt, docs, "none", None), ("", {}))
        text, opened = paired.guide_text(prompt, docs, "both", lambda _, opts: opts[1])
        self.assertEqual(set(opened), set(usage.SKILLS))
        for name, record in opened.items():
            excerpt = docs[name]["notes"][record["file"]]
            self.assertIn(excerpt, text)
            self.assertEqual(record["sha256"], usage.gate.digest(excerpt))


class Pairing(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "base"
        self.candidate = self.base.with_name("candidate")
        self.skills = self.base.with_name("skills")
        shutil.copytree(usage.SKILL_ROOT, self.skills)
        self.plan(self.base)

    def plan(self, folder):
        field.plan(
            folder,
            "fake",
            folder.name,
            "fixture",
            "90s",
            2,
            paired.config("a" * 64),
            skill_root=self.skills,
        )

    def edit(self):
        file = self.skills / "agent-evals" / "SKILL.md"
        file.write_text(file.read_text() + "\nChanged example.\n")

    def test_version_drift(self):
        self.edit()
        with self.assertRaisesRegex(ValueError, "frozen inputs"):
            paired.collect(self.base, 0, 1, self.skills)

    def test_regrade_does_not_rewrite_collection(self):
        self.simulate(self.base)
        dest = self.base.with_name("offline")
        with self.assertRaisesRegex(ValueError, "only an offline"):
            report.regrade_plan(self.base, dest)
        protocol = self.base / "protocol.json"
        old = usage.load(self.base)
        old["config"]["grader_revision"] = "b" * 64
        import json

        protocol.write_text(json.dumps(old))
        before = protocol.read_bytes()
        report.regrade_plan(self.base, dest)
        self.assertEqual(before, (dest / "collected.json").read_bytes())
        self.assertEqual(before, protocol.read_bytes())
        self.assertEqual(len(list((dest / "observations").iterdir())), 0)
        review.review(dest, set(), {})
        self.assertEqual(report.series(dest)[2]["received"], 38)
        (dest / "collected.json").write_text(json.dumps({**old, "packages": {}}))
        with self.assertRaisesRegex(ValueError, "changed collection"):
            report.series(dest)

    def test_missing_observations(self):
        with self.assertRaisesRegex(ValueError, "missing attempts"):
            report.series(self.base)

    def simulate(self, folder):
        def fake(port, model, prompt, limit, deadline, options=None):
            result = '{"action":"none"}' if options else "relatório"
            return (
                result,
                dict(total_tokens=12),
                "stop"
                if options or "titulo" in prompt or "grafia" in prompt
                else "length",
            )

        with patch.object(paired.client, "ask", side_effect=fake), patch(
            "builtins.print"
        ):
            paired.calibrate(folder, 1, self.skills)
            for rep in (0, 1):
                paired.collect(folder, rep, 1, self.skills)
        review.review(folder, set(), {})

    def test_full_pairing_and_changed_artifact(self):
        self.simulate(self.base)
        self.edit()
        self.plan(self.candidate)
        self.simulate(self.candidate)
        result = report.compare(
            self.base, self.candidate, usage.SKILL_ROOT, self.skills
        )
        self.assertTrue(result["candidate"]["guidance_verified"])
        with self.assertRaisesRegex(ValueError, "wrong skill snapshot"):
            report.series(self.candidate, usage.SKILL_ROOT)
        self.assertFalse(result["promotion"])
        self.assertEqual(len(result["transitions"]["stable_pass"]), 4)
        self.assertEqual(result["base"]["received"], 38)
        self.assertEqual(result["candidate"]["calibration_correct"], 2)
        with self.assertRaisesRegex(ValueError, "matched experiment"):
            report.compare(self.base, self.base)
        file = next((self.base / "proposals").glob("*.json"))
        file.write_text(file.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "changed response"):
            report.compare(self.base, self.candidate)
