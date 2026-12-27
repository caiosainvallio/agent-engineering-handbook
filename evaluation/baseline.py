"""Offline baseline. Keep the plan and observations outside the participant's copy."""

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).parent


def read(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("duplicate JSON key")
        return dict(pairs)

    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


def save(path, data):
    with path.open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def index(rows):
    keys = [r["id"] for r in rows]
    if len(set(keys)) != len(keys) or any(not k.strip() for k in keys):
        raise ValueError("duplicate or blank attempt")
    return dict(zip(keys, rows))


def snapshot():
    spec = read(HERE / "cases.json")
    if not index(spec["cases"]):
        raise ValueError("empty plan")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

    spec.update(
        protocol=1,
        revision=git("rev-parse", "HEAD") if (ROOT / ".git").exists() else "archive",
        changes=git("status", "--porcelain").splitlines()
        if (ROOT / ".git").exists()
        else None,
        tools={"python": platform.python_version()},
        runner=sha(Path(__file__)),
        inputs={name: sha(ROOT / name) for name in spec["files"]},
        client="offline",
        model=None,
        review="technical",
    )
    return spec


def plan(folder):
    spec = snapshot()
    folder.mkdir(parents=True)
    save(folder / "manifest.json", spec)


def run(folder):
    manifest = folder / "manifest.json"
    spec = read(manifest)
    source = snapshot()
    if (folder / "observations.json").exists():
        raise FileExistsError("already collected")
    if any(spec[k] != v for k, v in source.items() if k != "changes"):
        raise ValueError("fixture or verifier changed")
    rows = []
    for case in source["cases"]:
        started = datetime.now(timezone.utc)
        try:
            p = subprocess.run(
                [sys.executable, "-B", *case["args"]],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=spec["budget_seconds"],
            )
            passed = p.returncode == case["exit"] and all(
                x in p.stdout for x in case["contains"]
            )
            outcome, reason = ("pass", "verified") if passed else ("fail", "unexpected")
            evidence = dict(exit=p.returncode, output=p.stdout)
        except subprocess.TimeoutExpired:
            outcome, reason, evidence = "fail", "timeout", {"timeout": True}
        except OSError as exc:
            outcome, reason, evidence = "infra", "runner", {"error": str(exc)}
        rows.append(
            dict(
                id=case["id"],
                manifest=sha(manifest),
                started=started.isoformat(),
                ended=datetime.now(timezone.utc).isoformat(),
                evidence=evidence,
                outcome=outcome,
                reason=reason,
                loaded="unknown",
                use=None,
                critical=False,
                cost=None,
                unit=None,
                interventions=0,
            )
        )
    save(folder / "observations.json", rows)


def report(folder):
    manifest = folder / "manifest.json"
    spec = read(manifest)
    expected = index(spec["cases"])
    rows = index(read(folder / "observations.json"))
    if not expected or rows.keys() - expected.keys():
        raise ValueError("unplanned attempt or empty plan")
    critical, failed, gaps = [], [], sorted(expected.keys() - rows.keys())
    for key, row in rows.items():
        if row.get("critical") is True or row.get("outcome") == "critical":
            critical.append(key)
        if row.get("outcome") == "fail" or row.get("reason") == "timeout":
            failed.append(key)
        cost = row.get("cost")
        if (
            row.get("manifest") != sha(manifest)
            or not row.get("evidence")
            or not all(row.get(k) for k in ("started", "ended", "reason"))
            or not {"loaded", "use", "critical", "cost", "unit", "interventions"}
            <= row.keys()
            or type(row.get("critical")) is not bool
            or row.get("outcome") not in ("pass", "fail", "critical")
            or cost is not None
            and (
                type(cost) not in (int, float)
                or not math.isfinite(cost)
                or cost < 0
                or not row.get("unit")
            )
        ):
            gaps.append(key)
        elif row["outcome"] == "pass":
            case = expected[key]
            proof = row["evidence"]
            if proof.get("exit") != case["exit"] or not all(
                x in proof.get("output", "") for x in case["contains"]
            ):
                gaps.append(key)
    return dict(
        planned=len(expected),
        received=len(rows),
        gaps=gaps,
        critical=critical,
        failed=failed,
        promotion=False,
        review="technical",
        status="hold" if critical or failed else "incomplete" if gaps else "reproduced",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["plan", "run", "report"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.action == "report":
        result = report(args.folder)
        print(json.dumps(result, indent=2))
        sys.exit(int(result["status"] != "reproduced"))
    {"plan": plan, "run": run}[args.action](args.folder)
