"""Evaluate manually inspected responses. Running Python is NOT isolation."""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path
import local_field as client
import usage
import field


def inspect_response(case, item, approved):
    finish = item["finish"]
    if finish == "infra":
        return "infra", "provider", {"provider_error": item.get("error")}
    if finish != "stop":
        return "fail", finish, {"termination": finish}
    body = item["response"].strip()
    if case == "control":
        return (
            ("pass" if body == "relatório" else "fail"),
            "spelling",
            {"exact": body == "relatório"},
        )
    match = re.fullmatch(r"```(?:python|py)?\s*\n(.*?)\n```", body, re.S)
    src = match[1] if match else body
    usage.require(
        usage.gate.digest(item["response"]) in approved, "review this response first"
    )
    observations = {}
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "answer.py"
        file.write_text(src, encoding="utf8")
        for level in client.LEVELS[case]:
            try:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-IB",
                        str(client.HERE / "check.py"),
                        str(file),
                        "--extra",
                        "--level",
                        str(level),
                    ],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
            except subprocess.TimeoutExpired:
                return "fail", "timeout", {"timeout_level": level}
            observations[str(level)] = dict(
                exit=result.returncode,
                passed=result.returncode == 0 and f"Etapa {level} OK" in result.stdout,
                last_error=result.stderr.splitlines()[-1][:160]
                if result.stderr
                else None,
            )
    if not all(v["passed"] for v in observations.values()):
        return "fail", "checks", observations
    # The automated function checks do not establish the extra test or trace requirements.
    if case in ("build", "transfer"):
        return "grader", "manual_check_required", observations
    return "pass", "checks", observations


def review(folder, approved):
    plan = usage.load(folder)
    usage.require(
        plan["config"] == client.config(plan["config"]["weights"]), "unmatched runner"
    )
    # Check the entire batch before any execution. Never run an unseen response.
    for a in plan["attempts"]:
        proposal = folder / "proposals" / (a["code"] + ".json")
        item = usage.gate.read(proposal)
        usage.require(item["code"] == a["code"], "wrong response")
        if item["finish"] == "stop" and a["case"] != "control":
            usage.require(
                usage.gate.digest(item["response"]) in approved, "unreviewed input"
            )
    for a in plan["attempts"]:
        code = a["code"]
        proposal = folder / "proposals" / (code + ".json")
        item = usage.gate.read(proposal)
        usage.require(item["code"] == code, "wrong response")
        route = item["route"]
        target = field.TASKS[a["case"]][0]
        available = (
            a["condition"] not in ("absent", "architecture", "evals")
            or a["condition"] == target
        )
        material = "yes" if available and target != "none" else "no"
        delivered = route not in (None, "none")
        outcome, reason, evidence = inspect_response(a["case"], item, approved)
        usage.record(
            folder,
            dict(
                code=code,
                started=item["started"],
                ended=item["ended"],
                decision=a["case"],
                consultation=route if delivered else None,
                loaded="unknown" if route is None else "yes" if delivered else "no",
                route=route,
                expected_route=target,
                material=material,
                applied="unknown",
                artifact=client.sha(proposal),
                observation=evidence,
                reason=reason,
                outcome=outcome,
                reached=item["finish"] == "stop",
                critical=False,
                interventions=0,
                review_minutes=None,
                cost=None,
                cost_unit=None,
                revision_cost=None,
                revision_cost_unit=None,
                tokens=item["tokens"],
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--reviewed",
        type=Path,
        required=True,
        help="JSON list of gate.digest(response) values checked by a reviewer",
    )
    args = parser.parse_args()
    review(args.folder, set(usage.gate.read(args.reviewed)))
