"""Isolated incident rehearsal. Never touches the user's CLI database."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from . import engine as e, ops
from .store import init, tx


def exercise():
    with TemporaryDirectory() as folder:
        db = str(Path(folder) / "drill.sqlite")
        init(db)
        ops.configure(db, canary=100)
        lost = db, "ana", e.start(db, "ana", "Norte")
        waiting = db, "ana", e.start(db, "ana", "Sul")
        old = e.run(*waiting)
        preview = e.run(*lost)
        e.respond(*lost, "approve", preview["token"])
        e.dispatch(*lost, fault="after")
        before = ops.metrics(db)
        ops.configure(db, writes=False, canary=0)
        e.reconcile(*lost)
        ops.migrate(*waiting)
        new = e.run(*waiting)
        if new["token"] == old["token"] or new["release"] != "v1":
            raise AssertionError("approval survived migration")
        e.respond(*waiting, "approve", new["token"])
        if e.dispatch(*waiting) != "paused":
            raise AssertionError("write stop failed")
        ops.configure(db, writes=True)
        e.dispatch(*waiting)
        after = ops.metrics(db)
        with tx(db) as conn:
            total = conn.execute("SELECT count(*) FROM drafts").fetchone()[0]
        if not before["investigate_pending"] or total != 2 or after["confirmed"] != 2:
            raise AssertionError("incident unresolved")
        return dict(
            before=before,
            after=after,
            durable_drafts=total,
            old_approval_invalidated=True,
        )


if __name__ == "__main__":
    print(json.dumps(exercise(), indent=2))
