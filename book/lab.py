"""Laboratório local. Execute com Python 3.11 ou posterior."""
from math import comb

VERSOES = (("Norte", 1), ("Sul", 1), ("Norte", 3), ("Sul", 2))


def resolver(linhas):
    atuais = {}
    for campus, versao in linhas:
        atuais[campus] = max(atuais.get(campus, 0), versao)
    return list(atuais.items())


def avaliar(saida):
    # Oráculo independente para a fixture fixa. Exige uma linha por campus.
    esperado = {"Norte": 3, "Sul": 2}
    if (not isinstance(saida, (list, tuple))
            or any(not isinstance(row, (list, tuple)) or len(row) != 2
                   or type(row[0]) is not str for row in saida)):
        return False
    return (len(saida) == len(esperado)
            and all(type(v) is int and esperado.get(c) == v for c, v in saida)
            and len(dict(saida)) == len(esperado))


def pass_k(n, c, k):
    if not (0 <= c <= n and 1 <= k <= n):
        raise ValueError("Exija 0 ≤ c ≤ n e 1 ≤ k ≤ n")
    return 1 - comb(n-c, k)/comb(n, k), comb(c, k)/comb(n, k)


if __name__ == "__main__":
    ref = resolver(VERSOES)
    casos = [ref, ref[::-1], [], [("Norte", 1), ("Sul", 2)], ref + ref[:1]]
    resultados = [avaliar(caso) for caso in casos]
    assert resultados == [True, True, False, False, False]
    print("Controles do verificador", resultados)
    print("Exemplo independente com 3 sucessos em 5 tentativas, k=2", pass_k(5, 3, 2))
