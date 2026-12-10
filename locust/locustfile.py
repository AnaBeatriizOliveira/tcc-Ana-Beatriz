# =============================================================================
# Ataque DoS na camada de aplicação (HTTP GET flood) com o Locust
# -----------------------------------------------------------------------------
# Local de execução : máquina cliente (fora da nuvem)
# O que faz : cada usuário simulado envia requisições GET à página inicial do
#             servidor web da VM vítima, com intervalo de 0,1 a 0,3 s entre elas.
# Como usar : locust -f locustfile.py --headless -u 5000 -r <taxa> \
#               --run-time 20m --host http://<IP_DA_VITIMA> \
#               --csv <prefixo_dos_resultados>
# Saídas    : <prefixo>_stats_history.csv (requisições atendidas, falhas e
#             tempos de resposta a cada segundo), usado nas Figuras 7 e 9.
# =============================================================================

from locust import HttpUser, task, between

class AtaqueDDoS(HttpUser):
    wait_time = between(0.1, 0.3) # Requisições agressivas
    
    @task
    def carregar_pagina(self):
        self.client.get("/")