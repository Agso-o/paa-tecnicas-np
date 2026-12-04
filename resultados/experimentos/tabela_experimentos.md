# Resultados dos experimentos

Tempos medios em milissegundos, calculados somente sobre execucoes concluidas; casos em TLE ou pulados nao entram na media. A coluna de excesso compara a resposta gulosa com a DP.

| Conjunto | Grupo | Casos | Ingenua (ms) | TLE | Puladas | Gulosa (ms) | DP (ms) | Gulosa nao otima | Nao otima (%) | Maior excesso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Geradas | exponencial | 36 | 298.318 | 8 | 0 | 2.909 | 5.060 | 0 | 0.0 | 0 |
| Geradas | pequena | 20 | 3.092 | 0 | 0 | 2.907 | 6.447 | 2 | 10.0 | 2 |
| Geradas | grande | 80 | — | 0 | 80 | 2.885 | 5.782 | 50 | 62.5 | 56 |
| Geradas | contraexemplo | 3 | 2.952 | 0 | 0 | 2.776 | 5.157 | 3 | 100.0 | 9 |
| uDebug | udebug | 302 | — | 1 | 301 | 2.847 | 4.921 | 188 | 62.3 | 7 |
