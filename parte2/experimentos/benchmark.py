#!/usr/bin/env python3
"""Compila e compara as solucoes ingenua, gulosa e DP do problema 1034."""
import argparse
import json
import os
import platform
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
FONTES = {
    "ingenua": RAIZ / "parte1" / "festival-de-estatuas-de-gelo-ineficiente.cpp",
    "gulosa": RAIZ / "parte2" / "festival-guloso.cpp",
    "dp": RAIZ / "parte1" / "festival-de-estatuas-de-gelo.cpp",
}


def compilar(pasta):
    binarios = {}
    for nome, fonte in FONTES.items():
        binario = Path(pasta) / (nome + (".exe" if os.name == "nt" else ""))
        subprocess.run(["g++", "-O2", "-std=c++17", str(fonte), "-o", str(binario)],
                       check=True)
        binarios[nome] = binario
    return binarios


def carregar(caminho):
    """Le instancias em JSON (gerador) ou TXT no formato do problema (uDebug)."""
    texto = caminho.read_text(encoding="utf-8-sig")
    if caminho.suffix.lower() != ".txt":
        return json.loads(texto)
    try:
        numeros = iter([int(x) for x in texto.split()])
        instancias = []
        for i in range(1, next(numeros) + 1):
            n, m = next(numeros), next(numeros)
            blocos = [next(numeros) for _ in range(n)]
            instancias.append({"id": i, "grupo": caminho.stem, "n": n, "m": m,
                               "blocos": blocos})
    except (ValueError, StopIteration):
        raise SystemExit(f"{caminho}: entrada incompleta ou com texto nao numerico")
    if next(numeros, None) is not None:
        raise SystemExit(f"{caminho}: ha numeros sobrando apos o ultimo caso")
    return {"seed": None, "instancias": instancias}


def executar(binario, instancia, limite, repeticoes):
    entrada = (f"1\n{instancia['n']} {instancia['m']}\n"
               f"{' '.join(map(str, instancia['blocos']))}\n")
    tempos = []
    for _ in range(repeticoes):
        inicio = time.perf_counter()
        try:
            r = subprocess.run([str(binario)], input=entrada, capture_output=True,
                               text=True, timeout=limite)
        except subprocess.TimeoutExpired:
            return {"status": "tempo_excedido", "resposta": None, "tempo_ms": None}
        tempos.append((time.perf_counter() - inicio) * 1000)
        if r.returncode != 0:
            return {"status": "erro", "resposta": None, "tempo_ms": None}
    return {"status": "ok", "resposta": int(r.stdout),
            "tempo_ms": round(statistics.median(tempos), 3)}


def resumir(resultados):
    resumo = {}
    for grupo in dict.fromkeys(r["grupo"] for r in resultados):
        itens = [r for r in resultados if r["grupo"] == grupo]
        dados = {"instancias": len(itens)}
        for nome in FONTES:
            execs = [r["execucoes"][nome] for r in itens]
            tempos = [e["tempo_ms"] for e in execs if e["status"] == "ok"]
            dados[nome] = {
                status: sum(e["status"] == status for e in execs)
                for status in ("ok", "tempo_excedido", "erro", "pulado")
            }
            dados[nome]["tempo_medio_ms"] = (
                round(statistics.mean(tempos), 3) if tempos else None)
        dados["gulosa_nao_otima"] = sum(r["excesso_gulosa"] not in (None, 0) for r in itens)
        dados["maior_excesso_gulosa"] = max(
            (r["excesso_gulosa"] for r in itens if r["excesso_gulosa"] is not None),
            default=None)
        resumo[grupo] = dados
    return resumo


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--entrada", type=Path, default=AQUI / "entradas" / "instancias.json")
    p.add_argument("--saida", type=Path, default=AQUI / "resultados" / "benchmark.json")
    p.add_argument("--limite", type=float, default=5.0, help="segundos por execucao")
    p.add_argument("--repeticoes", type=int, default=3)
    p.add_argument("--m-max-ingenua", type=int, default=100,
                   help="acima desse M a ingenua nao e executada")
    a = p.parse_args()

    instancias = carregar(a.entrada)
    resultados = []
    with tempfile.TemporaryDirectory() as pasta:
        binarios = compilar(pasta)
        total = len(instancias["instancias"])
        for i, inst in enumerate(instancias["instancias"], 1):
            execs = {}
            for nome, binario in binarios.items():
                if nome == "ingenua" and inst["m"] > a.m_max_ingenua:
                    execs[nome] = {"status": "pulado", "resposta": None, "tempo_ms": None}
                else:
                    execs[nome] = executar(binario, inst, a.limite, a.repeticoes)

            otimo = execs["dp"]["resposta"]
            gulosa = execs["gulosa"]["resposta"]
            ingenua = execs["ingenua"]["resposta"]
            excesso = None if None in (otimo, gulosa) else gulosa - otimo
            if ingenua is not None and otimo is not None and ingenua != otimo:
                print(f"AVISO: ingenua e DP divergem na instancia {inst['id']}")
            resultados.append({**inst, "execucoes": execs, "excesso_gulosa": excesso})
            print(f"[{i}/{total}] {inst['grupo']} M={inst['m']}", flush=True)

    saida = {
        "configuracao": {"seed": instancias["seed"], "limite_s": a.limite,
                         "repeticoes": a.repeticoes,
                         "m_max_ingenua": a.m_max_ingenua,
                         "sistema": platform.platform()},
        "resumo": resumir(resultados),
        "resultados": resultados,
    }
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    a.saida.write_text(json.dumps(saida, indent=2), encoding="utf-8")
    print(f"Resultados salvos em {a.saida}")


if __name__ == "__main__":
    main()
