# 03. Idempotência

> **O chamado:** "Cliente foi cobrado duas vezes."

Aqui o problema não é o código errar: é o mesmo pedido chegar mais de uma vez. O cliente clica duas vezes, a internet falha e a aplicação tenta de novo. O servidor precisa saber lidar com isso sem cobrar duas vezes.

O caso 1 e o desafio são feitos no DBeaver, com duas abas. O caso 2 usa o Python, porque precisamos simular um timeout e uma nova tentativa automática.

### Arquivos deste estudo

| Arquivo | Para que serve |
|---|---|
| `estudo3_idempotencia/pagamento.py` | A função `pagar` grava um pagamento. Ela tem o parâmetro `simular_timeout`, que faz a função gravar a cobrança e **depois** dar timeout, como se a resposta tivesse se perdido no caminho. **É o arquivo que você vai editar** no caso 2. |
| `estudo3_idempotencia/retry.py` | A função `tentar_de_novo` repete a chamada esperando cada vez mais entre as tentativas. Não precisa mexer. |
| `estudo3_idempotencia/simular.py` | Simula dois cliques ao mesmo tempo, cada um com timeout na primeira tentativa, e confere quantas vezes o pedido foi cobrado. Não precisa mexer. |
| `common/carga.py` | Dispara os dois cliques ao mesmo tempo. |

---

## Caso 1: a cobrança duplicada

Uma cliente apertou "Pagar" duas vezes seguidas, na pressa. As duas requisições chegaram juntas no servidor. Vamos reproduzir.

Primeiro escolha um pedido pendente e anote o `id` (vamos chamar de `PEDIDO`):

```sql
SELECT id FROM pedidos WHERE status = 'pendente' LIMIT 1;
```

Abra duas abas no DBeaver (**Sessão A** e **Sessão B**, as duas em **Auto**) e rode o mesmo comando em cada uma:

```sql
INSERT INTO pagamentos (pedido_id, valor, status) VALUES (PEDIDO, 100, 'aprovado');
```

```sql
SELECT * FROM pagamentos WHERE pedido_id = PEDIDO;
```

Quantas cobranças existem para o pedido? O banco reclamou de alguma coisa? O que ele poderia fazer para impedir isso?

Existem **duas** cobranças, e o banco não reclamou de nada: para ele são dois pagamentos válidos.

### Correção

Limpe os pagamentos do pedido e ensine ao banco que **um pedido só pode ter um pagamento**:

```sql
DELETE FROM pagamentos WHERE pedido_id = PEDIDO;
```

```sql
ALTER TABLE pagamentos ADD CONSTRAINT uq_pagamentos_pedido UNIQUE (pedido_id);
```

Se o `ALTER TABLE` reclamar de duplicados que sobraram de antes, apague os repetidos e rode de novo:

```sql
DELETE FROM pagamentos p USING pagamentos q WHERE p.pedido_id = q.pedido_id AND p.id > q.id;
```

Repita o teste com as duas sessões. O segundo clique agora falha com `duplicate key value violates unique constraint`. Não cobra duas vezes, mas a cliente vê um **erro**. Isso ainda não é uma experiência boa, e é isso que o caso 2 resolve.

---

## Caso 2: o retry depois do timeout

Mesmo sem duplo clique, o problema aparece. A aplicação manda o pagamento, o gateway cobra, mas a resposta demora e a aplicação dá timeout. Sem saber se deu certo, ela tenta de novo.

Abra o `estudo3_idempotencia/pagamento.py`. Leia a função `pagar` e responda: em que momento a cobrança é gravada, e em que momento o timeout acontece? Leia também o `retry.py`: quanto a `tentar_de_novo` espera entre as tentativas?

Agora rode:

```powershell
uv run python -m estudo3_idempotencia.simular
```

O script simula dois cliques, cada um com timeout na primeira tentativa e uma nova tentativa depois. Quantas vezes o pedido foi cobrado? Como as tentativas automáticas ajudaram ou atrapalharam?

Se você aplicou a restrição do caso 1, repare também no que acontece com os erros: a nova tentativa tenta gravar de novo e leva o erro de duplicidade.

### Correção

A ideia: cada tentativa de pagamento tem uma **chave**. O servidor guarda as chaves que já viu, junto com a resposta que deu. Se a mesma chave chegar de novo, ele devolve a resposta guardada em vez de cobrar.

**1) A tabela de chaves**, no DBeaver:

```sql
CREATE TABLE idempotency_keys (
    chave     text NOT NULL,
    resposta  jsonb,
    criado_em timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX ON idempotency_keys (chave);
```

O índice único é o que garante que duas chamadas iguais não registram a chave duas vezes.

**2) O código.** Troque o conteúdo do `pagamento.py` por:

```python
from psycopg.types.json import Jsonb

from common.db import conectar


def pagar(pedido_id, valor, chave, simular_timeout=False):
    with conectar() as conexao:
        # tenta registrar a chave. Se ela já existe, o INSERT não faz nada e não devolve linha
        nova = conexao.execute(
            "INSERT INTO idempotency_keys (chave) VALUES (%s) ON CONFLICT DO NOTHING RETURNING chave",
            (chave,),
        ).fetchone()

        if nova is None:
            # chave repetida: devolve a resposta que já tinha sido guardada, sem cobrar de novo
            linha = conexao.execute(
                "SELECT resposta FROM idempotency_keys WHERE chave = %s",
                (chave,),
            ).fetchone()
            return linha[0]

        linha = conexao.execute(
            "INSERT INTO pagamentos (pedido_id, valor, status) VALUES (%s, %s, 'aprovado') RETURNING id",
            (pedido_id, valor),
        ).fetchone()
        resposta = {"pagamento_id": linha[0]}

        # guarda a resposta junto da chave, para as próximas tentativas
        conexao.execute(
            "UPDATE idempotency_keys SET resposta = %s WHERE chave = %s",
            (Jsonb(resposta), chave),
        )

    if simular_timeout:
        raise TimeoutError("gateway não respondeu a tempo")

    return resposta
```

Rode o `simular.py` de novo. O pedido é cobrado **uma única vez**, sem nenhum erro. Se os dois cliques chegam juntos, o segundo espera o primeiro terminar e depois recebe a mesma resposta.

---

## Desafio

Agora é com você: [abra o desafio do estudo 3](desafio.md).
