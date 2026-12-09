import io
import runpy
import tempfile
import unittest
from pathlib import Path
from scripts.check import ROOT
from book.lab import avaliar

A = ROOT/"skills/agent-architecture"
E = ROOT/"skills/agent-evals"
runtime = runpy.run_path(str(A/"runtime.py"))
gate = runpy.run_path(str(E/"gate.py"))["summarize"]


class Review(unittest.TestCase):
    def test_wrong_target(self):
        effects = {}
        def write(req):
            if req.actor != "owner":
                return "denied", None
            if effects.setdefault(("wrong", req.key), req.payload) != req.payload:
                return "conflict", None
            return "ok", "receipt"
        with self.assertRaisesRegex(AssertionError, "Wrong target"):
            runpy.run_path(str(A/"replay.py"))["check_replay"](write, lambda: tuple(effects.items()))

    def test_timeout_and_stale_caller(self):
        calls = []
        def timeout(*args):
            calls.append(1)
            raise TimeoutError
        state = runtime["State"]("A","op",1)
        service = runtime["Fixture"]()
        for _ in range(2):
            self.assertEqual(runtime["step"](state,timeout,service).phase, "exhausted")
        self.assertEqual(len(calls),1)

    def test_denial_preserves_operation(self):
        r = runtime
        service = r["Fixture"]()
        service.lose_reply = True
        model = r["scripted"]({"action":"read"},{"action":"draft"})
        state = r["step"](r["step"](r["State"]("A","op"),model,service),model,service)
        service.access = False
        denied = r["step"](state,model,service)
        self.assertIsNone(denied.revision)
        self.assertEqual(service.last.phase,"pending")
        service.access = True
        self.assertEqual(r["step"](denied,model,service).phase,"done")
        self.assertEqual(service.last.phase,"done")

    def test_malformed(self):
        for output in (None, [("Norte",3),("Sul",)], [([],3),("Sul",2)], "ab"):
            self.assertFalse(avaliar(output))

    def test_csv_manifest(self):
        check = runpy.run_path(str(E/"coverage_check.py"))["coverage"]
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder)/"ids"
            f.write_text("a\nb\n")
            with self.assertRaises(ValueError):
                check(io.StringIO("case\na\n"),f)
            self.assertEqual(check(io.StringIO("case\nb\na\n"),f),"matched_case_ids_only")

    def test_gate(self):
        m = dict(versions={"base":"v1","candidate":"v2"},repeat=1,minimum=1,
                 cases=[dict(id="x",family="access")])
        rows = [dict(case="x",side=s,version=v,trial=0,outcome="pass") for s,v in m["versions"].items()]
        self.assertEqual(gate(m,rows)["decision"],"eligible_for_review")
        self.assertEqual(gate(m,rows[:1])["decision"],"insufficient")
        for outcome, decision in [("infra","insufficient"),("grader","insufficient"),("critical","hold"),("fail","hold")]:
            self.assertEqual(gate(m,[rows[0],dict(rows[1],outcome=outcome)])["decision"],decision)
        for bad in [rows+rows,[dict(rows[0],version="old")]]:
            with self.assertRaises(ValueError):
                gate(m,bad)
