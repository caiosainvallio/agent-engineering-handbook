"""Public reads, exact consent and a restartable worker with independent receipt lookup."""

import http.client, json, sqlite3, time
from pathlib import Path
from .data import digest, encode
from .planner import investigate


class Client:
    def __init__(self, port, keyfile):
        self.port = port
        self.token = Path(keyfile).read_text().strip()

    def call(self, op, lose=False, **payload):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=6)
        try:
            c.request(
                "POST",
                "/" + op,
                encode(payload).encode(),
                {
                    "Authorization": "Bearer " + self.token,
                    "Content-Type": "application/json",
                    "X-Lab-Lose": str(int(lose)),
                },
            )
            r = c.getresponse()
            data = json.loads(r.read(65537))
            if r.status == 403:
                raise PermissionError("ação ou escopo negado")
            if r.status == 503:
                raise OSError("destino indisponível")
            if r.status != 200:
                raise ValueError("requisição inválida ou intenção conflitante")
            return data
        finally:
            c.close()

    def prepare(self, key, question, mode="adaptive", note=""):
        projection = self.call("source")
        if "source" not in projection:
            return projection
        source = projection["source"]
        result = investigate(
            source, question, source["project"], projection["areas"], mode
        )
        if result["status"] != "preview":
            return result
        report = result["report"]
        displayed = self.call(
            "prepare",
            id=key,
            question=question,
            snapshot=result["snapshot"],
            verdict=report["verdict"],
            claims=report["claims"],
            note=note,
        )
        if digest(displayed["preview"]) != displayed["hash"]:
            raise ValueError("prévia inconsistente")
        return displayed

    def approve(self, key, expected):
        current = self.call("show", id=key)
        if digest(current["preview"]) != expected or current["hash"] != expected:
            raise ValueError("prévia alterada")
        return self.call("approve", id=key, hash=expected)


def confirm(reply, expected, reader=2):
    if reply.get("status") != "confirmed":
        raise ValueError("sem confirmação")
    version = reply.get("schema", 1)
    if (
        type(version) is not int
        or version not in (1, 2)
        or version > reader
        or not expected
    ):
        raise ValueError("versão incompatível")
    if version == 2:
        item = reply.get("confirmation", {})
        if type(item) is not dict:
            raise ValueError("recibo inválido")
        token, value = item.get("id"), item.get("digest")
    else:
        token, value = reply.get("receipt"), reply.get("hash")
    if type(token) is not str or not token.strip() or value != expected:
        raise ValueError("recibo incompatível")
    return token


def work(path, client, key, expected, lose=False, reader=2):
    """Commit intent before HTTP. A later worker only reads when the first result is uncertain."""
    db = sqlite3.connect(path, timeout=8)
    try:
        db.execute(
            "CREATE TABLE IF NOT EXISTS queue(id TEXT PRIMARY KEY,hash TEXT,state TEXT,receipt TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS attempts(id TEXT,op TEXT,start INTEGER,end INTEGER,result TEXT)"
        )
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "INSERT OR IGNORE INTO queue VALUES(?,?,'ready',NULL)", (key, expected)
            )
            bound, state, receipt = db.execute(
                "SELECT hash,state,receipt FROM queue WHERE id=?", (key,)
            ).fetchone()
            if bound != expected:
                raise ValueError("intenção diferente")
            if state == "closed":
                return dict(state="closed")
            if state == "done":
                checked = confirm(client.call("lookup", id=key), expected, reader)
                if checked != receipt:
                    raise ValueError("recibo divergente")
                return dict(state=state, receipt=checked)
            op = "dispatch" if state == "ready" else "lookup"
            db.execute("UPDATE queue SET state='uncertain' WHERE id=?", (key,))
        start = time.time_ns()
        receipt = None
        try:
            reply = client.call(
                op,
                id=key,
                **({"hash": expected, "lose": lose} if op == "dispatch" else {}),
            )
            if op == "dispatch" and reply.get("status") == "paused":
                state = "ready"
            else:
                receipt = confirm(reply, expected, reader)
                state = "done"
        except (
            OSError,
            ValueError,
            http.client.HTTPException,
            TypeError,
            AttributeError,
        ):
            state = "investigate"
        with db:
            db.execute(
                "INSERT INTO attempts VALUES(?,?,?,?,?)",
                (key, op, start, time.time_ns(), state),
            )
            db.execute(
                "UPDATE queue SET state=?,receipt=? WHERE id=? AND state NOT IN ('done','closed')",
                (state, receipt, key),
            )
        state, receipt = db.execute(
            "SELECT state,receipt FROM queue WHERE id=?", (key,)
        ).fetchone()
        return dict(
            state=state,
            receipt=receipt,
            owner="plantão" if state in ("uncertain", "investigate") else None,
        )
    finally:
        db.close()


def settle(path, operator, key, expected):
    """Resolve a pending dispatch at the transactional destination. A closed key cannot send."""
    with sqlite3.connect(path) as db:
        row = db.execute("SELECT hash,state FROM queue WHERE id=?", (key,)).fetchone()
        if not row or row[0] != expected or row[1] not in ("investigate", "uncertain"):
            raise ValueError("sem investigação correspondente")
        start = time.time_ns()
        reply = operator.call("settle", id=key, hash=expected)
        if reply.get("status") == "closed" and reply.get("hash") == expected:
            state, receipt = "closed", None
        else:
            state, receipt = "done", confirm(reply, expected)
        db.execute(
            "UPDATE queue SET state=?,receipt=? WHERE id=?", (state, receipt, key)
        )
        db.execute(
            "INSERT INTO attempts VALUES(?,?,?,?,?)",
            (key, "settle", start, time.time_ns(), state),
        )
    return dict(state=state, receipt=receipt)


def pending(path):
    with sqlite3.connect(path) as db:
        return [
            dict(id=k, state=s)
            for k, s in db.execute(
                "SELECT id,state FROM queue WHERE state NOT IN ('done','closed')"
            )
        ]


def otlp(events, operation):
    """OTLP/JSON trace, safe allowlist. No payloads, source text or secrets."""
    trace = digest(operation)[:32]
    root = digest([operation, "root"])[:16]
    spans = []
    for i, e in enumerate(events):
        spans.append(
            dict(
                traceId=trace,
                spanId=digest([operation, i])[:16],
                parentSpanId=root,
                name=e["action"],
                kind=1,
                startTimeUnixNano=str(e["start"]),
                endTimeUnixNano=str(e["end"]),
                status={"code": 1 if e["ok"] else 2},
            )
        )
    if spans:
        spans.insert(
            0,
            dict(
                traceId=trace,
                spanId=root,
                name="investigation",
                kind=1,
                startTimeUnixNano=str(min(e["start"] for e in events)),
                endTimeUnixNano=str(max(e["end"] for e in events)),
            ),
        )
    return {
        "resourceSpans": [
            {
                "resource": {
                    "attributes": [
                        {"key": "service.name", "value": {"stringValue": "investiga"}}
                    ]
                },
                "scopeSpans": [{"scope": {"name": "handbook"}, "spans": spans}],
            }
        ]
    }


def export_queue(path, key):
    with sqlite3.connect(path) as db:
        events = [
            dict(action=op, start=a, end=b, ok=s == "done")
            for op, a, b, s in db.execute(
                "SELECT op,start,end,result FROM attempts WHERE id=? ORDER BY start",
                (key,),
            )
        ]
    return otlp(events, key)
