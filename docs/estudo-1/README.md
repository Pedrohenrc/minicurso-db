# 01. Consultas ineficientes

> **O chamado:** "O suporte reclama que a tela de pedidos do cliente demora segundos para abrir."

Esse é o problema mais comum de banco de dados: a consulta funciona, devolve o resultado certo, só que demora. Antes de chutar uma solução, a gente vai descobrir **por que** demora, olhando o plano que o Postgres monta para cada consulta.

Quase tudo é feito no DBeaver. O Python só entra no caso 3, para contar quantas queries a tela dispara.

### Arquivos deste estudo

| Arquivo | Para que serve |
|---|---|
| `estudo1_queries/tela_pedidos.py` | A função `tela_pedidos`: busca os 50 pedidos mais recentes do cliente e, para cada um, os itens. **É o arquivo que você vai editar** no caso 3. |
| `estudo1_queries/medir.py` | Roda a `tela_pedidos` e mostra quantas queries ela fez e quanto tempo levou. Não precisa mexer. |

---

## Caso 1: a lista de pedidos do cliente

Uma atendente abriu o cadastro da cliente 12345 e a lista de pedidos dela demora para aparecer. Por trás da tela existe uma busca simples: todos os pedidos daquele cliente. Vamos ver como o Postgres está resolvendo isso.

No DBeaver, abra um editor SQL e rode um comando de cada vez:

```sql
EXPLAIN SELECT * FROM pedidos WHERE cliente_id = 12345;
```

```sql
EXPLAIN ANALYZE SELECT * FROM pedidos WHERE cliente_id = 12345;
```

Olhe com calma o resultado dos dois. Que tipo de leitura ele está fazendo na tabela? Quantas linhas ele estimou e quantas realmente voltaram? Anote o `Execution Time` da segunda, é o seu "antes".

### Correção

O banco está lendo a tabela inteira (`Seq Scan`) para achar poucas linhas. Um índice em `cliente_id` deixa ele ir direto nelas:

```sql
CREATE INDEX idx_pedidos_cliente ON pedidos (cliente_id);
```

Rode o `EXPLAIN ANALYZE` de novo. O `Seq Scan` vira `Index Scan` (ou `Bitmap Index Scan`) e o tempo cai para menos de 1 ms.

---

## Caso 2: os últimos pedidos do cliente grande

O cliente 1 é uma empresa que compra o tempo todo, com uns 10 mil pedidos. A tela dele só mostra os **10 pedidos mais recentes**, e mesmo assim demora, mesmo depois da correção do caso 1.

```sql
EXPLAIN ANALYZE SELECT * FROM pedidos WHERE cliente_id = 1 ORDER BY criado_em DESC LIMIT 10;
```

O que o banco precisa fazer para entregar só 10 linhas? Procure no plano alguma etapa de ordenação (`Sort`) e pense no trabalho que ela dá. Anote o `Execution Time`.

### Correção

O índice atual acha os 10 mil pedidos do cliente, mas eles saem fora de ordem, e o banco precisa ordenar tudo para pegar 10. Um índice com **as duas colunas** entrega os pedidos do cliente já na ordem certa:

```sql
CREATE INDEX idx_pedidos_cliente_data ON pedidos (cliente_id, criado_em DESC);
```

Rode o `EXPLAIN ANALYZE` de novo: o `Sort` sumiu e o tempo caiu.

**Teste a ordem das colunas.** Troque pelo índice com as colunas invertidas e compare:

```sql
DROP INDEX idx_pedidos_cliente_data;
CREATE INDEX idx_teste_invertido ON pedidos (criado_em, cliente_id);
EXPLAIN ANALYZE SELECT * FROM pedidos WHERE cliente_id = 1 ORDER BY criado_em DESC LIMIT 10;
```

O plano piorou. Esse índice está organizado primeiro por data, então não serve para achar o cliente. Volte ao índice certo:

```sql
DROP INDEX idx_teste_invertido;
CREATE INDEX idx_pedidos_cliente_data ON pedidos (cliente_id, criado_em DESC);
```

---

## Caso 3: a tela com os itens dos pedidos

A tela de verdade mostra os 50 pedidos mais recentes do cliente **junto com os itens de cada um**. Abra o `estudo1_queries/tela_pedidos.py` e leia a função `tela_pedidos`.

Quantas queries ela dispara para montar a tela? Onde está o `for`, e o que tem dentro dele?

Agora rode:

```powershell
uv run python -m estudo1_queries.medir
```

Anote o número de queries e o tempo. Esse é o "8 segundos" do chamado.

### Correção

São duas correções, uma de cada vez.

**1) No banco.** Cada busca de itens precisa achar um `pedido_id` em 2 milhões de linhas, e não existe índice nisso:

```sql
CREATE INDEX idx_itens_pedido ON itens_pedido (pedido_id);
```

Rode o `medir.py` de novo. Cada busca ficou rápida, mas ainda são **51 queries**.

**2) No código.** O problema agora é o `for`: uma query para os pedidos, mais uma para cada pedido. Em vez de buscar os itens um pedido por vez, busque os itens de **todos os pedidos de uma vez** e depois separe por pedido. Troque o conteúdo de `tela_pedidos.py` por:

```python
def tela_pedidos(db, cliente_id, limite=50):
    """Monta a tela: os pedidos mais recentes do cliente, cada um com seus itens."""
    pedidos = db.execute(
        "SELECT id, status, total, criado_em FROM pedidos "
        "WHERE cliente_id = %s ORDER BY criado_em DESC LIMIT %s",
        (cliente_id, limite),
    ).fetchall()

    # junta os ids de todos os pedidos numa lista só
    ids = []
    for pedido in pedidos:
        ids.append(pedido[0])

    # uma única query traz os itens de todos os pedidos
    linhas = db.execute(
        "SELECT pedido_id, produto_id, quantidade, preco_unit FROM itens_pedido WHERE pedido_id = ANY(%s)",
        (ids,),
    ).fetchall()

    # separa os itens de cada pedido
    itens_por_pedido = {}
    for linha in linhas:
        pedido_id = linha[0]
        if pedido_id not in itens_por_pedido:
            itens_por_pedido[pedido_id] = []
        itens_por_pedido[pedido_id].append(linha[1:])

    tela = []
    for pedido in pedidos:
        itens = itens_por_pedido.get(pedido[0], [])
        tela.append({"pedido": pedido, "itens": itens})

    return tela
```

Rode o `medir.py` mais uma vez. Agora são **2 queries**. Compare o tempo com o que você anotou no começo.

---

## Caso 4: quando o índice não ajuda

Depois de criar índices, é comum a gente querer indexar tudo. Dois casos para ver que nem sempre funciona.

### A contagem de pedidos pagos

Uma tela do financeiro conta quantos pedidos estão `pago`:

```sql
EXPLAIN ANALYZE SELECT count(*) FROM pedidos WHERE status = 'pago';
```

Que tipo de leitura o Postgres escolheu? Pense na proporção de pedidos que são `pago`. Será que a escolha dele está errada?

Não está. Cerca de 70% da tabela é `pago`, então o banco vai ler quase tudo de qualquer jeito, e ler a tabela direto é mais barato do que ir e voltar no índice milhões de vezes. **Aqui não tem correção:** um índice só ajuda quando a consulta separa poucas linhas.

### A busca por email

O cadastro tem índice em `email`. Compare estas duas buscas pelo mesmo cliente:

```sql
EXPLAIN ANALYZE SELECT * FROM clientes WHERE email = 'Cliente777@Exemplo.com';
```

```sql
EXPLAIN ANALYZE SELECT * FROM clientes WHERE LOWER(email) = 'cliente777@exemplo.com';
```

A primeira usa o índice e a segunda não. Por quê? O índice guarda o email **do jeito que está gravado** (`Cliente777@Exemplo.com`). Quando a consulta aplica `LOWER()`, o banco não consegue usar um índice que guarda outra coisa.

### Correção

Crie um índice que guarda o resultado de `LOWER(email)`, sem mudar a consulta:

```sql
CREATE INDEX idx_clientes_email_lower ON clientes (LOWER(email));
```

Rode a segunda busca de novo: agora ela usa o índice.

---

## Caso 5: o que o índice custa

Todo índice que a gente criou deixa a leitura mais rápida. A pergunta agora é: e a escrita?

Vamos fazer um experimento com duas cópias da tabela de pedidos, uma sem nenhum índice e outra com dois:

```sql
CREATE TABLE t_sem_idx (LIKE pedidos INCLUDING DEFAULTS);
CREATE TABLE t_com_idx (LIKE pedidos INCLUDING DEFAULTS);
CREATE INDEX ON t_com_idx (cliente_id);
CREATE INDEX ON t_com_idx (cliente_id, criado_em DESC);
```

Agora insira a mesma quantidade de pedidos nas duas e compare o tempo que o DBeaver mostra:

```sql
INSERT INTO t_sem_idx SELECT * FROM pedidos LIMIT 500000;
```

```sql
INSERT INTO t_com_idx SELECT * FROM pedidos LIMIT 500000;
```

Compare também o espaço que cada uma ocupa:

```sql
SELECT pg_size_pretty(pg_relation_size('t_sem_idx')) AS tabela,
       pg_size_pretty(pg_total_relation_size('t_com_idx') - pg_relation_size('t_com_idx')) AS indices_da_t_com_idx;
```

Qual foi mais rápida para gravar? Quanto espaço os índices ocupam perto do tamanho da tabela? O que isso diz sobre criar índice em tudo?

**O que esperar:** o insert na tabela com índices é mais lento, porque o banco atualiza cada índice a cada linha, e os índices ocupam um espaço parecido com o da tabela. Moral: crie só os índices que as suas consultas realmente usam.

Para limpar:

```sql
DROP TABLE t_sem_idx, t_com_idx;
```

---

## Desafio

Agora é com você: [abra o desafio do estudo 1](desafio.md).
