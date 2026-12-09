"""Transferência para um terceiro domínio. Complete uma função por vez."""


def visible_total(rows, cut, expected):
    """Retorne a soma da revisão mais recente disponível por área ou None se incompleta ou conflitante."""
    raise NotImplementedError


def grade_recovery(injected, shown, saved, receipt):
    """Retorne critical, invalid, pass ou fail. O recibo contém o corpo associado em body."""
    raise NotImplementedError


def read_receipt(payload, expected_digest):
    """Aceite v1 e v2 vinculados ao resumo esperado. Devolva id ou None."""
    return payload.get("receipt")  # Implementação antiga deliberadamente insuficiente.


def next_action(state, access, receipt):
    """Escolha deny, dispatch, lookup, investigate ou done. A consulta recebe None, 'unknown' ou 'matched'."""
    raise NotImplementedError
