"""Compare blind labels. The adjudicated reference must be collected independently."""

import argparse, csv, json


def score(rows):
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("empty or repeated item")
    labels = {"pass", "fail", "abstain"}
    if any(
        not r["id"] or any(r[k] not in labels for k in ("a", "b", "reference", "judge"))
        for r in rows
    ):
        raise ValueError("missing or invalid labels")

    def rate(a, b):
        return dict(count=a, total=b, rate=a / b if b else None)

    neg = [r for r in rows if r["reference"] == "fail"]
    pos = [r for r in rows if r["reference"] == "pass"]
    return dict(
        n=len(rows),
        reviewer_disagreement=[r["id"] for r in rows if r["a"] != r["b"]],
        false_accept=rate(sum(r["judge"] == "pass" for r in neg), len(neg)),
        false_reject=rate(sum(r["judge"] == "fail" for r in pos), len(pos)),
        abstain=rate(sum(r["judge"] == "abstain" for r in rows), len(rows)),
        unresolved=[r["id"] for r in rows if r["reference"] == "abstain"],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    with open(p.parse_args().csv, encoding="utf-8-sig") as f:
        print(json.dumps(score(list(csv.DictReader(f))), indent=2))
