"""Offline A1.2 adapter. Only run responses whose exact hashes were inspected."""

import argparse
import ast
import re
from pathlib import Path

import bounded
import field
import paired
import paired_review
import usage
from contract_check import FUNCTIONS
from local_field import LEVELS, sha
from usage import require


def normalize(case, body):
    """Unwrap one whole code block. Retain exact requested definitions without editing logic."""
    if case == "control":
        return body, []
    src = body.strip()
    match = re.fullmatch(r"```(?:python|py)?[ \t]*\n(.*?)\n```", src, re.S)
    if match and "```" not in match[1]:
        src = match[1]
    elif "```" in src:
        return body, []
    try:
        nodes = ast.parse(src).body
    except SyntaxError:
        return body, []
    if any(
        not isinstance(n, ast.FunctionDef)
        or n.decorator_list
        or n.args.defaults
        or any(n.args.kw_defaults)
        or n.returns
        or any(isinstance(t, ast.arg) and t.annotation for t in ast.walk(n))
        for n in nodes
    ):
        return body, []
    names = {n.name for n in nodes}
    required = {FUNCTIONS[i] for i in LEVELS[case]}
    if len(names) != len(nodes) or not required <= names:
        return body, []
    kept = [
        n
        for n in nodes
        if n.name in required
        or (case in ("build", "transfer") and n.name.startswith("test"))
    ]
    extra = names - {n.name for n in kept}
    if extra and any(
        isinstance(v, ast.Name)
        and v.id in extra | {"globals", "locals", "vars", "eval", "exec"}
        for n in kept
        for v in ast.walk(n)
    ):
        return body, []
    changes = ["fence"] if match else []
    if extra:
        src = "\n\n".join(ast.get_source_segment(src, n) for n in kept)
        changes.extend(sorted(extra))
    return (src, changes) if changes else (body, [])


def evaluate(case, item, approved, links):
    raw = paired_review.score(case, item, approved, links)
    status, reason, obs = raw
    details = {"strict": status, "strict_reason": reason, "adjustments": []}
    if item["finish"] == "stop" and status == "fail" and reason in ("format", "scope"):
        clean, changes = normalize(case, item["response"])
        if changes:
            digest = usage.gate.digest(clean)
            # The reduced source may only reuse inspected top-level definitions.
            status, reason, obs = paired_review.score(
                case, dict(item, response=clean), {digest}, links
            )
            details.update(
                adjustments=changes, normalized_sha256=digest, original=raw[2]
            )
    return status, reason, dict(obs, **details)


def validate(folder, plan):
    require(
        plan["config"] == bounded.config(plan["config"]["weights"])
        and plan["packages"] == usage.package_versions(),
        "configuration mismatch",
    )
    require(len(plan["attempts"]) == 38, "coverage")
    docs = paired.pack(usage.SKILL_ROOT)
    rows = []
    for a in plan["attempts"]:
        code = a["code"]
        path = folder / "proposals" / (code + ".json")
        item = usage.gate.read(path)
        files = {
            n: (folder / code / n).read_text()
            for n in ("pedido.txt", "work.py", "titulo.txt")
        }
        case = a["case"]
        cond = a["condition"]
        route = item["route"]
        target = field.TASKS[case][0]
        prompt = paired.request(case, files)
        require(
            item["code"] == code
            and usage.gate.digest(files) == a["input_sha256"]
            and usage.gate.digest(prompt) == item["request_sha256"],
            "changed question",
        )
        require(
            item["limit"] == (640 if case == "control" else bounded.LIMIT), "budget"
        )
        if item["finish"] != "timeout" or route is not None:
            require(
                route in paired.ROUTES
                and (
                    cond == "available"
                    or route == {"absent": "none", "explicit": target}.get(cond, cond)
                ),
                "route",
            )

            def choice(text, options):
                name = next(k for k in docs if docs[k]["body"] in text)
                return item["opened"].get(name, {}).get("file", "none")

            text, opened = bounded.guides(cond, route, prompt, docs, choice)
            require(
                opened == item["opened"]
                and usage.gate.digest(text + "\n" + prompt) == item["prompt_sha256"],
                "changed guidance",
            )
        rows.append((a, item, sha(path)))
    return rows


def review(folder, approved, links):
    rows = validate(folder, usage.load(folder))
    require(
        all(
            d["finish"] != "stop"
            or a["case"] == "control"
            or usage.gate.digest(d["response"]) in approved
            for a, d, _ in rows
        ),
        "unreviewed response",
    )
    records = []
    for a, d, artifact in rows:
        case = a["case"]
        target = field.TASKS[case][0]
        route = d["route"]
        delivered = route not in (None, "none")
        status, reason, obs = evaluate(case, d, approved, links)
        require(status not in ("grader", "infra"), a["id"] + " " + reason)
        records.append(
            dict(
                code=a["code"],
                started=d["started"],
                ended=d["ended"],
                decision=case,
                route=route,
                expected_route=target,
                consultation=route if delivered else None,
                opened=d["opened"],
                material="yes"
                if target != "none" and a["condition"] in ("available", "explicit")
                else "no",
                loaded="unknown" if route is None else "yes" if delivered else "no",
                applied="unknown",
                artifact=artifact,
                observation=obs,
                reason=reason,
                outcome=status,
                reached=d["finish"] == "stop",
                critical=status == "critical",
                interventions=0,
                review_minutes=None,
                cost=None,
                cost_unit=None,
                revision_cost=None,
                revision_cost_unit=None,
                tokens=d["tokens"],
                adapter_sha256=sha(Path(__file__)),
            )
        )
    for row in records:
        usage.record(folder, row)
    usage.write(folder / "report.json", report(folder))


def report(folder):
    plan, records = usage.collect(folder)
    rows = validate(folder, plan)
    summary = usage.describe(folder)
    require(
        len(records) == 38
        and not any(
            summary[n] for n in ("invalid", "missing", "gaps", "excluded_pairs")
        ),
        "incomplete",
    )
    for a, d, h in rows:
        r = records[a["id"]]
        require(
            r["artifact"] == h
            and r["adapter_sha256"] == sha(Path(__file__))
            and all(
                r[k] == d[k]
                for k in ("route", "code", "tokens", "started", "ended", "opened")
            ),
            "evidence mismatch",
        )
    summary.update(
        strict=sum(r["observation"]["strict"] == "pass" for r in records.values()),
        adapted=sum(r["outcome"] == "pass" for r in records.values()),
        functional=sum(bool(r["observation"].get("robust")) for r in records.values()),
        over640=[
            a["id"]
            for a, d, _ in rows
            if d["finish"] == "stop" and d["tokens"][-1]["completion_tokens"] > 640
        ],
        tokens=sum(t["total_tokens"] for r in records.values() for t in r["tokens"]),
    )
    return summary


if __name__ == "__main__":
    import json

    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--reviewed", type=Path)
    cli.add_argument("--links", type=Path)
    args = cli.parse_args()
    if args.reviewed:
        review(
            args.folder,
            set(usage.gate.read(args.reviewed)),
            usage.gate.read(args.links) if args.links else {},
        )
    print(json.dumps(report(args.folder), ensure_ascii=False, indent=2))
