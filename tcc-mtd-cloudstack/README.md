# Moving Target Defense em nuvem privada: migração ao vivo e troca de endereço IP no Apache CloudStack

Códigos utilizados no Trabalho de Conclusão de Curso **"Moving Target Defense como Estratégia de Cibersegurança em Nuvem Privada: Avaliação Empírica da Migração ao Vivo e da Troca de Endereço IP no Apache CloudStack"**, apresentado ao curso de Bacharelado em Sistemas de Informação da Universidade Federal Rural de Pernambuco (UFRPE).

- **Autora:** Ana Beatriz de Oliveira
- **Orientador:** Prof. Gustavo Rau de Almeida Callou
- **Ano:** 2026

## Visão geral

O estudo avalia empiricamente dois mecanismos de *Moving Target Defense* (MTD), a migração ao vivo de VMs e a troca de endereço IP, frente a dois vetores de ataque: uma negação de serviço (DoS) na camada de aplicação e uma contenção de memória por *split lock*. Este repositório reúne os programas que geram os ataques, coletam as métricas e acionam o MTD.

## Estrutura

| Pasta | Conteúdo | Local de execução |
|---|---|---|
| [`locust/`](locust) | Ataque DoS (HTTP GET flood) com o Locust | Máquina cliente |
| [`splitlock/`](splitlock) | Programa em C que provoca *split locks* | VM atacante |
| [`coletor/`](coletor) | Coletor de CPU, memória e rede (via `/proc`) | VM vítima |
| [`benchmark/`](benchmark) | *Benchmark* de memória (trabalho útil, em lotes/s) | VM vítima |
| [`sonda/`](sonda) | Sonda de disponibilidade (cliente legítimo) | Máquina cliente |
| [`mtd/`](mtd) | *Scripts* de migração ao vivo e de troca de endereço IP | Máquina cliente |

## Ambiente experimental

- Apache CloudStack 4.23, zona avançada, hipervisor KVM/QEMU com libvirt
- Dois *hosts* Intel Core i5-4460S (Haswell), 4 núcleos e 16 GB de RAM, com armazenamento primário compartilhado via NFS
- VMs vítima e atacante com a oferta *Small Instance* (1 vCPU de 500 MHz e 512 MB de RAM)
- Servidor web Apache httpd na VM vítima, criada a partir de um *template*
- Máquina cliente externa à nuvem, que executa o Locust, a sonda e os *scripts* do MTD
- Relógios sincronizados por NTP

## Como os experimentos foram executados

Cada cenário durou 20 minutos e seguiu a mesma sequência:

1. **VM vítima:** inicia o coletor (`coletor/`) e, nos cenários de *split lock*, o *benchmark* (`benchmark/`), ambos em `/var/www/html`.
2. **Máquina cliente:** grava o IP da vítima em `alvo.txt` e inicia a sonda (`sonda/`).
3. **Ataque:** o Locust na máquina cliente (`locust/`, 5.000 usuários) ou o programa de *split lock* na VM atacante (`splitlock/`).
4. **MTD (cenários com defesa):** o *script* correspondente (`mtd/migracao.py` ou `mtd/mtd_troca_ip.py`) é iniciado junto e aguarda 600 segundos antes de acionar o mecanismo, de modo que a defesa ocorre no minuto 10.
5. **Encerramento:** ao fim dos 20 minutos, os programas são finalizados e os arquivos CSV e de registro são recolhidos. Os CSVs da VM vítima são baixados pelo próprio servidor web (`curl -O http://<IP_DA_VITIMA>/<arquivo>.csv`).

A coluna `Timestamp` dos CSVs e o horário registrado pela sonda permitem alinhar todas as séries no tempo. Os seis cenários e seus parâmetros estão descritos na Seção 4.5 da monografia.

## Requisitos

| Componente | Requisito |
|---|---|
| Coletor | Python 2 ou 3, sem bibliotecas externas |
| *Benchmark* | Python 2 |
| Locust | Python 3 e `pip install locust` |
| *Scripts* de MTD | Python 3 e `pip install cs` |
| *Split lock* | `gcc` com suporte a `pthread` |
| Sonda | Windows com PowerShell e `curl.exe` |

## Observação sobre credenciais

Os *scripts* em `mtd/` precisam da URL da API e das chaves (`api_key` e `secret_key`) de um usuário do CloudStack. Por segurança, as chaves foram removidas deste repositório: preencha os campos `COLOQUE_AQUI_...` com as suas antes de executar. Os IDs (UUIDs) de VM, *template*, rede e *host* que aparecem nos arquivos são os do ambiente original e devem ser substituídos pelos do seu ambiente.
