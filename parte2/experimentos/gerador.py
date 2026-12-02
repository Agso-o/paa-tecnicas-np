#!/usr/bin/env python3
"""Gera instancias do problema 1034 e salva em JSON."""
import argparse
import json
import random
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def blocos_aleatorios(rng, n, maior):
    """n comprimentos distintos entre 1 e maior, sempre incluindo o 1."""
    return [1] + sorted(rng.sample(range(2, maior + 1), n - 1))


def gerar(seed, quantidade):
    rng = random.Random(seed)
    instancias = []

    def adicionar(grupo, blocos, m):
        instancias.append({"id": len(instancias) + 1, "grupo": grupo,
                           "n": len(blocos), "m": m, "blocos": blocos})

    # Blocos fixos e M crescente: mostra o crescimento exponencial
    for m in range(5, 41):
        adicionar("exponencial", [1, 2, 3], m)

    # Pequenas aleatorias: a ingenua ainda consegue terminar
    for _ in range(quantidade):
        n = rng.randint(2, 5)
        adicionar("pequena", blocos_aleatorios(rng, n, 10), rng.randint(5, 25))

    # Grandes, nos limites do problema: gulosa x DP
    for m in (1_000, 10_000, 100_000, 1_000_000):
        for _ in range(quantidade):
            n = rng.randint(2, 25)
            adicionar("grande", blocos_aleatorios(rng, n, 100), m)

    # Contraexemplos conhecidos da gulosa
    adicionar("contraexemplo", [1, 3, 4], 6)
    adicionar("contraexemplo", [1, 5, 6], 10)
    adicionar("contraexemplo", [1, 15, 20], 30)

    return {"seed": seed, "instancias": instancias}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--quantidade", type=int, default=20,
                   help="instancias aleatorias por grupo/tamanho")
    p.add_argument("--saida", type=Path, default=AQUI / "entradas" / "instancias.json")
    a = p.parse_args()

    dados = gerar(a.seed, a.quantidade)
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    a.saida.write_text(json.dumps(dados, indent=2), encoding="utf-8")
    print(f"{len(dados['instancias'])} instancias salvas em {a.saida}")
