# -*- coding: utf-8 -*-
# =============================================================================
# benchmark.py - Benchmark de memória (medida de trabalho útil)
#
# Percorre um vetor de 500.000 inteiros em ordem aleatória, em lotes de 100.000
# acessos, e registra quantos lotes são concluídos a cada segundo. Como o vetor
# é maior que a cache do processador e os acessos são espalhados, a vazão
# depende do barramento de memória e, por isso, cai quando outra VM do mesmo
# host provoca split locks.
#
# Local de execução: na VM vítima, nos cenários de split lock.
# Execução:  nohup python benchmark.py <arquivo_saida.csv> > /dev/null 2>&1 &
# Duração:   20 minutos.
# Requer Python 2 (usa xrange).
# =============================================================================
import time, sys, random

if len(sys.argv) > 1:
    nome = sys.argv[1]
else:
    nome = 'bench.csv'

DURACAO = 1200          # 20 minutos
N = 500000              # tamanho do vetor (maior que a cache)
BATCH = 100000          # acessos por lote

dados = list(range(N))
idx = list(range(N))
random.shuffle(idx)     # ordem espalhada -> sensível à contenção de memória

f = open(nome, 'w')
f.write('Tempo(s),Timestamp,Lotes_por_s\n')
f.flush()

t0 = time.time()
seg = 0
prox = t0 + 1.0         # instante da próxima gravação
lotes = 0
while time.time() - t0 < DURACAO:
    # Um lote: 100.000 leituras em posições aleatórias do vetor
    s = 0
    for k in xrange(BATCH):
        s += dados[idx[k]]
    lotes += 1
    # A cada segundo, grava quantos lotes foram concluídos e zera o contador
    a = time.time()
    if a >= prox:
        f.write("%d,%.3f,%d\n" % (seg, a, lotes))
        f.flush()
        seg += 1
        lotes = 0
        prox += 1.0
f.close()
