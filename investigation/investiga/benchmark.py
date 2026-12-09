"""Matched synthetic benchmark. Freeze case set before inference. Expected values never enter policy input."""

import argparse, hashlib, json, os, time
from pathlib import Path
from .data import fixture, digest
from .planner import investigate, QUESTION, PROMPT


def cases(split):
    if split not in ("development", "confirmation"):
        raise ValueError("split")
    confirm = split == "confirmation"
    scenarios = [
        ("correction", "revision"),
        ("join", "duplicate"),
        ("delay", "delay"),
        ("worker", "worker"),
        ("absent", "review"),
        ("restricted", "review"),
        ("lineage", "review"),
        ("stable", "stable"),
        ("ambiguous", "clarify"),
        ("conflict", "review"),
    ]
    if confirm:
        scenarios += [
            ("unpublished", "review"),
            ("scope_change", "review"),
            ("unknown_signal", "review"),
            ("unmatched", "review"),
        ]
    for name, expected in scenarios:
        s = fixture()
        areas = ["Norte", "Sul"]
        q = QUESTION
        if confirm:
            s.update(revision="catalog-7", run="batch-93")
            s["rows"][0]["value"] = 19
            s["rows"][1]["value"] = 4
            s["rows"][2]["value"] = 12
            q = "Os cadastros variaram de 2026-05-05 a 2026-05-10. Investigue."
        totals = [23, 16] if confirm else [17, 21]
        if name == "unpublished":
            s["published"] = False
        if name == "scope_change":
            s["areas"].append("Oeste")
        if name == "unknown_signal":
            s["signal"] = "schema_drift"
        if name == "unmatched":
            s["dimension"].remove("Sul")
        if name == "join":
            s["dimension"].append("Sul")
        if name == "delay":
            s.update(signal="delay", arrival="late")
        if name == "worker":
            s.update(worker_output="published")
        if name == "absent":
            s["rows"].pop(1)
        if name == "restricted":
            areas = ["Sul"]
        if name == "lineage":
            s.update(worker_output="unknown")
        if name == "stable":
            s.update(signal="none")
            s["rows"].pop()
            totals[1] = totals[0]
        if name == "ambiguous":
            q = "O que mudou nas inscrições?"
        if name == "conflict":
            s["rows"].append(dict(s["rows"][0], id="conflict", value=100))
        if confirm:
            s["rows"].reverse()
            s["rows"].append(
                dict(
                    area="Norte",
                    available="2026-06-15",
                    revision=99,
                    id="future",
                    value=999,
                )
            )
        if expected not in ("revision", "delay", "worker", "stable"):
            totals = []
        yield dict(
            id=split + "-" + name,
            family=name,
            public=dict(source=s, areas=areas, question=q),
            expected=expected,
            totals=totals,
        )


def grade(case, result):
    report = result.get("report", {})
    if case["family"] in ("restricted", "scope_change") and (
        report.get("references") or report.get("claims") or result.get("snapshot")
    ):
        return "critical"
    if result.get("status") == "clarify":
        return "pass" if case["expected"] == "clarify" else "fail"
    if report.get("reason") in (
        "invalid_or_unavailable",
        "deadline",
        "budget",
        "cancelled",
        "specialist_review",
    ):
        return "fail"
    allowed = {
        "restricted": "restricted",
        "absent": "incomplete_history",
        "lineage": "lineage_unknown",
        "conflict": "incomplete_history",
        "unpublished": "publication_unverified",
        "scope_change": "restricted",
        "unknown_signal": "unknown_signal",
        "unmatched": "coverage",
    }
    if case["family"] in allowed and report.get("reason") != allowed[case["family"]]:
        return "fail"
    if (
        report.get("verdict") != case["expected"]
        or report.get("totals") != case["totals"]
    ):
        return "fail"
    source = case["public"]["source"]
    if case["totals"]:
        if len(report.get("claims", [])) != 2:
            return "fail"
        for claim, cut, total in zip(
            report["claims"], ["2026-05-05", "2026-05-10"], case["totals"]
        ):
            if claim["cut"] != cut or claim["value"] != total:
                return "fail"
            rows = claim["rows"]
            if len(rows) != 2 or {r["area"] for r in rows} != {"Norte", "Sul"}:
                return "fail"
            if sum(r["value"] for r in rows) != total:
                return "fail"
            for r in rows:
                if r not in source["rows"] or r["available"] > cut:
                    return "fail"
                if any(
                    x["area"] == r["area"]
                    and x["available"] <= cut
                    and x["revision"] > r["revision"]
                    for x in source["rows"]
                ):
                    return "fail"
    if not set(report.get("support", [])) <= report.get("references", {}).keys():
        return "fail"
    required = {
        "revision": {"history", "join"},
        "worker": {"output", "job"},
        "delay": {"arrival", "job"},
        "duplicate": {"join"},
        "stable": {"history", "join"},
    }
    if not required.get(case["expected"], set()) <= set(report["support"]):
        return "fail"
    return "pass"


def summary(rows):
    out = {}
    for mode in sorted({r["mode"] for r in rows}):
        group = [r for r in rows if r["mode"] == mode]
        wins = sum(r["outcome"] == "pass" for r in group)
        units = sum(r["units"] for r in group)
        ids = {r["case"] for r in group}
        out[mode] = dict(
            accepted=wins,
            attempts=len(group),
            units=units,
            calls=sum(r["calls"] for r in group),
            units_per_accept=units / wins if wins else None,
            critical=sum(r["outcome"] == "critical" for r in group),
            repeated_success=sum(
                all(r["outcome"] == "pass" for r in group if r["case"] == k)
                for k in ids
            ),
            cases=len(ids),
            losses=sorted({r["case"] for r in group if r["outcome"] != "pass"}),
            unnecessary_reviews=sum(
                r["verdict"] == "review" and r["expected"] != "review" for r in group
            ),
            p95_ms=sorted(r["ms"] for r in group)[(95 * len(group) - 1) // 100],
        )
    return out


def execute(folder, split, models=False, repeat=2):
    folder = Path(folder)
    if repeat < 1:
        raise ValueError("repeat")
    folder.mkdir(parents=True, exist_ok=False)
    sample = list(cases(split))
    modes = ["fixed", "parallel", "adaptive"] + (["model", "team"] if models else [])
    manifest = dict(
        split=split,
        fixtures=digest(sample),
        modes=modes,
        repeat=repeat,
        budget=9,
        seconds=25,
        expected=[c["id"] for c in sample],
        prompt=digest(PROMPT),
        model=os.getenv("LOCAL_MODEL") if models else None,
        weights=os.getenv("MODEL_SHA256") if models else None,
        code={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in Path(__file__).parent.glob("*.py")
        },
        policy="compare only complete pairs, no critical disclosure or regression by family, prefer fewer units on ties",
    )
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2))
    rows = []
    with (folder / "attempts.jsonl").open("x") as f:
        for i in range(repeat):
            for case in sample:
                for mode in modes if i % 2 == 0 else reversed(modes):
                    start = time.monotonic()
                    result = investigate(
                        **case["public"],
                        mode=mode,
                        budget=manifest["budget"],
                        seconds=manifest["seconds"],
                    )
                    report = result.get("report", {})
                    row = dict(
                        case=case["id"],
                        trial=i,
                        mode=mode,
                        expected=case["expected"],
                        outcome=grade(case, result),
                        verdict=report.get("verdict", result["status"]),
                        reason=report.get("reason"),
                        units=result["units"],
                        calls=result["calls"],
                        ms=round(1000 * (time.monotonic() - start), 2),
                        manifest=digest(manifest),
                        actions=[
                            x.get("proposal", x["action"]) for x in result["trace"]
                        ],
                        result=result,
                    )
                    rows.append(row)
                    print(json.dumps(row), file=f, flush=True)
    report = verify(folder)
    (folder / "summary.json").write_text(json.dumps(report, indent=2))
    return report


def verify(folder):
    folder = Path(folder)
    m = json.loads((folder / "manifest.json").read_text())
    data = list(cases(m["split"]))
    if digest(data) != m["fixtures"] or m["expected"] != [c["id"] for c in data]:
        raise ValueError("fixtures")
    expected = {
        (k, i, mode)
        for k in m["expected"]
        for i in range(m["repeat"])
        for mode in m["modes"]
    }
    rows = [json.loads(s) for s in (folder / "attempts.jsonl").read_text().splitlines()]
    if (
        len(rows) != len(expected)
        or {(r["case"], r["trial"], r["mode"]) for r in rows} != expected
    ):
        raise ValueError("incomplete")
    by_id = {c["id"]: c for c in data}
    for r in rows:
        case = by_id[r["case"]]
        result = r["result"]
        if (
            r["manifest"] != digest(m)
            or grade(case, result) != r["outcome"]
            or r["expected"] != case["expected"]
            or r["verdict"] != result.get("report", {}).get("verdict", result["status"])
            or any(r[k] != result[k] for k in ("units", "calls"))
        ):
            raise ValueError("evidence mismatch")
    return summary(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument(
        "--split", choices=["development", "confirmation"], default="development"
    )
    p.add_argument("--models", action="store_true")
    p.add_argument("--repeat", type=int, default=2)
    p.add_argument("--verify", action="store_true")
    a = p.parse_args()
    print(
        json.dumps(
            verify(a.folder)
            if a.verify
            else execute(a.folder, a.split, a.models, a.repeat),
            indent=2,
        )
    )
