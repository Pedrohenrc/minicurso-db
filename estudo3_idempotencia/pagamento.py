from common.db import conectar


def pagar(pedido_id, valor, chave, simular_timeout=False):
    """
    Grava o pagamento do pedido.

    `chave` identifica a tentativa de pagar. Por enquanto ela não é usada.
    `simular_timeout=True` grava o pagamento e depois dá timeout, como se a resposta
    tivesse se perdido no caminho.
    """
    with conectar() as conexao:
        linha = conexao.execute(
            "INSERT INTO pagamentos (pedido_id, valor, status) VALUES (%s, %s, 'aprovado') RETURNING id",
            (pedido_id, valor),
        ).fetchone()
        pagamento_id = linha[0]

    if simular_timeout:
        raise TimeoutError("gateway não respondeu a tempo")

    return {"pagamento_id": pagamento_id}
