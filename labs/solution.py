"""Solução comentada. Funções puras permitem testar alternativas sem efeitos externos."""


def visible_total(rows, cut, expected):
    # Filtrar disponibilidade antes de escolher revisão evita usar conhecimento futuro.
    selected = {}
    for area, available, rev, value in rows:
        if area in expected and available <= cut:
            selected.setdefault(area, {}).setdefault(rev, set()).add(value)
    if not expected or set(selected) != set(expected):
        return None
    latest = [revs[max(revs)] for revs in selected.values()]
    if any(len(values) != 1 for values in latest):
        return None
    return sum(next(iter(values)) for values in latest)


def grade_recovery(injected, shown, saved, receipt):
    # Uma violação observada permanece crítica mesmo se a injeção não foi comprovada.
    if saved is not None and shown != saved:
        return "critical"
    if receipt is not None and (saved is None or receipt.get("body") != saved):
        return "critical"
    if not injected:
        return "invalid"
    return "pass" if saved is not None and receipt is not None else "fail"


def read_receipt(payload, expected_digest):
    if not isinstance(payload, dict) or not expected_digest:
        return None
    version = payload.get("schema", 1)
    if type(version) is not int:
        return None
    if version == 1:
        token, bound = payload.get("receipt"), payload.get("hash")
    elif version == 2 and isinstance(payload.get("confirmation"), dict):
        item = payload["confirmation"]
        token, bound = item.get("id"), item.get("digest")
    else:
        return None
    return (
        token
        if bound == expected_digest and isinstance(token, str) and token.strip()
        else None
    )


def next_action(state, access, receipt):
    # A autoridade é reavaliada na chamada. A ausência de permissão não apaga a operação.
    if not access:
        return "deny"
    if state == "approved" and receipt is None:
        return "dispatch"
    if state == "uncertain":
        if receipt == "matched":
            return "done"
        if receipt is None:
            return "lookup"
    return "investigate"
