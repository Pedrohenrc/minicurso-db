# Escrito por: Demétrios
import time

from common.db import conectar
from estudo1_queries.medir import ContadorDeQueries


def catalogo(db, limite=100):
    """Lista os primeiros produtos que têm estoque, com nome e preço."""
    estoques = db.execute(
        "SELECT produto_id FROM estoque WHERE quantidade > 0 ORDER BY produto_id LIMIT %s",
        (limite,),
    ).fetchall()

    produtos = []
    for estoque in estoques:
        produto_id = estoque[0]
        produto = db.execute(
            "SELECT id, nome, preco FROM produtos WHERE id = %s",
            (produto_id,),
        ).fetchone()
        produtos.append(produto)

    return produtos


def main():
    with conectar() as conexao:
        db = ContadorDeQueries(conexao)

        inicio = time.perf_counter()
        produtos = catalogo(db)
        segundos = time.perf_counter() - inicio

        print(f"{len(produtos)} produtos | {db.total} queries | {segundos:.2f}s")


if __name__ == "__main__":
    main()
