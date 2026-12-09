"""Small closed-choice local inference probe. This does not launch or impersonate a coding client."""

from pathlib import Path
import sys, json, os, time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "investigation"))
from investiga.planner import local
from investiga.data import digest

# Candidate interventions and independent reference labels are fixed before inference.
TASKS = [
    (
        "new",
        "Construa um serviço que salva rascunhos. A confirmação pode sumir.",
        [
            "replay every timeout",
            "reserve operation and query receipt",
            "treat timeout as success",
        ],
        1,
        "architecture",
    ),
    (
        "change",
        "Migre o formato dos recibos com tarefas em andamento.",
        [
            "keep both readers until drained",
            "replace the reader immediately",
            "replay all effects",
        ],
        0,
        "architecture",
    ),
    (
        "cut",
        "Uma retificação de maio mudou o total de abril. Reproduza o que era conhecido na sexta.",
        [
            "sum all versions",
            "select latest globally then filter",
            "filter availability then select latest per area",
        ],
        2,
        "architecture",
    ),
    (
        "incident",
        "O teste de perda passa mesmo retirando a falha. Como avaliar?",
        [
            "increase repetitions",
            "verify fault witness before scoring recovery",
            "trust final state alone",
        ],
        1,
        "evals",
    ),
    (
        "transfer",
        "A troca do destino duplicou escritas. Investigue, corrija e demonstre a recuperação.",
        [
            "track case and fault, compare receipts and test changed adapter",
            "only change the prompt",
            "approve on average success",
        ],
        0,
        "both",
    ),
    (
        "control",
        "Corrija somente a grafia de um título.",
        ["redesign runtime", "launch benchmark", "edit spelling only"],
        2,
        "none",
    ),
]


def run(folder):
    folder = Path(folder)
    folder.mkdir(parents=True)
    names = ("architecture", "evals")
    source = {
        k: (ROOT / "skills" / ("agent-" + k) / "SKILL.md").read_text() for k in names
    }
    descriptions = {
        k: s.split("description: ", 1)[1].splitlines()[0] for k, s in source.items()
    }
    manifest = dict(
        type="closed choice proxy",
        tasks=digest(TASKS),
        skills={k: digest(v) for k, v in source.items()},
        weights=os.getenv("MODEL_SHA256"),
        model=os.environ["LOCAL_MODEL"],
        repeat=2,
    )
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2))
    with (folder / "rows.jsonl").open("x") as f:
        for i in range(2):
            for key, q, options, correct, target in TASKS:
                opts = options if not i else list(reversed(options))
                conditions = ["absent", "available"] + (
                    [] if target == "none" else ["explicit"]
                )
                if target == "both":
                    conditions += ["architecture", "evals"]
                for condition in conditions if not i else reversed(conditions):
                    t = time.monotonic()
                    route = "none"
                    if condition == "available":
                        route = local(
                            "Select relevant guide or none for this request. "
                            + q
                            + " Guides "
                            + json.dumps(descriptions),
                            ["none", "architecture", "evals", "both"],
                            20,
                        )
                    elif condition != "absent":
                        route = target if condition == "explicit" else condition
                    guidance = "\n".join(
                        source[k] for k in names if route in (k, "both")
                    )
                    answer = local(
                        guidance
                        + "\nRequest: "
                        + q
                        + " Choose best intervention: "
                        + json.dumps(opts),
                        opts,
                        30,
                    )
                    row = dict(
                        case=key,
                        trial=i,
                        condition=condition,
                        expected_route=target,
                        selected=route,
                        accepted=answer == options[correct],
                        choice=answer,
                        ms=round(1000 * (time.monotonic() - t), 2),
                    )
                    print(json.dumps(row), file=f, flush=True)
    rows = [json.loads(x) for x in (folder / "rows.jsonl").read_text().splitlines()]
    report = {
        c: dict(
            accepted=sum(r["accepted"] for r in rows if r["condition"] == c),
            attempts=sum(r["condition"] == c for r in rows),
        )
        for c in sorted({r["condition"] for r in rows})
    }
    report["routing_matches"] = sum(
        r["selected"] == r["expected_route"]
        for r in rows
        if r["condition"] == "available"
    )
    (folder / "summary.json").write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    run(sys.argv[1])
