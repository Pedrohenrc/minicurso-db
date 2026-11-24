# 02. Concorrência

> **O chamado:** "Vendemos mais unidades do que tínhamos em estoque."

Esse problema só aparece quando **mais de uma pessoa** usa o sistema ao mesmo tempo. Sozinho, o código funciona perfeitamente, e é por isso que ele costuma passar nos testes e estourar em produção.

Quase tudo aqui é feito no DBeaver com **duas abas abertas**, cada uma fazendo o papel de um cliente. O Python só entra no caso 3, para simular vinte clientes de uma vez.

### Arquivos deste estudo

| Arquivo | Para que serve |
|---|---|
| `estudo2_concorrencia/checkout.py` | A função `comprar` é o checkout da loja: lê o estoque, decide e baixa uma unidade. O `time.sleep` no meio representa o trabalho real de uma compra (cupom, frete). **É o arquivo que você vai editar** no caso 3. |
| `estudo2_concorrencia/simular.py` | Coloca o estoque em 1, dispara 20 compras ao mesmo tempo e confere o resultado. Não precisa mexer. |
| `common/carga.py` | Faz as 20 threads largarem juntas, para a concorrência acontecer de verdade. |

---

## Caso 1: o pedido que ficou pela metade

Montar um pedido tem dois passos: gravar o cabeçalho na tabela `pedidos` e depois gravar os itens em `itens_pedido`. Imagine que o segundo passo dá erro. Vamos ver o que sobra no banco.

Deixe o DBeaver no modo **Auto** e rode um comando de cada vez:

```sql
INSERT INTO pedidos (cliente_id, status, total) VALUES (1, 'pendente', 0) RETURNING id;
```

Anote o `id` que voltou (vamos chamar de `ID1`). Agora os itens. Esse comando vai falhar, porque o produto -1 não existe:

```sql
INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unit) VALUES (ID1, -1, 1, 10);
```

```sql
SELECT * FROM pedidos WHERE id = ID1;
```

O pedido existe? Tem algum item? Se isso acontecesse na loja de verdade, o que o cliente e o suporte veriam?

O pedido ficou lá, **sem itens**. No modo Auto, cada comando é confirmado sozinho, então o cabeçalho já estava gravado quando o segundo comando falhou.

### Correção

Os dois passos precisam valer juntos ou não valer: isso é uma **transação**. Mude o DBeaver para **Manual Commit** e repita com um pedido novo:

```sql
INSERT INTO pedidos (cliente_id, status, total) VALUES (1, 'pendente', 0) RETURNING id;
```

```sql
INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unit) VALUES (ID2, -1, 1, 10);
```

O segundo comando falha. Agora desfaça tudo:

```sql
ROLLBACK;
```

```sql
SELECT * FROM pedidos WHERE id = ID2;
```

Não volta nada: o `ROLLBACK` desfez o cabeçalho junto. Se tudo desse certo, o `COMMIT` gravaria os dois passos de uma vez.

Para limpar o lixo da primeira tentativa:

```sql
DELETE FROM pedidos WHERE id = ID1;
```

```sql
COMMIT;
```

---

## Caso 2: o estoque vendido duas vezes

Agora imagine que dois clientes tentem comprar o mesmo produto ao mesmo tempo, mas só havia 1 unidade no estoque.

Abra **dois editores SQL** no DBeaver e chame as abas de **Sessão A** e **Sessão B**. Coloque as duas em **Manual Commit**. Deixe o estoque do produto 1 com uma unidade:

```sql
UPDATE estoque SET quantidade = 1 WHERE produto_id = 1;
```

```sql
COMMIT;
```

Agora siga a linha do tempo, rodando cada passo na aba indicada e **na ordem da tabela**:

| Passo | Sessão | Comando |
|---|---|---|
| 1 | A | `SELECT quantidade FROM estoque WHERE produto_id = 1;` |
| 2 | B | `SELECT quantidade FROM estoque WHERE produto_id = 1;` |
| 3 | A | `UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 1;` e depois `COMMIT;` |
| 4 | B | `UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 1;` e depois `COMMIT;` |

```sql
SELECT quantidade FROM estoque WHERE produto_id = 1;
```

Quanto sobrou no estoque? O que cada cliente enxergou nos passos 1 e 2, e por que os dois acharam que podiam comprar?

Sobrou **-1**. Os dois leram `1` antes de qualquer um escrever, e cada um decidiu sozinho, com uma informação que já estava velha.

### Correção

O erro é separar "olhar" de "baixar". Faça os dois no **mesmo comando**, deixando o banco conferir a condição:

```sql
UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = 1 AND quantidade > 0;
```

Refaça o teste (estoque em 1, as duas sessões em Manual Commit), agora só com esse `UPDATE`:

| Passo | Sessão | O que fazer | O que acontece |
|---|---|---|---|
| 1 | A | roda o `UPDATE` | `Updated Rows: 1` |
| 2 | B | roda o `UPDATE` | **fica esperando** a Sessão A terminar |
| 3 | A | `COMMIT;` | libera a B |
| 4 | B | (o comando termina sozinho) | `Updated Rows: 0`, depois `COMMIT;` |

O número de linhas alteradas **é a decisão**: 1 significa que comprou, 0 significa que não tinha mais estoque. O estoque termina em 0, nunca negativo, e a Sessão B sabe que não conseguiu.

---

## Caso 3: vinte compras ao mesmo tempo

Na loja de verdade não são dois clientes, são dezenas. Abra o `estudo2_concorrencia/checkout.py` e leia a função `comprar`. Ela faz exatamente o que fizemos à mão no caso 2: lê o estoque, decide em Python e depois escreve.

Agora vamos rodar 20 compras simultâneas para 1 unidade de estoque:

```powershell
uv run python -m estudo2_concorrencia.simular
```

Rode algumas vezes. O resultado é sempre o mesmo? O que isso diz sobre achar esse tipo de bug só testando?

### Correção

Leve para o `checkout.py` a mesma correção do caso 2: um único `UPDATE` com `AND quantidade > 0`, e o `rowcount` diz se deu certo. Troque o conteúdo do arquivo por:

```python
import time

from common.db import conectar


def comprar(produto_id=1):
    """Tenta comprar 1 unidade. Devolve True se conseguiu e False se acabou o estoque."""
    with conectar() as conexao:
        time.sleep(0.01)  # representa o resto da compra (cupom, frete...)

        # o banco confere e baixa o estoque no mesmo comando
        resultado = conexao.execute(
            "UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = %s AND quantidade > 0",
            (produto_id,),
        )

        # rowcount = quantas linhas o UPDATE alterou: 1 comprou, 0 acabou o estoque
        return resultado.rowcount == 1
```

Rode o `simular.py` mais de uma vez. O resultado agora é sempre `1 vendas | estoque final = 0` e `OK`.

---

## Desafio

Agora é com você: [abra o desafio do estudo 2](desafio.md).
