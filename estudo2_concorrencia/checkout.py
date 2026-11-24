import time

from common.db import conectar


def comprar(produto_id=1):
    """Tenta comprar 1 unidade. Devolve True se conseguiu e False se acabou o estoque."""
    with conectar() as conexao:
        linha = conexao.execute(
            "SELECT quantidade FROM estoque WHERE produto_id = %s",
            (produto_id,),
        ).fetchone()
        quantidade = linha[0]

        if quantidade < 1:
            return False

        time.sleep(0.01)

        conexao.execute(
            "UPDATE estoque SET quantidade = quantidade - 1 WHERE produto_id = %s",
            (produto_id,),
        )
        return True
