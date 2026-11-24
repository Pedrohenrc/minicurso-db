import time

from common.db import conectar
from estudo1_queries.tela_pedidos import tela_pedidos


class ContadorDeQueries:
    """Fica na frente da conexão e conta quantas queries passam por ela."""

    def __init__(self, conexao):
        self.conexao = conexao
        self.total = 0

    def execute(self, sql, parametros=None):
        self.total += 1
        return self.conexao.execute(sql, parametros)


def main():
    with conectar() as conexao:
        db = ContadorDeQueries(conexao)

        inicio = time.perf_counter()
        tela = tela_pedidos(db, cliente_id=1)
        segundos = time.perf_counter() - inicio

        print(f"{len(tela)} pedidos | {db.total} queries | {segundos:.2f}s")


if __name__ == "__main__":
    main()
