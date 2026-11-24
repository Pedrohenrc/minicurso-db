# 05. Encerramento

Revendo o caminho: cada estudo partiu de um sintoma, usou uma ferramenta para achar a causa e terminou numa correção.

| Estudo | Sintoma | O que usamos para investigar |
|---|---|---|
| 01. Consultas | Tela lenta | `EXPLAIN ANALYZE` e o contador de queries |
| 02. Concorrência | Vendeu mais do que tinha | A linha do tempo de duas sessões |
| 03. Idempotência | Cobrança duplicada | Contar as linhas por pedido |
| 04. Conexões | `too many connections` | `pg_stat_activity` |

{% hint style="info" %}
O fio comum: **meça antes de mexer** e **deixe o banco garantir o que não pode dar errado**.
{% endhint %}

### Para estudar depois

- `SELECT ... FOR UPDATE` e os níveis de isolamento de transação
- `pg_stat_statements`, para achar as consultas mais caras de um sistema em produção
- PgBouncer, quando várias instâncias da aplicação disputam o limite de conexões
- Réplicas de leitura e backups
