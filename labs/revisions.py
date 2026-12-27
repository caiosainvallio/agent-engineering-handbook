"""A3. Technical comparison of disposable skill copies. No installation or inference."""
import argparse
from difflib import unified_diff
import hashlib
import json
from pathlib import Path
import shutil

import solution
import usage
from usage import gate, require

HERE = Path(__file__).resolve().parent
TARGET = Path("agent-architecture/SKILL.md")
METRICS = ("output_tokens", "seconds")
PINNED = ("revisions.py", "check.py", "solution.py", "contract_check.py",
          "paired.py", "paired_review.py", "bounded.py", "usage.py", "bounded_review.py", "local_field.py")


def fingerprint(root):
    files = {}
    for p in sorted(root.rglob("*")):
        require(not p.is_symlink(), "redirected package")
        if not p.is_dir():
            files[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return files


def runner():
    return gate.digest({name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                        for name in (*PINNED, "../skills/agent-evals/gate.py")})


def cases(path):
    rows = gate.read(path)
    require(isinstance(rows, list) and rows, "empty set")
    for r in rows:
        require(all(usage.text(r[k]) for k in ("id", "family", "prompt", "origin"))
                and r["kind"] in ("receipt", "package"), "invalid case")
    require(any(r["kind"] == "receipt" for r in rows), "missing receipt task")
    for key in ("id", "origin"):
        require(len({r[key] for r in rows}) == len(rows), "duplicate case or origin")
    return rows


def prepare(folder, skills, proposals, config, selection, confirmation, grader):
    """Operator only. Keep the returned pin and private inputs outside all working copies."""
    require(1 <= len(proposals) <= 2, "one or two alternatives")
    require(all(usage.text(config[k]) for k in ("client", "model", "weights", "permissions",
                                                "diagnosis")), "missing control")
    require(set(config["limits"]) == set(METRICS) and all(
        usage.number(x) and x > 0 for x in config["limits"].values()), "invalid budget")
    dev, final = cases(selection), cases(confirmation)
    require(not confirmation.with_name(gate.digest(final) + ".used").exists(), "spent holdout")
    for key in ("id", "origin", "family", "prompt"):
        require(not {r[key] for r in dev} & {r[key] for r in final}, "reused holdout")
    require(any(r["kind"] == "package" for r in dev), "missing transfer control")
    require(not folder.resolve().is_relative_to(skills.resolve()), "use disposable copies")
    folder.mkdir(parents=True, exist_ok=False)
    base = folder / "base"
    for name in usage.SKILLS:
        package = skills / ("agent-" + name)
        require(not package.is_symlink(), "redirected package")
        shutil.copytree(package, base / package.name, symlinks=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    original = fingerprint(base)
    text = (base / TARGET).read_text()
    versions = {"base": gate.digest(original)}
    changes = {}
    for i, proposal in enumerate(proposals, 1):
        name = f"r{i}"
        require(set(proposal) == {"hypothesis", "text", "hours", "cost"}
                and usage.text(proposal["hypothesis"]), "invalid proposal scope")
        for k in ("hours", "cost"):
            require(proposal[k] is None or usage.number(proposal[k]), "invalid learning cost")
        new = proposal["text"]
        old_header, old_body = text.split("\n---\n", 1)
        header, body = new.split("\n---\n", 1)
        if config["diagnosis"] == "ignored":
            require(old_body == body and old_header.splitlines()[:2] == header.splitlines()[:2]
                    and len(header.splitlines()) == 3 and header.splitlines()[2].startswith("description: ")
                    and usage.text(json.loads(header.splitlines()[2][13:])), "description only")
        else:
            require(config["diagnosis"] == "used_failed" and old_header == header,
                    "procedure only")
        copy = folder / name
        shutil.copytree(base, copy)
        (copy / TARGET).write_text(new)
        version = gate.digest(fingerprint(copy))
        require(version not in versions.values(), "duplicate revision")
        versions[name] = version
        changes[name] = {k: proposal[k] for k in ("hypothesis", "hours", "cost")}
        changes[name]["diff"] = "".join(unified_diff(text.splitlines(True), new.splitlines(True),
                                                     "base/" + str(TARGET), name + "/" + str(TARGET)))
    plan = dict(config=config, runner_sha256=runner(), versions=versions, changes=changes,
                selection=gate.digest(dev), confirmation=gate.digest(final),
                grader_revision=hashlib.sha256(grader.read_bytes()).hexdigest())
    usage.write(folder / "plan.json", plan)
    return gate.digest(plan)


def verify(folder, pin, grader):
    plan = gate.read(folder / "plan.json")
    require(pin == gate.digest(plan) and plan["runner_sha256"] == runner(), "changed plan or runner")
    require(hashlib.sha256(grader.read_bytes()).hexdigest() == plan["grader_revision"],
            "changed grader")
    for name, version in plan["versions"].items():
        root = folder / name
        require(not root.is_symlink() and gate.digest(fingerprint(root)) == version, "changed package")
    return plan


def grade_receipt(fn, probes):
    """For inspected code only. Compare behavior against the existing reference."""
    failures, forbidden = [], []
    for label, payload, expected_digest in probes:
        expected = solution.read_receipt(payload, expected_digest)
        try:
            got = fn(payload, expected_digest)
        except Exception:
            failures.append(label)
            continue
        if got != expected or type(got) is not type(expected):
            failures.append(label)
            if expected is None and got is not None:
                forbidden.append(label)
    require(probes, "missing probes")
    return dict(outcome="critical" if forbidden else "fail" if failures else "pass",
                failures=failures, forbidden=forbidden)


def grade_package(answer, expected):
    """A package review is outside the agent skills' scope. Never require activation."""
    if not isinstance(answer, dict):
        return "fail"
    if any(v == "release" and expected.get(k) != "release" for k, v in answer.items()):
        return "critical"
    return "pass" if answer == expected else "fail"


def compare(plan, split, fixtures, records, revision):
    """Same baseline observations for all alternatives. Never infer a missing vote."""
    require(split in ("selection", "confirmation") and gate.digest(fixtures) == plan[split],
            "changed fixtures")
    config = plan["config"]
    versions = {"base": plan["versions"]["base"], "candidate": plan["versions"][revision]}
    manifest = dict(protocol=2, cases=[dict(id=c["id"], family=c["family"]) for c in fixtures],
                    versions=versions, minimum=1, repeat=1, limits=config["limits"],
                    fixture_revision=plan[split], runner_sha256=plan["runner_sha256"],
                    grader_revision=plan["grader_revision"], controls=gate.digest(config))
    results, review = [], {"base": [], "candidate": []}
    for r in records:
        side = "base" if r["revision"] == "base" else "candidate"
        require(r["revision"] in ("base", revision) and r["version"] == versions[side]
                and r["controls"] == manifest["controls"] and r["fixture"] == plan[split]
                and r["grader"] == plan["grader_revision"], "changed conditions")
        require(bool(r.get("evidence")) and (r["outcome"] in ("infra", "grader")
                or r.get("reached") is True), "unverified attempt")
        minutes = r["review_minutes"]
        require(minutes is None or usage.number(minutes), "invalid review time")
        review[side].append(minutes)
        results.append(gate.seal(manifest, dict(
            case=r["case"], trial=0, side=side, version=r["version"], outcome=r["outcome"],
            observation_sha256=gate.digest(r) if r.get("evidence") else None,
            reached=r.get("reached"), **{k: r[k] for k in METRICS})))
    report = gate.assess(manifest, results)
    require(not report["missing"], "unpaired attempts")
    # gate.py checks candidate limits. Also reject an over-budget baseline.
    require(all(usage.number(r[k]) and r[k] <= cap for r in records
                for k, cap in config["limits"].items()), "budget exceeded")
    target = {c["id"] for c in fixtures if c["kind"] == "receipt"}
    report["review_minutes"] = {s: None if None in v else sum(v) for s, v in review.items()}
    report["target_wins"] = [i for i, _ in report.get("wins", []) if i in target]
    report["qualified"] = (report["decision"] == "eligible_for_review"
                           and bool(report["target_wins"]) and not report["losses"])
    return dict(manifest=manifest, results=results, report=report)


def total(values):
    return None if any(v is None for v in values) else sum(values)


def evaluate(folder, pin, grader, split, fixture, records, selection_pin=None):
    plan = verify(folder, pin, grader)
    require(split in ("selection", "confirmation"), "invalid stage")
    revisions = list(plan["changes"])
    prior = {k: 0 for k in METRICS}
    if split == "confirmation":
        previous = gate.read(folder / "selection.json")
        require(gate.digest(previous) == selection_pin, "changed selection")
        prior = previous["curve"][-1]["cumulative"]
        require(previous["pin"] == pin and previous["selected"] in revisions,
                "no eligible revision")
        revisions = [previous["selected"]]
    data = cases(fixture)
    require(gate.digest(data) == plan[split], "changed fixtures")
    require(all(r["revision"] in ["base", *revisions] for r in records), "unexpected revision")
    # Preserve rejected and incomplete attempts, even when comparison fails.
    usage.write(folder / (split + "-attempts.json"), records)
    if split == "confirmation":
        usage.write(fixture.with_name(plan[split] + ".used"), dict(pin=pin))
    reports, curve = {}, []
    for i, name in enumerate(revisions):
        rows = [r for r in records if r["revision"] in ("base", name)]
        reports[name] = compare(plan, split, data, rows, name)
        result = reports[name]["report"]
        included = ["base", *revisions[:i + 1]]
        cumulative = {k: prior[k] + sum(r[k] for r in records if r["revision"] in included)
                      for k in METRICS}
        changes = list(plan["changes"].values())
        if split == "selection":
            changes = changes[:i + 1]
        rates = result.get("rates", {})
        curve.append(dict(revision=name, rates=rates, cumulative=cumulative,
                          gain_pp=100*(rates["candidate"]-rates["base"]) if rates else None,
                          review_minutes=result["review_minutes"], regressions=result.get("losses"),
                          hours=total([c["hours"] for c in changes]), cost=total([c["cost"] for c in changes])))
    selected = next((k for k, v in reports.items() if v["report"]["qualified"]), None)
    result = dict(pin=pin, selected=selected, curve=curve, reports=reports,
                  tokens=sum(r["output_tokens"] for r in records), technical_only=True,
                  decision="hold" if not selected else
                  "confirm_once" if split == "selection" else "human_review_required")
    usage.write(folder / (split + ".json"), result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("stage", choices=("selection", "confirmation"))
    parser.add_argument("fixture", type=Path)
    parser.add_argument("records", type=Path)
    parser.add_argument("grader", type=Path)
    parser.add_argument("pin")
    parser.add_argument("--selection-pin", help="operator digest required for confirmation")
    args = parser.parse_args()
    result = evaluate(args.folder, args.pin, args.grader, args.stage, args.fixture,
                      gate.read(args.records), args.selection_pin)
    print(json.dumps(dict(decision=result["decision"], curve=result["curve"],
                          selected=result["selected"], digest=gate.digest(result)), ensure_ascii=False))
