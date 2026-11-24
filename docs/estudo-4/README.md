# 04. Conexões

> **O chamado:** "Na promoção, o sistema caiu com `too many connections`."

O banco não aguenta um número ilimitado de conexões. Quando a loja recebe um pico de acessos e cada requisição abre a própria conexão, o limite estoura e o sistema cai, mesmo que cada consulta seja rápida.

A queda é simulada com o Python, e a investigação é feita no DBeaver.

### Arquivos deste estudo

| Arquivo | Para que serve |
|---|---|
| `estudo4_conexoes/pico.py` | Simula o pico: abre 200 conexões ao mesmo tempo, cada uma segurando meio segundo, e mostra quantas passaram e quais erros deram. Aceita dois argumentos opcionais: o número de requisições e quantos segundos cada uma segura (`pico 40 30`). **É o arquivo que você vai editar** no caso 1. |
| `estudo4_conexoes/desafio_travado.py` | Um pool de 5 conexões que congela quando chegam clientes demais. É o desafio. |
| `estudo4_conexoes/desafio_pool.py` | Mede quantas consultas por segundo o banco entrega com pools de tamanhos diferentes. É o bônus do desafio. |
| `common/db.py` | Tem a função `criar_pool(n)`, que cria um conjunto de `n` conexões reaproveitáveis. |
| `docker-compose.yml` | O Postgres está configurado com limite de 50 conexões. |

---

## Caso 1: o pico da promoção

Na hora da promoção, 200 clientes pediram ao mesmo tempo. A aplicação abre uma conexão nova para cada requisição. Antes de rodar, veja qual é o limite do nosso Postgres:

```sql
SHOW max_connections;
```

Agora simule o pico:

```powershell
uv run python -m estudo4_conexoes.pico
```

Quantas requisições passaram? Quais erros apareceram? Qual é a relação entre esse resultado e o número que você acabou de ver?

No máximo umas 50 passam (menos, porque o DBeaver e o próprio Postgres também usam vagas). As outras recebem `too many connections`: o banco tem 50 vagas e 200 requisições chegaram juntas.

### Correção

Em vez de abrir uma conexão para cada requisição, a aplicação **reaproveita** conexões de um **pool**: 10 conexões abertas, e as requisições esperam a sua vez para usar uma. Edite o `pico.py` em dois pontos.

**1)** Troque o import e crie o pool logo abaixo da leitura dos argumentos:

```python
from common.db import criar_pool
```

```python
# 10 conexões reaproveitadas por todas as requisições
pool = criar_pool(10)
```

**2)** Na função `atender_requisicao`, em vez de abrir uma conexão nova, pegue uma emprestada do pool:

```python
def atender_requisicao(numero):
    """Pega uma conexão emprestada do pool e devolve no fim do `with`."""
    with pool.connection() as conexao:
        conexao.execute("SELECT pg_sleep(%s)", (SEGUNDOS,))
```

**3)** No `main`, feche o pool depois de rodar as requisições:

```python
    ok, erros, segundos = rodar_ao_mesmo_tempo(atender_requisicao, REQUISICOES)
    pool.close()
```

Rode o pico de novo. Agora as 200 passam, em uns 10 segundos (200 × 0,5 s ÷ 10 conexões). É mais lento do que "todo mundo de uma vez", mas **não cai**: as requisições esperam na fila em vez de derrubar o banco.

---

## Caso 2: quem está ocupando as conexões

O sistema caiu, mas quem estava usando as conexões? O banco sabe responder, e a tabela de sistema `pg_stat_activity` mostra tudo que está conectado.

Deixe pronta, em um editor do DBeaver, esta consulta, que conta as conexões por estado:

```sql
SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'loja' GROUP BY state ORDER BY 2 DESC;
```

Agora, no terminal, simule 40 clientes segurando a conexão por 30 segundos:

```powershell
uv run python -m estudo4_conexoes.pico 40 30
```

Enquanto isso roda, volte ao DBeaver e rode a consulta algumas vezes. Quantas conexões estão `active`? E `idle`? O que cada estado significa?

Como o `pico.py` já usa o pool do caso 1, você vai ver **10** conexões `active`, e não 40: o pool limita quantas existem de verdade. (Sem o pool, seriam 40.)

- `active`: está executando uma query agora (as conexões do script).
- `idle`: conectada, mas parada, sem fazer nada (as do DBeaver, por exemplo). Ela continua ocupando uma vaga.

---

## Caso 3: a conexão esquecida

Existe um tipo de conexão pior que a ociosa: a que abre uma transação e esquece de fechar. Ela ocupa uma vaga e ainda pode segurar travas de outras sessões. Acontece, por exemplo, quando o código dá erro no meio ou espera uma chamada externa sem fechar a transação.

Vamos reproduzir. Abra **três editores** no DBeaver, todos em **Manual Commit**, e rode em cada um:

```sql
SELECT 1;
```

Não dê `COMMIT` e deixe as abas assim. Em um **quarto** editor, rode:

```sql
SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'loja' GROUP BY state ORDER BY 2 DESC;
```

```sql
SELECT pid, state, now() - state_change AS parada_ha, left(query, 50) AS ultima_query
FROM pg_stat_activity
WHERE datname = 'loja' AND state LIKE 'idle%'
ORDER BY parada_ha DESC;
```

Que estado aparece para as três conexões? Há quanto tempo elas estão paradas? Rode a segunda consulta de novo daqui a pouco e compare.

O estado é `idle in transaction`, e o tempo parada só cresce.

### Correção

**Libere as conexões:** dê `COMMIT;` (ou `ROLLBACK;`) em cada uma das três abas e rode a consulta de novo. O estado volta para `idle`.

**No código**, a regra é: transação nunca fica aberta por esquecimento. O `with conectar() as conexao:` já garante isso, porque ele fecha a transação ao sair (confirma se deu certo, desfaz se deu erro), mesmo quando o código quebra no meio. E nunca segure uma transação aberta enquanto espera uma chamada externa (um gateway, um e-mail).

**Rede de segurança no banco:** o Postgres pode derrubar sozinho quem ficar parado numa transação por tempo demais. Isso vale para as próximas conexões:

```sql
ALTER DATABASE loja SET idle_in_transaction_session_timeout = '30s';
```

Para desfazer depois do experimento:

```sql
ALTER DATABASE loja RESET idle_in_transaction_session_timeout;
```

---

## Desafio

Agora é com você: [abra o desafio do estudo 4](desafio.md).
