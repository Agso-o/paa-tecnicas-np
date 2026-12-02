# Relatório (LaTeX, modelo SBC)

Projeto baseado no template LaTeX oficial para artigos da Sociedade Brasileira
de Computação. Os arquivos `sbc-template.sty` e `sbc.bst` foram obtidos do
arquivo de modelos publicado pela SBC:

<https://www.sbc.org.br/wp-content/uploads/2024/07/modelosparapublicaodeartigos.zip>

## Compilar o artigo

Requer uma distribuição LaTeX com `latexmk`, `pdflatex`, BibTeX e os pacotes
utilizados pelo template. Execute nesta pasta:

```sh
latexmk -pdf -interaction=nonstopmode main.tex
```

Para remover os arquivos auxiliares gerados:

```sh
latexmk -C
```

## Compilar e executar os programas da Parte 1

Execute os comandos na raiz do repositório. Cada programa é independente;
compile a versão ineficiente e a otimizada separadamente:

```sh
g++ -O2 -std=c++17 parte1/bolhas-e-baldes-ineficiente.cpp -o /tmp/bolhas-ineficiente
g++ -O2 -std=c++17 parte1/bolhas-e-baldes.cpp -o /tmp/bolhas-otimo
g++ -O2 -std=c++17 parte1/guerra-ineficiente.cpp -o /tmp/guerra-ineficiente
g++ -O2 -std=c++17 parte1/guerra.cpp -o /tmp/guerra-otimo
g++ -O2 -std=c++17 parte1/festival-de-estatuas-de-gelo-ineficiente.cpp -o /tmp/festival-ineficiente
g++ -O2 -std=c++17 parte1/festival-de-estatuas-de-gelo.cpp -o /tmp/festival-dp
```

Alimente os executáveis pela entrada padrão no formato do Beecrowd. Exemplos
pequenos para conferência funcional:

```sh
printf '3\n3 2 1\n0\n' | /tmp/bolhas-otimo
printf '3\n1 2 3\n2 3 1\n' | /tmp/guerra-otimo
printf '1\n3 6\n1 3 4\n' | /tmp/festival-dp
```

As saídas esperadas são, respectivamente, `Marcelo`, `2` e `2`. Repita cada
caso com a versão ineficiente correspondente para conferir que ambas
implementam a mesma resposta. Esses exemplos verificam o funcionamento, mas
não substituem medições de desempenho com várias instâncias e tamanhos.

## Reproduzir os experimentos da Parte 1 (1088 e 2095)

Na raiz do repositório, execute:

```sh
python3 parte1/benchmark_parte1.py
```

O benchmark usa semente 2026, cinco repetições, timeout de dez segundos,
instâncias decrescentes para 1088 e habilidades aleatórias para 2095. Por
padrão, testa $N=100$ a $16\,000$ no problema 1088 e $S=3$ a $10$ no 2095.
Verifica também se as duas versões dão a mesma resposta. Os resultados JSON,
CSV, Markdown e SVG são gravados em `parte1/experimentos/`. Os executáveis
são compilados antes das medições com `g++ -O2 -std=c++17`.

Para converter os dois gráficos incluídos no artigo para PDF:

```sh
rsvg-convert -f pdf parte1/experimentos/tempos-1088.svg -o relatorio/experimentos/tempos-1088.pdf
rsvg-convert -f pdf parte1/experimentos/tempos-2095.svg -o relatorio/experimentos/tempos-2095.pdf
```

As medições de 2095 ficam limitadas a tamanhos pequenos, pois a força bruta
enumera permutações. Não aumente esses tamanhos sem ajustar o timeout e
considerar o custo fatorial. Tempos em instâncias pequenas incluem a
inicialização de cada processo, conforme discutido no artigo.

## Reproduzir os experimentos do problema 1034

Os benchmarks disponíveis comparam a solução recursiva ingênua, a gulosa e
a programação dinâmica do problema 1034. Na raiz do repositório:

```sh
python3 parte2/experimentos/gerador.py --seed 42
python3 parte2/experimentos/benchmark.py \
  --entrada parte2/experimentos/entradas/instancias.json \
  --saida parte2/experimentos/resultados/benchmark.json
python3 parte2/experimentos/benchmark.py \
  --entrada parte2/experimentos/entradas/udebug.txt \
  --saida parte2/experimentos/resultados/udebug.json
python3 parte2/experimentos/gerar_relatorio.py
```

O benchmark compila as três soluções com `g++ -O2 -std=c++17`, usa três
repetições, timeout de cinco segundos e pula a solução ingênua para $M>100$.
Os resultados são salvos em JSON. O gerador de relatório atualiza CSV,
Markdown e SVG em `relatorio/experimentos/`. Os PDFs usados pelo artigo são
conversões desses SVGs; após atualizar os gráficos, reconverta-os, por
exemplo, com `rsvg-convert -f pdf relatorio/experimentos/tempos.svg -o relatorio/experimentos/tempos.pdf`.

**Escopo atual:** o script em `parte1/benchmark_parte1.py` mede as duas
versões de 1088 e 2095 nos tamanhos controlados descritos acima. Os scripts
em `parte2/experimentos/` fazem a comparação mais ampla da Parte 2 para o
problema 1034. A Parte 1 agora tem medições locais para os três problemas;
elas não substituem as submissões ao Beecrowd.

## Resultados no Beecrowd

Os resultados das submissões (Accepted/TLE/WA, com número e tempo) estão na
Tabela 5 do artigo. Todas as soluções ineficientes receberam TLE e todas as
otimizadas foram aceitas; no 1034, a gulosa recebeu WA e a primeira versão da
DP recebeu TLE antes da versão final aceita.

O artigo diferencia explicitamente o timeout local de cinco segundos do
resultado do juiz.
