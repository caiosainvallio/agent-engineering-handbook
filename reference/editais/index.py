"""Small exact-text index. Replace all derived sections in the same transaction."""

from .store import scope, tx
from .policy import digest


def ingest(path, actor, document, version, sections):
    if (
        type(version) is not int
        or version < 1
        or type(document) is not str
        or not document
        or type(sections) is not list
        or not all(type(x) is str for x in sections)
    ):
        raise ValueError("entrada inválida")
    sections = [s.strip() for s in sections if s.strip()]
    fingerprint = digest(sections)
    with tx(path) as db:
        project = scope(db, actor)
        old = db.execute(
            "SELECT rev,fingerprint FROM documents WHERE project=? AND doc=?",
            (project, document),
        ).fetchone()
        if old and version <= old[0]:
            if (version, fingerprint) == tuple(old):
                return "unchanged"
            raise ValueError("revisão antiga ou conflitante")
        db.execute(
            "DELETE FROM sections WHERE project=? AND doc=?", (project, document)
        )
        db.executemany(
            "INSERT INTO sections VALUES(?,?,?,?,?)",
            [(project, document, version, i, s) for i, s in enumerate(sections)],
        )
        db.execute(
            "INSERT OR REPLACE INTO documents VALUES(?,?,?,?)",
            (project, document, version, fingerprint),
        )
    return "indexed" if sections else "withdrawn"


def search(path, actor, term):
    if not term.strip():
        raise ValueError("termo ausente")
    with tx(path) as db:
        return [
            dict(r)
            for r in db.execute(
                "SELECT doc,rev,position,body FROM sections WHERE project=? AND instr(body,?)>0 "
                "ORDER BY doc,position",
                (scope(db, actor), term),
            )
        ]


if __name__ == "__main__":
    import tempfile
    from pathlib import Path
    from .store import init

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "docs.sqlite"
        init(path)
        for rev, sections in [
            (1, ["Prazo antigo", "Anexo revogado"]),
            (2, ["Prazo novo"]),
            (3, []),
        ]:
            print(
                rev,
                ingest(path, "ana", "edital", rev, sections),
                search(path, "ana", "Prazo"),
                search(path, "ana", "Anexo"),
            )
