from common.carga import rodar_ao_mesmo_tempo
from common.db import criar_pool

TAMANHOS_DO_POOL = [1, 2, 5, 10, 20, 40]
CLIENTES = 100
QUERIES_POR_CLIENTE = 5

# uma conta grande, só para gastar CPU do banco
CONSULTA_PESADA = "SELECT sum(i) FROM generate_series(1, 200000) i"


def medir(tamanho):
    pool = criar_pool(tamanho)
    pool.wait()  # espera as conexões abrirem antes de começar a medir

    def cliente(numero):
        for _ in range(QUERIES_POR_CLIENTE):
            with pool.connection() as conexao:
                conexao.execute(CONSULTA_PESADA)

    _, erros, segundos = rodar_ao_mesmo_tempo(cliente, CLIENTES, largar_juntas=False)
    pool.close()

    total_de_queries = CLIENTES * QUERIES_POR_CLIENTE
    por_segundo = total_de_queries / segundos
    print(f"pool={tamanho:>3}  {por_segundo:7.0f} queries/s  erros={len(erros)}")


def main():
    for tamanho in TAMANHOS_DO_POOL:
        medir(tamanho)


if __name__ == "__main__":
    main()
