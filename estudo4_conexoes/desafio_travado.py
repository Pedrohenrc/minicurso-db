# Escrito por: [NOME DO PROFESSOR]
import sys

from common.carga import rodar_ao_mesmo_tempo
from common.db import criar_pool

# Uso: desafio_travado.py [quantos_clientes]
CLIENTES = 10
if len(sys.argv) > 1:
    CLIENTES = int(sys.argv[1])

# um pool pequeno, de 5 conexões. Quem pedir a 6ª espera uma ser devolvida (até 10 segundos)
pool = criar_pool(5, timeout=10)


def buscar_nome(cliente_id):
    """Busca o nome do cliente. Pega uma conexão do pool."""
    with pool.connection() as conexao:
        linha = conexao.execute("SELECT nome FROM clientes WHERE id = %s", (cliente_id,)).fetchone()
        return linha[0]


def atender_pedido(numero):
    """Atende um pedido: faz um trabalho no banco e depois busca o nome do cliente."""
    with pool.connection() as conexao:
        conexao.execute("SELECT pg_sleep(0.1)")  # representa o trabalho do pedido
        return buscar_nome(numero + 1)


def main():
    ok, erros, segundos = rodar_ao_mesmo_tempo(atender_pedido, CLIENTES)
    pool.close()
    print(f"{len(ok)}/{CLIENTES} pedidos ok | {len(erros)} falharam | {segundos:.1f}s")

    if erros:
        print("primeiro erro:", str(erros[0]).strip().splitlines()[0])


if __name__ == "__main__":
    main()
