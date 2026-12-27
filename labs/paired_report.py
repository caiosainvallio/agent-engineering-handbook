"""Compare complete A1.1 series without executing model code or granting promotion."""

import argparse
from collections import Counter
import json
import shutil
from pathlib import Path
import field
import paired
import usage
from local_field import sha
from usage import require


def regrade_plan(source, destination):
    """Prepare a fresh offline series. Preserve the full frozen plan and every proposal."""
    plan = usage.load(source)
    cfg = plan["config"]
    expected = paired.config(cfg["weights"])
    require(
        {**cfg, "grader_revision": expected["grader_revision"]} == expected
        and cfg != expected,
        "only an offline grader change is allowed",
    )
    require("collected_sha256" not in plan, "use original collection")
    destination.mkdir(parents=True)
    for name in ("manifest.json", "calibration.json"):
        shutil.copyfile(source / name, destination / name)
    (destination / "proposals").mkdir()
    (destination / "observations").mkdir()
    for a in plan["attempts"]:
        code = a["code"]
        (destination / code).mkdir()
        for name in ("pedido.txt", "work.py", "titulo.txt"):
            shutil.copyfile(source / code / name, destination / code / name)
        item = Path("proposals") / (code + ".json")
        shutil.copyfile(source / item, destination / item)
    shutil.copyfile(source / "protocol.json", destination / "collected.json")
    usage.write(
        destination / "protocol.json",
        dict(plan, config=expected, collected_sha256=usage.gate.digest(plan)),
    )


def verify_guidance(docs, item, prompt):
    excerpts = item["opened"]
    parts = []
    for name in usage.SKILLS:
        if item["route"] not in (name, "both"):
            require(name not in excerpts, "unselected guide")
            continue
        guide = docs[name]
        parts.append(guide["body"])
        if name in excerpts:
            entry = excerpts[name]
            excerpt = guide["notes"].get(entry["file"])
            require(
                excerpt and usage.gate.digest(excerpt) == entry["sha256"],
                "changed excerpt",
            )
            parts.append(excerpt)
    require(
        set(excerpts) <= set(docs)
        and usage.gate.digest("\n".join(parts) + "\n" + prompt)
        == item["prompt_sha256"],
        "changed guidance",
    )


def series(folder, root=None):
    p, data = usage.collect(folder)
    cfg = p["config"]
    require(cfg == paired.config(cfg["weights"]), "incompatible lab")
    if "collected_sha256" in p:
        original = usage.gate.read(folder / "collected.json")
        require(
            p
            == dict(
                original,
                config=dict(original["config"], grader_revision=cfg["grader_revision"]),
                collected_sha256=usage.gate.digest(original),
            ),
            "changed collection",
        )
    docs = None
    if root is not None:
        require(usage.package_versions(root) == p["packages"], "wrong skill snapshot")
        docs = paired.pack(root)
    rows = p["attempts"]
    required = {
        f"{case}-{rep}-{cond}"
        for rep in range(2)
        for case in field.TASKS
        for cond in (
            ["absent", "available"]
            + ([] if case == "control" else ["explicit"])
            + (["architecture", "evals"] if case == "transfer" else [])
        )
    }
    require(set(data) == required and len(rows) == len(required), "missing attempts")
    cal = usage.gate.read(folder / "calibration.json")
    require(
        [(v["order"], v["expected"]) for v in cal]
        == [(rep, expected) for rep in (0, 1) for _, expected in paired.CALIBRATION]
        and all(v["actual"] in paired.ROUTES for v in cal),
        "invalid calibration",
    )
    summary = usage.describe(folder)
    summary["calibration_correct"] = sum(v["expected"] == v["actual"] for v in cal)
    summary["guidance_verified"] = docs is not None
    stats = Counter()
    for a in rows:
        key = a["id"]
        r = data[key]
        require(
            key == f'{a["case"]}-{a["repeat"]}-{a["condition"]}' and usage.usable(r),
            "invalid attempt",
        )
        path = folder / "proposals" / (a["code"] + ".json")
        require(sha(path) == r["artifact"], "changed response")
        item = usage.gate.read(path)
        require(
            all(
                item[k] == r[k]
                for k in ("code", "started", "ended", "tokens", "route", "opened")
            ),
            "record mismatch",
        )
        files = {
            n: (folder / a["code"] / n).read_text()
            for n in ("work.py", "pedido.txt", "titulo.txt")
        }
        prompt = paired.request(a["case"], files)
        require(
            usage.gate.digest(files) == a["input_sha256"]
            and usage.gate.digest(prompt) == item["request_sha256"],
            "changed request",
        )
        target = field.TASKS[a["case"]][0]
        cond = a["condition"]
        route = item["route"]
        if item["finish"] != "timeout" or route is not None:
            require(
                route in paired.ROUTES
                and (
                    cond == "available"
                    or route == {"absent": "none", "explicit": target}.get(cond, cond)
                ),
                "route mismatch",
            )
            if docs is not None:
                verify_guidance(docs, item, prompt)
            if route == "none":
                require(
                    not item["opened"]
                    and item["prompt_sha256"] == usage.gate.digest("\n" + prompt),
                    "unexpected guidance",
                )
        obs = r["observation"]
        stats.update(
            passed=int(r["outcome"] == "pass"),
            core=int(obs.get("core", False)),
            robust=int(obs.get("robust", False)),
            opened=len(item["opened"]),
            tokens=sum(t["total_tokens"] for t in item["tokens"]),
            selection_tokens=sum(t["total_tokens"] for t in item["tokens"][:-1]),
        )
    summary["metrics"] = dict(stats)
    return p, data, summary


def compare(base, candidate, base_skills=None, candidate_skills=None):
    p, x, left = series(base, base_skills)
    q, y, right = series(candidate, candidate_skills)
    require(
        p["config"] == q["config"] and p["packages"] != q["packages"],
        "not a matched experiment",
    )
    moves = {}
    for a, b in zip(p["attempts"], q["attempts"], strict=True):
        require(
            all(a[k] == b[k] for k in a if k not in ("code", "revision")),
            "unpaired inputs",
        )
        key = a["id"]
        before = x[key]["outcome"] == "pass"
        after = y[key]["outcome"] == "pass"
        status = (
            ("stable_pass" if before else "stable_failure")
            if before == after
            else ("gain" if after else "loss")
        )
        moves.setdefault(status, []).append(key)
    return dict(base=left, candidate=right, transitions=moves, promotion=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("base", type=Path)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("--base-skills", type=Path)
    cli.add_argument("--candidate-skills", type=Path)
    args = cli.parse_args()
    print(
        json.dumps(
            compare(args.base, args.candidate, args.base_skills, args.candidate_skills),
            indent=2,
            ensure_ascii=False,
        )
    )
