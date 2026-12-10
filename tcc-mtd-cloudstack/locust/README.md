# Ataque DoS (Locust)

`locustfile.py` define usuários simulados que enviam continuamente requisições `GET /` ao servidor web da VM vítima, com intervalo aleatório de 0,1 a 0,3 s entre requisições. Como toda a carga parte de uma única máquina, trata-se de um DoS na camada de aplicação (HTTP GET flood).

**Requisito:** `pip install locust`

**Execução utilizada nos experimentos (5.000 usuários, 20 minutos):**

```bash
locust -f locustfile.py --headless -u 5000 -r <taxa_de_criacao> --run-time 20m \
       --host http://<IP_DA_VITIMA> --csv <prefixo>
```

O arquivo `<prefixo>_stats_history.csv` registra, a cada segundo, as requisições atendidas, as falhas e os tempos de resposta.
