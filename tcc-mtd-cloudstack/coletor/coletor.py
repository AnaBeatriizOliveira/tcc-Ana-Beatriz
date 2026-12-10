# -*- coding: utf-8 -*-
# =============================================================================
# coletor.py - Coletor de métricas da VM vítima
#
# Lê, a cada segundo, os arquivos /proc/stat, /proc/meminfo e /proc/net/dev e
# grava em CSV o uso de CPU (%), a memória em uso (MB) e o volume acumulado de
# dados recebidos (Download) e enviados (Upload) pela interface eth0, em KB,
# desde o início da coleta. A coluna Timestamp (época Unix) permite alinhar
# estes dados aos registros do Locust, da sonda e do script de MTD.
#
# Local de execução: na VM vítima, dentro de /var/www/html, para que o CSV possa ser
#            baixado por HTTP ao final do experimento.
# Execução:  nohup python coletor.py <arquivo_saida.csv> > /dev/null 2>&1 &
# Duração:   1.200 amostras (20 minutos).
# Compatível com Python 2 e Python 3.
# =============================================================================
import time
import sys

# Nome do arquivo de saída (argumento opcional)
nome_arquivo = 'dados.csv'
if len(sys.argv) > 1:
    nome_arquivo = sys.argv[1]

DURACAO = 1200  # segundos

f_out = open(nome_arquivo, 'w')
f_out.write('Tempo(s),Timestamp,CPU(%),Memoria(MB),Download(KB),Upload(KB)\n')
f_out.flush()

def get_cpu():
    # Primeira linha de /proc/stat: tempos agregados da CPU.
    # l[4] é o tempo ocioso (idle); a soma de l[1:] é o tempo total.
    f = open('/proc/stat', 'r')
    l = f.readline().split()
    f.close()
    return float(l[4]), sum([float(x) for x in l[1:]])

def get_net():
    # Bytes recebidos (RX) e enviados (TX) pela interface eth0
    f = open('/proc/net/dev', 'r')
    linhas = f.readlines()
    f.close()
    for line in linhas:
        if 'eth0' in line:
            p = line.split(':')[1].split()
            return int(p[0]), int(p[8])
    return 0, 0

def get_mem():
    # Memória em uso = total - livre - buffers - cache (convertida de KB para MB)
    f = open('/proc/meminfo', 'r')
    total = free = buffers = cached = 0
    for line in f.readlines():
        if line.startswith('MemTotal:'): total = int(line.split()[1])
        elif line.startswith('MemFree:'): free = int(line.split()[1])
        elif line.startswith('Buffers:'): buffers = int(line.split()[1])
        elif line.startswith('Cached:'): cached = int(line.split()[1])
    f.close()
    return (total - free - buffers - cached) / 1024.0

# Leituras iniciais (referência)
idle_prev, total_prev = get_cpu()
net_in_start, net_out_start = get_net()

for s in range(DURACAO):
    time.sleep(1)
    # Uso de CPU no último segundo, pela diferença entre duas leituras
    idle_now, total_now = get_cpu()
    if total_now > total_prev:
        cpu_perc = 100.0 * (1.0 - ((idle_now - idle_prev) / (total_now - total_prev)))
    else:
        cpu_perc = 0.0
    idle_prev, total_prev = idle_now, total_now
    mem = get_mem()
    # Tráfego acumulado desde o início da coleta, em KB
    net_in, net_out = get_net()
    down = (net_in - net_in_start) / 1024.0
    up = (net_out - net_out_start) / 1024.0
    f_out.write("%d,%.3f,%.2f,%.2f,%.2f,%.2f\n" % (s, time.time(), cpu_perc, mem, down, up))
    f_out.flush()

f_out.close()
