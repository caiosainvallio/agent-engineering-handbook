"""Versioned evidence for a resumed investigation. Scope is supplied by a trusted caller."""

import json
from .data import digest, fixture, search
from .planner import investigate


class Library:
    def __init__(self):
        self.documents = {}
        self.cache = {}
        self.access = {}
        self.epoch = {}

    def grant(self, user, project, areas):
        self.access[user] = (project, tuple(sorted(areas)))
        self.epoch[user] = self.epoch.get(user, 0) + 1
        self.cache = {k: v for k, v in self.cache.items() if k[0] != user}

    def replace(self, project, revision, source, passages):
        previous = self.documents.get(project)
        if previous and revision <= previous[0]:
            raise ValueError("revisão antiga")
        if source["project"] != project:
            raise PermissionError("escopo")
        self.documents[project] = (
            revision,
            json.loads(json.dumps(source)),
            dict(passages),
        )
        self.cache = {k: v for k, v in self.cache.items() if k[1] != project}

    def query(self, user, question, method="aliases"):
        if user not in self.access:
            raise PermissionError("acesso")
        project, areas = self.access[user]
        rev, source, passages = self.documents[project]
        if not set(source["areas"]) <= set(areas):
            raise PermissionError("cobertura restrita")
        key = (user, project, self.epoch[user], rev, digest(question), method)
        if key not in self.cache:
            ids = (
                semantic(passages, question)
                if method == "lsa"
                else search(passages, question, method)
            )
            # Only a matching authoritative definition permits the calculation.
            if "metric" not in ids[:2]:
                result = {"status": "review", "reason": "definition_missing"}
            else:
                result = investigate(source, question, project, areas)
            self.cache[key] = dict(
                result=result, selected=ids[:2], revision=rev, epoch=self.epoch[user]
            )
        return json.loads(json.dumps(self.cache[key]))

    def resume(self, user, question, checkpoint):
        fresh = self.query(user, question)
        if any(fresh[k] != checkpoint.get(k) for k in ("revision", "epoch")):
            return dict(status="review", reason="revalidate", current=fresh)
        return fresh


def semantic(passages, question):
    # Optional latent semantic analysis over the authorized corpus, fitted afresh for the lab.
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.metrics.pairwise import cosine_similarity

    if not passages:
        return []
    keys = sorted(passages)
    vector = TfidfVectorizer()
    matrix = vector.fit_transform([passages[k] for k in keys])
    if min(matrix.shape) < 3:
        return search(passages, question)
    model = TruncatedSVD(n_components=2, random_state=17)
    docs = model.fit_transform(matrix)
    query = model.transform(vector.transform([question]))
    scores = cosine_similarity(query, docs)[0]
    return [
        keys[i]
        for i in sorted(range(len(keys)), key=lambda i: -scores[i])
        if scores[i] > 0.15
    ]


def exercise(lsa=False):
    lib = Library()
    lib.grant("ana", "A", ["Norte", "Sul"])
    src = fixture()
    docs = {
        "metric": "inscrições por área",
        "glossary": "cadastros inscrições registros",
        "jobs": "atraso da origem",
        "lineage": "origem atraso publicação",
    }
    lib.replace("A", 1, src, docs)
    q = "Cadastros 2026-05-05 e 2026-05-10"
    methods = ["exact", "aliases"] + (["lsa"] if lsa else [])
    hits = {k: lib.query("ana", q, k)["selected"] for k in methods}
    first = lib.query("ana", q)
    checkpoint = {k: first[k] for k in ("revision", "epoch")}
    src["rows"][-1]["value"] = 16
    src["revision"] = "catalog-2"
    lib.replace("A", 2, src, docs)
    resumed = lib.resume("ana", q, checkpoint)
    if resumed["reason"] != "revalidate":
        raise AssertionError("stale summary")
    lib.replace("A", 3, src, {})
    if lib.query("ana", q)["result"]["status"] != "review":
        raise AssertionError("withdrawal")
    lib.grant("ana", "A", [])
    try:
        lib.resume("ana", q, checkpoint)
    except PermissionError:
        pass
    else:
        raise AssertionError("revocation")
    return dict(
        top_two=hits,
        before=first["result"]["report"]["totals"],
        after=resumed["current"]["result"]["report"]["totals"],
        withdrawn=True,
        revoked=True,
    )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--lsa", action="store_true")
    print(json.dumps(exercise(p.parse_args().lsa), indent=2))
