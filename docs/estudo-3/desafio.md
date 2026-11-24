# Desafio

O desenvolvedor **Thiago** fez o app da loja criar pedidos, mas esqueceu de tratar a chave no servidor. Para cada tentativa de compra, o app gera uma chave (por exemplo, `pedido-123`) e a envia junto com o pedido. Se a rede falhar, o app reenvia a **mesma chave**.

Hoje o servidor ignora a chave. Abra duas sessões no DBeaver (as duas em **Auto**), escolha uma chave e rode o mesmo comando nas duas, simulando o reenvio:

```sql
INSERT INTO pedidos (cliente_id, status, total) VALUES (1, 'pendente', 0) RETURNING id;
```

Dois pedidos foram criados. Crie a solução para que, **não importa quantas vezes** a mesma chave chegue, exista **um único** pedido, e todas as chamadas recebam o **mesmo `id`** de volta.

Dica: você já tem tudo o que precisa do caso 2. A resposta guardada pode ser um texto no mesmo formato JSON do caso 2, por exemplo `{"pedido_id": 42}`.
