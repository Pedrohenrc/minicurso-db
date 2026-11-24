# Minicurso: Database Engineering na prática

PostgreSQL + Python 3.12 + Docker + uv, com DBeaver como cliente SQL. Um e-commerce fictício que "quebra" a cada estudo.

O material de acompanhamento da aula está em [`docs/`](docs/README.md) (formato GitBook: `.gitbook.yaml` + `docs/SUMMARY.md`).

| Bloco | Página |
|---|---|
| Abertura | [00. Preparando o ambiente](docs/00-ambiente.md) |
| Estudo 1: consultas ineficientes | [docs/estudo-1](docs/estudo-1/README.md) |
| Estudo 2: concorrência | [docs/estudo-2](docs/estudo-2/README.md) |
| Intervalo | |
| Estudo 3: idempotência | [docs/estudo-3](docs/estudo-3/README.md) |
| Estudo 4: conexões | [docs/estudo-4](docs/estudo-4/README.md) |
| Encerramento | [docs/05-encerramento.md](docs/05-encerramento.md) |

## Setup rápido

```powershell
uv sync
docker compose up -d --wait
```

DBeaver: PostgreSQL, `localhost:5432`, banco `loja`, usuário e senha `postgres`.
Scripts Python: da raiz do repo, `uv run python -m estudoN_x.modulo` (ex.: `uv run python -m estudo2_concorrencia.simular`).

## Reset

Do zero (refaz o seed): `docker compose down -v; docker compose up -d --wait`.

## Checklist do professor

- [ ] Testar `docker compose up` e `uv sync` do zero em máquina limpa
- [ ] Testar a conexão do DBeaver em uma máquina dos alunos
- [ ] Ensaiar o minicurso inteiro, principalmente os Estudos 2 e 4
- [ ] Baixar a imagem antes: `docker pull postgres:16`
- [ ] Slides-resumo por estudo
- [ ] Material só do professor, ignorado pelo git: [solucoes/ROTEIRO.md](solucoes/ROTEIRO.md) (ordem, termos e analogias) e [solucoes/GABARITO.md](solucoes/GABARITO.md) (respostas por caso e desafio; os casos já têm a correção guiada nas páginas, só os desafios ficam em aberto)
