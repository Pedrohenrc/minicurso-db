# Desafio

São duas partes: a **parte 1** é de índices e a **parte 2** é outro N+1.

## Parte 1: índices

O desenvolvedor **Bonfim** reclamou que duas consultas continuam lentas. O time de operações roda as duas todo dia:

```sql
SELECT * FROM pedidos WHERE status = 'pendente' AND criado_em > now() - interval '1 day';
```

```sql
SELECT * FROM pedidos WHERE status = 'enviado' AND criado_em >= now() - interval '1 day';
```

Para cada uma: investigue com `EXPLAIN ANALYZE`, corrija e confirme a melhora.

Depois responda:

- Um único índice resolve as duas?
- Se não, qual a diferença entre as soluções que você escolheu para cada uma, e qual ocupa menos espaço?

## Parte 2: outro N+1

A loja precisa de uma tela com os 100 primeiros produtos que têm estoque, mostrando **nome e preço**. Para resolver esse problema, o desenvolvedor Demétrios fez uma solução, utilize seus conhecimentos para verificar se a solução está correta.

Abra o `estudo1_queries/catalogo.py`, leia a função `catalogo` e rode:

```powershell
uv run python -m estudo1_queries.catalogo
```

Responda antes de mexer:

- Quantas queries ela dispara? De onde vem esse número?
- É o mesmo problema do caso 3?

Agora corrija. O resultado tem que continuar o mesmo (os mesmos 100 produtos, com id, nome e preço), mas com **2 queries**.

Dica: lembre do que fizemos no caso 3.

---

Para refazer o estudo do zero, tirando os índices que você criou, apague-os um por um com `DROP INDEX`.
