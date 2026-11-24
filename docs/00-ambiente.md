# 00. Preparando o ambiente

Faça isso antes do dia da aula. A parte mais demorada é baixar a imagem do Docker.

### Subir o banco

Na raiz do repositório:

```powershell
uv sync
docker compose up -d --wait
```

O primeiro comando instala as dependências do Python. O segundo sobe o PostgreSQL em segundo plano e espera ele ficar pronto. Na primeira vez, ele cria as tabelas e popula os dados (100 mil clientes, 1 milhão de pedidos, 2 milhões de itens), então a primeira subida demora mais que as outras.

Para começar tudo do zero, apagando os dados: `docker compose down -v` e depois `docker compose up -d --wait`.

### Conectar o DBeaver

Crie uma conexão PostgreSQL com estes dados:

| Campo | Valor |
|---|---|
| Host | `localhost` |
| Porta | `5432` |
| Database | `loja` |
| Usuário | `postgres` |
| Senha | `postgres` |

Para testar, rode `SELECT count(*) FROM pedidos;`. Tem que voltar `1000000`.

### O que você precisa saber do DBeaver

- **Novo editor SQL:** `Ctrl+]`. Cada editor novo é uma **sessão** separada no banco. Vamos usar isso várias vezes: duas abas abertas são dois clientes diferentes.
- **Rodar o comando sob o cursor:** `Ctrl+Enter`. **Rodar o script todo:** `Alt+X`.
- **Tempo de execução:** aparece embaixo, no resultado.
- **Modo de transação:** na barra de ferramentas tem um botão que mostra *Auto*. Nesse modo cada comando é confirmado sozinho. Trocando para *Manual Commit*, os comandos só valem depois de um `COMMIT;` (ou somem com um `ROLLBACK;`).
- **Comando girando sem terminar:** ele está esperando alguma outra sessão. Não é erro, e vamos ver isso no estudo 2.

### Os arquivos do repositório

| Arquivo | Para que serve |
|---|---|
| `docker-compose.yml` | Sobe o Postgres. O `max_connections` está em 50 de propósito, por causa do estudo 4. |
| `sql/00_schema.sql` | Cria as seis tabelas. Roda sozinho na primeira subida. |
| `sql/01_seed.sql` | Enche as tabelas com dados aleatórios. Também roda sozinho. |
| `pyproject.toml` | Lista as dependências do Python, instaladas pelo `uv`. |
| `common/db.py` | Abre conexões com o banco (`conectar`) e cria pools de conexões (`criar_pool`). |
| `common/carga.py` | Dispara várias threads ao mesmo tempo, para simular vários clientes simultâneos. |
| `estudo1_queries/` | `tela_pedidos.py` é a tela de pedidos (você edita no caso 3). `medir.py` roda a tela e conta as queries. `catalogo.py` é o catálogo do desafio. |
| `estudo2_concorrencia/` | `checkout.py` é o checkout (você edita no caso 3). `simular.py` dispara 20 compras ao mesmo tempo. |
| `estudo3_idempotencia/` | `pagamento.py` é o pagamento (você edita no caso 2). `retry.py` tenta de novo. `simular.py` simula dois cliques. |
| `estudo4_conexoes/` | `pico.py` simula o pico de acessos (você edita no caso 1). `desafio_travado.py` é o desafio do pool que trava. `desafio_pool.py` é o bônus. |

### O e-commerce

| Tabela | O que guarda |
|---|---|
| `clientes` | Quem compra: `id, nome, email, criado_em`. |
| `produtos` | O catálogo, com 1.000 produtos: `id, nome, preco`. |
| `estoque` | Quantas unidades de cada produto: `produto_id, quantidade`. |
| `pedidos` | Um pedido por cliente, com `status` (`pendente`, `pago` ou `enviado`), `total` e `criado_em`. |
| `itens_pedido` | As linhas de cada pedido: `pedido_id, produto_id, quantidade, preco_unit`. |
| `pagamentos` | As cobranças de cada pedido. |

Alguns detalhes dos dados que vamos usar: o cliente 1 é uma empresa com uns 10 mil pedidos; só 2% dos pedidos estão `pendente`; os emails têm letras maiúsculas (`Cliente777@Exemplo.com`).

As tabelas quase não têm proteção: só chaves primárias, estrangeiras e um índice em `clientes(email)`. É isso que deixa o e-commerce quebrar.
