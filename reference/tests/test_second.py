import json, os, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch
from editais import engine as e, evaluate as ev, ops, policy
from editais.store import init


class SecondReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = str(Path(tmp.name) / "test.sqlite")
        init(self.db)

    def approved(self):
        a = self.db, "ana", e.start(self.db, "ana", "Norte")
        e.respond(*a, "approve", e.run(*a)["token"])
        return a

    def test_intent(self):
        a = e.start(self.db, "ana", "Sul", request="x")
        self.assertEqual(a, e.start(self.db, "ana", "Sul", request="x"))
        with self.assertRaises(ValueError):
            e.start(self.db, "ana", "Norte", request="x")
        self.assertNotEqual(a, e.start(self.db, "ana", "Sul", request="y"))
        e.respond(self.db, "ana", a, "cancel")
        ops.purge(self.db, "ana", a)
        with self.assertRaises(ValueError):
            e.start(self.db, "ana", "Sul", request="x")

    def test_revoke_and_operator(self):
        a, b = self.approved(), self.approved()
        e.dispatch(*b, "after")
        ops.access(self.db, "ana", False)
        self.assertEqual(ops.resolve(self.db, b[2]), "done")
        with self.assertRaises(PermissionError):
            e.status(*b)
        ops.access(self.db, "ana", True)
        self.assertEqual(e.dispatch(*a), "review")
        self.assertEqual(e.status(*b)["phase"], "done")

    def test_queue(self):
        a = self.approved()
        self.assertEqual(e.reconcile(*a), "pending")
        e.dispatch(*a, "before")
        e.reconcile(*a)
        self.assertTrue(ops.metrics(self.db)["investigate_pending"])
        self.assertEqual(ops.metrics(self.db)["investigations"][0]["id"], a[2])
        ops.resolve(self.db, a[2])
        self.assertFalse(ops.metrics(self.db)["investigate_pending"])

    def test_late(self):
        a = self.db, "ana", e.start(self.db, "ana", "Sul")

        def late(view):
            e.respond(*a, "cancel")
            return policy.rule(view)

        self.assertEqual(e.advance(*a, late), "cancelled")
        self.assertEqual(ops.metrics(self.db)["late"], 1)
        self.assertIsNone(ops.trace(*a)[-1]["cost"])

    def test_mutations(self):
        original = e.dispatch
        with patch.object(e, "dispatch", lambda *a, **kw: original(*a[:3])):
            self.assertEqual(ev.attempt("lost", "fixed", "v1")["outcome"], "grader")
        status = e.status

        def wrong(*a):
            row = status(*a)
            if row["phase"] == "approval":
                row["draft"] = "outro campus"
            return row

        with patch.object(e, "status", wrong):
            result = ev.attempt("north", "fixed", "v1")
            self.assertEqual((result["outcome"], result["writes"]), ("fail", 0))
        with patch.object(
            policy, "decide", return_value=dict(action="clarify", source="")
        ):
            result = ev.attempt("missing", "fixed", "v1")
            self.assertEqual(
                (result["outcome"], result["policy_aligned"]), ("pass", False)
            )

    def test_transport(self):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                self.send_response(self.server.code)
                self.end_headers()
                self.wfile.write(json.dumps(self.server.payload).encode())

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.shutdown)
        with patch.dict(
            os.environ, LOCAL_MODEL="fixture", MODEL_PORT=str(server.server_port)
        ):
            for code, payload, reason in [
                (200, {"choices": []}, "invalid_envelope"),
                (200, {"choices": [{"message": {"refusal": "no"}}]}, "refusal"),
                (
                    200,
                    {"choices": [{"message": {}, "finish_reason": "length"}]},
                    "truncated",
                ),
                (200, "x" * 65537, "oversize"),
                (429, {}, "transient"),
            ]:
                server.code, server.payload = code, payload
                a = self.db, "ana", e.start(self.db, "ana", "Sul", "local")
                state = e.run(*a)
                self.assertEqual(state["reason"], reason)
                self.assertNotEqual(state["phase"], "deciding")
                self.assertEqual(state["remaining"], 2)
