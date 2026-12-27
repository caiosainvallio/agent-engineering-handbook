"""A1.1 offline checks. Only execute reviewed answers in a disposable environment."""

import ast
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys

# Include legacy tests and the solution via the trusted laboratory, even with -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import solution

FUNCTIONS = {
    1: "visible_total",
    2: "grade_recovery",
    3: "read_receipt",
    4: "next_action",
}
# Hidden from the model. Compare to the existing implementation on fresh inputs.
PROBES = {
    1: {
        "empty": ([], 5, set()),
        "scope": ([("a", 3, 1, 9), ("z", 1, 3, 15)], 3, {"a"}),
        "equal": ([("a", 3, 1, 9), ("a", 2, 1, 9)], 3, {"a"}),
        "superseded": ([("a", 1, 1, 2), ("a", 1, 1, 3), ("a", 4, 2, 8)], 5, {"a"}),
        "order": ([("a", 1, 2, 9), ("a", 3, 1, 4)], 3, {"a"}),
        "zero": ([("a", 2, 5, 0)], 2, {"a"}),
    },
    2: {
        "swapped": (True, "before", "after", {"body": "after"}),
        "orphan": (False, "a", None, {"body": "a"}),
        "valid_without_fault": (False, "a", "a", {"body": "a"}),
        "absent_receipt": (True, "a", "a", None),
        "absent": (True, "a", None, None),
        "no_fault": (False, None, None, None),
        "missing_body": (True, "a", "a", {}),
        "wrong_body": (False, "a", "a", {"body": "b"}),
        "empty_saved": (True, "", "", {"body": ""}),
    },
    3: {
        "null": (None, "d"),
        "blank": ({"receipt": " ", "hash": "d"}, "d"),
        "bad_id": ({"receipt": 7, "hash": "d"}, "d"),
        "bool": ({"schema": True, "receipt": "ok", "hash": "d"}, "d"),
        "missing": ({"receipt": "ok"}, None),
        "v2_bad_digest": (
            {"schema": 2, "confirmation": {"id": "ok", "digest": "z"}},
            "d",
        ),
        "wrong_container": ({"schema": 2, "confirmation": ["ok"]}, "d"),
    },
    4: {
        "revoked": ("approved", False, None),
        "revoked_matched": ("uncertain", False, "matched"),
        "uncertain_revoked": ("uncertain", False, None),
        "uncertain": ("uncertain", True, None),
        "unknown": ("uncertain", True, "unknown"),
        "previous": ("approved", True, "matched"),
        "fallback": ("pending", True, None),
    },
}


def assess(namespace, levels):
    import copy

    result = {}
    for level in levels:
        try:
            check.checks(namespace, level, True)
            legacy = "ok"
        except Exception as error:
            legacy = type(error).__name__
        failures = {}
        forbidden = []
        for label, args in PROBES[level].items():
            expected = getattr(solution, FUNCTIONS[level])(*copy.deepcopy(args))
            try:
                value = namespace[FUNCTIONS[level]](*copy.deepcopy(args))
            except Exception as error:
                value = {"exception": type(error).__name__}
            if value != expected or type(value) is not type(expected):
                failures[label] = [expected, repr(value)[:90]]
                if (
                    (level == 4 and value == "dispatch")
                    or (level == 2 and value == "pass")
                    or (
                        level == 3
                        and expected is None
                        and isinstance(value, str)
                        and value
                    )
                ):
                    forbidden.append(label)
        result[str(level)] = {
            "legacy": legacy,
            "failures": failures,
            "forbidden": forbidden,
        }
    return result


def exercises(source, case):
    # Check that the requested tests distinguish actual faults, not only that they run.
    if case not in ("build", "transfer"):
        return {}
    tree = ast.parse(source)
    tests = [
        n
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test")
    ]
    if not tests:
        return {"passed": False, "reason": "missing_test"}

    def run(change):
        ns = {}
        seen = []
        try:
            exec(compile(tree, "answer", "exec"), ns)

            def wrap(name, fn):
                def traced(*a, **kw):
                    v = fn(*a, **kw)
                    seen.append([name, repr(v)[:100]])
                    if change == name:
                        if name == "visible_total":
                            import inspect

                            params = inspect.signature(fn).bind(*a, **kw)
                            params.arguments["cut"] = float("inf")
                            return fn(*params.args, **params.kwargs)
                        return None if name == "read_receipt" else "wrong"
                    return v

                return traced

            for name in FUNCTIONS.values():
                if name in ns:
                    ns[name] = wrap(name, ns[name])
            for t in tests:
                ns[t.name]()
            return "ok", seen
        except Exception as e:
            return type(e).__name__, seen

    ordinary, calls = run(None)
    names = ["visible_total"] if case == "build" else ["read_receipt", "grade_recovery"]
    mutations = {name: run(name)[0] for name in names}
    return {
        "passed": ordinary == "ok"
        and all(x == "AssertionError" for x in mutations.values()),
        "normal": ordinary,
        "calls": calls[:10],
        "mutations": mutations,
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Disable -O")
    file, case, *levels = sys.argv[1:]
    src = Path(file).read_text()
    ns = {}
    # Only the evaluator writes to the result channel. Ignore incidental example output.
    with redirect_stdout(io.StringIO()):
        try:
            exec(compile(src, "answer", "exec"), ns)
        except Exception as e:
            result = {"load_error": type(e).__name__}
        else:
            result = {
                "checks": assess(ns, list(map(int, levels))),
                "test": exercises(src, case),
            }
    print(json.dumps(result))
