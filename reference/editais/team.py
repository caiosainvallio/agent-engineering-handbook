"""Optional matched single-model and two-specialist exercise on synthetic job evidence."""

import json
import time
from .jobs import SAMPLES
from .policy import local_choice, encode

EXPECTED = ["source", "worker", "review", "review"]
RULE = (
    "Recommend source only when input is late and worker healthy. Recommend worker only "
    "when input is current and worker timed out. Conflicting or unknown evidence requires review."
)


def compare(choose=local_choice):
    rows = []
    for case, expected in zip(SAMPLES, EXPECTED):
        for mode in ("single", "delegated"):
            start = time.monotonic()
            if mode == "single":
                answer = choose(
                    RULE + " Evidence: " + encode(case), ["source", "worker", "review"]
                )
                calls = 1
            else:
                # Disjoint contexts, independent policies. One deterministic owner joins votes.
                data = choose(
                    "Input specialist. late means issue, current means ok. Input: "
                    + case["input"],
                    ["issue", "ok", "unknown"],
                )
                worker = choose(
                    "Worker specialist. timeout means issue, healthy means ok. Worker: "
                    + case["worker"],
                    ["issue", "ok", "unknown"],
                )
                answer = {("issue", "ok"): "source", ("ok", "issue"): "worker"}.get(
                    (data, worker), "review"
                )
                calls = 2
            rows.append(
                dict(
                    case=case["id"],
                    mode=mode,
                    expected=expected,
                    actual=answer,
                    passed=answer == expected,
                    calls=calls,
                    ms=round(1000 * (time.monotonic() - start), 2),
                )
            )
    return rows


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
