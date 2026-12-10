# Sonda de disponibilidade

`sonda.ps1` emula um cliente legítimo. A cada 500 ms, lê o endereço de destino no arquivo `alvo.txt`, envia uma requisição HTTP com tempo máximo de 2 segundos e registra o horário, o IP consultado e o código de resposta (`200` para sucesso, `000` para falha ou tempo esgotado). A disponibilidade observada é a proporção de respostas `200` no total de sondagens.

O arquivo `alvo.txt` emula o DNS. Nos cenários sem troca de IP, ele mantém o endereço da VM vítima. No cenário de troca de IP, o *script* `mtd/mtd_troca_ip.py` grava nele o endereço da nova VM, e a sonda passa a consultá-la na requisição seguinte. Por isso, a sonda e o *script* devem rodar na mesma pasta.

**Execução (na máquina cliente, Windows):**

```powershell
Set-Content alvo.txt <IP_DA_VITIMA>
powershell -ExecutionPolicy Bypass -File sonda.ps1
```

Cada linha do registro tem o formato `HH:mm:ss.fff IP código`.
