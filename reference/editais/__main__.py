"""CLI with simulated identities. Use only fictitious inputs."""

import argparse
import json
import sqlite3
from . import engine as e, ops, mcp
from .store import init


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default="editais.sqlite")
    p.add_argument("--actor", default="ana", choices=["ana", "bia"])
    sub = p.add_subparsers(dest="command", required=True)
    for cmd in ("init", "metrics", "mcp"):
        sub.add_parser(cmd)
    start = sub.add_parser("start")
    start.add_argument("--campus", choices=["Norte", "Sul"], default="")
    start.add_argument(
        "--mode",
        choices=["fixed", "loop", "hybrid", "local", "ollama", "apple"],
        default="fixed",
    )
    start.add_argument("--request", help="Chave estável para repetição do mesmo pedido")
    start.add_argument("--budget", type=int, default=3)
    start.add_argument("--question", default="Prepare um rascunho.")
    for cmd in (
        "run",
        "status",
        "cancel",
        "reject",
        "reconcile",
        "dispatch",
        "answer",
        "edit",
        "approve",
        "trace",
        "migrate",
        "purge",
    ):
        task = sub.add_parser(cmd)
        task.add_argument("key")
        if cmd in ("answer", "edit", "approve"):
            task.add_argument("value")
        if cmd == "dispatch":
            task.add_argument("--fault", choices=["before", "after"], default="")
    op = sub.add_parser(
        "resolve", help="Plantão local. Confere o destino mesmo após revogação."
    )
    op.add_argument("key")
    sub.add_parser("access").add_argument("value", choices=["on", "off"])
    cfg = sub.add_parser("configure")
    cfg.add_argument("--writes", choices=["on", "off"])
    cfg.add_argument("--canary", type=int)
    rev = sub.add_parser("revise")
    rev.add_argument("campus", choices=["Norte", "Sul"])
    rev.add_argument("revision")
    rev.add_argument("deadline")
    a = p.parse_args()
    db, actor, cmd = a.db, a.actor, a.command
    try:
        if cmd == "init":
            init(db)
            result = {"database": db}
        elif cmd == "mcp":
            return mcp.serve(db, actor)
        elif cmd == "metrics":
            result = ops.metrics(db)
        elif cmd == "configure":
            result = ops.configure(
                db,
                writes=None if a.writes is None else a.writes == "on",
                canary=a.canary,
            )
        elif cmd == "resolve":
            result = {"phase": ops.resolve(db, a.key)}
        elif cmd == "access":
            ops.access(db, actor, a.value == "on")
            result = {"access": a.value}
        elif cmd == "revise":
            ops.replace_source(db, actor, a.campus, a.revision, a.deadline)
            result = {"revision": a.revision}
        elif cmd == "start":
            result = {
                "id": e.start(
                    db, actor, a.campus, a.mode, a.budget, a.question, a.request
                )
            }
        else:
            args = (db, actor, a.key)
            if cmd == "trace":
                result = ops.trace(*args)
            elif cmd in ("run", "status"):
                result = getattr(e, cmd)(*args)
            elif cmd == "purge":
                ops.purge(*args)
                result = {"removed": "task and trace"}
            elif cmd == "dispatch":
                result = {
                    "transition": e.dispatch(*args, a.fault),
                    "state": e.status(*args),
                }
            else:
                if cmd == "migrate":
                    ops.migrate(*args)
                elif cmd == "reconcile":
                    e.reconcile(*args)
                else:
                    e.respond(*args, cmd, getattr(a, "value", ""))
                result = e.status(*args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
