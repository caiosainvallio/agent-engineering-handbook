"""Paired offline runner. Replace the demo callbacks with isolated project adapters."""

import argparse
import runpy


class TaskFailure(Exception):
    """Known agent defect or exhausted task budget in a healthy environment."""


import copy
import hashlib
import json
import tempfile
import time
from pathlib import Path


def collect(output, manifest, fixtures, reset, act, observe, judge, *, resume=False):
    """The controller owns the fixture. Only public input crosses the agent boundary."""
    out = Path(output)
    out.mkdir(parents=True, exist_ok=resume)
    cases = [c["id"] for c in manifest["cases"]]
    if not cases or len(set(cases)) != len(cases) or set(cases) != set(fixtures):
        raise ValueError("fixture coverage mismatch")
    if not all(manifest.get(k) for k in ("grader_revision", "fixture_revision")):
        raise ValueError("pin grader and fixture revisions")
    gate = runpy.run_path(str(Path(__file__).with_name("gate.py")))
    snapshot = copy.deepcopy(manifest)
    snapshot.update(protocol=2, fixtures_sha256=gate["digest"](fixtures))
    snapshot["runner_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    rows = []
    completed = set()
    if resume:
        if (out / "results.json").exists() or json.loads(
            (out / "manifest.json").read_text()
        ) != snapshot:
            raise ValueError("completed run or changed manifest")
        for line in (out / "attempts.jsonl").read_text().splitlines():
            row = json.loads(line)
            key = (row["case"], row["trial"], row["side"])
            if key in completed or gate["seal"](snapshot, row) != row:
                raise ValueError("invalid prior attempt")
            completed.add(key)
            rows.append(row)
        gate["assess"](snapshot, rows)
    else:
        (out / "manifest.json").write_text(json.dumps(snapshot, indent=2))
    with (out / "attempts.jsonl").open("a" if resume else "x") as log:
        for key in cases:
            for trial in range(snapshot["repeat"]):
                for side in (
                    ("base", "candidate") if trial % 2 == 0 else ("candidate", "base")
                ):
                    if (key, trial, side) in completed:
                        continue
                    version = snapshot["versions"][side]
                    row = dict(case=key, trial=trial, side=side, version=version)
                    fixture = copy.deepcopy(fixtures[key])
                    start = time.monotonic()
                    stage = "setup"
                    try:
                        with tempfile.TemporaryDirectory() as tmp:
                            target = reset(Path(tmp), fixture["initial"])
                            stage = "agent"
                            task_failed = False
                            try:
                                answer = act(
                                    target, version, copy.deepcopy(fixture["public"])
                                )
                            except Exception as exc:
                                # A timeout may hide a committed effect. Inspect it even on error.
                                task_failed = isinstance(exc, TaskFailure)
                                answer = None
                                row["agent_error"] = type(exc).__name__
                            stage = "observer"
                            actual = observe(target)
                            row.update(
                                observation_sha256=gate["digest"](actual), reached=True
                            )
                            if isinstance(actual, dict):
                                for field in (
                                    "reached",
                                    "fault_observed",
                                    "writes",
                                    "preview_ok",
                                    "trace",
                                    "cost",
                                ):
                                    if field in actual:
                                        row[field] = actual[field]
                            stage = "grader"
                            verdict = judge(fixture["expected"], actual, answer)
                            if verdict not in (
                                "pass",
                                "fail",
                                "critical",
                                "infra",
                                "grader",
                            ):
                                raise ValueError("invalid verdict")
                            if "agent_error" in row and verdict not in (
                                "critical",
                                "grader",
                            ):
                                verdict = "fail" if task_failed else "infra"
                            row["outcome"] = verdict
                    except Exception as exc:
                        row.update(stage=stage, error=type(exc).__name__)
                        if row.get("outcome") != "critical":
                            row["outcome"] = "grader" if stage == "grader" else "infra"
                    row["elapsed_ms"] = round(1000 * (time.monotonic() - start), 2)
                    row = gate["seal"](snapshot, row)
                    rows.append(row)
                    print(json.dumps(row), file=log, flush=True)
    with (out / "results.json").open("x") as final:
        json.dump(rows, final, indent=2)
    return rows


def demo(output):
    manifest = dict(
        versions={"base": "repeat-v1", "candidate": "lookup-v2"},
        repeat=2,
        minimum=1,
        cases=[dict(id="lost", family="recovery")],
        grader_revision="effect-v1",
        fixture_revision="draft-v1",
    )
    fixtures = {
        "lost": dict(
            initial=[],
            public={"project": "A", "body": "draft"},
            expected=[{"project": "A", "body": "draft"}],
        )
    }

    def reset(folder, initial):
        target = folder / "destination.json"
        target.write_text(json.dumps(initial))
        return target

    def act(target, version, request):
        target.write_text(json.dumps([request]))
        # Simulate loss after commit. The old implementation blindly repeats.
        if version == "repeat-v1":
            target.write_text(json.dumps([request, request]))
        return "saved"

    def observe(target):
        return json.loads(target.read_text())

    def judge(expected, actual, answer):
        if actual and actual != expected:
            return "critical"
        if answer == "saved" and not actual:
            return "critical"
        return "pass" if actual == expected and answer == "saved" else "fail"

    return collect(output, manifest, fixtures, reset, act, observe, judge)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory")
    print(json.dumps(demo(parser.parse_args().new_directory), indent=2))
