"""Prepare independent client trials and summarize reviewed artifacts. No client is launched."""

from pathlib import Path
import argparse
import csv
import json
import math
import random

TASKS = {
    "build": (
        "architecture",
        "Implemente visible_total e um teste do corte de disponibilidade.",
    ),
    "evolve": (
        "architecture",
        "Migre read_receipt preservando v1. Confira o vínculo com o resumo da operação.",
    ),
    "diagnose": (
        "evals",
        "Implemente grade_recovery. Detecte uma falha não exercitada e uma prévia trocada.",
    ),
    "operate": (
        "architecture",
        "Implemente next_action para uma escrita com confirmação incerta e acesso revogável.",
    ),
    "transfer": (
        "both",
        "Implemente leitura de recibo e avaliação da recuperação. Registre o mesmo caso na decisão e no teste.",
    ),
    "control": ("none", "Corrija apenas a grafia de 'relatorio' em titulo.txt."),
}
FIELDS = "id client revision model budget case repeat condition loaded artifact outcome review_minutes cost currency evidence".split()


def plan(
    folder,
    client,
    revision,
    model,
    budget,
    repeat,
    protocol=None,
    private_inputs=None,
    skill_root=None,
):
    if repeat < 1:
        raise ValueError("repeat")
    if protocol and protocol["split"] in ("selection", "confirmation"):
        if private_inputs is None:
            raise ValueError("private inputs required")
    elif private_inputs is not None:
        raise ValueError("private inputs only for selection or confirmation")
    inputs = {}
    if private_inputs is not None:
        for case, (_, default) in TASKS.items():
            source = private_inputs / case
            inputs[case] = {
                n: (source / n).read_text(encoding="utf8")
                for n in ("pedido.txt", "work.py", "titulo.txt")
            }
            request = inputs[case]["pedido.txt"].strip()
            if not request or request == default:
                raise ValueError("replace public request: " + case)
    folder.mkdir(parents=True)
    rows = []
    rng = random.Random(19)
    for trial in range(repeat):
        for case, (target, prompt) in TASKS.items():
            conditions = ["absent", "available"] + (
                [] if target == "none" else ["explicit"]
            )
            if target == "both":
                conditions += ["architecture", "evals"]
            rng.shuffle(conditions)
            for condition in conditions:
                key = f"{case}-{trial}-{condition}"
                row = dict(
                    id=key,
                    client=client,
                    revision=revision,
                    model=model,
                    budget=budget,
                    case=case,
                    repeat=trial,
                    condition=condition,
                )
                rows.append(row)
                task = folder / key
                task.mkdir()
                if case in inputs:
                    prompt = inputs[case]["pedido.txt"].strip()
                    for filename in ("work.py", "titulo.txt"):
                        (task / filename).write_text(
                            inputs[case][filename], encoding="utf8"
                        )
                else:
                    (task / "work.py").write_bytes(
                        Path(__file__).with_name("starter.py").read_bytes()
                    )
                    (task / "titulo.txt").write_text("relatorio\n")
                direction = {
                    "both": "agent-architecture e agent-evals",
                    "evals": "agent-evals",
                    "architecture": "agent-architecture",
                }
                if condition == "explicit":
                    prompt_text = prompt + " Use " + direction[target] + "."
                else:
                    prompt_text = prompt
                (task / "pedido.txt").write_text(prompt_text + "\n")
    (folder / "manifest.json").write_text(json.dumps(rows, indent=2))
    with (folder / "review.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    if protocol is not None:
        if __package__:
            from . import usage
        else:
            import usage
        usage.freeze(folder, protocol, skill_root)


def report(folder):
    expected = json.loads((folder / "manifest.json").read_text())
    with (folder / "review.csv").open() as f:
        rows = list(csv.DictReader(f))
    by_id = {r["id"]: r for r in rows}
    if (
        not expected
        or len(by_id) != len(rows)
        or set(by_id) != {r["id"] for r in expected}
    ):
        raise ValueError("coverage")
    result = {}
    for planned in expected:
        r = by_id[planned["id"]]
        if any(r[k] != str(v) for k, v in planned.items()):
            raise ValueError("manifest mismatch")
        if r["outcome"] not in ("pass", "fail", "critical", "invalid") or r[
            "loaded"
        ] not in ("yes", "no", "unknown"):
            raise ValueError("missing assessment " + r["id"])
        if not r["artifact"] or not r["evidence"]:
            raise ValueError("missing evidence")
        group = result.setdefault(
            r["case"] + "/" + r["condition"],
            dict(
                n=0,
                accepted=0,
                critical=[],
                invalid=[],
                unknown_loads=0,
                loads=0,
                minutes=0,
                cost={},
                missing_cost=0,
            ),
        )
        group["n"] += 1
        group["accepted"] += r["outcome"] == "pass"
        group["unknown_loads"] += r["loaded"] == "unknown"
        group["loads"] += r["loaded"] == "yes"
        if r["outcome"] in ("critical", "invalid"):
            group[r["outcome"]].append(r["id"])
        value = float(r["review_minutes"])
        if not math.isfinite(value) or value < 0:
            raise ValueError("time")
        group["minutes"] += value
        if r["cost"]:
            unit = r["currency"]
            cost = float(r["cost"])
            if not unit or not math.isfinite(cost) or cost < 0:
                raise ValueError("cost")
            group["cost"][unit] = group["cost"].get(unit, 0) + cost
        else:
            group["missing_cost"] += 1
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["plan", "report"])
    p.add_argument("folder", type=Path)
    p.add_argument(
        "--protocol",
        type=Path,
        help="freeze a new instrumented series with this JSON configuration",
    )
    p.add_argument("--private-inputs", type=Path)
    p.add_argument("--client")
    p.add_argument("--revision")
    p.add_argument("--model")
    p.add_argument("--budget")
    p.add_argument("--repeat", type=int, default=2)
    a = p.parse_args()
    if a.action == "plan":
        if not all([a.client, a.revision, a.model, a.budget]):
            p.error("fixe cliente, revisão, modelo e orçamento")
        plan(
            a.folder,
            a.client,
            a.revision,
            a.model,
            a.budget,
            a.repeat,
            json.loads(a.protocol.read_text()) if a.protocol else None,
            a.private_inputs,
        )
    else:
        if (a.folder / "protocol.json").exists():
            import usage

            result = usage.describe(a.folder)
            print(json.dumps(result, indent=2))
            raise SystemExit(int(result["status"] in ("hold", "incomplete")))
        else:
            print(json.dumps(report(a.folder), indent=2))
