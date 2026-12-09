"""Optional integrations. No workspace connection in the default path."""

import argparse, json, subprocess, os
from pathlib import Path
from .data import fixture
from .planner import investigate


def run_metadata(payload):
    """Transport state alone cannot establish publication or causal impact."""
    state = payload.get("state") or {}
    run = payload.get("run_id")
    if type(run) is not int or run < 1:
        raise ValueError("invalid run")
    lifecycle = state.get("life_cycle_state")
    result = state.get("result_state")
    return dict(
        run_id=run,
        lifecycle=lifecycle
        if lifecycle
        in ("RUNNING", "TERMINATED", "PENDING", "SKIPPED", "INTERNAL_ERROR")
        else "unknown",
        result=result
        if result in ("SUCCESS", "FAILED", "TIMEDOUT", "CANCELED")
        else "unknown",
        publication="requires independent lineage",
    )


def fetch(run_id, profile):
    if run_id < 1 or not profile:
        raise ValueError("explicit run and profile required")
    raw = subprocess.check_output(
        [
            "databricks",
            "jobs",
            "get-run",
            str(run_id),
            "--profile",
            profile,
            "-o",
            "json",
        ],
        timeout=30,
        stderr=subprocess.DEVNULL,
    )
    meta = run_metadata(json.loads(raw))
    if meta["run_id"] != run_id:
        raise ValueError("wrong run")
    return meta


def trace_local(folder):
    # Intentionally set an isolated backend only for this explicit local smoke test.
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    os.environ["MLFLOW_TRACKING_URI"] = "sqlite:///" + str(folder / "trace.db")
    os.environ["MLFLOW_REGISTRY_URI"] = os.environ["MLFLOW_TRACKING_URI"]
    os.environ["MLFLOW_ENABLE_ASYNC_TRACE_LOGGING"] = "false"
    os.environ["MLFLOW_ENABLE_TELEMETRY"] = "false"
    os.environ.pop("MLFLOW_EXPERIMENT_ID", None)
    os.environ.pop("MLFLOW_EXPERIMENT_NAME", None)
    import mlflow

    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    experiment = mlflow.create_experiment(
        "investigacao-local", artifact_location=(folder / "artifacts").as_uri()
    )
    mlflow.set_experiment(experiment_id=experiment)
    with mlflow.start_span(name="investigation") as root:
        root.set_inputs({"fixture": "synthetic-v1"})
        result = investigate(fixture(), span=lambda name: mlflow.start_span(name=name))
        root.set_outputs(
            {"verdict": result["report"]["verdict"], "units": result["units"]}
        )
    trace_id = mlflow.get_last_active_trace_id()
    if not trace_id:
        raise RuntimeError("missing trace")
    (folder / "trace-id.txt").write_text(trace_id)
    mlflow.flush_trace_async_logging()
    trace = mlflow.get_trace(trace_id)
    if trace is None:
        raise RuntimeError("trace not persisted")
    names = sorted(s.name for s in trace.data.spans)
    if names != sorted(["investigation", "job", "output", "join", "history"]):
        raise RuntimeError("missing spans")
    return dict(mlflow=mlflow.__version__, persisted=True, spans=names)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("trace-local").add_argument("folder")
    job = sub.add_parser("job")
    job.add_argument("run_id", type=int)
    job.add_argument("--profile", required=True)
    args = p.parse_args()
    print(
        json.dumps(
            trace_local(args.folder)
            if args.cmd == "trace-local"
            else fetch(args.run_id, args.profile),
            indent=2,
        )
    )
