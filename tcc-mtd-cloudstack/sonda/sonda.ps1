# =============================================================================
# sonda.ps1 - Sonda de disponibilidade (cliente legítimo)
#
# A cada 500 ms, lê o IP de destino no arquivo alvo.txt, envia uma requisição
# HTTP a esse endereço, com limite de 2 segundos de espera, e registra o
# horário, o IP consultado e o código de resposta. Um código 200 indica
# requisição atendida; 000 indica falha ou tempo esgotado.
#
# O arquivo alvo.txt emula o DNS: nos cenários sem troca de IP ele mantém o
# endereço da VM vítima; no cenário de troca de IP, o script mtd_troca_ip.py
# grava nele o endereço da nova VM, e a sonda passa a consultá-la.
#
# Local de execução: na máquina cliente (Windows, PowerShell), na mesma pasta do
#            alvo.txt e do mtd_troca_ip.py.
# Antes:     Set-Content alvo.txt <IP_DA_VITIMA>
# Execução:  powershell -ExecutionPolicy Bypass -File sonda.ps1
# Encerrar:  Ctrl+C ao fim dos 20 minutos.
# =============================================================================

$SAIDA = "sonda.txt"    # arquivo de registro

while ($true) {
    $ip = (Get-Content alvo.txt -TotalCount 1).Trim()
    $t  = Get-Date -Format "HH:mm:ss.fff"
    $c  = curl.exe -s -o NUL -m 2 -w "%{http_code}" "http://$ip"
    "$t $ip $c" | Tee-Object -FilePath $SAIDA -Append
    Start-Sleep -Milliseconds 500
}
