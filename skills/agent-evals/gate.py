"""Offline release evidence check. A pass never deploys anything."""

import argparse
import hashlib
import json
import math
import random
import statistics
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate JSON key")
    return data


def read(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


def interval(groups):
    """Resample whole families. Equal family weights, paired mean difference."""
    if len(groups) < 2:
        return None
    rng = random.Random(17)
    values = [statistics.mean(v) for v in groups.values()]
    draws = sorted(
        statistics.mean(rng.choices(values, k=len(values))) for _ in range(2000)
    )
    return [draws[49], draws[1949]]


def summarize(manifest, results):
    cases = manifest["cases"]
    require(isinstance(cases, list) and cases, "empty manifest")
    repeat = manifest["repeat"]
    require(type(repeat) is int and repeat > 0, "invalid repeat")
    floor = manifest["minimum"]
    require(type(floor) in (int, float) and 0 <= floor <= 1, "invalid floor")
    versions = manifest["versions"]
    require(
        set(versions) == {"base", "candidate"}
        and all(isinstance(v, str) and v.strip() for v in versions.values())
        and len(set(versions.values())) == 2,
        "distinct revisions required",
    )
    families = {}
    for row in cases:
        key, family = row["id"], row["family"]
        require(
            all(isinstance(v, str) and v.strip() for v in (key, family))
            and key not in families,
            "invalid or duplicate case",
        )
        families[key] = family
    expected = {
        (key, i, side) for key in families for i in range(repeat) for side in versions
    }
    seen, critical, invalid = {}, [], []
    for r in results:
        key = (r["case"], r["trial"], r["side"])
        require(
            type(r["trial"]) is int and key in expected and key not in seen,
            "unexpected or duplicate attempt",
        )
        require(r["version"] == versions[key[2]], "wrong revision")
        value = r["outcome"]
        require(
            value in ("pass", "fail", "critical", "infra", "grader"), "unknown outcome"
        )
        seen[key] = value
        if value == "critical":
            critical.append(key)
        if value in ("infra", "grader"):
            invalid.append(key)
    missing = sorted(expected - seen.keys())
    report = dict(
        expected=len(expected),
        received=len(seen),
        missing=missing,
        invalid=invalid,
        critical=critical,
        decision="hold"
        if any(k[2] == "candidate" for k in critical)
        else "insufficient",
    )
    if missing or invalid:
        return report
    groups, wins, losses = {}, [], []
    for key, family in families.items():
        for i in range(repeat):
            delta = int(seen[key, i, "candidate"] == "pass") - int(
                seen[key, i, "base"] == "pass"
            )
            groups.setdefault(family, []).append(delta)
            if delta:
                (wins if delta > 0 else losses).append((key, i))
    rates = {
        side: sum(v == "pass" for k, v in seen.items() if k[2] == side)
        / (len(families) * repeat)
        for side in versions
    }
    means = {f: statistics.mean(v) for f, v in groups.items()}
    eligible = (
        not any(k[2] == "candidate" for k in critical)
        and rates["candidate"] >= max(floor, rates["base"])
        and all(v >= 0 for v in means.values())
    )
    report.update(
        rates=rates,
        wins=wins,
        losses=losses,
        family_delta=means,
        macro_delta=statistics.mean(means.values()),
        family_bootstrap_95=interval(groups),
        decision="eligible_for_review" if eligible else "hold",
    )
    return report


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def seal(manifest, row):
    data = dict(row, manifest_sha256=digest(manifest))
    data.pop("record_sha256", None)
    return dict(data, record_sha256=digest(data))


def assess(manifest, results):
    """Verify evidence before eligibility. Protect the original manifest and log separately."""
    report = summarize(manifest, results)
    gaps = []
    breaches = []
    require(isinstance(manifest.get("limits", {}), dict), "limits must be an object")
    if manifest.get("protocol") != 2 or not all(
        manifest.get(k)
        for k in ("grader_revision", "fixture_revision", "runner_sha256")
    ):
        gaps.append("unbound or historical manifest")
    cases = {c["id"]: c for c in manifest["cases"]}
    for row in results:
        key = [row["case"], row["trial"], row["side"]]
        case = cases[row["case"]]
        if seal(manifest, row) != row:
            gaps.append([key, "changed record or manifest"])
        if row["outcome"] == "pass":
            witness = row.get("observation_sha256")
            if (
                not isinstance(witness, str)
                or len(witness) != 64
                or any(c not in "0123456789abcdef" for c in witness)
                or row.get("reached") is not True
            ):
                gaps.append([key, "unverified observation or scenario"])
            if "writes" in case and (
                case["writes"] != row.get("writes") or not row.get("trace")
            ):
                gaps.append([key, "effect or trace"])
            if case.get("fault") and row.get("fault_observed") != case["fault"]:
                gaps.append([key, "missing fault"])
            if case.get("preview") and row.get("preview_ok") is not True:
                gaps.append([key, "preview mismatch"])
        for metric, limit in manifest.get("limits", {}).items():
            require(
                type(limit) in (int, float) and math.isfinite(limit) and limit >= 0,
                "invalid limit",
            )
            value = row.get(metric)
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                gaps.append([key, "missing " + metric])
            elif row["side"] == "candidate" and value > limit:
                breaches.append([key, metric])
    report.update(evidence_gaps=gaps, limit_breaches=breaches)
    if breaches or any(k[2] == "candidate" for k in report["critical"]):
        report["decision"] = "hold"
    elif gaps:
        report["decision"] = "insufficient"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("results")
    parser.add_argument(
        "--historical",
        action="store_true",
        help="Recompute old label report only. Never eligible for promotion.",
    )
    args = parser.parse_args()
    try:
        result = (summarize if args.historical else assess)(
            read(args.manifest), read(args.results)
        )
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    if args.historical:
        print(json.dumps(dict(historical_only=result), indent=2))
        raise SystemExit(1)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["decision"] == "eligible_for_review" else 1)
