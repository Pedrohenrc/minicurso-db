import uuid

from common.carga import rodar_ao_mesmo_tempo
from common.db import conectar
from estudo3_idempotencia.pagamento import pagar
from estudo3_idempotencia.retry import tentar_de_novo


def escolher_pedido_pendente():
    """Pega um pedido pendente e apaga os pagamentos que ele já tinha."""
    with conectar() as conexao:
        linha = conexao.execute(
            "SELECT id, total FROM pedidos WHERE status = 'pendente' ORDER BY id LIMIT 1"
        ).fetchone()
        pedido_id = linha[0]
        valor = linha[1]
        conexao.execute("DELETE FROM pagamentos WHERE pedido_id = %s", (pedido_id,))
    return pedido_id, valor


def contar_pagamentos(pedido_id):
    with conectar() as conexao:
        linha = conexao.execute(
            "SELECT count(*) FROM pagamentos WHERE pedido_id = %s", (pedido_id,)
        ).fetchone()
    return linha[0]


def main():
    pedido_id, valor = escolher_pedido_pendente()
    chave = str(uuid.uuid4())  # a mesma chave nos dois cliques

    def clique(numero):
        # a 1ª tentativa dá timeout (depois de gravar), a 2ª funciona
        timeouts = [True, False]

        def tentativa():
            dar_timeout = timeouts.pop(0)
            return pagar(pedido_id, valor, chave, simular_timeout=dar_timeout)

        return tentar_de_novo(tentativa)

    # dois cliques ao mesmo tempo
    resultados, erros, segundos = rodar_ao_mesmo_tempo(clique, 2)

    cobrancas = contar_pagamentos(pedido_id)
    print(f"pedido {pedido_id} cobrado {cobrancas}x | erros = {len(erros)} | {segundos:.2f}s")

    for erro in erros:
        print("erro:", repr(erro))

    if cobrancas == 1 and len(erros) == 0:
        print("OK")
    else:
        print("BUG: cliente cobrado mais de uma vez, ou recebeu erro")


if __name__ == "__main__":
    main()
