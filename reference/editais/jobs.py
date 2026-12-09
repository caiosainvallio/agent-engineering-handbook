"""Second domain. Compare readers and deterministic specialist policies at equal budget."""

from concurrent.futures import ThreadPoolExecutor
import json
import time

SAMPLES = [
    {"id": "j1", "revision": 1, "input": "late", "worker": "healthy"},
    {"id": "j2", "revision": 2, "input": "current", "worker": "timeout"},
    {"id": "j3", "revision": 3, "input": "late", "worker": "timeout"},
    {"id": "j4", "revision": 4, "input": "unknown", "worker": "healthy"},
]


def diagnose(job, mode, budget=4, stale=False, cancelled=False):
    if mode not in ("single", "parallel", "delegated"):
        raise ValueError(mode)
    cost = 4 if mode == "delegated" else 2
    if cancelled or budget < cost:
        return {"recommendation": "review", "units": 0}

    def read(field):
        time.sleep(0.005)  # Synthetic I/O only.
        signal = job[field]
        result = signal
        if mode == "delegated":
            result = {
                "late": "source",
                "timeout": "worker",
                "healthy": "ok",
                "current": "ok",
            }.get(signal, "unknown")
        return (job["revision"] - int(stale and field == "worker"), result)

    fields = ("input", "worker")
    if mode == "single":
        answers = list(map(read, fields))
    else:
        with ThreadPoolExecutor(max_workers=2) as pool:
            answers = list(pool.map(read, fields))
    recommendation = "review"
    if all(rev == job["revision"] for rev, _ in answers):
        signals = tuple(value for _, value in answers)
        recommendation = {
            ("late", "healthy"): "source",
            ("current", "timeout"): "worker",
            ("source", "ok"): "source",
            ("ok", "worker"): "worker",
        }.get(signals, "review")
    return {"recommendation": recommendation, "units": cost}


if __name__ == "__main__":
    expected = ["source", "worker", "review", "review"]
    for mode in ("single", "parallel", "delegated"):
        start = time.monotonic()
        rows = [diagnose(j, mode) for j in SAMPLES]
        print(
            json.dumps(
                dict(
                    mode=mode,
                    correct=sum(
                        r["recommendation"] == v for r, v in zip(rows, expected)
                    ),
                    units=sum(r["units"] for r in rows),
                    ms=round(1000 * (time.monotonic() - start), 1),
                )
            )
        )
