"""Loopback-only approval and destination service. Distinct SQLite file from the worker."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse, hmac, json, os, secrets, sqlite3, time, uuid
from .data import digest, encode, fixture
from .planner import investigate

ROLES = {
    "ana": ("A", ["Norte", "Sul"]),
    "sul": ("A", ["Sul"]),
    "bia": ("B", ["Norte", "Sul"]),
    "worker": ("A", []),
    "operator": ("*", []),
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY,token TEXT,enabled INTEGER,epoch INTEGER);
CREATE TABLE IF NOT EXISTS sources(project TEXT PRIMARY KEY,body TEXT);
CREATE TABLE IF NOT EXISTS config(id INTEGER PRIMARY KEY,writes INTEGER,canary INTEGER);
CREATE TABLE IF NOT EXISTS plans(id TEXT PRIMARY KEY,actor TEXT,project TEXT,intent TEXT,body TEXT,
 hash TEXT,epoch INTEGER,expires REAL,approved INTEGER,version INTEGER);
CREATE TABLE IF NOT EXISTS effects(id TEXT PRIMARY KEY,hash TEXT,body TEXT,receipt TEXT UNIQUE,version INTEGER);
CREATE TABLE IF NOT EXISTS audit(time REAL,actor TEXT,operation TEXT,event TEXT);
"""


@contextmanager
def transaction(path):
    db = sqlite3.connect(path, timeout=5, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    finally:
        db.close()


def initialize(folder):
    folder = Path(folder)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    path = folder / "service.sqlite"
    with sqlite3.connect(path) as db:
        db.executescript(SCHEMA)
    with transaction(path) as db:
        for name in ROLES:
            token = secrets.token_urlsafe(32)
            file = folder / (name + ".key")
            with os.fdopen(
                os.open(file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w"
            ) as f:
                f.write(token)
            db.execute("INSERT INTO users VALUES(?,?,1,0)", (name, digest(token)))
        for project in ("A", "B"):
            s = fixture()
            s["project"] = project
            if project == "B":
                s["rows"][0]["value"] = 90
            db.execute("INSERT INTO sources VALUES(?,?)", (project, encode(s)))
        db.execute("INSERT INTO config VALUES(1,1,0)")
    return path


def require(ok):
    if not ok:
        raise PermissionError("denied")


def auth(db, token):
    user = db.execute("SELECT * FROM users WHERE token=?", (digest(token),)).fetchone()
    require(user and user["enabled"])
    return user


def receipt(row):
    return (
        dict(receipt=row["receipt"], hash=row["hash"])
        if row["version"] == 1
        else dict(schema=2, confirmation=dict(id=row["receipt"], digest=row["hash"]))
    )


def handle(db, token, op, p):
    user = auth(db, token)
    name = user["name"]
    project, areas = ROLES[name]
    key = p.get("id", "")
    if (
        type(key) != str
        or len(key) > 80
        or (key and not key.replace("-", "").isalnum())
    ):
        raise ValueError()
    config = db.execute("SELECT * FROM config").fetchone()
    admin = name == "operator"

    def audit(event):
        db.execute("INSERT INTO audit VALUES(?,?,?,?)", (time.time(), name, key, event))

    if op in ("configure", "access", "revise", "metrics", "migrate"):
        require(admin)
        if op == "configure":
            w = p.get("writes", config["writes"])
            c = p.get("canary", config["canary"])
            if w not in (0, 1) or type(c) != int or not 0 <= c <= 100:
                raise ValueError()
            db.execute("UPDATE config SET writes=?,canary=?", (w, c))
        if op == "access":
            require(p["actor"] in ("ana", "bia", "sul") and type(p["enabled"]) == bool)
            db.execute(
                "UPDATE users SET enabled=?,epoch=epoch+1 WHERE name=?",
                (p["enabled"], p["actor"]),
            )
        if op == "revise":
            s = json.loads(
                db.execute("SELECT body FROM sources WHERE project='A'").fetchone()[0]
            )
            s["revision"] = uuid.uuid4().hex
            s["rows"][-1]["value"] += 1
            db.execute("UPDATE sources SET body=? WHERE project='A'", (encode(s),))
        if op == "migrate":
            require(
                not db.execute("SELECT 1 FROM effects WHERE id=?", (key,)).fetchone()
            )
            row = db.execute("SELECT * FROM plans WHERE id=?", (key,)).fetchone()
            require(row and row["version"] == 2 and row["approved"] >= 0)
            body = json.loads(row["body"])
            body.update(version=1, nonce=uuid.uuid4().hex)
            db.execute(
                "UPDATE plans SET version=1,approved=0,body=?,hash=? WHERE id=?",
                (encode(body), digest(body), key),
            )
        audit(op)
        return dict(
            **dict(db.execute("SELECT writes,canary FROM config").fetchone()),
            effects=db.execute("SELECT count(*) FROM effects").fetchone()[0],
            approved_without_receipt=db.execute(
                "SELECT count(*) FROM plans WHERE approved=1 AND id NOT IN (SELECT id FROM effects)"
            ).fetchone()[0],
        )
    if op == "source":
        require(name not in ("worker", "operator"))
        s = json.loads(
            db.execute(
                "SELECT body FROM sources WHERE project=?", (project,)
            ).fetchone()[0]
        )
        if not set(s["areas"]) <= set(areas):
            return dict(status="review", reason="scope_incomplete")
        return dict(source=s, areas=areas)
    if not key:
        raise ValueError()
    plan = db.execute("SELECT * FROM plans WHERE id=?", (key,)).fetchone()
    if op == "prepare" and not plan:
        require(name == "ana")
        s = json.loads(
            db.execute(
                "SELECT body FROM sources WHERE project=?", (project,)
            ).fetchone()[0]
        )
        require(p["snapshot"] == digest(s))
        # Independently regenerate the canonical display. A policy cannot write arbitrary content.
        canonical = investigate(s, p["question"], project, areas)
        require(canonical["status"] == "preview")
        report = canonical["report"]
        require(p["verdict"] == report["verdict"] and p["claims"] == report["claims"])
        if type(p.get("note", "")) != str or len(p.get("note", "")) > 300:
            raise ValueError()
        version = 2 if int(digest(key)[:8], 16) % 100 < config["canary"] else 1
        expiry = int(time.time()) + 900
        body = dict(
            operation=key,
            actor=name,
            destination=project,
            action="save_recommendation",
            snapshot=digest(s),
            epoch=user["epoch"],
            expires=expiry,
            version=version,
            report=report,
            note=p.get("note", ""),
        )
        db.execute(
            "INSERT INTO plans VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                key,
                name,
                project,
                digest(p),
                encode(body),
                digest(body),
                user["epoch"],
                expiry,
                0,
                version,
            ),
        )
        audit("prepared")
        return dict(preview=body, hash=digest(body), approved=0)
    require(
        plan
        and (
            admin or (plan["project"] == project and name in (plan["actor"], "worker"))
        )
    )
    effect = db.execute("SELECT * FROM effects WHERE id=?", (key,)).fetchone()
    if op == "settle":
        require(admin and p.get("hash") == plan["hash"])
        if effect:
            require(effect["hash"] == plan["hash"])
            audit("operator_confirmed")
            return dict(status="confirmed", **receipt(effect))
        # Fence later writers in the very transaction that established absence.
        db.execute("UPDATE plans SET approved=-1 WHERE id=?", (key,))
        audit("operator_closed_without_effect")
        return dict(status="closed", hash=plan["hash"])
    if op == "lookup":
        require(admin or name == "worker" or name == plan["actor"])
        audit("lookup")
        return (
            dict(status="absent")
            if not effect
            else dict(status="confirmed", **receipt(effect))
        )
    require(not admin)
    if op == "cancel":
        require(name == plan["actor"])
        if effect:
            return dict(status="already_saved", **receipt(effect))
        db.execute("UPDATE plans SET approved=-1 WHERE id=?", (key,))
        audit("cancelled")
        return dict(status="cancelled")
    if op == "dispatch" and effect:
        require(name == "worker" and p.get("hash") == effect["hash"])
        return dict(status="confirmed", **receipt(effect))
    owner = db.execute("SELECT * FROM users WHERE name=?", (plan["actor"],)).fetchone()
    s = json.loads(
        db.execute("SELECT body FROM sources WHERE project=?", (project,)).fetchone()[0]
    )
    body = json.loads(plan["body"])
    require(
        owner["enabled"]
        and owner["epoch"] == plan["epoch"]
        and plan["approved"] >= 0
        and plan["expires"] > time.time()
        and body["snapshot"] == digest(s)
        and digest(body) == plan["hash"]
        and not effect
    )
    if op in ("prepare", "show"):
        require(name == plan["actor"])
        if op == "prepare" and digest(p) != plan["intent"]:
            raise ValueError("conflict")
        return dict(preview=body, hash=plan["hash"], approved=plan["approved"])
    require(hmac.compare_digest(p["hash"], plan["hash"]))
    if op == "approve":
        require(name == plan["actor"])
        db.execute("UPDATE plans SET approved=1 WHERE id=?", (key,))
        audit("approved")
        return dict(status="approved", hash=plan["hash"])
    require(op == "dispatch" and name == "worker" and plan["approved"] == 1)
    if not config["writes"]:
        return dict(status="paused")
    db.execute(
        "INSERT INTO effects VALUES(?,?,?,?,?)",
        (key, plan["hash"], plan["body"], uuid.uuid4().hex, plan["version"]),
    )
    audit("saved")
    return dict(
        status="confirmed",
        **receipt(db.execute("SELECT * FROM effects WHERE id=?", (key,)).fetchone()),
    )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.connection.settimeout(5)
        try:
            n = int(self.headers.get("Content-Length", "-1"))
            if not 0 < n <= 65536:
                raise ValueError()
            auth_header = self.headers.get("Authorization", "")
            require(auth_header.startswith("Bearer "))
            payload = json.loads(self.rfile.read(n))
            if type(payload) != dict:
                raise ValueError()
            op = self.path.strip("/")
            with transaction(self.server.db) as db:
                result = handle(db, auth_header[7:], op, payload)
            if (
                self.server.faults
                and op == "dispatch"
                and self.headers.get("X-Lab-Lose") == "1"
                and result["status"] == "confirmed"
            ):
                self.close_connection = True
                return
            code = 200
        except PermissionError:
            code, result = 403, dict(error="denied")
        except (ValueError, TypeError, KeyError, RecursionError):
            code, result = 400, dict(error="invalid or conflicting request")
        except sqlite3.Error:
            code, result = 503, dict(error="storage unavailable")
        body = encode(result).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def server(path, port=0, faults=False):
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    httpd.db = path
    httpd.faults = faults
    return httpd


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--port", type=int, default=18761)
    p.add_argument("--lab-faults", action="store_true")
    a = p.parse_args()
    path = a.folder / "service.sqlite"
    if not path.is_file():
        p.error("initialize first")
    with server(path, a.port, a.lab_faults) as httpd:
        print("127.0.0.1", httpd.server_port, flush=True)
        httpd.serve_forever()
