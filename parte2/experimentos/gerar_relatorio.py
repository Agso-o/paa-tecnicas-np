#!/usr/bin/env python3
"""Gera tabelas CSV/Markdown e graficos SVG dos resultados do benchmark."""
import argparse
import csv
import html
import json
import math
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
ALGORITMOS = ("ingenua", "gulosa", "dp")
ROTULOS = {"ingenua": "Ingenua", "gulosa": "Gulosa", "dp": "DP"}
CORES = {"ingenua": "#d95f59", "gulosa": "#e6a23c", "dp": "#4c78a8"}


def carregar(caminho):
    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados.get("resultados"), list) or not dados["resultados"]:
        raise ValueError(f"{caminho}: campo 'resultados' ausente ou vazio")
    return dados


def agregar(arquivos):
    grupos = {}
    for rotulo, dados in arquivos:
        for item in dados["resultados"]:
            chave = (rotulo, item["grupo"])
            grupos.setdefault(chave, []).append(item)

    linhas = []
    for (conjunto, grupo), itens in grupos.items():
        linha = {
            "conjunto": conjunto,
            "grupo": grupo,
            "instancias": len(itens),
        }
        for algoritmo in ALGORITMOS:
            execucoes = [item["execucoes"][algoritmo] for item in itens]
            linha[f"{algoritmo}_ok"] = sum(e["status"] == "ok" for e in execucoes)
            linha[f"{algoritmo}_tle"] = sum(
                e["status"] == "tempo_excedido" for e in execucoes)
            linha[f"{algoritmo}_puladas"] = sum(
                e["status"] == "pulado" for e in execucoes)
            tempos = [e["tempo_ms"] for e in execucoes
                      if e["status"] == "ok" and e["tempo_ms"] is not None]
            linha[f"{algoritmo}_media_ms"] = (
                sum(tempos) / len(tempos) if tempos else None)

        excessos = [item["excesso_gulosa"] for item in itens
                    if item.get("excesso_gulosa") is not None]
        linha["gulosa_nao_otima"] = sum(excesso != 0 for excesso in excessos)
        linha["gulosa_nao_otima_pct"] = (
            100 * linha["gulosa_nao_otima"] / len(excessos) if excessos else None)
        linha["maior_excesso"] = max(excessos) if excessos else None
        linhas.append(linha)
    return linhas


def formatar_numero(valor, casas=3):
    if valor is None:
        return "—"
    return f"{valor:.{casas}f}"


def salvar_tabelas(linhas, pasta):
    campos = [
        "conjunto", "grupo", "instancias",
        "ingenua_ok", "ingenua_tle", "ingenua_puladas", "ingenua_media_ms",
        "gulosa_ok", "gulosa_tle", "gulosa_puladas", "gulosa_media_ms",
        "dp_ok", "dp_tle", "dp_puladas", "dp_media_ms",
        "gulosa_nao_otima", "gulosa_nao_otima_pct", "maior_excesso",
    ]
    with (pasta / "tabela_experimentos.csv").open(
            "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)

    colunas = [
        ("conjunto", "Conjunto"), ("grupo", "Grupo"), ("instancias", "Casos"),
        ("ingenua_media_ms", "Ingenua (ms)"), ("ingenua_tle", "TLE"),
        ("ingenua_puladas", "Puladas"), ("gulosa_media_ms", "Gulosa (ms)"),
        ("dp_media_ms", "DP (ms)"), ("gulosa_nao_otima", "Gulosa nao otima"),
        ("gulosa_nao_otima_pct", "Nao otima (%)"), ("maior_excesso", "Maior excesso"),
    ]
    linhas_md = [
        "# Resultados dos experimentos", "",
        "Tempos medios em milissegundos, calculados somente sobre execucoes "
        "concluidas; casos em TLE ou pulados nao entram na media. "
        "A coluna de excesso compara a resposta gulosa com a DP.", "",
        "| " + " | ".join(titulo for _, titulo in colunas) + " |",
        "| " + " | ".join("---" for _ in colunas) + " |",
    ]
    for linha in linhas:
        celulas = []
        for chave, _ in colunas:
            valor = linha.get(chave)
            if chave.endswith("_media_ms"):
                valor = formatar_numero(valor)
            elif chave == "gulosa_nao_otima_pct":
                valor = formatar_numero(valor, 1)
            elif valor is None:
                valor = "—"
            celulas.append(str(valor))
        linhas_md.append("| " + " | ".join(celulas) + " |")
    (pasta / "tabela_experimentos.md").write_text(
        "\n".join(linhas_md) + "\n", encoding="utf-8")


def svg_inicio(titulo, descricao, largura=1000, altura=560):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#253247}'
        '.titulo{font-size:23px;font-weight:bold}.eixo{font-size:13px}'
        '.rotulo{font-size:12px}.grade{stroke:#d9e0e8;stroke-width:1}'
        '.legenda{font-size:13px}</style>',
        f'<text x="50" y="38" class="titulo">{html.escape(titulo)}</text>',
        f'<text x="50" y="62" class="eixo">{html.escape(descricao)}</text>',
    ]


def texto(x, y, valor, classe="rotulo", ancora="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{classe}" '
            f'text-anchor="{ancora}">{html.escape(str(valor))}</text>')


def escala_log(valor, minimo, maximo, topo, base):
    valor = max(minimo, min(maximo, valor))
    fracao = (math.log10(valor) - math.log10(minimo)) / (
        math.log10(maximo) - math.log10(minimo))
    return base - fracao * (base - topo)


def salvar_grafico_tempos(linhas, caminho):
    largura, altura = 1000, 560
    esquerda, direita, topo, base = 100, 960, 105, 430
    dados = [linha for linha in linhas if any(
        linha[f"{algoritmo}_media_ms"] is not None for algoritmo in ALGORITMOS)]
    valores = [linha[f"{algoritmo}_media_ms"] for linha in dados
               for algoritmo in ALGORITMOS
               if linha[f"{algoritmo}_media_ms"] is not None]
    maximo = max(10, max(valores, default=10))
    minimo = max(0.1, min(valores, default=0.1))
    maximo = 10 ** math.ceil(math.log10(maximo))
    minimo = 10 ** math.floor(math.log10(minimo))
    elementos = svg_inicio(
        "Tempo medio por algoritmo e conjunto",
        "Escala logaritmica; medias apenas das execucoes concluidas (ms).",
        largura, altura)

    potencias = [10 ** expoente for expoente in range(
        math.floor(math.log10(minimo)), math.ceil(math.log10(maximo)) + 1)]
    for valor in potencias:
        y = escala_log(valor, minimo, maximo, topo, base)
        elementos.append(f'<line x1="{esquerda}" y1="{y:.1f}" '
                         f'x2="{direita}" y2="{y:.1f}" class="grade"/>')
        elementos.append(texto(esquerda - 12, y + 4, f"{valor:g}", ancora="end"))
    elementos.append(
        f'<line x1="{esquerda}" y1="{topo}" x2="{esquerda}" y2="{base}" '
        'stroke="#64748b"/>')
    elementos.append(
        f'<line x1="{esquerda}" y1="{base}" x2="{direita}" y2="{base}" '
        'stroke="#64748b"/>')

    slot = (direita - esquerda) / max(1, len(dados))
    largura_barra = min(42, slot * 0.22)
    for indice, linha in enumerate(dados):
        centro = esquerda + (indice + 0.5) * slot
        for deslocamento, algoritmo in zip((-1, 0, 1), ALGORITMOS):
            valor = linha[f"{algoritmo}_media_ms"]
            x = centro + deslocamento * largura_barra - largura_barra / 2
            if valor is None:
                continue
            y = escala_log(valor, minimo, maximo, topo, base)
            elementos.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{largura_barra - 2:.1f}" '
                f'height="{base - y:.1f}" fill="{CORES[algoritmo]}"/>')
            elementos.append(texto(x + largura_barra / 2 - 1, y - 5,
                                   f"{valor:.1f}"))
        elementos.append(texto(centro, base + 22,
                               f"{linha['conjunto']}/{linha['grupo']}"))

    for indice, algoritmo in enumerate(ALGORITMOS):
        x = 340 + indice * 150
        elementos.append(
            f'<rect x="{x}" y="500" width="14" height="14" '
            f'fill="{CORES[algoritmo]}"/>')
        elementos.append(texto(x + 22, 512, ROTULOS[algoritmo],
                               classe="legenda", ancora="start"))
    elementos.append("</svg>")
    caminho.write_text("\n".join(elementos), encoding="utf-8")


def salvar_grafico_gulosa(linhas, caminho):
    largura, altura = 1000, 520
    esquerda, direita, topo, base = 100, 950, 105, 420
    dados = [linha for linha in linhas if linha["gulosa_nao_otima_pct"] is not None]
    elementos = svg_inicio(
        "Frequencia de respostas gulosas nao otimas",
        "Percentual de instancias em que gulosa usou mais blocos que DP.",
        largura, altura)
    for valor in range(0, 101, 20):
        y = base - valor / 100 * (base - topo)
        elementos.append(f'<line x1="{esquerda}" y1="{y:.1f}" '
                         f'x2="{direita}" y2="{y:.1f}" class="grade"/>')
        elementos.append(texto(esquerda - 12, y + 4, f"{valor}%", ancora="end"))
    elementos.append(
        f'<line x1="{esquerda}" y1="{base}" x2="{direita}" y2="{base}" '
        'stroke="#64748b"/>')
    slot = (direita - esquerda) / max(1, len(dados))
    largura_barra = min(100, slot * 0.58)
    for indice, linha in enumerate(dados):
        centro = esquerda + (indice + 0.5) * slot
        percentual = linha["gulosa_nao_otima_pct"]
        y = base - percentual / 100 * (base - topo)
        elementos.append(
            f'<rect x="{centro - largura_barra / 2:.1f}" y="{y:.1f}" '
            f'width="{largura_barra:.1f}" height="{base - y:.1f}" '
            f'fill="{CORES["gulosa"]}"/>')
        elementos.append(texto(centro, y - 7, f"{percentual:.1f}%"))
        elementos.append(texto(centro, base + 22,
                               f"{linha['conjunto']}/{linha['grupo']}"))
    elementos.append(
        f'<line x1="{esquerda}" y1="{topo}" x2="{esquerda}" y2="{base}" '
        'stroke="#64748b"/>')
    elementos.append("</svg>")
    caminho.write_text("\n".join(elementos), encoding="utf-8")


def salvar_grafico_crescimento(dados, caminho):
    largura, altura = 1000, 560
    esquerda, direita, topo, base = 100, 950, 105, 430
    pontos = [item for item in dados["resultados"]
              if item["grupo"] == "exponencial"]
    pontos.sort(key=lambda item: item["m"])
    elementos = svg_inicio(
        "Crescimento da solucao ingenua",
        "Instancias exponenciais por M; execucao ingenua limitada a 5 s.",
        largura, altura)
    minimo, maximo = 1, 5000
    for valor in (1, 10, 100, 1000, 5000):
        y = escala_log(valor, minimo, maximo, topo, base)
        elementos.append(f'<line x1="{esquerda}" y1="{y:.1f}" '
                         f'x2="{direita}" y2="{y:.1f}" class="grade"/>')
        etiqueta = f"{valor / 1000:g} s" if valor >= 1000 else f"{valor} ms"
        elementos.append(texto(esquerda - 12, y + 4, etiqueta, ancora="end"))
    elementos.append(
        f'<line x1="{esquerda}" y1="{base}" x2="{direita}" y2="{base}" '
        'stroke="#64748b"/>')
    elementos.append(
        f'<line x1="{esquerda}" y1="{topo}" x2="{esquerda}" y2="{base}" '
        'stroke="#64748b"/>')
    maior_m = max((item["m"] for item in pontos), default=1)

    for algoritmo in ALGORITMOS:
        coordenadas = []
        for item in pontos:
            execucao = item["execucoes"][algoritmo]
            if execucao["status"] == "ok" and execucao["tempo_ms"] is not None:
                tempo = execucao["tempo_ms"]
            elif algoritmo == "ingenua" and execucao["status"] == "tempo_excedido":
                tempo = maximo
            else:
                continue
            x = esquerda + (item["m"] / maior_m) * (direita - esquerda)
            y = escala_log(tempo, minimo, maximo, topo, base)
            coordenadas.append((x, y, item["m"], execucao["status"]))
        for x, y, _, _ in coordenadas:
            elementos.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" '
                f'fill="{CORES[algoritmo]}"/>')
        if algoritmo == "ingenua":
            for x, y, _, status in coordenadas:
                if status == "tempo_excedido":
                    elementos.append(
                        f'<path d="M{x - 5:.1f},{y - 5:.1f} '
                        f'L{x + 5:.1f},{y + 5:.1f} M{x + 5:.1f},{y - 5:.1f} '
                        f'L{x - 5:.1f},{y + 5:.1f}" stroke="#8b1e1e" '
                        'stroke-width="2"/>')

    for valor in (0, 10, 20, 30, 40):
        x = esquerda + valor / maior_m * (direita - esquerda)
        elementos.append(texto(x, base + 22, valor))
    elementos.append(texto((esquerda + direita) / 2, base + 50, "Valor de M",
                           classe="eixo"))
    for indice, algoritmo in enumerate(ALGORITMOS):
        x = 315 + indice * 150
        elementos.append(
            f'<circle cx="{x}" cy="500" r="5" fill="{CORES[algoritmo]}"/>')
        elementos.append(texto(x + 14, 504, ROTULOS[algoritmo],
                               classe="legenda", ancora="start"))
    elementos.append(texto(760, 504, "× TLE ingenua", classe="legenda",
                           ancora="start"))
    elementos.append("</svg>")
    caminho.write_text("\n".join(elementos), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--benchmark", type=Path,
        default=AQUI / "resultados" / "benchmark.json")
    parser.add_argument(
        "--udebug", type=Path,
        default=AQUI / "resultados" / "udebug.json")
    parser.add_argument(
        "--saida", type=Path,
        default=RAIZ / "relatorio" / "experimentos")
    args = parser.parse_args()

    benchmark = carregar(args.benchmark)
    udebug = carregar(args.udebug)
    arquivos = [("Geradas", benchmark), ("uDebug", udebug)]
    linhas = agregar(arquivos)
    args.saida.mkdir(parents=True, exist_ok=True)
    salvar_tabelas(linhas, args.saida)
    salvar_grafico_tempos(linhas, args.saida / "tempos.svg")
    salvar_grafico_gulosa(linhas, args.saida / "gulosa-nao-otima.svg")
    salvar_grafico_crescimento(benchmark, args.saida / "crescimento-ingenua.svg")
    print(f"Tabelas e graficos salvos em {args.saida}")


if __name__ == "__main__":
    main()
