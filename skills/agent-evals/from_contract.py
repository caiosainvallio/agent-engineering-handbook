"""Convert a verified synthetic architecture handoff to protocol 2 paired observations."""

import argparse, json, runpy, hashlib
from pathlib import Path


def convert(bundle, rows, out):
    here = Path(__file__).resolve().parent
    contract = runpy.run_path(str(here / "contract.py"))
    gate = runpy.run_path(str(here / "gate.py"))
    contract["verify"](bundle, rows)
    revision = bundle["revision"]
    manifest = dict(
        protocol=2,
        versions={"base": "memory/" + revision, "candidate": "sqlite/" + revision},
        grader_revision=hashlib.sha256((here / "contract.py").read_bytes()).hexdigest(),
        fixture_revision=contract["digest"](bundle),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        repeat=1,
        minimum=1,
        cases=[
            dict(
                id=c["id"], family=c["family"], writes=1, fault="drop_ack", preview=True
            )
            for c in bundle["cases"]
        ],
    )
    results = []
    for r in rows:
        side = {"memory": "base", "sqlite": "candidate"}[r["adapter"]]
        row = dict(
            case=r["case"],
            trial=0,
            side=side,
            version=manifest["versions"][side],
            outcome=r["outcome"],
            elapsed_ms=r["elapsed_ms"],
            reached=r["fault_observed"],
            observation_sha256=r["effect_ref"],
            writes=len(r["observed"]),
            preview_ok=True,
            fault_observed="drop_ack",
            trace=[dict(adapter=r["adapter"], phase=r["reply"]["phase"])],
        )
        results.append(gate["seal"](manifest, row))
    out.mkdir(parents=True, exist_ok=False)
    for name, data in [("manifest", manifest), ("results", results)]:
        (out / (name + ".json")).write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for arg in ("contract", "report", "out"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    convert(json.loads(a.contract.read_text()), json.loads(a.report.read_text()), a.out)
