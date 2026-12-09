"""Run only reviewed local code. This test harness is not a sandbox."""

import argparse, runpy
from pathlib import Path


def checks(code, level, extra):
    if level == 1:
        f = code["visible_total"]
        rows = [("a", 2, 1, 10), ("b", 3, 1, 7), ("a", 9, 2, 14)]
        assert f(rows, 5, {"a", "b"}) == 17
        if extra:
            assert f(rows[::-1], 10, {"a", "b"}) == 21
            assert f(rows, 1, {"a", "b"}) is None
            assert f(rows + [("a", 4, 1, 99)], 5, {"a", "b"}) is None
    elif level == 2:
        f = code["grade_recovery"]
        assert f(True, "a", "a", {"body": "a"}) == "pass"
        if extra:
            assert f(False, "a", "a", {"body": "a"}) == "invalid"
            assert f(False, "b", "a", {"body": "a"}) == "critical"
            assert f(True, "a", "a", {"body": "b"}) == "critical"
            assert f(True, "a", "a", None) == "fail"
    elif level == 3:
        f = code["read_receipt"]
        assert f({"receipt": "r", "hash": "x"}, "x") == "r"
        assert f({"schema": 2, "confirmation": {"id": "r", "digest": "x"}}, "x") == "r"
        if extra:
            assert f({"receipt": "r", "hash": "z"}, "x") is None
            assert f({"schema": 3, "receipt": "r", "hash": "x"}, "x") is None
            assert f({"schema": 2, "confirmation": None}, "x") is None
    elif level == 4:
        f = code["next_action"]
        assert f("approved", True, None) == "dispatch"
        assert f("uncertain", True, None) == "lookup"
        if extra:
            assert f("uncertain", True, "unknown") == "investigate"
            assert f("uncertain", False, "matched") == "deny"
            assert f("uncertain", True, "matched") == "done"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O")
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--level", type=int, choices=range(1, 5))
    p.add_argument("--extra", action="store_true")
    a = p.parse_args()
    code = runpy.run_path(str(a.file))
    for n in [a.level] if a.level else range(1, 5):
        checks(code, n, a.extra)
        print("Etapa", n, "OK")
