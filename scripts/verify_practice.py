"""Exercise the distributed archives and the published commands in a clean directory."""

import json, re, subprocess, sys, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"


def require(value, message):
    if not value:
        raise AssertionError(message)


def blocks(name):
    return re.findall(
        r"^```sh\n(.*?)^```$", (BOOK / (name + ".qmd")).read_text(), re.M | re.S
    )


def run(cwd, args, code=0, stdin=None):
    r = subprocess.run(
        args, cwd=cwd, input=stdin, capture_output=True, text=True, timeout=90
    )
    require(r.returncode == code, (args, r.stderr[-1600:], r.stdout[-500:]))
    return r.stdout


def shell(cwd, s, code=0, stdin=None):
    return run(cwd, ["bash", "-eu", "-o", "pipefail", "-c", s], code, stdin)


def verify_data(base):
    inv = base / "investigation"
    ref = base / "reference"
    read = lambda f: json.loads(f.read_text())
    scores = {}
    for split in ("development", "confirmation"):
        folder = inv / "evidence" / split
        report = json.loads(
            run(
                inv,
                [sys.executable, "-m", "investiga.benchmark", str(folder), "--verify"],
            )
        )
        require(report == read(folder / "summary.json"), split)
        scores[split] = report
    policies = dict(
        fixed="Fixa",
        parallel="Paralela",
        adaptive="Adaptativa por regras",
        model="Seleção pelo Qwen",
        team="Dois especialistas com Qwen",
    )
    table = []
    for key, title in policies.items():
        a, b = scores["development"][key], scores["confirmation"][key]
        table.append(
            f"|{title}|{a['accepted']}/{a['attempts']}|{b['accepted']}/{b['attempts']}|{b['units']}|{b['calls']}|"
        )
    require("\n".join(table) in (BOOK / "decisoes.qmd").read_text(), table)
    counts = []
    for mode, code, accepted, aligned in [("local", 1, 16, 14), ("hybrid", 0, 18, 16)]:
        folder = ref / "evidence" / ("current-" + mode)
        report = json.loads(
            run(
                ref,
                [
                    sys.executable,
                    "verify.py",
                    str(folder / "manifest.json"),
                    str(folder / "results.json"),
                ],
                code,
            )
        )
        require(report == read(folder / "decision.json"), mode)
        rows = [r for r in read(folder / "results.json") if r["side"] == "candidate"]
        require(sum(r["outcome"] == "pass" for r in rows) == accepted, "product")
        require(sum(r["policy_aligned"] for r in rows) == aligned, "policy")
        counts.append(
            (
                sum(r["outcome"] == "pass" for r in rows),
                sum(r["policy_aligned"] for r in rows),
                sum(r["interventions"] for r in rows),
                sum(r["model_calls"] for r in rows),
            )
        )
        for r in rows:
            proposals = [e["result"] for e in r["trace"] if e["event"] == "decision"]
            if r["case"] == "ambiguous":
                require(
                    proposals
                    == (["select"] if mode == "local" else ["clarify", "select"]),
                    "ambiguity",
                )
            if r["case"] == "missing":
                require(proposals == ["clarify"] and r["phase"] == "review", "missing")
    labels = (
        "Produto aceito",
        "Todas as propostas alinhadas à política de referência na própria trajetória",
        "Propostas divergentes registradas",
        "Chamadas ao modelo registradas",
    )
    table = [f"|{name}|{x}|{y}|" for name, (x, y) in zip(labels, zip(*counts))]
    article = (BOOK / "auditoria.qmd").read_text()
    require("\n".join(table) in article, table)
    require(
        "Em `ambiguous`, o modelo propõe `select`. O controlador encaminha à revisão."
        in article,
        "recheck attribution against ambiguous traces",
    )
    require(
        "Ambas as candidatas propõem `clarify`. O controlador encaminha à revisão."
        in article,
        "recheck missing-source intervention",
    )
    require(
        "O modelo propõe selecionar uma fonte nas duas repetições. O controlador impede a seleção ambígua"
        in (BOOK / "avaliacao.qmd").read_text(),
        "recheck historical attribution",
    )
    lab = base / "labs"
    rows = [
        json.loads(x) for x in (lab / "evidence/rows.jsonl").read_text().splitlines()
    ]
    require(
        len(rows) == 38
        and len({(r["case"], r["trial"], r["condition"]) for r in rows}) == 38,
        "pilot coverage",
    )
    require(
        sum(
            r["selected"] == r["expected_route"]
            for r in rows
            if r["condition"] == "available"
        )
        == 2,
        "pilot routing",
    )
    for condition, expected in [("absent", 8), ("available", 6), ("explicit", 3)]:
        require(
            sum(r["accepted"] for r in rows if r["condition"] == condition) == expected,
            "pilot results",
        )
    for p in base.rglob("*.json"):
        read(p)


def verify_service(inv):
    script = blocks("investigacao")
    shell(inv, script[0])
    shell(inv, script[1].splitlines()[0])
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "investiga.service",
            "sandbox",
            "--port",
            "0",
            "--lab-faults",
        ],
        cwd=inv,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        port = server.stdout.readline().split()[-1]
        with_port = lambda s: s.replace(
            "python3 -m investiga ", "python3 -m investiga --port " + port + " "
        )
        out = shell(inv, with_port(script[2]))
        require("scope_incomplete" in out, "restricted user")
        token = re.search(r'"hash": "([0-9a-f]{64})"', out)[1]
        out = shell(inv, with_port(script[3]), stdin=token + "\n")
        require('"state": "done"' in out and '"effects": 1' in out, "worker recovery")
    finally:
        server.terminate()
        server.wait(timeout=10)
        server.stdout.close()


def main():
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        for file in [
            BOOK / "editais.zip",
            BOOK / "investiga.zip",
            BOOK / "laboratorios.zip",
            *sorted((BOOK / "kits").glob("*.zip")),
        ]:
            with zipfile.ZipFile(file) as z:
                z.extractall(base)
        verify_data(base)
        verify_service(base / "investigation")
        ref = base / "reference"
        out = shell(ref, blocks("requisitos")[0] + "\n" + 'printf "ID=%s" "$id"')
        key = re.search("ID=([a-f0-9]+)", out)[1]
        token = re.search(r'"token": "([a-f0-9]+)"', out)[1]
        out = shell(
            ref, "id=" + key + "\n" + blocks("requisitos")[1], stdin=token + "\n"
        )
        require('"phase": "done"' in out, "editais recovery")
        for name in ("execucao", "evidencia", "autoridade"):
            for s in blocks(name):
                shell(ref, s)
        for s in blocks("auditoria")[0].splitlines():
            shell(ref, s, 0 if "hybrid" in s else 1)
        shell(base, blocks("pratica")[0])
        run(
            base,
            [
                sys.executable,
                "agent-evals/from_contract.py",
                "casos.json",
                "retorno.json",
                "matched",
            ],
        )
        run(
            base,
            [
                sys.executable,
                "agent-evals/gate.py",
                "matched/manifest.json",
                "matched/results.json",
            ],
        )
        run(base / "agent-architecture", [sys.executable, "replay.py"])
        blind, full = blocks("juizes")[0].splitlines()
        votes = json.loads(shell(base / "agent-evals", blind))
        report = json.loads(shell(base / "agent-evals", full))
        require(
            votes["reviewer_agreement"]["rate"] == 3 / 4
            and votes["reviewer_kappa"] == 7 / 11
            and votes["reviewer_disagreement"] == ["alternative"]
            and "true_reject" not in votes
            and all(report[k] == v for k, v in votes.items())
            and report["true_reject"]["rate"] == 0
            and report["true_accept"]["rate"] == 1 / 2,
            "reviewer and judge example",
        )
        demo, rollback = blocks("juizes")[1].splitlines()
        triage = json.loads(shell(base / "agent-evals", demo))
        original = json.loads(shell(base / "agent-evals", rollback))
        require(
            triage["coverage"]["count"] == 80 and triage["volume"] == 90
            and triage["cascade"]["total_cost"] == 407 and triage["cascade"]["p95_ms"] == 135
            and triage["net_after_development"] == -1095
            and original["cascade"] == triage["full"] and original["coverage"]["count"] == 0,
            "frozen cascade and full rollback",
        )
        for split, n in (("development", 100), ("confirmation", 140)):
            path = base / "investigation" / "evidence" / split / "attempts.jsonl"
            logs = list(map(json.loads, path.read_text().splitlines()))
            claims = [r for r in logs if r["result"].get("report", {}).get("claims")]
            require(len(logs) == n and len(claims) == 24 and len({r["case"] for r in claims}) == 4,
                    "Investiga semantic inventory")
        shell(ref, blocks("avaliacao")[1])
        lab = base / "labs"
        shell(lab, blocks("trilhas")[0], 1)
        shell(lab, blocks("campo")[0])
        run(lab, [sys.executable, "field.py", "report", "tentativas"], 1)
        run(lab, [sys.executable, "check.py", "solution.py", "--extra"])
        run(lab, [sys.executable, "local_field.py", "sample-series", "--plan",
                  "a" * 64, "--revision", "smoke"])
        run(lab, [sys.executable, "paired.py", "plan", "sample-paired",
                  "--client", "offline", "--weights", "b" * 64,
                  "--model", "synthetic", "--revision", "smoke"])
        run(lab, [sys.executable, "bounded.py", "plan", "sample-bounded",
                  "--client", "offline", "--weights", "c" * 64,
                  "--model", "synthetic", "--revision", "smoke"])
        for script in ("paired_review.py", "paired_report.py", "bounded_review.py", "revisions.py"):
            run(lab, [sys.executable, script, "--help"])
        report = json.loads(run(lab, [sys.executable, "usage.py", "report", "sample-series"], 1))
        require(len(report["missing"]) == 38 and report["paired"] is None,
                "missing field observations")
    print("Verified archives, measured results, CLI exercises and expected failures")


if __name__ == "__main__":
    main()
