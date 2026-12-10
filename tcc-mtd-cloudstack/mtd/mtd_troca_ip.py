# =============================================================================
# MTD por troca de endereço IP (Cenário 4)
# -----------------------------------------------------------------------------
# Local de execução : máquina cliente, com acesso à API do CloudStack
# Requisito : pip install cs
# Como usar : rode antes o verificar_ids.py para conferir os IDs; depois inicie
#             este script junto com o ataque. Os passos executados no minuto 10
#             estão descritos no bloco de comentários abaixo.
# Saída     : alvo.txt com o IP da nova VM (lido pela sonda) e o resumo dos
#             tempos de cada etapa (Tabela 6 da monografia).
# =============================================================================

import os
import time
import urllib.request
from cs import CloudStack

# =========================================================
# MTD por troca de IP (re-instanciacao da VM a partir do template)
# Inicie este script JUNTO com o Locust. No minuto 10 ele:
#  1. cria uma VM nova a partir do template (IP novo)
#  2. espera o httpd da VM nova responder
#  3. atualiza alvo.txt (emula a atualizacao de DNS para os clientes legitimos)
#  4. salva o CSV do coletor da VM antiga e destroi a VM antiga
# =========================================================

api_url = 'http://10.0.1.239:8080/client/api'
api_key = 'COLOQUE_AQUI_SUA_API_KEY'
secret_key = 'COLOQUE_AQUI_SUA_SECRET_KEY'
cs = CloudStack(endpoint=api_url, key=api_key, secret=secret_key)

# >>> PREENCHA ANTES DE CADA TESTE <<<
VM_ANTIGA_ID = '18e24962-b329-4027-ada0-7bb59a25fbc6'  # Compute > Instances > (VM) > ID
VM_ANTIGA_IP = '10.0.1.208'                           # IP da VM atacada
CSV_COLETOR  = 'dados_troca_ip_5000_final.csv'         # mesmo nome usado no coletor da VM

# >>> PREENCHA UMA VEZ <<<
TEMPLATE_ID  = '9f9242ec-ed5a-4669-aba0-b9d44319da59'           # Images > Templates > template-httpd-mtd > ID
OFFERING_ID  = '1c600595-c758-433b-9c7a-31759c0cb949'   # Service Offerings > Compute offerings > (a mesma da VM) > ID
ZONE_ID      = '9a0623fa-b587-4632-8573-1a8c4ceb2673'              # Infrastructure > Zones > Zone1 > ID
NETWORK_ID   = '94b7745d-bac2-4e04-8ce5-9c2bec8d273d'          # Network > Guest networks > rede-mtd2 > ID

ESPERA = 600          # segundos ate disparar a MTD (minuto 10)
ARQ_ALVO = 'alvo.txt' # arquivo lido pela sonda (emula o DNS)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def esperar_job(jobid):
    while True:
        time.sleep(2)
        r = cs.queryAsyncJobResult(jobid=jobid)
        if r.get('jobstatus') != 0:
            return r


log(f"Aguardando {ESPERA} s para acionar a MTD...")
time.sleep(ESPERA)

t0 = time.time()
log("MTD acionada: criando VM nova a partir do template...")
r = cs.deployVirtualMachine(
    serviceofferingid=OFFERING_ID,
    templateid=TEMPLATE_ID,
    zoneid=ZONE_ID,
    networkids=NETWORK_ID,
    name=f"mtd-{time.strftime('%H%M%S')}",
)
res = esperar_job(r['jobid'])
if res.get('jobstatus') != 1:
    log(f"ERRO ao criar a VM nova: {res.get('jobresult')}")
    raise SystemExit(1)

vm = res['jobresult']['virtualmachine']
novo_id = vm['id']
novo_ip = vm['nic'][0]['ipaddress']
t1 = time.time()
log(f"VM nova criada: {novo_ip} (id {novo_id}) em {t1 - t0:.1f} s. Aguardando o httpd...")

while True:
    try:
        urllib.request.urlopen(f"http://{novo_ip}/", timeout=2)
        break
    except Exception:
        time.sleep(1)
t2 = time.time()
log(f"httpd da VM nova respondendo ({t2 - t0:.1f} s desde o acionamento).")

with open(ARQ_ALVO + '.tmp', 'w') as f:
    f.write(novo_ip)
os.replace(ARQ_ALVO + '.tmp', ARQ_ALVO)  # troca atomica: a sonda nunca le o arquivo pela metade
log(f"Redirecionamento feito: clientes legitimos agora acessam {novo_ip}")

try:
    dados = urllib.request.urlopen(f"http://{VM_ANTIGA_IP}/{CSV_COLETOR}", timeout=30).read()
    with open(CSV_COLETOR, 'wb') as f:
        f.write(dados)
    log(f"CSV do coletor da VM antiga salvo em {CSV_COLETOR}")
except Exception as e:
    log(f"AVISO: nao foi possivel baixar o CSV da VM antiga: {e}")

log("Destruindo a VM antiga...")
r = cs.destroyVirtualMachine(id=VM_ANTIGA_ID, expunge=True)
esperar_job(r['jobid'])
t3 = time.time()

log("=== RESUMO ===")
log(f"Criacao da VM nova:            {t1 - t0:.1f} s")
log(f"Ate o httpd novo responder:     {t2 - t0:.1f} s")
log(f"Ate a VM antiga ser destruida:  {t3 - t0:.1f} s")
log(f"IP antigo: {VM_ANTIGA_IP} -> IP novo: {novo_ip} (id {novo_id})")