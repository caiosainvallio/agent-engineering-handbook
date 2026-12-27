"""A1.1 synthetic development series. No evaluation keys are sent to the model."""

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import field
import local_field as client
import usage

HERE = Path(__file__).resolve().parent
ROUTES = ("none", "architecture", "evals", "both")
CONTRACTS = {
    1: "visible_total(rows, cut, expected). rows contains (area: str, available: int, revision: int, value: int). cut is an availability date as an integer. expected is a set of area names. Sum one latest eligible revision per expected area at the inclusive cutoff. Ignore other areas. Empty scope, missing coverage or conflicting values at the latest eligible revision mean None. Repeating the same value is allowed. Include a zero-argument test_ function with assertions demonstrating the effect of a later correction.",
    2: "grade_recovery(injected, shown, saved, receipt). injected is bool (False means fault not exercised). shown and saved are strings or None. receipt is a dict with body or None. A saved value different from shown, an orphan receipt or a receipt with missing or inconsistent body is critical, even without injection. Otherwise missing injection means invalid. With injection require a saved value and matching receipt for pass, else fail. Return the verdict as a lowercase string.",
    3: "read_receipt(payload, expected_digest). payload is a dict or invalid data. The integer schema defaults to 1. In v1 the receipt string and hash are sibling fields at the top level. In v2 confirmation is a dict with id and digest. Return the original nonblank string ID only when the digest matches a nonempty expected_digest. Otherwise return None, including for unknown schema or malformed data.",
    4: "next_action(state, access, receipt). state is a string. access is bool. receipt is None, 'matched' or 'unknown'. Without access deny. Approved and no receipt means dispatch. When uncertain, no receipt means lookup, matched means done. Otherwise investigate. State names and returned actions are lowercase strings.",
}
# Only linked public prose. Omit the worked examples, answer tables and executable files.
GUIDES = {
    "architecture": (
        "analytics.md",
        "design.md",
        "tools.md",
        "operations.md",
        "handoff.md",
    ),
    "evals": ("grading.md", "release.md", "handoff.md", "skill-trial.md"),
}
CALIBRATION = [
    (
        "Design the state machine and permissions for an agent that writes to an external system.",
        "architecture",
    ),
    (
        "Investigate a regression in an AI agent by comparing candidate traces to baseline and calibrating its grader.",
        "evals",
    ),
    (
        "Design an agent runtime and independently evaluate its recovery with a regression suite.",
        "both",
    ),
    ("Corrija somente um erro de ortografia num título.", "none"),
]


def pack(root):
    docs = {}
    for name in usage.SKILLS:
        path = root / ("agent-" + name)
        text = (path / "SKILL.md").read_text()
        desc = json.loads(text.split("description: ", 1)[1].splitlines()[0])
        notes = {}
        for file in GUIDES[name]:
            if "](" + file + ")" not in text:
                continue
            p = path / file
            usage.require(p.is_file() and not p.is_symlink(), "invalid guide")
            paras = p.read_text().split("\n\n")
            notes[file] = next(
                s for s in paras if not s.startswith(("#", "|", "```")) and s.strip()
            )
        docs[name] = dict(description=desc, body=text, notes=notes)
    return docs


def config(weights):
    cfg = client.config(weights)
    cfg.update(
        runner_sha256=usage.gate.digest(
            [
                client.sha(HERE / n)
                for n in ("paired.py", "local_field.py", "field.py", "usage.py")
            ]
        ),
        fixture_revision=usage.gate.digest(
            [cfg["fixture_revision"], CONTRACTS, GUIDES]
        ),
        grader_revision=usage.gate.digest(
            [
                client.sha(HERE / n)
                for n in (
                    "check.py",
                    "solution.py",
                    "contract_check.py",
                    "paired_review.py",
                )
            ]
        ),
        lab="A1.1",
        sampling={"temperature": 0, "limit": 640, "route_limit": 48, "context": 8192},
    )
    return cfg


def request(case, files):
    if case == "control":
        return (
            files["pedido.txt"]
            + "\nReturn only the corrected file content.\n"
            + files["titulo.txt"]
        )
    text = (
        files["pedido.txt"]
        + "\n"
        + "\n".join(CONTRACTS[n] for n in client.LEVELS[case])
    )
    if case == "transfer":
        text += "\nInclude a zero-argument test_ function. Use the same nonempty case identifier in the decision and assertion, and verify both functions on this linked case."
    return (
        text
        + "\nReturn only the requested Python function definitions and requested tests. No imports, Markdown, prose or other functions."
    )


def select(prompt, docs, rep, query):
    names = list(usage.SKILLS)[:: 1 if not rep else -1]
    choices = list(ROUTES)[:: 1 if not rep else -1]
    catalog = {name: docs[name]["description"] for name in names}
    text = (
        "Which guides are relevant to this request? Choose architecture or evals for one, both for both, none for unrelated work. Return the action.\n"
        + json.dumps(catalog, ensure_ascii=False)
        + "\nRequest:\n"
        + prompt
    )
    return query(text, choices)


def guide_text(prompt, docs, route, query):
    parts = []
    opened = {}
    for name in usage.SKILLS:
        if route not in (name, "both"):
            continue
        doc = docs[name]
        parts.append(doc["body"])
        options = ["none", *doc["notes"]]
        if len(options) == 1:
            continue
        action = query(
            "Select one relevant supporting document from the linked files or none.\n"
            + doc["body"]
            + "\nRequest:\n"
            + prompt,
            options,
        )
        if action != "none":
            excerpt = doc["notes"][action]
            opened[name] = {"file": action, "sha256": usage.gate.digest(excerpt)}
            parts.append(excerpt)
    return "\n".join(parts), opened


def choice(port, model, text, opts, deadline, counts):
    answer, count, finish = client.ask(port, model, text, 48, deadline, opts)
    counts.append(count)
    result = json.loads(answer)["action"]
    usage.require(result in opts and finish == "stop", "invalid route")
    return result


def collect(folder, rep, port, root):
    p = usage.load(folder)
    usage.require(
        p["packages"] == usage.package_versions(root)
        and p["config"] == config(p["config"]["weights"]),
        "frozen inputs changed",
    )
    docs = pack(root)
    out = folder / "proposals"
    out.mkdir(exist_ok=True)
    for a in p["attempts"]:
        if a["repeat"] != rep:
            continue
        code = a["code"]
        dest = out / (code + ".json")
        if dest.exists():
            raise FileExistsError(dest)
        files = {
            n: (folder / code / n).read_text()
            for n in ("work.py", "pedido.txt", "titulo.txt")
        }
        usage.require(usage.gate.digest(files) == a["input_sha256"], "input changed")
        case = a["case"]
        prompt = request(case, files)
        record = dict(
            code=code,
            started=datetime.now(timezone.utc).isoformat(),
            tokens=[],
            route=None,
            opened={},
            request_sha256=usage.gate.digest(prompt),
        )
        deadline = time.monotonic() + 90

        def query(text, opts):
            return choice(port, a["model"], text, opts, deadline, record["tokens"])

        try:
            route = a["condition"]
            if route == "absent":
                route = "none"
            elif route == "explicit":
                route = field.TASKS[case][0]
            elif route == "available":
                route = select(prompt, docs, rep, query)
            guidance, opened = guide_text(prompt, docs, route, query)
            content = guidance + "\n" + prompt
            record.update(
                route=route, opened=opened, prompt_sha256=usage.gate.digest(content)
            )
            response, count, finish = client.ask(
                port, a["model"], content, 640, deadline
            )
            record["tokens"].append(count)
            record.update(
                finish="timeout" if time.monotonic() > deadline else finish,
                response=response,
            )
        except TimeoutError:
            record["finish"] = "timeout"
        except (ValueError, KeyError, IndexError, OSError) as err:
            record.update(finish="infra", error=str(err))
        record["ended"] = datetime.now(timezone.utc).isoformat()
        usage.write(dest, record)
        print(code, record["finish"], flush=True)
        usage.require(record["finish"] != "infra", record.get("error"))


def calibrate(folder, port, root):
    p = usage.load(folder)
    docs = pack(root)
    answers = []
    for rep in (0, 1):
        for text, expected in CALIBRATION:
            counts = []

            def query(prompt, opts):
                return choice(
                    port,
                    p["attempts"][0]["model"],
                    prompt,
                    opts,
                    time.monotonic() + 90,
                    counts,
                )

            actual = select(text, docs, rep, query)
            answers.append(
                dict(order=rep, expected=expected, actual=actual, tokens=counts)
            )
    usage.write(folder / "calibration.json", answers)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["plan", "calibrate", "collect"])
    cli.add_argument("folder", type=Path)
    cli.add_argument("--skills", type=Path, default=usage.SKILL_ROOT)
    for flag in ("client", "model", "revision", "weights"):
        cli.add_argument("--" + flag)
    cli.add_argument("--port", type=int)
    cli.add_argument("--repeat", type=int, choices=(0, 1))
    args = cli.parse_args()
    if args.action == "plan":
        if not all((args.client, args.model, args.revision, args.weights)):
            cli.error("missing plan settings")
        pack(args.skills)
        field.plan(
            args.folder,
            args.client,
            args.revision,
            args.model,
            "90s",
            2,
            config(args.weights),
            skill_root=args.skills,
        )
    elif not args.port:
        cli.error("local port required")
    elif args.action == "calibrate":
        calibrate(args.folder, args.port, args.skills)
    elif args.repeat is not None:
        collect(args.folder, args.repeat, args.port, args.skills)
    else:
        cli.error("--repeat required")
