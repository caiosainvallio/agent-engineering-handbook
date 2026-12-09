import argparse, json, uuid, http.client, sqlite3
from pathlib import Path
from .client import settle, Client, work, pending, otlp, export_queue
from .service import initialize
from .data import fixture
from .planner import investigate, QUESTION


def main():
    p = argparse.ArgumentParser(description="Investigador local de dados sintéticos")
    p.add_argument("--port", type=int, default=18761)
    p.add_argument("--key", type=Path)
    p.add_argument("--queue", default="worker.sqlite")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").add_argument("folder")
    for cmd in ("demo", "prepare"):
        t = sub.add_parser(cmd)
        t.add_argument("--question", default=QUESTION)
        t.add_argument(
            "--mode",
            choices=["fixed", "parallel", "adaptive", "model", "team"],
            default="adaptive",
        )
        if cmd == "prepare":
            t.add_argument("id")
            t.add_argument("--note", default="")
        else:
            t.add_argument("--budget", type=int, default=9)
            t.add_argument("--trace", type=Path)
    for cmd in (
        "show",
        "approve",
        "cancel",
        "lookup",
        "work",
        "settle",
        "migrate",
        "export",
    ):
        t = sub.add_parser(cmd)
        t.add_argument("id")
        if cmd in ("approve", "work", "settle"):
            t.add_argument("hash")
        if cmd == "work":
            t.add_argument("--lose", action="store_true")
    for cmd in ("pending", "metrics", "revise"):
        sub.add_parser(cmd)
    t = sub.add_parser("configure")
    t.add_argument("--writes", type=int, choices=[0, 1], required=True)
    t.add_argument("--canary", type=int, default=0)
    t = sub.add_parser("access")
    t.add_argument("actor")
    t.add_argument("enabled", choices=["on", "off"])
    a = p.parse_args()
    try:
        if a.cmd == "init":
            result = dict(storage=str(initialize(a.folder)))
        elif a.cmd == "demo":
            result = investigate(fixture(), a.question, mode=a.mode, budget=a.budget)
            if a.trace:
                with a.trace.open("x") as f:
                    json.dump(otlp(result["trace"], uuid.uuid4().hex), f)
        elif a.cmd == "pending":
            result = pending(a.queue)
        elif a.cmd == "export":
            result = export_queue(a.queue, a.id)
        else:
            if not a.key:
                p.error("informe --key antes do comando")
            c = Client(a.port, a.key)
            if a.cmd == "prepare":
                result = c.prepare(a.id, a.question, a.mode, a.note)
            elif a.cmd == "approve":
                result = c.approve(a.id, a.hash)
            elif a.cmd == "settle":
                result = settle(a.queue, c, a.id, a.hash)
            elif a.cmd == "work":
                result = work(a.queue, c, a.id, a.hash, a.lose)
            elif a.cmd == "configure":
                result = c.call(a.cmd, writes=a.writes, canary=a.canary)
            elif a.cmd == "access":
                result = c.call(a.cmd, actor=a.actor, enabled=a.enabled == "on")
            else:
                result = c.call(a.cmd, **({"id": a.id} if hasattr(a, "id") else {}))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (
        OSError,
        ValueError,
        sqlite3.Error,
        http.client.HTTPException,
        KeyError,
    ) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
