#!/usr/bin/env python3
"""Compara localmente as versoes ineficientes e otimizadas de 1088 e 2095."""
import argparse
import csv
import json
import math
import platform
import random
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA_PADRAO = RAIZ / "parte1" / "experimentos"
FONTES = {
    "1088": {
        "ineficiente": RAIZ / "parte1" / "bolhas-e-baldes-ineficiente.cpp",
        "otima": RAIZ / "parte1" / "bolhas-e-baldes.cpp",
    },
    "2095": {
        "ineficiente": RAIZ / "parte1" / "guerra-ineficiente.cpp",
        "otima": RAIZ / "parte1" / "guerra.cpp",
    },
}
CORES = {"ineficiente": "#d95f59", "otima": "#4c78a8"}


def compilar(pasta):
    binarios = {}
    for problema, versoes in FONTES.items():
        binarios[problema] = {}
        for versao, fonte in versoes.items():
            executavel = Path(pasta) / f"{problema}-{versao}"
            subprocess.run(
                ["g++", "-O2", "-std=c++17", str(fonte), "-o", str(executavel)],
                check=True,
            )
            binarios[problema][versao] = executavel
    return binarios


def gerar_instancias(seed, tamanhos_1088, tamanhos_2095):
    rng = random.Random(seed)
    instancias = {"1088": [], "2095": []}
    for n in tamanhos_1088:
        instancias["1088"].append({
            "n": n,
            "tipo": "decrescente",
            "permutacao": list(range(n, 0, -1)),
        })
    for n in tamanhos_2095:
        instancias["2095"].append({
            "n": n,
            "inimigo": rng.sample(range(1, 10 * n + 1), n),
            "amigo": rng.sample(range(1, 10 * n + 1), n),
        })
    return instancias


def entrada_1088(instancia):
    valores = " ".join(map(str, instancia["permutacao"]))
    return f"{instancia['n']}\n{valores}\n0\n"


def entrada_2095(instancia):
    inimigo = " ".join(map(str, instancia["inimigo"]))
    amigo = " ".join(map(str, instancia["amigo"]))
    return f"{instancia['n']}\n{inimigo}\n{amigo}\n"


def executar(executavel, entrada, timeout):
    inicio = time.perf_counter()
    try:
        processo = subprocess.run(
            [str(executavel)],
            input=entrada,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "resposta": None, "tempo_ms": None}

    elapsed_ms = (time.perf_counter() - inicio) * 1000
    if processo.returncode != 0:
        raise RuntimeError(
            f"{executavel} terminou com codigo {processo.returncode}: "
            f"{processo.stderr.strip()}"
        )
    try:
        token = processo.stdout.strip().splitlines()[-1]
    except IndexError as erro:
        raise RuntimeError(
            f"saida inesperada de {executavel}: {processo.stdout!r}"
        ) from erro
    try:
        resposta = int(token)
    except ValueError:
        resposta = token
    return {"status": "ok", "resposta": resposta, "tempo_ms": elapsed_ms}


def medir(instancias, binarios, repeticoes, timeout):
    resultados = []
    for problema, casos in instancias.items():
        montar_entrada = entrada_1088 if problema == "1088" else entrada_2095
        for instancia in casos:
            entrada = montar_entrada(instancia)
            execucoes = {}
            for versao, executavel in binarios[problema].items():
                medidas = [
                    executar(executavel, entrada, timeout)
                    for _ in range(repeticoes)
                ]
                respostas = {m["resposta"] for m in medidas if m["status"] == "ok"}
                if len(respostas) > 1:
                    raise RuntimeError(
                        f"Respostas inconsistentes: problema {problema}, "
                        f"n={instancia['n']}, versao {versao}"
                    )
                if any(m["status"] != "ok" for m in medidas):
                    execucoes[versao] = {
                        "status": "timeout",
                        "resposta": None,
                        "tempo_mediano_ms": None,
                    }
                else:
                    execucoes[versao] = {
                        "status": "ok",
                        "resposta": respostas.pop(),
                        "tempo_mediano_ms": round(
                            statistics.median(m["tempo_ms"] for m in medidas), 3
                        ),
                    }

            if any(ex["status"] != "ok" for ex in execucoes.values()):
                correto = False
            else:
                correto = (
                    execucoes["ineficiente"]["resposta"]
                    == execucoes["otima"]["resposta"]
                )
            if not correto:
                raise RuntimeError(
                    f"Versoes divergiram ou houve timeout em {problema}, "
                    f"n={instancia['n']}: {execucoes}"
                )

            resultados.append({
                "problema": problema,
                **instancia,
                "execucoes": execucoes,
            })
            print(f"Problema {problema}, n={instancia['n']}: OK", flush=True)
    return resultados


def criar_linhas(resultados):
    linhas = []
    for item in resultados:
        ineficiente = item["execucoes"]["ineficiente"]["tempo_mediano_ms"]
        otima = item["execucoes"]["otima"]["tempo_mediano_ms"]
        linhas.append({
            "problema": item["problema"],
            "n": item["n"],
            "tipo": item.get("tipo", "aleatoria"),
            "ineficiente_ms": ineficiente,
            "otima_ms": otima,
            "aceleracao": ineficiente / otima if otima else None,
            "resposta": item["execucoes"]["otima"]["resposta"],
        })
    return linhas


def salvar_tabelas(linhas, pasta):
    campos = [
        "problema", "n", "tipo", "ineficiente_ms", "otima_ms",
        "aceleracao", "resposta",
    ]
    with (pasta / "tempos_parte1.csv").open(
        "w", newline="", encoding="utf-8"
    ) as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)

    md = [
        "# Experimentos locais — Parte 1",
        "",
        "Mediana do tempo por execução de processo, em milissegundos. "
        "As entradas de 1088 são permutações decrescentes (pior caso de "
        "trocas do Bubble Sort); as entradas de 2095 são geradas com semente "
        "fixa. O processo é iniciado a cada repetição, portanto os tempos "
        "pequenos incluem o custo de inicialização.",
        "",
        "| Problema | n | Entrada | Ineficiente (ms) | Otimizada (ms) | Aceleração |",
        "| --- | ---: | --- | ---: | ---: | ---: |",
    ]
    for linha in linhas:
        md.append(
            f"| {linha['problema']} | {linha['n']} | {linha['tipo']} | "
            f"{linha['ineficiente_ms']:.3f} | {linha['otima_ms']:.3f} | "
            f"{linha['aceleracao']:.2f}x |"
        )
    (pasta / "tempos_parte1.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def salvar_grafico(problema, linhas, caminho):
    dados = [linha for linha in linhas if linha["problema"] == problema]
    largura, altura = 760, 440
    esquerda, direita, topo, base = 85, 725, 85, 345
    valores = [
        valor
        for item in dados
        for valor in (item["ineficiente_ms"], item["otima_ms"])
        if valor is not None and valor > 0
    ]
    maximo = max(valores, default=1)
    minimo = min(valores, default=0.1)
    ymin = 10 ** int(__import__("math").floor(__import__("math").log10(minimo)))
    ymax = 10 ** int(__import__("math").ceil(__import__("math").log10(maximo)))
    if ymin == ymax:
        ymax *= 10

    def y(valor):
        valor = max(ymin, min(ymax, valor))
        frac = (math.log10(valor) - math.log10(ymin)) / (
            math.log10(ymax) - math.log10(ymin)
        )
        return base - frac * (base - topo)

    elementos = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#253247}'
        '.title{font-size:20px;font-weight:bold}.label{font-size:12px}'
        '.grid{stroke:#d9e0e8;stroke-width:1}</style>',
        f'<text x="{esquerda}" y="35" class="title">Problema {problema}: '
        'tempo por tamanho da entrada</text>',
        '<text x="85" y="58" class="label">Mediana (ms), eixo vertical logaritmico</text>',
    ]
    for potencia in range(int(math.log10(ymin)), int(math.log10(ymax)) + 1):
        valor = 10 ** potencia
        yy = y(valor)
        elementos.append(
            f'<line x1="{esquerda}" y1="{yy:.1f}" x2="{direita}" '
            f'y2="{yy:.1f}" class="grid"/>'
        )
        elementos.append(
            f'<text x="{esquerda - 10}" y="{yy + 4:.1f}" class="label" '
            f'text-anchor="end">{valor:g}</text>'
        )
    elementos.extend([
        f'<line x1="{esquerda}" y1="{topo}" x2="{esquerda}" y2="{base}" stroke="#64748b"/>',
        f'<line x1="{esquerda}" y1="{base}" x2="{direita}" y2="{base}" stroke="#64748b"/>',
    ])
    nmin = min(item["n"] for item in dados)
    nmax = max(item["n"] for item in dados)
    span = max(1, nmax - nmin)
    for item in dados:
        xx = esquerda + (item["n"] - nmin) / span * (direita - esquerda)
        for campo, versao in (("ineficiente_ms", "ineficiente"), ("otima_ms", "otima")):
            yy = y(item[campo])
            elementos.append(
                f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="5" fill="{CORES[versao]}"/>'
            )
        elementos.append(
            f'<text x="{xx:.1f}" y="{base + 20}" class="label" '
            f'text-anchor="middle">{item["n"]}</text>'
        )
    elementos.append(
        f'<text x="{(esquerda + direita) / 2}" y="{base + 44}" class="label" '
        'text-anchor="middle">Tamanho da entrada (n)</text>'
    )
    for indice, (versao, rotulo) in enumerate((
        ("ineficiente", "Ineficiente"),
        ("otima", "Otimizada"),
    )):
        xx = 270 + indice * 150
        elementos.append(
            f'<circle cx="{xx}" cy="415" r="5" fill="{CORES[versao]}"/>'
        )
        elementos.append(
            f'<text x="{xx + 12}" y="419" class="label">{rotulo}</text>'
        )
    elementos.append("</svg>")
    caminho.write_text("\n".join(elementos), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--repeticoes", type=int, default=5)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO)
    parser.add_argument(
        "--tamanhos-1088",
        type=int,
        nargs="+",
        default=[100, 500, 1000, 2000, 5000, 10000, 16000],
    )
    parser.add_argument(
        "--tamanhos-2095",
        type=int,
        nargs="+",
        default=[3, 4, 5, 6, 7, 8, 9, 10],
    )
    args = parser.parse_args()
    if args.repeticoes < 1 or args.timeout <= 0:
        parser.error("--repeticoes e --timeout devem ser positivos")

    instancias = gerar_instancias(
        args.seed, args.tamanhos_1088, args.tamanhos_2095
    )
    args.saida.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as pasta:
        binarios = compilar(pasta)
        resultados = medir(instancias, binarios, args.repeticoes, args.timeout)

    linhas = criar_linhas(resultados)
    saida = {
        "configuracao": {
            "seed": args.seed,
            "repeticoes": args.repeticoes,
            "timeout_s": args.timeout,
            "compilacao": "g++ -O2 -std=c++17",
            "sistema": platform.platform(),
        },
        "resultados": resultados,
    }
    (args.saida / "tempos_parte1.json").write_text(
        json.dumps(saida, indent=2), encoding="utf-8"
    )
    salvar_tabelas(linhas, args.saida)
    for problema in FONTES:
        salvar_grafico(
            problema, linhas, args.saida / f"tempos-{problema}.svg"
        )
    print(f"Resultados salvos em {args.saida}")


if __name__ == "__main__":
    main()
