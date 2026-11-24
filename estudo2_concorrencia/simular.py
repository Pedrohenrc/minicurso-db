from common.carga import rodar_ao_mesmo_tempo
from common.db import conectar
from estudo2_concorrencia.checkout import comprar

PRODUTO = 1
COMPRAS = 20


def deixar_estoque_com_1_unidade():
    with conectar() as conexao:
        conexao.execute("UPDATE estoque SET quantidade = 1 WHERE produto_id = %s", (PRODUTO,))


def ler_estoque():
    with conectar() as conexao:
        linha = conexao.execute("SELECT quantidade FROM estoque WHERE produto_id = %s", (PRODUTO,)).fetchone()
    return linha[0]


def uma_compra(numero):
    return comprar(PRODUTO)


def main():
    deixar_estoque_com_1_unidade()

    resultados, erros, segundos = rodar_ao_mesmo_tempo(uma_compra, COMPRAS)

    vendas = resultados.count(True)
    estoque = ler_estoque()
    print(f"{vendas} vendas | estoque final = {estoque} | erros = {len(erros)} | {segundos:.2f}s")

    if erros:
        print("primeiro erro:", erros[0])

    if vendas == 1 and estoque == 0:
        print("OK")
    else:
        print("BUG: vendeu mais do que tinha")


if __name__ == "__main__":
    main()
