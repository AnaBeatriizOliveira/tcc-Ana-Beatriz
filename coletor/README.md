# Coletor de métricas

`coletor.py` registra, a cada segundo e durante 20 minutos, o uso de CPU, a memória em uso e o tráfego de rede acumulado da VM vítima, lidos diretamente de `/proc`. Não depende de bibliotecas externas e funciona em Python 2 ou 3.

**Execução (na VM vítima):**

```bash
cd /var/www/html
nohup python coletor.py dados_<cenario>.csv > /dev/null 2>&1 &
tail -n 2 dados_<cenario>.csv    # confere se a coleta começou
```

O arquivo é gravado em `/var/www/html` para que possa ser baixado pelo servidor web ao final do experimento:

```bash
curl -O http://<IP_DA_VITIMA>/dados_<cenario>.csv
```

**Colunas do CSV:** `Tempo(s)`, `Timestamp` (época Unix), `CPU(%)`, `Memoria(MB)`, `Download(KB)` e `Upload(KB)`. As duas últimas são acumuladas desde o início da coleta; a taxa por segundo é a diferença entre linhas consecutivas.
