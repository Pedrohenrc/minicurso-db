# Desafio

O desenvolvedor **Jefferson** fez o checkout vender **dois produtos por pedido**, baixando o estoque na ordem do carrinho. Utilize seus conhecimentos para verificar se a solução dele está correta.

O cliente X compra os produtos 1 e 2. A cliente Y compra os produtos 2 e 1. Cada um baixa o estoque na ordem em que o carrinho está montado.

Abra **duas sessões** no DBeaver (A e B), as duas em **Manual Commit**. Prepare o estoque:

```sql
UPDATE estoque SET quantidade = 100 WHERE produto_id IN (1, 2);
```

```sql
COMMIT;
```

Siga a linha do tempo, na ordem:

| Passo | Sessão | Comando |
|---|---|---|
| 1 | A | `UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 1 AND quantidade > 0;` |
| 2 | B | `UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 2 AND quantidade > 0;` |
| 3 | A | `UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 2 AND quantidade > 0;` |
| 4 | B | `UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 1 AND quantidade > 0;` |

O que aconteceu no passo 3? E no passo 4? Quem estava esperando quem?

Depois dê `ROLLBACK;` nas duas sessões.

### Agora corrija

Refaça a compra dos dois clientes de um jeito que isso **nunca** aconteça, mesmo com os carrinhos montados em ordens diferentes. Teste de novo com as duas sessões e dê `ROLLBACK;` no fim.
