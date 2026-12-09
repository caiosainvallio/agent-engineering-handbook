"""Local operator exercises. These functions assume control of the test database."""

import json
import math
from .store import tx
from .engine import load, save, TERMINAL


def configure(path, *, writes=None, canary=None):
    with tx(path) as db:
        if writes is not None:
            db.execute("UPDATE config SET writes=?", (int(bool(writes)),))
        if canary is not None:
            if not 0 <= canary <= 100:
                raise ValueError("intervalo 0 a 100")
            db.execute("UPDATE config SET canary=?", (canary,))
        return dict(db.execute("SELECT * FROM config").fetchone())


def access(path, actor, enabled):
    with tx(path) as db:
        if not enabled:
            db.execute(
                "INSERT INTO grants VALUES(?,1) ON CONFLICT(actor) DO UPDATE SET generation=generation+1",
                (actor,),
            )
        if not db.execute(
            "UPDATE access SET enabled=? WHERE actor=?", (int(enabled), actor)
        ).rowcount:
            raise ValueError("ator desconhecido")


def trace(path, actor, key):
    with tx(path) as db:
        load(db, actor, key)
        return [
            dict(seq=r[0], time=r[1], event=r[2], **json.loads(r[3]))
            for r in db.execute(
                "SELECT seq,ts,kind,detail FROM events WHERE task=? ORDER BY seq",
                (key,),
            )
        ]


def metrics(path):
    with tx(path) as db:
        states = [json.loads(r[0]) for r in db.execute("SELECT state FROM tasks")]
        db_late = db.execute(
            "SELECT count(*) FROM events WHERE kind='late'"
        ).fetchone()[0]
        durations = sorted(
            json.loads(r[0])["ms"]
            for r in db.execute("SELECT detail FROM events WHERE kind='decision'")
        )
    pending = sum(s["phase"] == "pending" for s in states)
    return dict(
        tasks=len(states),
        confirmed=sum(s["phase"] == "done" for s in states),
        pending=pending,
        review=sum(s["phase"] == "review" for s in states),
        attempts=sum(s["attempts"] for s in states),
        observed_decisions=len(durations),
        decision_p95_ms=durations[math.ceil(0.95 * len(durations)) - 1]
        if durations
        else None,
        investigations=[
            dict(id=s["id"], owner="plantao", reason=s["reason"])
            for s in states
            if s["phase"] == "review" and s["reason"] == "unconfirmed"
        ],
        late=db_late,
        investigate_pending=bool(
            pending or any(s["reason"] == "unconfirmed" for s in states)
        ),
    )


def migrate(path, actor, key):
    """Explicit fallback to v1 before an effect. Never reinterpret an approved command."""
    with tx(path) as db:
        s = load(db, actor, key)
        if s["phase"] not in {"ready", "clarify", "approval"} or s["release"] != "v2":
            raise ValueError("reconciliar ou manter a versão original")
        for field in ("source", "token", "expires", "body"):
            s.pop(field, None)
        s.update(release="v1", inspected="")
        return save(db, s, "ready", "migrated")


def replace_source(path, actor, campus, new_id, deadline):
    from .store import records, scope

    if not new_id.isalnum() or not deadline or len(deadline) > 32:
        raise ValueError("fonte inválida")
    with tx(path) as db:
        project = scope(db, actor)
        previous = records(db, actor, campus)
        if len(previous) != 1:
            raise ValueError("fonte ambígua")
        old = previous[0]
        db.execute(
            "UPDATE sources SET active=0 WHERE project=? AND id=?", (project, old["id"])
        )
        db.execute(
            "INSERT INTO sources VALUES(?,?,?,?,?,?,1)",
            (project, new_id, campus, old["rev"] + 1, deadline, old["rule"]),
        )


def purge(path, actor, key):
    """Remove local task derivatives only after resolving effects. No backup erasure claim."""
    with tx(path) as db:
        s = load(db, actor, key)
        if s["phase"] not in TERMINAL or (
            s["phase"] == "review" and s["reason"] == "unconfirmed"
        ):
            raise ValueError("resolver a pendência primeiro")
        db.execute("DELETE FROM events WHERE task=?", (key,))
        db.execute("DELETE FROM tasks WHERE id=?", (key,))
        # The authorized business record has a separate retention lifecycle.


def resolve(path, key):
    """Trusted local operator only. Absence is final only for this transactional destination."""
    with tx(path) as db:
        row = db.execute("SELECT state FROM tasks WHERE id=?", (key,)).fetchone()
        if not row:
            raise ValueError("tarefa desconhecida")
        s = json.loads(row[0])
        if not (
            (s["phase"] == "pending" and s["reason"] != "approved")
            or (s["phase"] == "review" and s["reason"] == "unconfirmed")
        ):
            raise ValueError("sem investigação de envio")
        effect = db.execute("SELECT * FROM drafts WHERE operation=?", (key,)).fetchone()
        if not effect:
            return save(db, s, "review", "operator_verified_absent", owner="plantao")
        if (
            any(effect[k] != s[k] for k in ("project", "actor", "body"))
            or effect["fingerprint"] != s["token"]
        ):
            return save(db, s, "review", "unconfirmed", owner="plantao")
        s["receipt"] = effect["receipt"]
        return save(db, s, "done", "operator_confirmed", owner="plantao")
