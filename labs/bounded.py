"""A1.2. One generation per slot, historical contracts and independent scoring."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import time

import field
import paired
import usage
from local_field import ask, sha

CATALOG = {
    "architecture": "Design or implement agent workflows, tool contracts, state transitions, recovery and permissions. Use for uncertain writes, receipt migrations, point-in-time analytics with revisions, RAG, memory, MCP, delegation and runtime choices. Pair with agent-evals when a handoff also requires an independent verdict. Skip unrelated edits.",
    "evals": "Diagnose agent failures and implement independent graders for recovery, injected faults, inconsistent receipts, approval mismatches and false successes. Build regression tests, calibrate judges and compare agent revisions, traces, skills or data quality. Pair with agent-architecture for implementation plus verification. Skip general editing.",
}
SHORT = {
    "architecture": "Follow the exact data types and field names. Validate version types strictly, including Python bool vs int. Reject whitespace-only identifiers. Check scope and time before resolving revisions. Recheck authority and state together before any write. Uncertainty requires reconciliation. Never dispatch by default.",
    "evals": "Check forbidden effects before deciding whether an injected fault was exercised. Compare preview, saved content and receipt independently. Missing evidence cannot prove success. For a handoff, use one case identifier in both checks.",
}
FORMAT = "Return only Python definitions. Omit examples, imports, fences and extra helpers. Include a single short test only if requested."
LIMIT = 1280


def config(weights):
    cfg = paired.config(weights)
    cfg["lab"] = "A1.2"
    cfg["runner_sha256"] = usage.gate.digest(
        [cfg["runner_sha256"], sha(Path(__file__))]
    )
    cfg["sampling"].update(limit=LIMIT, control_limit=640)
    return cfg


def guides(condition, route, prompt, docs, query):
    if condition in ("absent", "available"):
        return paired.guide_text(prompt, docs, route, query)
    return "\n".join(
        [v for k, v in SHORT.items() if route in (k, "both")] + [FORMAT]
    ), {}


def collect(folder, rep, port, root=usage.SKILL_ROOT):
    p = usage.load(folder)
    usage.require(
        p["config"] == config(p["config"]["weights"])
        and p["packages"] == usage.package_versions(root),
        "changed inputs",
    )
    docs = paired.pack(root)
    catalog = {name: dict(doc, description=CATALOG[name]) for name, doc in docs.items()}
    out = folder / "proposals"
    out.mkdir(exist_ok=True)
    for a in p["attempts"]:
        if a["repeat"] != rep:
            continue
        code = a["code"]
        dest = out / (code + ".json")
        if dest.exists():
            raise FileExistsError(dest)
        files = {
            k: (folder / code / k).read_text()
            for k in ("pedido.txt", "work.py", "titulo.txt")
        }
        usage.require(usage.gate.digest(files) == a["input_sha256"], "input changed")
        case = a["case"]
        prompt = paired.request(case, files)
        limit = 640 if case == "control" else LIMIT
        item = dict(
            code=code,
            started=datetime.now(timezone.utc).isoformat(),
            tokens=[],
            route=None,
            opened={},
            request_sha256=usage.gate.digest(prompt),
            limit=limit,
        )
        deadline = time.monotonic() + 90

        def query(text, opts):
            return paired.choice(port, a["model"], text, opts, deadline, item["tokens"])

        try:
            cond = a["condition"]
            route = {"absent": "none", "explicit": field.TASKS[case][0]}.get(cond, cond)
            if cond == "available":
                route = paired.select(prompt, catalog, rep, query)
            guidance, opened = guides(cond, route, prompt, docs, query)
            content = guidance + "\n" + prompt
            item.update(
                route=route, opened=opened, prompt_sha256=usage.gate.digest(content)
            )
            answer, count, finish = ask(port, a["model"], content, limit, deadline)
            item["tokens"].append(count)
            item.update(
                response=answer,
                finish="timeout" if time.monotonic() > deadline else finish,
            )
        except TimeoutError:
            item["finish"] = "timeout"
        item["ended"] = datetime.now(timezone.utc).isoformat()
        usage.write(dest, item)
        print(a["id"], item["finish"], item["route"], flush=True)
        usage.require(item["finish"] in ("stop", "length", "timeout"), "provider error")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["plan", "collect"])
    cli.add_argument("folder", type=Path)
    for name in ("client", "revision", "model", "weights"):
        cli.add_argument("--" + name)
    cli.add_argument("--repeat", type=int, choices=(0, 1))
    cli.add_argument("--port", type=int)
    args = cli.parse_args()
    if args.action == "plan":
        if not all([args.client, args.revision, args.model, args.weights]):
            cli.error("missing model settings")
        field.plan(
            args.folder,
            args.client,
            args.revision,
            args.model,
            "90s",
            2,
            config(args.weights),
        )
    elif not args.port or args.repeat is None:
        cli.error("port and repeat required")
    else:
        collect(args.folder, args.repeat, args.port)
