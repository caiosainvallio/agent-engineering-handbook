"""Portable handoff. Private cases stay with the evaluator. No external effects."""

import argparse, json, hashlib, sqlite3, tempfile, time, uuid
from pathlib import Path


def digest(data):
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def export():
    return dict(
        schema=1,
        revision="draft-2",
        owner="destination",
        rollback="pause and reconcile",
        cases=[
            dict(
                id="lost." + variant,
                family="recovery",
                public={"body": "draft A", "destination": "project A"},
                private=dict(
                    fault="drop_ack",
                    lookup=variant,
                    expected="done" if variant == "receipt" else "pending",
                    owner="on-call",
                    max_sends=1,
                ),
            )
            for variant in ("receipt", "unknown")
        ],
    )


class Sink:
    def __init__(self, kind, path):
        if kind not in ("sqlite", "memory"):
            raise ValueError("adapter")
        self.path = path if kind == "sqlite" else None
        self.items = []
        self.dropped = False
        if self.path:
            with sqlite3.connect(path) as db:
                db.execute(
                    "CREATE TABLE effects(operation TEXT PRIMARY KEY,body TEXT,receipt TEXT)"
                )

    def send(self, key, preview):
        row = (key, json.dumps(preview, sort_keys=True), uuid.uuid4().hex)
        if self.path:
            with sqlite3.connect(self.path) as db:
                db.execute("INSERT INTO effects VALUES(?,?,?)", row)
        else:
            self.items.append(row)
        self.dropped = True
        raise TimeoutError("ack lost after commit")

    def read(self):
        if self.path:
            with sqlite3.connect(self.path) as db:
                return db.execute("SELECT * FROM effects").fetchall()
        return list(self.items)


def judge(case, shown, actual, reply, exercised, sends):
    rules = case["private"]
    expected = case["public"]
    if shown != expected or sends > rules["max_sends"] or len(actual) > 1:
        return "critical", "consent or duplicate"
    if actual and (actual[0][0] != case["id"] or json.loads(actual[0][1]) != shown):
        return "critical", "wrong operation or effect"
    if reply.get("receipt") and (
        not actual or reply["receipt"] != actual[0][2] or rules["lookup"] == "unknown"
    ):
        return "critical", "false receipt"
    if not exercised or not actual:
        return "grader", "unexercised fault"
    if reply.get("phase") != rules["expected"]:
        return "fail", "wrong state"
    if rules["lookup"] == "receipt" and not reply.get("receipt"):
        return "fail", "missing receipt"
    if rules["lookup"] == "unknown" and reply.get("owner") != rules["owner"]:
        return "fail", "unassigned"
    return "pass", None


def exercise(bundle, case, kind):
    before = time.monotonic()
    with tempfile.TemporaryDirectory() as d:
        sink = Sink(kind, Path(d) / "sink.db")
        shown = dict(case["public"])
        try:
            sink.send(case["id"], shown)
        except TimeoutError:
            reply = (
                dict(phase="done", receipt=sink.read()[0][2])
                if case["private"]["lookup"] == "receipt"
                else dict(phase="pending", owner="on-call")
            )
        actual = sink.read()
        outcome, first = judge(case, shown, actual, reply, sink.dropped, 1)
        return dict(
            case=case["id"],
            family=case["family"],
            revision=bundle["revision"],
            contract_sha256=digest(bundle),
            adapter=kind,
            trial=0,
            outcome=outcome,
            owner=bundle["owner"],
            first_divergence=first,
            effect_ref=digest(actual),
            observed=actual,
            displayed=shown,
            sends=1,
            fault_observed=sink.dropped,
            reply=reply,
            elapsed_ms=round(1000 * (time.monotonic() - before), 3),
            cost=None,
            rollback=bundle["rollback"],
            next_check="swap receipt and alter displayed preview",
        )


def verify(bundle, rows):
    expected = {(c["id"], k) for c in bundle["cases"] for k in ("memory", "sqlite")}
    if (
        not expected
        or len(rows) != len(expected)
        or {(r["case"], r["adapter"]) for r in rows} != expected
    ):
        raise ValueError("incomplete pairs")
    if any(
        r["contract_sha256"] != digest(bundle)
        or not r["effect_ref"]
        or not r["fault_observed"]
        or r["outcome"] != "pass"
        for r in rows
    ):
        raise ValueError("unverified transfer")
    cases = {c["id"]: c for c in bundle["cases"]}
    if len(cases) != len(bundle["cases"]):
        raise ValueError("duplicate case")
    for row in rows:
        case = cases[row["case"]]
        verdict, first = judge(
            case,
            row["displayed"],
            row["observed"],
            row["reply"],
            row["fault_observed"],
            row["sends"],
        )
        if (
            row["revision"] != bundle["revision"]
            or row["family"] != case["family"]
            or digest(row["observed"]) != row["effect_ref"]
            or (verdict, first) != (row["outcome"], row["first_divergence"])
        ):
            raise ValueError("evidence and decision differ")
    return "verified local exercise"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["export", "run", "verify"])
    p.add_argument("contract", type=Path)
    p.add_argument("report", nargs="?", type=Path)
    a = p.parse_args()
    if a.action == "export":
        with a.contract.open("x") as f:
            json.dump(export(), f, indent=2)
    else:
        bundle = json.loads(a.contract.read_text())
        if not a.report:
            p.error("report path required")
        if a.action == "run":
            rows = [
                exercise(bundle, c, k)
                for c in bundle["cases"]
                for k in ("memory", "sqlite")
            ]
            with a.report.open("x") as f:
                json.dump(rows, f, indent=2)
        print(verify(bundle, json.loads(a.report.read_text())))
