# Benchmark de memória

`benchmark.py` mede o trabalho útil da VM vítima nos cenários de *split lock*. Ele percorre um vetor de 500.000 inteiros em ordem aleatória, em lotes de 100.000 acessos, e grava a cada segundo o número de lotes concluídos. Como os acessos são espalhados por uma área maior que a *cache*, a vazão reflete a disputa pelo barramento de memória.

**Requisito:** Python 2 (o *script* usa `xrange`).

**Execução (na VM vítima, junto com o coletor):**

```bash
cd /var/www/html
nohup python benchmark.py bench_<cenario>.csv > /dev/null 2>&1 &
```

**Colunas do CSV:** `Tempo(s)`, `Timestamp` (época Unix) e `Lotes_por_s`.
