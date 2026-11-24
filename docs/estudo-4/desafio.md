# Desafio

## O pool que trava

Depois do pico da promoção, a desenvolvedora **Beatriz** colocou um pool de **5 conexões** na aplicação. Em testes com poucos clientes tudo funciona. Mas em produção, com mais gente, o sistema **congela**: não dá erro na hora, só fica parado, e depois de um tempo começam a aparecer erros de timeout.

Abra o `estudo4_conexoes/desafio_travado.py` e leia o código. Depois rode, primeiro com poucos clientes e depois com mais:

```powershell
uv run python -m estudo4_conexoes.desafio_travado 3
```

```powershell
uv run python -m estudo4_conexoes.desafio_travado 10
```

Responda antes de mexer:

- Por que com 3 clientes funciona e com 10 não?
- Com 10 clientes, quantas conexões cada cliente está segurando e quantas está esperando?
- Em que linha do código cada cliente fica parado?

Para ver isso no banco, rode o `desafio_travado.py 10` e, **nos primeiros segundos**, rode no DBeaver a consulta do caso 2:

```sql
SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'loja' GROUP BY state ORDER BY 2 DESC;
```

Quantas conexões aparecem, e em que estado?

Agora corrija. Com **10 clientes**, os 10 pedidos precisam terminar sem erro, **sem aumentar o tamanho do pool**.

Dica: pense em quantas conexões cada pedido realmente precisa para fazer o seu trabalho.

## Bônus: qual o melhor tamanho de pool?

o `desafio_pool.py` roda uma carga que usa bastante CPU do banco e mede quantas consultas por segundo ele entrega com pools de 1, 2, 5, 10, 20 e 40 conexões.

```powershell
uv run python -m estudo4_conexoes.desafio_pool
```

- A partir de que tamanho o ganho acaba?
- Por que mais conexões não trazem mais desempenho?
- Que tamanho você escolheria para a aplicação, e como justificaria?
