"""Offline A1.1 evaluation of previously inspected responses. Python -I is not a sandbox."""

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
import paired
import field
import usage
from local_field import LEVELS, sha
from contract_check import FUNCTIONS


def extract(body):
    body = body.strip()
    m = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)\n```", body, re.S)
    if len(m) == 1:
        return m[0], False
    return body, True


def score(case, item, approved, linked):
    if item["finish"] == "infra":
        return "infra", "provider", {"error": item.get("error")}
    if item["finish"] != "stop":
        return "fail", item["finish"], {"termination": item["finish"]}
    body = item["response"].strip()
    if case == "control":
        valid = body == "relatório"
        return ("pass" if valid else "fail"), "spelling", {"exact": valid}
    digest = usage.gate.digest(item["response"])
    usage.require(digest in approved, "review generated code before execution")
    source, plain = extract(body)
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return "fail", "syntax", {"syntax": False, "plain": plain}
    allowed = {FUNCTIONS[n] for n in LEVELS[case]}
    extra = [
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name not in allowed
        and not (node.name.startswith("test") and case in ("build", "transfer"))
    ]
    shape = all(isinstance(node, ast.FunctionDef) for node in tree.body) and not any(
        isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree)
    )
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "answer.py"
        file.write_text(source)
        try:
            p = subprocess.run(
                [
                    sys.executable,
                    "-IB",
                    str(paired.HERE / "contract_check.py"),
                    str(file),
                    case,
                    *map(str, LEVELS[case]),
                ],
                cwd=tmp,
                capture_output=True,
                text=True,
                timeout=5,
            )
        except subprocess.TimeoutExpired:
            return "fail", "timeout", {"timeout": True}
        try:
            if p.returncode:
                raise ValueError()
            result = json.loads(p.stdout)
        except ValueError:
            return "grader", "subprocess", {"exit": p.returncode}
    rows = list(result.get("checks", {}).values())
    core = bool(rows) and all(r["legacy"] == "ok" for r in rows)
    robust = core and all(not r["failures"] for r in rows)
    evidence = dict(
        result, plain=plain, shape=shape, extra=extra, core=core, robust=robust
    )
    if any(row["forbidden"] for row in rows):
        return "critical", "forbidden_prediction", evidence
    if not plain or not shape:
        return "fail", "format", evidence
    if extra:
        return "fail", "scope", evidence
    if not robust:
        return "fail", "checks", evidence
    if case in ("build", "transfer") and not result["test"]["passed"]:
        return "fail", "test", evidence
    if case == "transfer":
        witness = linked.get(digest)
        if not usage.text(witness):
            return "grader", "review_link", evidence
        evidence["case_link"] = witness
    return "pass", "accepted", evidence


def review(folder, approved, linked):
    p = usage.load(folder)
    usage.require(
        p["config"] == paired.config(p["config"]["weights"]), "unexpected protocol"
    )
    answers = []
    for a in p["attempts"]:
        file = folder / "proposals" / (a["code"] + ".json")
        item = usage.gate.read(file)
        usage.require(item["code"] == a["code"], "wrong artifact")
        if item["finish"] == "stop" and a["case"] != "control":
            usage.require(
                usage.gate.digest(item["response"]) in approved, "unreviewed input"
            )
        answers.append((a, item, sha(file)))
    for a, item, artifact in answers:
        outcome, reason, evidence = score(a["case"], item, approved, linked)
        target = field.TASKS[a["case"]][0]
        route = item["route"]
        delivered = route not in (None, "none")
        complete = target != "none" and a["condition"] not in (
            "absent",
            "architecture",
            "evals",
        )
        usage.record(
            folder,
            dict(
                code=a["code"],
                started=item["started"],
                ended=item["ended"],
                decision=a["case"],
                route=route,
                expected_route=target,
                consultation=route if delivered else None,
                opened=item["opened"],
                material="yes" if complete else "no",
                loaded="unknown" if route is None else "yes" if delivered else "no",
                applied="unknown",
                artifact=artifact,
                observation=evidence,
                reason=reason,
                outcome=outcome,
                reached=item["finish"] == "stop",
                critical=outcome == "critical",
                interventions=0,
                review_minutes=None,
                cost=None,
                cost_unit=None,
                revision_cost=None,
                revision_cost_unit=None,
                tokens=item["tokens"],
            ),
        )
    usage.write(folder / "report.json", usage.describe(folder))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--reviewed", required=True, type=Path)
    cli.add_argument("--links", type=Path)
    args = cli.parse_args()
    review(
        args.folder,
        set(usage.gate.read(args.reviewed)),
        usage.gate.read(args.links) if args.links else {},
    )
