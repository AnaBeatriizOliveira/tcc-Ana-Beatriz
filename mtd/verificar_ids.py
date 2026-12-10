# =============================================================================
# Verificação dos IDs usados no mtd_troca_ip.py
# -----------------------------------------------------------------------------
# Apenas consulta a API do CloudStack (não cria nem destrói nada) e confirma
# que a VM, o template, a oferta de serviço, a zona e a rede existem.
# =============================================================================

# Confere os IDs usados no mtd_troca_ip.py SEM criar nem destruir nada.
from cs import CloudStack

api_url = 'http://10.0.1.239:8080/client/api'
api_key = 'COLOQUE_AQUI_SUA_API_KEY'
secret_key = 'COLOQUE_AQUI_SUA_SECRET_KEY'
cs = CloudStack(endpoint=api_url, key=api_key, secret=secret_key)

checks = [
    ("VM antiga", lambda: cs.listVirtualMachines(id='18e24962-b329-4027-ada0-7bb59a25fbc6')['virtualmachine'][0]['name']),
    ("Template",  lambda: cs.listTemplates(id='9f9242ec-ed5a-4669-aba0-b9d44319da59', templatefilter='all')['template'][0]['name']),
    ("Offering",  lambda: cs.listServiceOfferings(id='1c600595-c758-433b-9c7a-31759c0cb949')['serviceoffering'][0]['name']),
    ("Zona",      lambda: cs.listZones(id='9a0623fa-b587-4632-8573-1a8c4ceb2673')['zone'][0]['name']),
    ("Rede",      lambda: cs.listNetworks(id='94b7745d-bac2-4e04-8ce5-9c2bec8d273d', listall=True)['network'][0]['name']),
]
for nome, f in checks:
    try:
        print(f"[OK]   {nome}: {f()}")
    except Exception as e:
        print(f"[ERRO] {nome}: {e}")