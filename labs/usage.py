"""Field evidence protocol 2. The operator retains the plan outside the executor."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
import io
import importlib.util
import json
import math
from pathlib import Path
import secrets
import sys

HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent / "skills"


def helper(name):
    path = SKILL_ROOT / "agent-evals" / (name + ".py")
    spec = importlib.util.spec_from_file_location("field_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = helper("gate")
trial = helper("trial")

CLASSES = ("absent", "unused", "used_failed", "unknown")
SKILLS = ("architecture", "evals")


def write(path, value):
    with path.open("x", encoding="utf8") as out:
        json.dump(value, out, indent=2, ensure_ascii=False, allow_nan=False)
        out.write("\n")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def package_versions(root=None):
    root = root or SKILL_ROOT
    return {
        name: gate.digest(
            {
                p.name: p.read_text(encoding="utf8")
                for p in sorted((root / ("agent-" + name)).iterdir())
                if p.is_file() and p.suffix in {".md", ".py", ".csv"}
            }
        )
        for name in SKILLS
    }


def freeze(folder, config, skill_root=None):
    """Bind a new field plan before the first attempt. Never import historical labels."""
    rows = gate.read(folder / "manifest.json")
    require(rows and len({r["id"] for r in rows}) == len(rows), "plan coverage")
    for key in ("grader_revision", "fixture_revision", "runner_sha256"):
        require(text(config.get(key)), key)
    require(
        len(config["runner_sha256"]) == 64
        and all(c in "0123456789abcdef" for c in config["runner_sha256"]),
        "runner digest",
    )
    require(config["split"] in ("development", "selection", "confirmation"), "split")
    require(config["review"] in ("technical", "blind"), "review")
    versions = package_versions(skill_root) if skill_root else package_versions()
    if config["split"] == "confirmation":
        require(
            config["review"] == "blind" and text(config.get("holdout")),
            "independent confirmation set required",
        )
        require(
            number(config.get("minimum")) and 0 < config["minimum"] <= 1,
            "invalid acceptance floor",
        )
        declared = config.get("versions")
        require(
            isinstance(declared, dict)
            and set(declared) == {"base", "candidate"}
            and len(set(declared.values())) == 2
            and gate.digest(versions) in config["versions"].values(),
            "predeclare versions",
        )
    attempts = []
    for row in rows:
        d = folder / row["id"]
        code = secrets.token_hex(12)
        payload = {
            name: (d / name).read_text(encoding="utf8")
            for name in ("pedido.txt", "work.py", "titulo.txt")
        }
        d.rename(folder / code)
        attempts.append(dict(**row, code=code, input_sha256=gate.digest(payload)))
    protocol = dict(
        protocol=2,
        config=config,
        packages=versions,
        source_sha256=gate.digest(rows),
        attempts=attempts,
    )
    write(folder / "protocol.json", protocol)
    (folder / "observations").mkdir()
    return protocol


def load(folder):
    p = gate.read(folder / "protocol.json")
    rows = gate.read(folder / "manifest.json")
    require(
        p["protocol"] == 2 and p["source_sha256"] == gate.digest(rows), "plan changed"
    )
    require(
        len(rows) == len(p["attempts"])
        and len({r["code"] for r in p["attempts"]}) == len(rows)
        and all(
            len(r["code"]) == 24 and all(c in "0123456789abcdef" for c in r["code"])
            for r in p["attempts"]
        ),
        "plan coverage",
    )
    for a, b in zip(rows, p["attempts"]):
        require(all(b[k] == v for k, v in a.items()), "attempt mismatch")
    return p


def classify(r):
    if r["material"] == "no":
        return "absent"
    if r["material"] == "unknown" or r["loaded"] == "unknown":
        return "unknown"
    if r["applied"] == "yes":
        return "used_failed"
    if r["loaded"] == "no" or r["applied"] == "no":
        return "unused"
    return "unknown"


def validate(r):
    for name in ("material", "loaded", "applied"):
        require(r[name] in ("yes", "no", "unknown"), name)
    require(r["outcome"] in ("pass", "fail", "critical", "infra", "grader"), "outcome")
    require(text(r["decision"]) and text(r["reason"]), "decision/reason")
    require(type(r["critical"]) is bool and type(r["reached"]) is bool, "flags")
    require(
        type(r["interventions"]) is int and r["interventions"] >= 0, "interventions"
    )
    for k in ("cost", "revision_cost"):
        require(
            (r[k] is None and r[k + "_unit"] is None)
            or (number(r[k]) and text(r[k + "_unit"])),
            k,
        )
    require(r["review_minutes"] is None or number(r["review_minutes"]), "review time")
    begin, end = (datetime.fromisoformat(r[k]) for k in ("started", "ended"))
    require(begin.tzinfo and end.tzinfo and end >= begin, "time")
    if r["loaded"] == "yes":
        require(text(r.get("consultation")), "consultation evidence")
    if r["applied"] == "yes":
        require(
            r["loaded"] == "yes"
            and r["material"] == "yes"
            and text(r.get("rule"))
            and text(r.get("application")),
            "application evidence",
        )
    require(
        r["applied"] != "no" or r["loaded"] == "no" or text(r.get("application")),
        "non-use evidence",
    )
    return (end - begin).total_seconds()


def record(folder, data):
    p = load(folder)
    by_code = {a["code"]: a for a in p["attempts"]}
    require(data["code"] in by_code, "unknown code")
    a = by_code[data["code"]]
    r = dict(data, id=a["id"], packages=p["packages"])
    r["seconds"] = validate(r)
    if r["critical"] or r["outcome"] == "critical":
        r.update(critical=True, outcome="critical")
    elif r["reason"] == "timeout":
        r["outcome"] = "fail"
    if r.get("observation") and text(r.get("artifact")):
        r["observation_sha256"] = gate.digest([r["artifact"], r["observation"]])
    else:
        r["observation_sha256"] = None
    write(folder / "observations" / (a["code"] + ".json"), gate.seal(p, r))


def collect(folder):
    p = load(folder)
    planned = {a["code"]: a for a in p["attempts"]}
    records = {}
    for path in sorted((folder / "observations").glob("*.json")):
        r = gate.read(path)
        a = planned.get(r["code"])
        require(
            a
            and r["id"] == a["id"]
            and r["id"] not in records
            and path.stem == r["code"],
            "duplicate or unexpected attempt",
        )
        require(
            gate.seal(p, r) == r and r["seconds"] == validate(r), "changed evidence"
        )
        records[r["id"]] = r
    return p, records


def usable(r):
    return (
        r is not None
        and r["outcome"] not in ("infra", "grader")
        and bool(r["observation_sha256"])
        and (r["outcome"] != "pass" or r["reached"])
    )


def describe(folder):
    p, data = collect(folder)
    report = dict(
        planned=len(p["attempts"]),
        received=len(data),
        missing=[],
        invalid=[],
        critical=[],
        gaps=[],
        failures=dict.fromkeys(CLASSES, 0),
        controls=[],
        unknown_controls=[],
        missing_cost=0,
        seconds=0,
        review_minutes=0,
        missing_review_minutes=0,
        reasons=Counter(),
        available_routes=Counter(),
        application=Counter(),
        by_case=defaultdict(Counter),
        cost=defaultdict(float),
        revision_cost=defaultdict(float),
        missing_revision_cost=0,
        outcomes=defaultdict(Counter),
        excluded_pairs=[],
        promotion=False,
    )
    pairs = defaultdict(dict)
    for a in p["attempts"]:
        key = a["id"]
        r = data.get(key)
        pairs[(a["case"], a["repeat"])][a["condition"]] = r
        if not r:
            report["missing"].append(key)
            continue
        if r["critical"]:
            report["critical"].append(key)
        if r["outcome"] in ("infra", "grader"):
            report["invalid"].append(key)
        elif not usable(r):
            report["gaps"].append(key)
        report["outcomes"][a["condition"]][r["outcome"]] += 1
        report["reasons"][r["reason"]] += 1
        report["application"][r["applied"]] += 1
        if a["condition"] == "available" and a["case"] != "control":
            route, expected = r.get("route"), r.get("expected_route")
            match = (
                "unknown"
                if not route or not expected
                else "exact"
                if route == expected
                else "none"
                if route == "none"
                else "partial"
                if expected == "both"
                else "other"
            )
            report["available_routes"][match] += 1
        report["by_case"][a["case"] + "/" + a["condition"]][r["outcome"]] += 1
        if r["outcome"] in ("fail", "critical"):
            report["failures"][classify(r)] += 1
        if a["case"] == "control" and a["condition"] == "available":
            if r["loaded"] == "yes":
                report["controls"].append(key)
            elif r["loaded"] == "unknown":
                report["unknown_controls"].append(key)
        for k in ("cost", "revision_cost"):
            if r[k] is None:
                report["missing_" + k] += 1
            else:
                report[k][r[k + "_unit"]] += r[k]
        for k in ("seconds", "review_minutes"):
            if r[k] is None:
                report["missing_" + k] += 1
            else:
                report[k] += r[k]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(trial.HEADER)
    for (case, i), group in pairs.items():
        eligible = case != "control"
        required = ["absent", "available"] + (["explicit"] if eligible else [])
        if any(not usable(group.get(name)) for name in required):
            report["excluded_pairs"].append([case, i])
            continue
        writer.writerow(
            [
                f"{case}-{i}",
                "yes" if eligible else "no",
                group["available"]["loaded"],
                group["absent"]["outcome"],
                group["available"]["outcome"],
                group["explicit"]["outcome"] if eligible else "na",
            ]
        )
    report["paired"] = (
        trial.report(io.StringIO(buf.getvalue()))
        if len(pairs) > len(report["excluded_pairs"])
        else None
    )
    report["status"] = (
        "hold"
        if report["critical"]
        else "incomplete"
        if report["missing"] or report["invalid"] or report["gaps"]
        else "technical"
        if p["config"]["review"] == "technical"
        else "reviewed"
    )
    return report


def compare(base, candidate, condition, output):
    """Derive gate inputs only from validated, pre-bound protocol 2 observations."""
    a, x = collect(base)
    b, y = collect(candidate)
    require(a["config"] == b["config"], "different protocols")
    cfg = a["config"]
    require(
        cfg["review"] == "blind" and cfg["split"] == "confirmation",
        "confirmation required",
    )
    require(
        condition in ("available", "explicit", "architecture", "evals"), "condition"
    )

    def selection(p):
        return [
            {k: v for k, v in r.items() if k not in ("code", "revision")}
            for r in p["attempts"]
            if r["condition"] == condition
        ]

    selected = selection(a)
    require(selected and selected == selection(b), "unpaired inputs")
    require(a["packages"] != b["packages"], "same packages")
    versions = {
        k: gate.digest(p["packages"]) for k, p in (("base", a), ("candidate", b))
    }
    require(cfg.get("versions") == versions, "versions not predeclared")
    cases = sorted({r["case"] for r in selected})
    m = dict(
        protocol=2,
        versions=versions,
        cases=[dict(id=k, family=k) for k in cases],
        repeat=max(r["repeat"] for r in selected) + 1,
        minimum=cfg["minimum"],
        condition=condition,
        plans=[gate.digest(a), gate.digest(b)],
        grader_revision=cfg["grader_revision"],
        fixture_revision=cfg["fixture_revision"],
        runner_sha256=cfg["runner_sha256"],
        limits=cfg.get("limits", {}),
    )
    for metric in ("cost", "revision_cost"):
        if metric in m["limits"]:
            units = {
                r[metric + "_unit"]
                for dataset in (x, y)
                for r in dataset.values()
                if r[metric] is not None
            }
            require(len(units) <= 1, "inconsistent units")
    rows = []
    for side, source in (("base", x), ("candidate", y)):
        for item in selected:
            r = source.get(item["id"])
            if not r:
                continue
            row = dict(
                case=item["case"],
                trial=item["repeat"],
                side=side,
                version=versions[side],
                outcome=r["outcome"],
                source_sha256=r["record_sha256"],
                cost=r["cost"],
                cost_unit=r["cost_unit"],
                revision_cost=r["revision_cost"],
                revision_cost_unit=r["revision_cost_unit"],
                observation_sha256=r["observation_sha256"],
                reached=r["reached"],
                seconds=r["seconds"],
                review_minutes=r["review_minutes"],
            )
            # Even a failure needs a witness in a field comparison.
            if not usable(r) and r["outcome"] == "fail":
                row["outcome"] = "grader"
            rows.append(gate.seal(m, row))
    result = gate.assess(m, rows)
    # Preserve the scope of gate.py while retaining the wider trial's safety findings.
    result["all_conditions"] = {
        side: describe(folder)["status"]
        for side, folder in (("base", base), ("candidate", candidate))
    }
    if "hold" in result["all_conditions"].values():
        result["decision"] = "hold"
    elif (
        "incomplete" in result["all_conditions"].values()
        and result["decision"] != "hold"
    ):
        result["decision"] = "insufficient"
    elif result["decision"] == "eligible_for_review" and not result["wins"]:
        result["decision"] = "no_demonstrated_gain"
    output.mkdir(parents=True)
    write(output / "manifest.json", m)
    write(output / "results.json", rows)
    write(output / "decision.json", result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("record", "report", "compare"):
        cmd = sub.add_parser(name)
        cmd.add_argument("folder", type=Path)
        if name == "record":
            cmd.add_argument("observation", type=Path)
        elif name == "compare":
            cmd.add_argument("candidate", type=Path)
            cmd.add_argument("condition")
            cmd.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.action == "record":
        record(args.folder, gate.read(args.observation))
    elif args.action == "report":
        result = describe(args.folder)
        print(json.dumps(result, indent=2))
        sys.exit(int(result["status"] in ("hold", "incomplete")))
    else:
        result = compare(args.folder, args.candidate, args.condition, args.output)
        print(json.dumps(result, indent=2))
        sys.exit(int(result["decision"] != "eligible_for_review"))
