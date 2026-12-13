"""Compare blind labels. The adjudicated reference must be collected independently."""

import argparse, csv, json
from collections import Counter


def score(rows, *, reviewers_only=False):
    if not rows or len({r.get("id") for r in rows}) != len(rows):
        raise ValueError("empty or repeated item")
    labels = {"pass", "fail", "abstain"}
    fields = ("a", "b") if reviewers_only else ("a", "b", "reference", "judge")
    if any(
        not (r.get("id") or "").strip() or any(r.get(k) not in labels for k in fields)
        for r in rows
    ):
        raise ValueError("missing or invalid labels")

    def rate(a, b):
        return dict(count=a, total=b, rate=a / b if b else None)

    # Count abstention as an explicit third label. Use the original blind votes.
    n = len(rows)
    a, b = (Counter(r[key] for r in rows) for key in ("a", "b"))
    matches = sum(r["a"] == r["b"] for r in rows)
    expected_pairs = sum(a[label] * b[label] for label in labels)
    denominator = n * n - expected_pairs
    report = dict(
        n=n,
        reviewer_agreement=rate(matches, n),
        reviewer_expected_agreement=expected_pairs / (n * n),
        reviewer_kappa=(matches * n - expected_pairs) / denominator if denominator else None,
        reviewer_disagreement=[r["id"] for r in rows if r["a"] != r["b"]],
    )
    if reviewers_only:
        return report

    neg = [r for r in rows if r["reference"] == "fail"]
    pos = [r for r in rows if r["reference"] == "pass"]
    return dict(
        **report,
        false_accept=rate(sum(r["judge"] == "pass" for r in neg), len(neg)),
        false_reject=rate(sum(r["judge"] == "fail" for r in pos), len(pos)),
        true_accept=rate(sum(r["judge"] == "pass" for r in pos), len(pos)),
        true_reject=rate(sum(r["judge"] == "fail" for r in neg), len(neg)),
        abstain=rate(sum(r["judge"] == "abstain" for r in rows), len(rows)),
        unresolved=[r["id"] for r in rows if r["reference"] == "abstain"],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--reviewers-only", action="store_true", help="Only require id,a,b")
    args = p.parse_args()
    with open(args.csv, encoding="utf-8-sig", newline="") as f:
        print(json.dumps(score(list(csv.DictReader(f)), reviewers_only=args.reviewers_only), indent=2))
