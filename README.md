# Minicurso: Database Engineering na prática

PostgreSQL + Python 3.12 + Docker + uv, com DBeaver como cliente SQL. Um e-commerce fictício que "quebra" a cada estudo.

Este repositório tem as atividades. O passo a passo da aula está no GitBook do minicurso.

## Link do Material
https://pedro-23.gitbook.io/pedro-docs

## Setup rápido

```powershell
uv sync
docker compose up -d --wait
```

DBeaver: PostgreSQL, `localhost:5432`, banco `loja`, usuário e senha `postgres`.
Scripts Python: da raiz do repo, `uv run python -m estudoN_x.modulo` (ex.: `uv run python -m estudo2_concorrencia.simular`).

## Reset

Do zero (refaz o seed): `docker compose down -v; docker compose up -d --wait`.
