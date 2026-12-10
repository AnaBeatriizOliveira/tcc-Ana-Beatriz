# =============================================================================
# MTD por migração ao vivo (Cenários 3 e 6)
# -----------------------------------------------------------------------------
# Local de execução : máquina cliente, com acesso à API do CloudStack
# Requisito : pip install cs
# Como usar : preencha api_url, api_key, secret_key, vm_id e destino_host_id e
#             inicie o script junto com o ataque. Após 600 s (minuto 10), ele
#             solicita migrateVirtualMachine e acompanha o job até o fim,
#             informando a duração da migração (resolução de 3 s).
# =============================================================================

import time
from cs import CloudStack

# 1. Configurar a conexao com o Management Server
api_url = 'http://10.0.1.239:8080/client/api'
api_key = 'COLOQUE_AQUI_SUA_API_KEY'
secret_key = 'COLOQUE_AQUI_SUA_SECRET_KEY'

cs = CloudStack(endpoint=api_url, key=api_key, secret=secret_key)

# 2. Dados da Migracao  >>> TROQUE PELOS IDs NOVOS <<<
vm_id = '1764a2ce-1a6f-4b64-8144-396a6b769eed'          # Compute > Instances > VMMTD > campo ID
destino_host_id = '6f8fed28-cc79-4d99-98be-f09e7bb7b3b6'  # Infrastructure > Hosts > host2.local > campo ID

# 3. Espera ate o minuto 10 do teste (inicie este script junto com o Locust)
ESPERA = 600  # segundos
print(f"[*] {time.strftime('%H:%M:%S')} Aguardando {ESPERA} s para migrar...")
time.sleep(ESPERA)

inicio = time.time()
print(f"[*] {time.strftime('%H:%M:%S')} Iniciando migracao da VM para o Host {destino_host_id}...")

try:
    resultado = cs.migrateVirtualMachine(
        virtualmachineid=vm_id,
        hostid=destino_host_id
    )

    job_id = resultado.get('jobid')
    print(f"[*] Comando aceito pelo CloudStack! ID da Tarefa (Job): {job_id}")
    print("[*] Aguardando a conclusao da migracao...")

    job_status = 0
    while job_status == 0:
        time.sleep(3)
        job_result = cs.queryAsyncJobResult(jobid=job_id)
        job_status = job_result.get('jobstatus')

    fim = time.time()
    if job_status == 1:
        print(f"[+] {time.strftime('%H:%M:%S')} SUCESSO: migracao concluida!")
        print(f"[+] Duracao total da migracao (aprox., resolucao de 3 s): {fim - inicio:.1f} s")
    elif job_status == 2:
        print(f"[-] {time.strftime('%H:%M:%S')} ERRO: a migracao falhou.")
        print(f"Detalhes: {job_result.get('jobresult')}")

except Exception as e:
    print(f"[-] ERRO na comunicacao com a API: {e}")