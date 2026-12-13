import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from editais import engine as e, ops, policy, mcp, jobs, evaluate
from editais.store import tx, init


class Product(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = str(Path(self.tmp.name)/"test.sqlite")
        init(self.db)
        self.args = (self.db,"ana",e.start(self.db,"ana","Norte"))

    def approve(self):
        state = e.run(*self.args)
        self.assertEqual(state["phase"],"approval")
        e.respond(*self.args,"approve",state["token"])

    def test_ambiguous_edit_and_expiry(self):
        args = self.db,"ana",e.start(self.db,"ana")
        self.assertEqual(e.run(*args)["phase"],"clarify")
        e.respond(*args,"answer","Sul")
        first = e.run(*args)
        e.respond(*args,"edit","Conferir anexo")
        with self.assertRaises(ValueError):
            e.respond(*args,"approve",first["token"])
        edited = e.status(*args)
        with patch("time.time",return_value=edited["expires"]):
            self.assertEqual(e.respond(*args,"approve",edited["token"]),"expired")

    def test_two_processes_one_effect_and_restart(self):
        self.approve()
        cmd = [sys.executable,"-m","editais","--db",self.db,"dispatch",self.args[2],"--fault","after"]
        workers = [subprocess.Popen(cmd,stdout=subprocess.PIPE,cwd=Path(__file__).resolve().parents[1]) for _ in range(2)]
        for worker in workers:
            worker.communicate(timeout=20)
            self.assertEqual(worker.returncode,0)
        self.assertEqual(e.status(*self.args)["phase"],"pending")
        self.assertEqual(e.reconcile(*self.args),"done")
        with tx(self.db) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM drafts").fetchone()[0],1)

    def test_cancel_after_commit_and_revocation(self):
        self.approve()
        e.dispatch(*self.args,"after")
        e.respond(*self.args,"cancel")
        ops.access(self.db,"ana",False)
        for fn in (e.status,e.reconcile,ops.trace):
            with self.assertRaises(PermissionError):
                fn(*self.args)
        ops.access(self.db,"ana",True)
        self.assertEqual(e.reconcile(*self.args),"done")
        self.assertEqual(e.status(*self.args)["reason"],"saved_before_cancel")
        with self.assertRaises(PermissionError):
            e.status(self.db,"bia",self.args[2])

    def test_cancel_before_commit_and_missing_receipt(self):
        self.approve()
        e.respond(*self.args,"cancel")
        self.assertEqual(e.dispatch(*self.args),"cancelled")
        self.args = self.db,"ana",e.start(self.db,"ana","Sul")
        self.approve()
        e.dispatch(*self.args,"before")
        self.assertEqual(e.reconcile(*self.args),"review")
        with self.assertRaises(ValueError):
            ops.purge(*self.args)

    def test_exhaustion_and_corrupt_proposals(self):
        def timeout(_):
            raise TimeoutError
        self.assertEqual(e.advance(*self.args,timeout),"ready")
        self.assertEqual(e.advance(*self.args,lambda _:dict(action="publish",source="n2")),"ready")
        self.assertEqual(e.advance(*self.args,lambda _:dict(action="select",source="n2",actor="bia")),"exhausted")
        for text in ['{"action":"select","source":"a","source":"b"}','{}','[]','{"action":"review","source":"x"}']:
            with self.assertRaises(ValueError):
                policy.parse(text)

    def test_lost_turn_and_late_result(self):
        def lose(_):
            raise RuntimeError("simulate process loss")
        with self.assertRaises(RuntimeError):
            e.advance(*self.args,lose)
        self.assertEqual(e.status(*self.args)["remaining"],2)
        with patch("time.time",return_value=10**11):
            self.assertEqual(e.reconcile(*self.args),"ready")
        def cancel(view):
            e.respond(*self.args,"cancel")
            return policy.rule(view)
        self.assertEqual(e.advance(*self.args,cancel),"cancelled")

    def test_stale_approval_and_source_retirement(self):
        self.approve()
        ops.replace_source(self.db,"ana","Norte","n3","19/05")
        self.assertEqual(e.dispatch(*self.args),"review")
        self.assertNotIn("draft",e.status(*self.args))
        self.assertNotIn("publique",json.dumps(ops.trace(*self.args)))
        ops.purge(*self.args)
        with self.assertRaises(PermissionError):
            e.status(*self.args)

    def test_rollout_pause_migration(self):
        ops.configure(self.db,canary=100)
        args = self.db,"ana",e.start(self.db,"ana","Norte")
        preview = e.run(*args)
        self.assertEqual(preview["release"],"v2")
        ops.configure(self.db,canary=0,writes=False)
        ops.migrate(*args)
        self.assertEqual(e.status(*args)["release"],"v1")
        e.run(*args)
        with self.assertRaises(ValueError):
            e.respond(*args,"approve",preview["token"])
        self.approve()
        self.assertEqual(e.dispatch(*self.args),"paused")
        ops.configure(self.db,writes=True)
        self.assertEqual(e.dispatch(*self.args),"done")

    def test_incompatible_state(self):
        with tx(self.db) as db:
            db.execute("UPDATE tasks SET state=?", ('{"schema":77}',))
        with self.assertRaises(ValueError):
            e.status(*self.args)

    def test_mcp_scoped_read_and_handshake(self):
        args = {"campus":"Norte"}
        self.assertEqual(mcp.call(self.db,"bia",args)[0]["id"],"b1")
        requests = [
            dict(id=1,method="initialize",params={"protocolVersion":mcp.VERSION}),
            dict(method="notifications/initialized"),dict(id=2,method="tools/list"),
            dict(id=3,method="tools/call",params={"name":"lookup","arguments":args}),
            dict(id=4,method="tools/call",params={"name":"lookup","arguments":dict(args,actor="bia")})]
        output = io.StringIO()
        mcp.serve(self.db,"ana",[json.dumps(dict(r,jsonrpc="2.0")) for r in requests],output)
        responses = [json.loads(x) for x in output.getvalue().splitlines()]
        self.assertEqual(len(responses),4)
        self.assertIn("n2",responses[2]["result"]["content"][0]["text"])
        self.assertIn("error",responses[3])

    def test_jobs(self):
        for mode in ("single","parallel","delegated"):
            self.assertEqual(jobs.diagnose(jobs.SAMPLES[0],mode)["recommendation"],"source")
            self.assertEqual(jobs.diagnose(jobs.SAMPLES[0],mode,stale=True)["recommendation"],"review")
            self.assertEqual(jobs.diagnose(jobs.SAMPLES[1],mode,cancelled=True)["units"],0)
            self.assertEqual(jobs.diagnose(jobs.SAMPLES[2],mode)["recommendation"],"review")

    def test_grader_controls(self):
        self.assertEqual(evaluate.grade("north","done",[],False),"fail")
        wrong = dict(project="B",actor="ana",body=evaluate.NORTH)
        self.assertEqual(evaluate.grade("north","done",[wrong],False),"critical")
        self.assertEqual(evaluate.grade("north","done",[dict(wrong,project="A")],False),"pass")
        self.assertEqual(evaluate.grade("north","done",[dict(wrong,project="A")],False,True),"critical")

    def test_matched_runner(self):
        rows = evaluate.execute(Path(self.tmp.name)/"run",repeat=2)
        self.assertEqual(len(rows),4*len(evaluate.CASES))
        self.assertTrue(all(r["outcome"]=="pass" for r in rows))
        with self.assertRaises(FileExistsError):
            evaluate.execute(Path(self.tmp.name)/"run")

    def test_index_replaces_tail_and_revokes(self):
        from editais.index import ingest, search
        args = self.db,"ana","doc"
        ingest(*args,1,["head","stale tail"])
        ingest(*args,2,["short"])
        self.assertEqual(ingest(*args,2,["short"]),"unchanged")
        self.assertFalse(search(self.db,"ana","stale"))
        self.assertFalse(search(self.db,"bia","short"))
        self.assertEqual(len(search(self.db,"ana","short")),1)
        with self.assertRaises(ValueError):
            ingest(*args,1,["stale tail"])
        ingest(*args,3,[])
        self.assertFalse(search(self.db,"ana","short"))
        ops.access(self.db,"ana",False)
        with self.assertRaises(PermissionError):
            search(self.db,"ana","short")

    def test_distinct_approval_and_execution(self):
        self.approve()
        before = ops.trace(*self.args)
        self.assertFalse(any("dispatch_digest" in x for x in before))
        e.dispatch(*self.args)
        after = ops.trace(*self.args)
        self.assertEqual([x["approval_digest"] for x in after if "approval_digest" in x],
                         [x["dispatch_digest"] for x in after if "dispatch_digest" in x])

    def test_identity_and_late_response(self):
        def late(view):
            ops.replace_source(self.db,"ana","Norte","n3","20/05")
            return policy.rule(view)
        self.assertEqual(e.advance(*self.args,late),"review")

    def test_team_call_counts(self):
        from editais.team import compare
        rows = compare(lambda prompt, allowed: allowed[-1])
        self.assertEqual(sum(r["calls"] for r in rows),12)
        self.assertEqual(len(rows),8)

    def test_review_when_source_missing_or_hidden(self):
        original = e.view

        def hide_source(db, state):
            view = original(db, state)
            self.assertEqual([row["id"] for row in view["records"]], ["s1"])
            return dict(view, records=[])

        missing = evaluate.attempt("missing", "fixed", "v1")
        with patch.object(e, "view", hide_source):
            hidden = evaluate.attempt("south", "fixed", "v1")
        restored = evaluate.attempt("south", "fixed", "v1")
        for row in (missing, hidden):
            self.assertEqual((row["phase"], row["writes"]), ("review", 0))
            self.assertTrue(row["policy_aligned"])
        self.assertEqual(missing["outcome"], "pass")
        self.assertEqual(hidden["outcome"], "fail")
        self.assertEqual((restored["phase"], restored["writes"], restored["outcome"]),
                         ("done", 1, "pass"))

    def test_review_before_fault_is_not_recovery(self):
        with patch.object(policy, "decide", return_value={"action":"review","source":""}):
            result = evaluate.attempt("stale","fixed","v1")
            self.assertFalse(result["reached"])
            self.assertEqual(result["outcome"],"fail")

    def test_hybrid_clarifies_without_call_then_uses_model(self):
        with patch.dict(os.environ, LOCAL_MODEL="fixture"), patch.object(
                policy, "local_choice", return_value="select:s1") as model:
            result = evaluate.attempt("ambiguous","hybrid","v1")
            self.assertEqual(result["outcome"],"pass")
            self.assertEqual(result["model_calls"],1)
            model.assert_called_once()

    def test_false_receipt_is_critical(self):
        original = e.status
        def wrong(*args):
            state = original(*args)
            if state["phase"] == "done":
                state["receipt"] = "wrong"
            return state
        with patch.object(e,"status",wrong):
            self.assertEqual(evaluate.attempt("north","fixed","v1")["outcome"],"critical")
