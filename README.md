# Trabalho Final de PAA — Bolhas e Baldes, Guerra e Festival de Estátuas de Gelo

Equipe: Antonio Gemesson Sousa de Oliveira, Ivan Vitor Dias de Oliveira, Gleidson Luan Sena Alves (UFPI).

## Estrutura

As pastas `parte1/` e `parte2/` precisam ficar lado a lado na mesma pasta raiz, porque os scripts da Parte 2 compilam códigos que estão na Parte 1.

```
.
├── relatorio_final_paa.pdf
├── README.md
├── parte1/
│   ├── bolhas-e-baldes-ineficiente.cpp        # 1088 – Bubble Sort, O(N²)
│   ├── bolhas-e-baldes.cpp                    # 1088 – Merge Sort contando inversões, O(N log N)
│   ├── guerra-ineficiente.cpp                 # 2095 – todas as permutações, O(S!·S)
│   ├── guerra.cpp                             # 2095 – guloso com multiset, O(S log S)
│   ├── festival-de-estatuas-de-gelo-ineficiente.cpp  # 1034 – recursão sem memoização, exponencial
│   ├── festival-de-estatuas-de-gelo.cpp       # 1034 – programação dinâmica (versão aceita)
│   ├── benchmark_parte1.py                    # experimentos de 1088 e 2095
│   └── experimentos/                          # resultados: tempos_parte1.{json,csv,md}, tempos-1088.svg, tempos-2095.svg
└── parte2/
    ├── festival-guloso.cpp                    # 1034 – heurística gulosa (não ótima)
    └── experimentos/
        ├── gerador.py                         # gera as 139 instâncias (semente 42)
        ├── benchmark.py                       # roda ingênua, gulosa e DP e compara tempo e qualidade
        ├── gerar_relatorio.py                 # gera tabelas e gráficos a partir dos resultados
        ├── entradas/instancias.json           # instâncias geradas
        ├── entradas/udebug.txt                # 302 casos do uDebug (formato do problema)
        └── resultados/{benchmark,udebug}.json # resultados usados no relatório
```

## Requisitos

- `g++` com suporte a C++17
- Python 3.8 ou mais recente (só a biblioteca padrão)
- Linux ou macOS; no Windows, os scripts também funcionam se o `g++` estiver no PATH

## Compilar e executar uma solução

Cada programa lê a entrada padrão no formato do Beecrowd:

```bash
g++ -O2 -std=c++17 parte1/festival-de-estatuas-de-gelo.cpp -o dp
printf "1\n3 6\n1 3 4\n" | ./dp          # saída: 2
```

## Reproduzir os experimentos

Rode todos os comandos a partir da pasta raiz. Cada script compila sozinho os códigos de que precisa, em uma pasta temporária.

**Parte 1 (1088 e 2095).** Usa a semente 2026 e cinco repetições por tamanho. O resultado vai para `parte1/experimentos/`.

```bash
python3 parte1/benchmark_parte1.py
```

**Parte 2 (1034).** Usa limite local de 5 s por execução e três repetições. A versão ingênua só roda quando M ≤ 100.

```bash
cd parte2/experimentos
python3 gerador.py                                   # recria entradas/instancias.json (opcional, semente 42)
python3 benchmark.py                                 # instâncias geradas -> resultados/benchmark.json
python3 benchmark.py --entrada entradas/udebug.txt --saida resultados/udebug.json
python3 gerar_relatorio.py                           # tabelas e gráficos -> ../../relatorio/experimentos/
```

O benchmark das instâncias geradas leva alguns minutos, porque cada instância do grupo exponencial com M ≥ 33 espera os 5 s do limite antes de ser marcada como TLE.

As opções de cada script aparecem com `--help` (por exemplo, `--limite`, `--repeticoes`, `--m-max-ingenua` e `--seed`).

## Observação

Os tempos medidos incluem a criação do processo e a leitura da entrada. Por isso, os valores absolutos variam conforme a máquina, mas a relação entre as abordagens se mantém.