"""Summarize matched skill trials. No model calls or release decisions."""
import argparse
import csv
import json

HEADER = ["case", "eligible", "loaded", "absent", "available", "explicit"]
OUTCOMES = {"pass", "fail", "critical"}


def read(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("Expected " + ",".join(HEADER))
    seen = set()
    for fields in reader:
        if len(fields) != len(HEADER):
            raise ValueError(f"Wrong column count at line {reader.line_num}")
        row = dict(zip(HEADER, (s.strip() for s in fields)))
        key = row["case"]
        directed = OUTCOMES if row["eligible"] == "yes" else {"na"}
        if (not key or key in seen or row["eligible"] not in {"yes", "no"}
                or row["loaded"] not in {"yes", "no", "unknown"}
                or row["absent"] not in OUTCOMES or row["available"] not in OUTCOMES
                or row["explicit"] not in directed):
            raise ValueError(f"Invalid or duplicate trial at line {reader.line_num}")
        seen.add(key)
        yield row
    if not seen:
        raise ValueError("No matched attempts")


def outcomes(rows, condition):
    return dict(accepted=sum(r[condition] == "pass" for r in rows),
                attempted=len(rows),
                critical=[r["case"] for r in rows if r[condition] == "critical"])


def changes(rows, before, after):
    return dict(wins=[r["case"] for r in rows if r[before] != "pass" and r[after] == "pass"],
                losses=[r["case"] for r in rows if r[before] == "pass" and r[after] != "pass"])


def report(stream):
    trials = list(read(stream))
    result = {}
    for name, flag in (("eligible", "yes"), ("controls", "no")):
        rows = [r for r in trials if r["eligible"] == flag]
        unknown = sum(r["loaded"] == "unknown" for r in rows)
        observed = len(rows) - unknown
        loaded = sum(r["loaded"] == "yes" for r in rows)
        group = dict(discovery=dict(loaded=loaded, observed=observed, unknown=unknown,
                                    fraction=loaded / observed if observed else None),
                     absent=outcomes(rows, "absent"), available=outcomes(rows, "available"),
                     absent_to_available=changes(rows, "absent", "available"))
        if flag == "yes":
            group["explicit"] = outcomes(rows, "explicit")
            group["available_to_explicit"] = changes(rows, "available", "explicit")
        result[name] = group
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    from coverage_check import coverage
    parser.add_argument("--cases", help="Independent case list, one ID per line")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            checked = coverage(stream, args.cases)
            print(json.dumps(dict(coverage=checked, **report(stream)), indent=2))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
