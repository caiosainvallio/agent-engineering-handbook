"""Describe paired agent outcomes. Exit status indicates input validity only."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation

HEADER = "case,slice,base,candidate,base_cost,candidate_cost".split(",")
OUTCOMES = {"pass", "fail", "critical"}


def read(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("Expected header " + ",".join(HEADER))
    seen = set()
    for row in reader:
        row = [field.strip() for field in row]
        if len(row) != len(HEADER) or not all(row):
            raise ValueError(f"Missing or extra data at line {reader.line_num}")
        case, group, base, candidate, *costs = row
        if case in seen or {base, candidate} - OUTCOMES:
            raise ValueError(f"Duplicate case or unknown outcome at line {reader.line_num}")
        seen.add(case)
        try:
            costs = [Decimal(c) for c in costs]
        except InvalidOperation as exc:
            raise ValueError(f"Invalid cost at line {reader.line_num}") from exc
        if any(not c.is_finite() or c < 0 for c in costs):
            raise ValueError("Costs must be finite and nonnegative")
        yield case, group, base, candidate, *costs
    if not seen:
        raise ValueError("No matched cases")


def summarize(rows):
    result = {"cases": len(rows),
              "wins": sum(r[2] != "pass" and r[3] == "pass" for r in rows),
              "losses": sum(r[2] == "pass" and r[3] != "pass" for r in rows)}
    for idx, name in enumerate(("base", "candidate"), 2):
        accepted = sum(r[idx] == "pass" for r in rows)
        cost = sum(r[idx + 2] for r in rows)
        result[name] = dict(accepted=accepted,
                            critical=[r[0] for r in rows if r[idx] == "critical"],
                            total_cost=str(cost),
                            cost_per_accepted=str(cost / accepted) if accepted else None)
    return result


def compare(stream):
    rows = list(read(stream))
    groups = {}
    for row in rows:
        groups.setdefault(row[1], []).append(row)
    return {"overall": summarize(rows),
            "slices": {key: summarize(group) for key, group in groups.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    from coverage_check import coverage
    parser.add_argument("--cases", help="Independent case list, one ID per line")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            checked = coverage(stream, args.cases)
            print(json.dumps(dict(coverage=checked, **compare(stream)), indent=2))
    except (OSError, ValueError, ArithmeticError, csv.Error) as exc:
        parser.error(str(exc))
