# Scripts de MTD (API do CloudStack)

| Arquivo | Função |
|---|---|
| `migracao.py` | Migração ao vivo: aguarda 600 s, chama `migrateVirtualMachine` para levar a VM vítima ao *host* 2 e informa a duração da operação. |
| `mtd_troca_ip.py` | Troca de endereço IP: aguarda 600 s, cria uma nova VM a partir do *template* (`deployVirtualMachine`), espera o httpd responder, grava o novo IP em `alvo.txt` (emulando a atualização de DNS) e destrói a VM original (`destroyVirtualMachine`). |
| `verificar_ids.py` | Confere, sem alterar nada, se os IDs configurados no `mtd_troca_ip.py` existem no CloudStack. |

**Requisito:** `pip install cs`

Antes de executar, preencha `api_url`, `api_key`, `secret_key` e os IDs do seu ambiente. O arquivo `alvo.txt` é lido pela sonda a cada requisição, por isso a troca do seu conteúdo redireciona o cliente legítimo para a nova VM.
