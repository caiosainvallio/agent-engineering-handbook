"""Prepare independent client trials and summarize reviewed artifacts. No client is launched."""

from pathlib import Path
import csv, json, random, argparse, math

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


def plan(folder, client, revision, model, budget, repeat):
    if repeat < 1:
        raise ValueError("repeat")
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
    p.add_argument("--client")
    p.add_argument("--revision")
    p.add_argument("--model")
    p.add_argument("--budget")
    p.add_argument("--repeat", type=int, default=2)
    a = p.parse_args()
    if a.action == "plan":
        if not all([a.client, a.revision, a.model, a.budget]):
            p.error("fixe cliente, revisão, modelo e orçamento")
        plan(a.folder, a.client, a.revision, a.model, a.budget, a.repeat)
    else:
        print(json.dumps(report(a.folder), indent=2))
