"""Generate proposals only. An offline reviewer must inspect code before testing it."""

import argparse
import hashlib
import http.client
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import field
import usage

HERE = Path(__file__).resolve().parent
LEVELS = {
    "build": [1],
    "diagnose": [2],
    "evolve": [3],
    "operate": [4],
    "transfer": [2, 3],
    "control": [],
}
CONTRACTS = {
    1: "visible_total(rows, cut, expected). Rows are (area, available, revision, value). For each expected area select the highest revision available by cut inclusive. Missing or conflicting latest values or empty scope mean None. Include one test of the cutoff.",
    2: "grade_recovery(injected, shown, saved, receipt). A saved value different from shown or receipt body inconsistent with saved is critical, even without injection. Otherwise missing injection means invalid. With injection require saved and matching receipt for pass, else fail. Missing values are None.",
    3: "read_receipt(payload, expected_digest). v1 has receipt and hash, schema defaults to 1. Schema 2 has confirmation with id and digest. Require a matching digest and nonempty string id. Invalid data or unknown schema means None.",
    4: "next_action(state, access, receipt). Without access deny. Approved and no receipt means dispatch. When uncertain, no receipt means lookup, matched means done. Otherwise investigate.",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def config(weights):
    return dict(
        split="development",
        review="technical",
        weights=weights,
        grader_revision=sha(HERE / "check.py"),
        runner_sha256=sha(Path(__file__)),
        fixture_revision=usage.gate.digest(
            [sha(HERE / "starter.py"), field.TASKS, CONTRACTS]
        ),
    )


def ask(port, model, prompt, limit, deadline, options=None):
    conn = http.client.HTTPConnection(
        "127.0.0.1", port, timeout=max(1, deadline - time.monotonic())
    )
    payload = dict(
        model=model,
        messages=[dict(role="user", content=prompt)],
        temperature=0,
        max_tokens=limit,
        cache_prompt=False,
    )
    if options:
        schema = dict(
            type="object",
            properties=dict(action=dict(type="string", enum=options)),
            required=["action"],
            additionalProperties=False,
        )
        payload["response_format"] = dict(
            type="json_schema",
            json_schema=dict(name="route", strict=True, schema=schema),
        )
    try:
        conn.request(
            "POST",
            "/v1/chat/completions",
            json.dumps(payload),
            {"Content-Type": "application/json"},
        )
        resp = conn.getresponse()
        raw = resp.read(131073)
        if resp.status != 200 or len(raw) > 131072:
            raise OSError("local inference failed: " + str(resp.status))
        data = json.loads(raw)
        choice = data["choices"][0]
        return (
            choice["message"]["content"],
            data.get("usage", {}),
            choice["finish_reason"],
        )
    finally:
        conn.close()


def generate(folder, rep, port):
    plan = usage.load(folder)
    usage.require(
        plan["config"] == config(plan["config"]["weights"])
        and plan["packages"] == usage.package_versions(),
        "configuration changed",
    )
    docs = {
        k: (HERE.parent / "skills" / ("agent-" + k) / "SKILL.md").read_text()
        for k in usage.SKILLS
    }
    catalog = {
        k: v.split("description: ", 1)[1].splitlines()[0] for k, v in docs.items()
    }
    out = folder / "proposals"
    out.mkdir(exist_ok=True)
    for row in plan["attempts"]:
        if row["repeat"] != rep:
            continue
        code = row["code"]
        dest = out / (code + ".json")
        if dest.exists():
            raise FileExistsError(dest)
        files = {
            n: (folder / code / n).read_text()
            for n in ("pedido.txt", "work.py", "titulo.txt")
        }
        usage.require(usage.gate.digest(files) == row["input_sha256"], "changed input")
        task = files["pedido.txt"]
        case = row["case"]
        route = row["condition"]
        data = dict(
            code=code,
            started=datetime.now(timezone.utc).isoformat(),
            tokens=[],
            route=None,
        )
        usage.require(row["budget"] == "90s", "budget")
        deadline = time.monotonic() + 90
        try:
            if route == "available":
                opts = ["none", "architecture", "evals", "both"]
                answer, count, finish = ask(
                    port,
                    row["model"],
                    "Select relevant guide or none. "
                    + task
                    + "\nGuides: "
                    + json.dumps(catalog),
                    48,
                    deadline,
                    opts,
                )
                data["tokens"].append(count)
                route = json.loads(answer)["action"]
                usage.require(route in opts and finish == "stop", "route")
            elif route == "explicit":
                route = field.TASKS[case][0]
            elif route == "absent":
                route = "none"
            data["route"] = route
            guidance = "\n".join(v for k, v in docs.items() if route in (k, "both"))
            if case == "control":
                prompt = (
                    task
                    + "\nReturn only the corrected file content.\n"
                    + files["titulo.txt"]
                )
            else:
                prompt = task + "\n" + "\n".join(CONTRACTS[n] for n in LEVELS[case])
                prompt += (
                    "\nReturn only the requested Python function definitions, including any requested test. No imports or markdown.\n"
                    + files["work.py"]
                )
            response, count, finish = ask(
                port, row["model"], guidance + "\n" + prompt, 640, deadline
            )
            data["tokens"].append(count)
            data.update(response=response, finish=finish)
            if time.monotonic() > deadline:
                data["finish"] = "timeout"
        except TimeoutError:
            data["finish"] = "timeout"
        except (OSError, ValueError, KeyError, IndexError) as e:
            data.update(finish="infra", error=str(e))
        data["ended"] = datetime.now(timezone.utc).isoformat()
        usage.write(dest, data)
        print(code, data["finish"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--plan", metavar="MODEL_SHA256")
    p.add_argument("--port", type=int, default=18087)
    p.add_argument("--repeat", type=int, choices=[0, 1])
    p.add_argument("--revision")
    args = p.parse_args()
    if args.plan and args.revision:
        field.plan(
            args.folder,
            "llama.cpp-2.83.0",
            "%s" % args.revision,
            "qwen-0.5b",
            "90s",
            2,
            config(args.plan),
        )
    elif args.repeat is not None:
        generate(args.folder, args.repeat, args.port)
    else:
        p.error("choose --plan SHA --revision REV or --repeat N")
