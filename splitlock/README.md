# Ataque de split lock

`splitlock.c` posiciona um inteiro de 4 bytes no byte 62 de um *buffer* alinhado em 64 bytes, de modo que ele atravesse a fronteira entre duas linhas de *cache*. Cada *thread* executa continuamente a instrução atômica `lock incl` sobre esse endereço, o que força o processador a bloquear o barramento de memória a cada instrução.

Antes de iniciar o ataque, o programa verifica se o sistema permite *split locks*. Se o núcleo estiver configurado para bloqueá-los (`split_lock_detect=fatal`), o processo recebe o sinal `SIGBUS` e o programa encerra com uma mensagem. Caso contrário, informa que o *split lock* é permitido e inicia as *threads*.

**Compilar e executar (na VM atacante):**

```bash
gcc -O2 -pthread -o splitlock splitlock.c
./splitlock -t <threads> -d <segundos>
```

Sem `-t`, o programa usa uma *thread* por vCPU; sem `-d`, executa até receber Ctrl+C. Ao final, informa o total de operações realizadas.

O efeito é medido na VM vítima, alocada no mesmo *host*, pelo *benchmark* de memória (pasta `benchmark/`).
