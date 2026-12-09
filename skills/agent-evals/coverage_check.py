"""Check exact case identity before interpreting descriptive CSV summaries."""
import csv
from pathlib import Path


def coverage(stream, manifest):
    if manifest is None:
        return "unchecked_descriptive_only"
    expected = Path(manifest).read_text(encoding="utf-8-sig").splitlines()
    if (not expected or any(not x or x.strip() != x for x in expected)
            or len(set(expected)) != len(expected)):
        raise ValueError("Invalid case list")
    reader = csv.reader(stream, strict=True)
    next(reader, None)
    actual = [row[0].strip() for row in reader if row]
    stream.seek(0)
    if sorted(actual) != sorted(expected):
        raise ValueError("Missing, duplicate or unexpected case")
    return "matched_case_ids_only"
