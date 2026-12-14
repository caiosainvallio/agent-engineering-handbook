"""Transitions for a draft-only service. CLI identities simulate authenticated sessions."""

import http.client
import subprocess
import json
import os
import time
import uuid
from . import policy
from .policy import digest, encode
from .store import tx, scope, records, event, generation

TERMINAL = {"done", "cancelled", "review", "exhausted", "expired", "rejected"}


def load(db, actor, key):
    project = scope(db, actor)
    row = db.execute(
        "SELECT state FROM tasks WHERE id=? AND actor=? AND project=?",
        (key, actor, project),
    ).fetchone()
    if not row:
        raise PermissionError("acesso negado")
    state = json.loads(row[0])
    if state.get("schema") != 1 or state.get("release") not in ("v1", "v2"):
        raise ValueError("estado incompatível, isolar para migração")
    return state


def save(db, s, phase, reason="", **metrics):
    s.update(phase=phase, reason=reason)
    db.execute("UPDATE tasks SET state=? WHERE id=?", (encode(s), s["id"]))
    metrics.setdefault("applied", phase)
    event(db, s["id"], phase, reason=reason, remaining=s["remaining"], **metrics)
    return phase


def prompt_id(mode):
    return digest(
        policy.LOCAL_PROMPT
        if mode in ("local", "hybrid")
        else policy.PROMPT
        if mode in ("apple", "ollama")
        else "rule-v1"
    )


def model_id(mode):
    name = {
        "hybrid": "LOCAL_MODEL",
        "local": "LOCAL_MODEL",
        "ollama": "OLLAMA_MODEL",
    }.get(mode)
    if name and not os.environ.get(name):
        raise ValueError("configure " + name)
    return os.environ[name] if name else mode


def start(
    path,
    actor,
    campus="",
    mode="fixed",
    budget=3,
    question="Prepare um rascunho.",
    request=None,
):
    if (
        campus not in ("", "Norte", "Sul")
        or not 1 <= budget <= 8
        or not 0 < len(question) <= 500
    ):
        raise ValueError("entrada inválida")
    if mode not in ("fixed", "loop", "hybrid", "apple", "ollama", "local"):
        raise ValueError("política inválida")
    key = uuid.uuid4().hex
    with tx(path) as db:
        project = scope(db, actor)
        if request is not None:
            if type(request) is not str or not request.strip() or len(request) > 128:
                raise ValueError("chave de intenção inválida")
            body_hash = digest([campus, mode, budget, question])
            prev = db.execute(
                "SELECT body_hash,task FROM intents WHERE actor=? AND project=? AND request=?",
                (actor, project, request),
            ).fetchone()
            if prev:
                if prev[0] != body_hash:
                    raise ValueError("mesma chave com outra intenção")
                if not db.execute(
                    "SELECT 1 FROM tasks WHERE id=?", (prev[1],)
                ).fetchone():
                    raise ValueError("intenção retirada, não reenviar automaticamente")
                return prev[1]
            db.execute(
                "INSERT INTO intents VALUES(?,?,?,?,?)",
                (actor, project, request, body_hash, key),
            )
        percent = db.execute("SELECT canary FROM config").fetchone()[0]
        release = "v2" if int(key[:8], 16) % 100 < percent else "v1"
        model = model_id(mode)
        s = dict(
            id=key,
            schema=1,
            release=release,
            actor=actor,
            project=project,
            generation=generation(db, actor),
            question=question,
            campus=campus,
            mode=mode,
            model=model,
            remaining=budget,
            inspected="",
            cancelled=False,
            attempts=0,
            prompt=prompt_id(mode),
            contract=digest(policy.SCHEMA),
            created=time.time(),
        )
        db.execute(
            "INSERT INTO tasks VALUES(?,?,?,?)", (key, actor, project, encode(s))
        )
        save(
            db,
            s,
            "ready",
            release=release,
            policy=mode,
            prompt=s["prompt"],
            contract=s["contract"],
        )
    return key


def view(db, s):
    rows = records(db, s["actor"], s["campus"])
    if len(rows) > 8:
        raise ValueError("refine a consulta")
    if s["mode"] == "loop" or s["release"] == "v2":
        rows = [
            r
            if r["id"] == s["inspected"]
            else {k: r[k] for k in ("id", "campus", "rev")}
            for r in rows
        ]
    return dict(question=s["question"], campus=s["campus"], records=rows)


def evidence(db, s):
    rows = records(db, s["actor"], s["campus"])
    return rows[0] if len(rows) == 1 else None


def fingerprint(s):
    fields = ("id", "actor", "project", "release", "source", "body", "expires")
    # Preserve legacy receipt lookup. Old unsigned generations cannot authorize new sends.
    return digest(
        {k: s[k] for k in fields + (("generation",) if "generation" in s else ())}
    )


def current(db, s):
    return (
        s.get("generation") == generation(db, s["actor"])
        and s.get("source") == evidence(db, s)
        and s.get("source") is not None
        and s.get("token") == fingerprint(s)
    )


def status(path, actor, key):
    with tx(path) as db:
        s = load(db, actor, key)
        result = {
            k: s[k]
            for k in ("id", "phase", "reason", "remaining", "release", "cancelled")
        }
        result["destination"] = s["project"]
        if s["phase"] == "clarify":
            result["question"] = "Qual campus, Norte ou Sul?"
        if s["phase"] in ("approval", "done"):
            if current(db, s):
                result["draft"] = s["body"]
                if s["phase"] == "approval":
                    result.update(token=s["token"], expires=s["expires"])
            else:
                result["notice"] = "Fonte ou autorização alterada. Prévia indisponível."
        if s["phase"] == "done":
            result["receipt"] = s["receipt"]
        return result


def advance(path, actor, key, proposer=None):
    # Reserve a turn durably. A new worker cannot reuse a lost turn.
    with tx(path) as db:
        s = load(db, actor, key)
        if s["phase"] != "ready":
            return s["phase"]
        if s.get("generation") != generation(db, actor):
            return save(db, s, "review", "authorization_changed")
        if s["remaining"] <= 0:
            return save(db, s, "exhausted")
        if (
            s["prompt"] != prompt_id(s["mode"])
            or s["contract"] != digest(policy.SCHEMA)
            or s["model"] != model_id(s["mode"])
        ):
            return save(db, s, "review", "config_changed")
        try:
            observation = view(db, s)
        except ValueError:
            return save(db, s, "review", "coverage")
        s["remaining"] -= 1
        s["attempts"] += 1
        s["ticket"] = ticket = uuid.uuid4().hex
        s["lease"] = time.time() + 60
        save(
            db,
            s,
            "deciding",
            observation=digest(observation),
            attempt=s["attempts"],
            input_bytes=len(encode(observation).encode()),
            visible=len(observation["records"]),
        )
    before = time.monotonic()
    error = ""
    try:
        choice = (
            proposer(observation) if proposer else policy.decide(s["mode"], observation)
        )
        policy.validate(choice)
    except policy.ProviderResponse as exc:
        error = str(exc)
    except (ValueError, TypeError, KeyError, RecursionError):
        error = "invalid"
    except (OSError, subprocess.SubprocessError, http.client.HTTPException):
        error = "provider"
    elapsed = round((time.monotonic() - before) * 1000, 2)
    with tx(path) as db:
        s = load(db, actor, key)
        route = (
            "rule"
            if s["mode"] in ("fixed", "loop")
            or (s["mode"] == "hybrid" and policy.needs_campus(observation))
            else "model"
        )
        detail = dict(
            route="injected" if proposer else route,
            ms=elapsed,
            turn=ticket,
            result=error or choice["action"],
            cost=None,
        )
        if s["phase"] != "deciding" or s["ticket"] != ticket:
            event(db, key, "late", **detail)
            return s["phase"]
        if s.get("generation") != generation(db, actor):
            event(db, key, "late", **detail)
            return save(db, s, "review", "authorization_changed")
        expected = policy.rule(observation)
        event(
            db,
            key,
            "decision",
            **detail,
            observation=digest(observation),
            admissible=[expected],
            reference="" if error else choice["source"],
            aligned=not error and choice == expected,
        )
        if error in {"refusal", "oversize", "truncated", "provider_rejected"}:
            return save(db, s, "review", error)
        if time.time() >= s["lease"] or error:
            return save(
                db,
                s,
                "ready" if s["remaining"] else "exhausted",
                error or "expired_turn",
            )
        try:
            unchanged = view(db, s) == observation
        except ValueError:
            unchanged = False
        if not unchanged:
            return save(db, s, "review", "context_changed")
        act, ref = choice["action"], choice["source"]
        visible = {r["id"]: r for r in observation["records"]}
        if act == "clarify" and not s["campus"] and len(visible) > 1:
            return save(db, s, "clarify")
        if act == "inspect" and ref in visible and "deadline" not in visible[ref]:
            s["inspected"] = ref
            return save(db, s, "ready" if s["remaining"] else "exhausted")
        row = evidence(db, s)
        if act != "select" or row is None or visible.get(ref) != row:
            return save(
                db,
                s,
                "review",
                "insufficient_or_invalid",
                applied="review",
                intervened=choice != expected,
            )
        s["source"] = row
        # A citation supports the deadline. Eligibility requires separate evidence.
        s["body"] = (
            f"Campus {row['campus']}. Prazo {row['deadline']}. "
            f"Elegibilidade a confirmar. Fonte [{ref}, revisão {row['rev']}]."
        )
        s["expires"] = time.time() + 900
        s["token"] = fingerprint(s)
        return save(db, s, "approval")


def run(path, actor, key, *, proposer=None):
    # A provider error yields control to the caller for bounded, delayed retry.
    for _ in range(8):
        if advance(path, actor, key, proposer) != "ready":
            break
        if status(path, actor, key)["reason"]:
            break
    return status(path, actor, key)


def respond(path, actor, key, action, value=""):
    with tx(path) as db:
        s = load(db, actor, key)
        phase = s["phase"]
        if action == "cancel":
            if phase in TERMINAL:
                return phase
            s["cancelled"] = True
            if phase == "pending" and s["reason"] != "approved":
                return save(db, s, "pending", "cancel_requested")
            return save(db, s, "cancelled", "cancel_before_send")
        if action == "answer" and phase == "clarify" and value in ("Norte", "Sul"):
            s.update(campus=value, inspected="")
            return save(db, s, "ready")
        if action == "reject" and phase == "approval":
            return save(db, s, "rejected")
        if action == "edit" and phase == "approval" and 0 < len(value.strip()) <= 300:
            if not current(db, s):
                return save(db, s, "review", "stale")
            s["body"] += "\nNota do usuário: " + value.strip()
            s["expires"] = time.time() + 900
            s["token"] = fingerprint(s)
            return save(db, s, "approval", "edited")
        if action == "approve" and phase == "approval":
            if value != s["token"]:
                raise ValueError("prévia diferente")
            if time.time() >= s["expires"]:
                return save(db, s, "expired")
            if not current(db, s):
                return save(db, s, "review", "stale")
            return save(db, s, "pending", "approved", approval_digest=s["token"])
        raise ValueError("transição inválida")


def dispatch(path, actor, key, fault=""):
    # Separate transactions model a lost reply. The service owns the unique key.
    with tx(path) as db:
        s = load(db, actor, key)
        if s["phase"] != "pending" or s["reason"] != "approved":
            return s["phase"]
        if not db.execute("SELECT writes FROM config").fetchone()[0]:
            return "paused"
        if time.time() >= s["expires"]:
            return save(db, s, "expired")
        if not current(db, s):
            return save(db, s, "review", "stale")
        if fault == "before":
            return save(db, s, "pending", "uncertain")
        db.execute(
            "INSERT OR IGNORE INTO drafts VALUES(?,?,?,?,?,?)",
            (key, s["project"], actor, s["token"], s["body"], uuid.uuid4().hex),
        )
        save(db, s, "pending", "uncertain", dispatch_digest=s["token"])
    if fault == "after":
        with tx(path) as db:
            event(db, key, "fault_injected", point="after_commit")
        return "pending"
    return reconcile(path, actor, key)


def reconcile(path, actor, key):
    with tx(path) as db:
        s = load(db, actor, key)
        if s["phase"] == "deciding" and time.time() >= s["lease"]:
            return save(db, s, "ready" if s["remaining"] else "exhausted", "lost_turn")
        if s["phase"] != "pending" or s["reason"] == "approved":
            return s["phase"]
        row = db.execute("SELECT * FROM drafts WHERE operation=?", (key,)).fetchone()
        if (
            row
            and all(row[k] == s[k] for k in ("project", "actor", "body"))
            and row["fingerprint"] == s["token"]
        ):
            s["receipt"] = row["receipt"]
            return save(
                db, s, "done", "saved_before_cancel" if s["cancelled"] else "confirmed"
            )
        return save(db, s, "review", "unconfirmed")
