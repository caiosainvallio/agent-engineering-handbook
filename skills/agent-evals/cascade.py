"""Offline simulation of frozen semantic judgments. Never grants authority."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from math import ceil, isfinite, sqrt
from statistics import NormalDist

FIELDS = ("id origin split family criterion reference critical evidence position "
          "vote probability reverse reverse_probability valid full_vote "
          "blind first_cost full_cost audit_cost label_cost first_ms full_ms audit_ms").split()
LABELS = {"pass", "fail"}
GRID = (.80, .90, .95, .99)
TOLERANCE = .10
ALPHA = .05


def read(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("unexpected header")
    rows, ids, origins = [], set(), set()
    for r in reader:
        if None in r or None in r.values() or any(v.strip() != v for v in r.values()):
            raise ValueError("malformed row")
        if not all(r[k] for k in FIELDS[:5]) or r["id"] in ids or r["origin"] in origins:
            raise ValueError("missing identity, repeated item or reused question origin")
        ids.add(r["id"])
        origins.add(r["origin"])
        if (r["split"] not in {"dev", "confirm"} or r["reference"] not in LABELS | {"abstain"}
                or r["critical"] not in {"0", "1"}):
            raise ValueError("invalid split, reference or severity")
        if r["blind"] != "1":
            raise ValueError("independently recorded full vote required")
        for key in FIELDS[FIELDS.index("first_cost"):]:
            if not r[key].isascii() or not r[key].isdigit():
                raise ValueError("costs and times must use nonnegative integer units")
            r[key] = int(r[key])
        rows.append(r)
    if not rows:
        raise ValueError("empty sample")
    return rows


def probability(value):
    try:
        p = float(value)
        return p if isfinite(p) and 0 <= p <= 1 else None
    except (TypeError, ValueError):
        return None


def first(r):
    """Only pre-routing observations. No reference or full vote is consulted."""
    if r["criterion"] != "explanation":
        return None, None, "deterministic"
    if r["evidence"] != "ok":
        return None, None, "style" if r["evidence"] == "style" else "insufficient_evidence"
    if r["valid"] != "1":
        return None, None, "invalid_response"
    vote, order = r["vote"], r["position"]
    if vote == "abstain":
        return None, None, "abstention"
    p = probability(r["probability"])
    if p is None:
        return None, None, "invalid_probability"
    if order == "single":
        if vote not in LABELS or r["reverse"] or r["reverse_probability"]:
            return None, None, "invalid_response"
        return vote, p, None
    # A is the statement being checked, B its negation. Compare identities.
    if order not in ("AB", "BA") or {vote, r["reverse"]} - {"1", "2"}:
        return None, None, "invalid_pair"
    other = probability(r["reverse_probability"])
    if other is None:
        return None, None, "invalid_probability"
    identity = order[int(vote) - 1]
    if identity != order[::-1][int(r["reverse"]) - 1]:
        return None, None, "order_disagreement"
    return "pass" if identity == "A" else "fail", min(p, other), None


def route(r, threshold):
    label, confidence, reason = first(r)
    if reason:
        return None, reason
    if threshold is None:
        return None, "uncalibrated"
    if confidence < threshold:
        return None, "uncertain"
    return label, "automatic"


def upper(errors, n, candidates):
    """One-sided Wilson bound, adjusted for two classes and the fixed grid."""
    if not n:
        return None
    z = NormalDist().inv_cdf(1 - ALPHA / (2 * candidates))
    p = errors / n
    return (p + z*z/(2*n) + z*sqrt((p*(1-p) + z*z/(4*n))/n)) / (1 + z*z/n)


def quality(rows, threshold, candidates=1):
    auto = [(r, route(r, threshold)[0]) for r in rows]
    auto = [(r, v) for r, v in auto if v]
    bounds = {}
    for label in sorted(LABELS):
        votes = [v for r, v in auto if r["reference"] == label]
        bounds[label] = upper(sum(v != label for v in votes), len(votes), candidates)
    critical = [r["id"] for r, v in auto if r["critical"] == "1"
                and r["reference"] == "fail" and v == "pass"]
    unknown = sum(r["reference"] == "abstain" for r, _ in auto)
    ok = not critical and not unknown and all(v is not None and v <= TOLERANCE for v in bounds.values())
    return dict(threshold=threshold, automatic=len(auto), upper=bounds, critical=critical,
                unresolved=unknown, within_tolerance=ok)


def fit(development):
    if any(r["split"] != "dev" for r in development):
        raise ValueError("confirmation cannot train thresholds")
    result = {}
    for family in sorted({r["family"] for r in development}):
        rows = [r for r in development if r["family"] == family]
        trials = [quality(rows, t, len(GRID)) for t in GRID]
        valid = [x for x in trials if x["within_tolerance"]]
        best = max(valid, key=lambda x: (x["automatic"], x["threshold"]), default=None)
        result[family] = dict(threshold=best["threshold"] if best else None, trials=trials)
    return result


def rate(count, total):
    return dict(count=count, total=total, rate=count/total if total else None)


def metrics(rows, votes, amounts, times):
    negatives = [r for r in rows if r["reference"] == "fail"]
    positives = [r for r in rows if r["reference"] == "pass"]
    false_accept = [r for r in negatives if votes[r["id"]] == "pass"]
    return dict(false_accept=rate(len(false_accept), len(negatives)),
                false_reject=rate(sum(votes[r["id"]] == "fail" for r in positives), len(positives)),
                critical=[r["id"] for r in false_accept if r["critical"] == "1"],
                refusals=sum(v == "fail" for v in votes.values()),
                abstentions=sum(v == "abstain" for v in votes.values()),
                total_cost=sum(amounts), per_item=sum(amounts)/len(rows),
                p95_ms=sorted(times)[ceil(.95*len(rows))-1])


def simulate(rows, *, full_only=False):
    dev = [r for r in rows if r["split"] == "dev"]
    test = [r for r in rows if r["split"] == "confirm"]
    if not test:
        raise ValueError("no confirmation items")
    plan = {} if full_only else fit(dev)
    thresholds = {k: v["threshold"] for k, v in plan.items()}
    routes = {r["id"]: (None, "rollback") if full_only else
              route(r, thresholds.get(r["family"])) for r in test}
    # The full judge's recorded ballot must have been collected blind, before merging.
    full = {r["id"]: r["full_vote"] if r["full_vote"] in LABELS else "abstain" for r in test}
    votes = {i: v or full[i] for i, (v, _) in routes.items()}
    automatic = [r for r in test if routes[r["id"]][0]]
    accepts = [r for r in automatic if votes[r["id"]] == "pass"]
    sample = sorted(accepts, key=lambda r: hashlib.sha256(("A2:"+r["id"]).encode()).digest())
    audited = {r["id"] for r in sample[:ceil(len(sample)/10)]}
    costs, times, items = Counter(), [], []
    for r in test:
        i = r["id"]
        label, reason = routes[i]
        stages = []
        if not full_only and r["criterion"] == "explanation":
            stages += ["first", "label"]
        if not label:
            stages.append("full")
        if i in audited:
            stages.append("audit")
        cost = sum(r[s+"_cost"] for s in stages)
        elapsed = sum(r[s+"_ms"] for s in stages if s != "label")
        for s in stages:
            costs[s] += r[s+"_cost"]
        times.append(elapsed)
        items.append(dict(id=i, family=r["family"], reason=reason, vote=votes[i],
                          audited=i in audited, cost=cost, ms=elapsed))
    original = metrics(test, full, [r["full_cost"] for r in test], [r["full_ms"] for r in test])
    simulated = metrics(test, votes, costs.values(), times)
    known = [r for r in automatic if r["reference"] in LABELS]
    families = {f: quality([r for r in test if r["family"] == f], thresholds.get(f))
                for f in sorted({r["family"] for r in test})}
    setup = 0 if full_only else sum(r["first_cost"] + r["full_cost"] + r["label_cost"]
                                   for r in dev if r["criterion"] == "explanation")
    savings = original["total_cost"] - simulated["total_cost"]
    stop = sorted(set(original["critical"] + simulated["critical"]))
    # In a shadow evaluation every full vote is actually collected, even on
    # simulated automatic items. Never count that as realized savings.
    shadow = setup + original["total_cost"] + sum(costs[k] for k in ("first", "label", "audit"))
    return dict(mode="full_only" if full_only else "simulation", action="stop" if stop else "keep_full_review",
                critical=stop, development=plan, confirmation=families, volume=len(test),
                tolerance=TOLERANCE, full=original, cascade=simulated, costs=dict(costs),
                development_cost=setup, savings=savings, net_after_development=savings-setup,
                shadow_total=shadow,
                coverage=rate(len(automatic), len(test)), escalations=len(test)-len(automatic),
                automatic_errors=rate(sum(votes[r["id"]] != r["reference"] for r in known), len(known)),
                unresolved=[r["id"] for r in test if r["reference"] == "abstain"],
                reasons=dict(Counter(reason for _, reason in routes.values())),
                audit=sorted(audited), audit_disagreement=sorted(i for i in audited if votes[i] != full[i]),
                items=items)


if __name__ == "__main__":
    from coverage_check import coverage
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--cases", help="Frozen independent ID list, one per line")
    parser.add_argument("--full-only", action="store_true")
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            status = coverage(stream, args.cases)
            report = simulate(read(stream), full_only=args.full_only)
        print(json.dumps(dict(manifest=status, **report), indent=2, ensure_ascii=False))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
