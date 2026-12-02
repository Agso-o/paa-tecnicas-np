# Experimentos locais — Parte 1

Mediana do tempo por execução de processo, em milissegundos. As entradas de 1088 são permutações decrescentes (pior caso de trocas do Bubble Sort); as entradas de 2095 são geradas com semente fixa. O processo é iniciado a cada repetição, portanto os tempos pequenos incluem o custo de inicialização.

| Problema | n | Entrada | Ineficiente (ms) | Otimizada (ms) | Aceleração |
| --- | ---: | --- | ---: | ---: | ---: |
| 1088 | 100 | decrescente | 3.063 | 3.186 | 0.96x |
| 1088 | 500 | decrescente | 3.510 | 3.557 | 0.99x |
| 1088 | 1000 | decrescente | 4.918 | 3.503 | 1.40x |
| 1088 | 2000 | decrescente | 9.957 | 3.743 | 2.66x |
| 1088 | 5000 | decrescente | 44.696 | 4.295 | 10.41x |
| 1088 | 10000 | decrescente | 166.675 | 5.991 | 27.82x |
| 1088 | 16000 | decrescente | 423.073 | 7.168 | 59.02x |
| 2095 | 3 | aleatoria | 3.624 | 3.700 | 0.98x |
| 2095 | 4 | aleatoria | 3.763 | 3.614 | 1.04x |
| 2095 | 5 | aleatoria | 3.712 | 3.482 | 1.07x |
| 2095 | 6 | aleatoria | 3.815 | 3.759 | 1.01x |
| 2095 | 7 | aleatoria | 4.321 | 3.765 | 1.15x |
| 2095 | 8 | aleatoria | 3.916 | 3.522 | 1.11x |
| 2095 | 9 | aleatoria | 8.147 | 3.239 | 2.52x |
| 2095 | 10 | aleatoria | 49.286 | 3.811 | 12.93x |
