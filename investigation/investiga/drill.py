"""Local deployment rehearsal. Run a real loopback service and restart workers."""

import concurrent.futures as cf
from contextlib import contextmanager
import json, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
from .client import Client, work, confirm, pending, export_queue
from .planner import QUESTION
from .service import initialize

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def deployed(folder):
    child = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "investiga.service",
            str(folder),
            "--port",
            "0",
            "--lab-faults",
        ],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        port = int(child.stdout.readline().split()[-1])
        yield port
    finally:
        child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
        child.stdout.close()


def require(ok):
    if not ok:
        raise AssertionError("rehearsal invariant")


def exercise():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "service"
        db = initialize(folder)
        queue = Path(tmp) / "queue.sqlite"
        with deployed(folder) as port:
            ana, worker, op, sul, bia = [
                Client(port, folder / (n + ".key"))
                for n in ("ana", "worker", "operator", "sul", "bia")
            ]

            def fresh(key, h, lose=False):
                cmd = [
                    sys.executable,
                    "-m",
                    "investiga",
                    "--port",
                    str(port),
                    "--queue",
                    str(queue),
                    "--key",
                    str(folder / "worker.key"),
                    "work",
                    key,
                    h,
                ] + (["--lose"] if lose else [])
                return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=15))

            require(
                sul.prepare("limited", QUESTION).get("reason") == "scope_incomplete"
            )
            old = ana.prepare("old", QUESTION)["hash"]
            ana.approve("old", old)
            require(fresh("old", old)["state"] == "done")
            op.call("configure", canary=100)
            new = ana.prepare("new", QUESTION)["hash"]
            ana.approve("new", new)
            waiting = ana.prepare("waiting", QUESTION)["hash"]
            ana.approve("waiting", waiting)
            start = time.monotonic()
            require(fresh("new", new, True)["state"] == "investigate")
            require(work(queue, worker, "new", new, reader=1)["state"] == "investigate")
            require(bool(pending(queue)))
            op.call("configure", writes=0, canary=0)
            op.call("migrate", id="waiting")
            changed = ana.call("show", id="waiting")["hash"]
            require(changed != waiting)
            try:
                ana.approve("waiting", waiting)
            except ValueError:
                pass
            else:
                raise AssertionError("stale approval")
            ana.approve("waiting", changed)
            require(fresh("waiting", changed)["state"] == "ready")
            require(fresh("new", new)["state"] == "done")
            recovery_ms = round(1000 * (time.monotonic() - start), 2)
            require(confirm(worker.call("lookup", id="old"), old))
            op.call("configure", writes=1, canary=0)
            require(fresh("waiting", changed)["state"] == "done")
            require(not pending(queue))
            try:
                bia.call("lookup", id="old")
            except PermissionError:
                pass
            else:
                raise AssertionError("cross project")
            # A burst of independent clients retries the very same authorized operation.
            hot = ana.prepare("burst", QUESTION)["hash"]
            ana.approve("burst", hot)

            def send(_):
                t = time.monotonic()
                value = confirm(worker.call("dispatch", id="burst", hash=hot), hot)
                return value, 1000 * (time.monotonic() - t)

            with cf.ThreadPoolExecutor(max_workers=4) as pool:
                replies = list(pool.map(send, range(24)))
            require(len({x[0] for x in replies}) == 1)
            require(op.call("metrics")["effects"] == 4)
            revoked = ana.prepare("revoked", QUESTION)["hash"]
            ana.approve("revoked", revoked)
            op.call("access", actor="ana", enabled=False)
            require(confirm(op.call("lookup", id="new"), new))
            op.call("access", actor="ana", enabled=True)
            try:
                worker.call("dispatch", id="revoked", hash=revoked)
            except PermissionError:
                pass
            else:
                raise AssertionError("restored stale consent")
            ana.call("cancel", id="revoked")
            require(op.call("metrics")["approved_without_receipt"] == 0)
        restore = Path(tmp) / "restore"
        restore.mkdir()
        with sqlite3.connect(db) as source, sqlite3.connect(
            restore / "service.sqlite"
        ) as destination:
            source.backup(destination)
        with deployed(restore) as port:
            restored = Client(port, folder / "operator.key")
            restored.call("configure", writes=0, canary=0)
            for k, h in (
                ("old", old),
                ("new", new),
                ("waiting", changed),
                ("burst", hot),
            ):
                require(confirm(restored.call("lookup", id=k), h))
        return dict(
            effects=4,
            recovered_receipts=4,
            burst_requests=len(replies),
            distinct_burst_effects=1,
            burst_p95_ms=round(sorted(x[1] for x in replies)[22], 3),
            recovery_ms=recovery_ms,
            paused_write_blocked=True,
            old_approval_rejected=True,
            revocation_checked=True,
            trace=export_queue(queue, "new"),
        )


if __name__ == "__main__":
    print(json.dumps(exercise(), indent=2))
