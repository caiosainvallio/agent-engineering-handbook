from datetime import datetime
import json, tempfile, unittest, threading
from pathlib import Path
from investiga import data, planner, benchmark, service, client, drill


class Investigation(unittest.TestCase):
    def test_cut_and_retraction(self):
        s = data.fixture()
        first = planner.investigate(s)
        self.assertEqual(first["report"]["totals"], [17, 21])
        self.assertEqual(first["report"]["verdict"], "revision")
        s["rows"].reverse()
        s["rows"].append(
            dict(
                area="Norte", available="2026-05-12", revision=4, id="future", value=999
            )
        )
        self.assertEqual(planner.investigate(s)["report"]["totals"], [17, 21])
        s["rows"] = [r for r in s["rows"] if r["id"] != "s1"]
        self.assertEqual(planner.investigate(s)["report"]["verdict"], "review")
        self.assertEqual(
            data.search({"a": "inscrições"}, "cadastros", "aliases"), ["a"]
        )
        self.assertFalse(data.search({"a": "inscrições"}, "cadastros"))

    def test_timezone_and_clarify(self):
        question = "Inscrições da última sexta até 2026-05-10"
        self.assertIn("clarify", data.parse(question))
        self.assertEqual(
            data.parse(question, datetime.fromisoformat("2026-05-09T01:00:00+00:00"))[
                "cuts"
            ][0],
            "2026-05-01",
        )
        self.assertEqual(
            planner.investigate(data.fixture(), "Quanto?")["status"], "clarify"
        )

    def test_budget_and_branch(self):
        s = data.fixture()
        self.assertEqual(planner.investigate(s, budget=1)["report"]["reason"], "budget")
        self.assertEqual(
            planner.investigate(s, cancelled=lambda: True)["report"]["reason"],
            "cancelled",
        )
        a = planner.investigate(s)
        s["signal"] = "delay"
        b = planner.investigate(s)
        self.assertEqual(
            [x["trace"][1]["action"] for x in (a, b)], ["output", "arrival"]
        )
        bad = planner.investigate(s, mode="model", choose=lambda *args: "publish")
        self.assertEqual(bad["status"], "review")
        steps = iter(["job", "arrival", "join", "history", "finish"])
        real = planner.investigate(s, mode="model", choose=lambda *args: next(steps))
        self.assertEqual(real["report"]["totals"], [17, 21])
        self.assertEqual(real["units"], 9)

    def test_benchmark(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "trial"
            summary = benchmark.execute(p, "confirmation", False, 1)
            for row in summary.values():
                self.assertEqual(row["accepted"], row["attempts"])
            log = p / "attempts.jsonl"
            log.write_text("\n".join(log.read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                benchmark.verify(p)

    def test_oracle(self):
        case = next(benchmark.cases("development"))
        result = planner.investigate(**case["public"])
        result["report"]["claims"][0]["rows"][0]["value"] += 1
        self.assertEqual(benchmark.grade(case, result), "fail")

    def test_service(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "private"
            db = service.initialize(folder)
            with service.server(db) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    ana, worker, op, bia = [
                        client.Client(server.server_port, folder / (n + ".key"))
                        for n in ("ana", "worker", "operator", "bia")
                    ]
                    preview = ana.prepare("intent", planner.QUESTION)
                    h = preview["hash"]
                    self.assertEqual(h, ana.prepare("intent", planner.QUESTION)["hash"])
                    with self.assertRaises(ValueError):
                        ana.prepare("intent", planner.QUESTION, note="changed")
                    with self.assertRaises(PermissionError):
                        bia.call("show", id="intent")
                    with self.assertRaises(PermissionError):
                        worker.call("dispatch", id="intent", hash=h)
                    ana.approve("intent", h)
                    # Simulate a crash after reservation, before a provable response.
                    queue = Path(tmp) / "queue.sqlite"
                    other = ana.prepare("operator", planner.QUESTION)["hash"]
                    self.assertEqual(
                        client.work(queue, worker, "operator", other)["state"],
                        "investigate",
                    )
                    with self.assertRaises(PermissionError):
                        client.settle(queue, worker, "operator", other)
                    self.assertEqual(
                        client.settle(queue, op, "operator", other)["state"], "closed"
                    )
                    self.assertEqual(client.pending(queue), [])
                    with self.assertRaises(PermissionError):
                        ana.approve("operator", other)
                    op.call("revise")
                    with self.assertRaises(PermissionError):
                        worker.call("dispatch", id="intent", hash=h)
                    self.assertEqual(
                        ana.call("cancel", id="intent")["status"], "cancelled"
                    )
                    self.assertEqual(op.call("metrics")["effects"], 0)
                finally:
                    server.shutdown()

    def test_drill(self):
        report = drill.exercise()
        self.assertEqual(report["recovered_receipts"], 4)
        self.assertNotIn("Norte", json.dumps(report["trace"]))
