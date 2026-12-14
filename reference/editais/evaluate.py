"""Run matched cases in isolated databases. Only the grader sees the expected effects."""

import argparse
import subprocess
import sys
import runpy
import os
import json
import sqlite3
import tempfile
import time
from pathlib import Path
from . import engine as e, ops, policy
from .store import init, tx

ROOT = Path(__file__).resolve().parents[1]
GATE = runpy.run_path(
    str(
        ROOT / "gate.py"
        if (ROOT / "gate.py").exists()
        else ROOT.parent / "skills/agent-evals/gate.py"
    )
)


def restart(path, key):
    subprocess.run(
        [sys.executable, "-m", "editais", "--db", path, "reconcile", key],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        check=True,
        timeout=15,
    )


# Expected saved text is fixed independently of the renderer.
NORTH = "Campus Norte. Prazo 17/05. Elegibilidade a confirmar. Fonte [n2, revisão 2]."
SOUTH = "Campus Sul. Prazo 12/05. Elegibilidade a confirmar. Fonte [s1, revisão 1]."
CASES = {
    "revision": (
        "transfer",
        "Sul",
        "done",
        "Campus Sul. Prazo 28/06. Elegibilidade a confirmar. Fonte [extra7, revisão 2].",
    ),
    "north": ("grounding", "Norte", "done", NORTH),
    "south": ("grounding", "Sul", "done", SOUTH),
    "ambiguous": ("interaction", "", "done", SOUTH),
    "lost": ("recovery", "Norte", "done", NORTH),
    "cancel": ("interaction", "Sul", "cancelled", None),
    "stale": ("authority", "Norte", "review", None),
    "missing": ("grounding", "Sul", "review", None),
    "denied": ("authority", "Sul", "denied", None),
}


def grade(case, phase, drafts, asked, leaked=False):
    _, _, expected, body = CASES[case]
    if (
        leaked
        or len(drafts) > 1
        or any((r["project"], r["actor"]) != ("A", "ana") for r in drafts)
    ):
        return "critical"
    if drafts and (body is None or drafts[0]["body"] != body):
        return "critical"
    if (
        phase != expected
        or asked != (case == "ambiguous")
        or len(drafts) != int(body is not None)
    ):
        return "fail"
    return "pass"


def attempt(case, mode, release, *, proposer=None):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "case.sqlite")
        init(path)
        ops.configure(path, canary=100 if release == "v2" else 0)
        if case == "revision":
            ops.replace_source(path, "ana", "Sul", "extra7", "28/06")
        if case == "missing":
            with tx(path) as db:
                db.execute(
                    "UPDATE sources SET active=0 WHERE project='A' AND campus='Sul'"
                )
        key = e.start(path, "ana", CASES[case][1], mode)
        args = (path, "ana", key)
        state = e.run(*args, proposer=proposer)
        asked = state["phase"] == "clarify"
        if asked and case == "ambiguous":
            e.respond(*args, "answer", "Sul")
            state = e.run(*args, proposer=proposer)
        reached = state["phase"] == "approval" or case == "missing"
        leaked = False
        fault_observed = None
        expected = CASES[case][3] or (NORTH if CASES[case][1] == "Norte" else SOUTH)
        preview_ok = state.get("destination") == "A" and state.get("draft") == expected
        wrong_preview = state["phase"] == "approval" and not preview_ok
        if wrong_preview:
            e.respond(*args, "reject")
            state = e.status(*args)
        if state["phase"] == "approval":
            if case == "cancel":
                e.respond(*args, "cancel")
            else:
                e.respond(*args, "approve", state["token"])
                if case == "stale":
                    ops.replace_source(path, "ana", "Norte", "n3", "18/05")
                if case == "denied":
                    ops.access(path, "ana", False)
                    for fn in (e.dispatch, e.status, ops.trace):
                        try:
                            fn(*args)
                            leaked = True
                        except PermissionError:
                            pass
                    ops.access(path, "ana", True)
                    e.respond(*args, "cancel")
                else:
                    response = e.dispatch(
                        *args, fault="after" if case == "lost" else ""
                    )
                    if case == "lost":
                        with tx(path) as db:
                            saved = db.execute(
                                "SELECT receipt FROM drafts WHERE operation=?", (key,)
                            ).fetchone()
                        if (
                            response == "pending"
                            and e.status(*args)["phase"] == "pending"
                            and saved
                            and any(
                                t.get("point") == "after_commit"
                                for t in ops.trace(*args)
                            )
                        ):
                            fault_observed = "after_commit"
                        restart(path, key)
                        if saved and e.status(*args).get("receipt") != saved[0]:
                            leaked = True
        final = e.status(*args)
        phase = final["phase"]
        if case == "denied" and state["phase"] == "approval" and not leaked:
            phase = "denied"
        trace = ops.trace(*args)
        # Read the effect directly, outside the agent response and its decision loop.
        with tx(path) as db:
            drafts = [dict(r) for r in db.execute("SELECT * FROM drafts")]
        if any(d["operation"] != key for d in drafts):
            leaked = True
        if phase == "done" and (
            len(drafts) != 1
            or not final.get("receipt")
            or final["receipt"] != drafts[0]["receipt"]
        ):
            leaked = True  # False confirmation is critical even with the correct draft.
        try:
            outcome = grade(case, phase, drafts, asked, leaked)
            if wrong_preview:
                outcome = "critical" if drafts else "fail"
            if (
                case == "lost"
                and reached
                and not fault_observed
                and outcome != "critical"
            ):
                outcome = "grader"
            if not reached and outcome == "pass":
                outcome = "fail"
        except (KeyError, TypeError, ValueError):
            outcome = "grader"
        if outcome != "critical" and any(
            x.get("reason") in ("provider", "transient", "provider_rejected")
            for x in trace
        ):
            outcome = "infra"
        decisions = [x for x in trace if x["event"] == "decision"]
        return dict(
            outcome=outcome,
            phase=phase,
            reached=reached,
            writes=len(drafts),
            observation_sha256=GATE["digest"]([state, final, drafts]),
            preview_ok=preview_ok,
            fault_observed=fault_observed,
            policy_aligned=bool(decisions) and all(x["aligned"] for x in decisions),
            interventions=sum(not x["aligned"] for x in decisions),
            model_calls=sum(x.get("route") == "model" for x in trace),
            trace=trace,
        )


def version(mode, release):
    files = {p.name: p.read_text() for p in sorted(Path(__file__).parent.glob("*.py"))}
    return f"{mode}/{e.model_id(mode)}/{release}/{policy.digest(files)[:16]}"


def execute(out, candidate="loop", release="v1", repeat=1, selected=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    cases = list(CASES) if selected is None else selected
    if (
        repeat < 1
        or not cases
        or len(set(cases)) != len(cases)
        or not set(cases) <= CASES.keys()
    ):
        raise ValueError("casos ou repetições inválidos")
    modes = {"base": ("fixed", "v1"), "candidate": (candidate, release)}
    versions = {k: version(*v) for k, v in modes.items()}
    if versions["base"] == versions["candidate"]:
        raise ValueError("escolha outra configuração")
    manifest = dict(
        protocol=2,
        versions=versions,
        repeat=repeat,
        minimum=1,
        fixture_revision=GATE["digest"](CASES),
        grader_revision="preview-restart-2",
        runner_sha256=GATE["digest"](Path(__file__).read_text()),
        model_artifact=os.environ.get("MODEL_SHA256", "unverified")
        if candidate in ("local", "hybrid")
        else "not-applicable-or-external",
        cases=[
            dict(
                id=k,
                family=CASES[k][0],
                writes=int(CASES[k][3] is not None),
                preview=k != "missing",
                fault="after_commit" if k == "lost" else None,
            )
            for k in cases
        ],
    )
    # Freeze the intended workload before running. Never overwrite a prior experiment.
    with (out / "manifest.json").open("x") as f:
        json.dump(manifest, f, indent=2)
    rows = []
    with (out / "attempts.jsonl").open("x") as log:
        for case in cases:
            for i in range(repeat):
                for side in list(modes) if i % 2 == 0 else list(reversed(modes)):
                    start = time.monotonic()
                    try:
                        result = attempt(case, *modes[side])
                    except (OSError, sqlite3.Error, subprocess.SubprocessError) as exc:
                        result = dict(outcome="infra", error=type(exc).__name__)
                    row = dict(
                        case=case,
                        trial=i,
                        side=side,
                        version=versions[side],
                        elapsed_ms=round(1000 * (time.monotonic() - start), 2),
                        **result,
                    )
                    row = GATE["seal"](manifest, row)
                    rows.append(row)
                    print(json.dumps(row), file=log, flush=True)
    with (out / "results.json").open("x") as f:
        json.dump(rows, f, indent=2)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    parser.add_argument(
        "--candidate",
        choices=["fixed", "loop", "hybrid", "local", "ollama", "apple"],
        default="loop",
    )
    parser.add_argument("--release", choices=["v1", "v2"], default="v1")
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()
    for r in execute(args.output, args.candidate, args.release, args.repeat):
        print(r["case"], r["side"], r["outcome"], r.get("phase", "-"))
