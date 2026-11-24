def tela_pedidos(db, cliente_id, limite=50):
    """Monta a tela: os pedidos mais recentes do cliente, cada um com seus itens."""

    pedidos = db.execute(
        "SELECT id, status, total, criado_em FROM pedidos "
        "WHERE cliente_id = %s ORDER BY criado_em DESC LIMIT %s",
        (cliente_id, limite),
    ).fetchall()

    tela = []
    for pedido in pedidos:
        pedido_id = pedido[0]
        itens = db.execute(
            "SELECT produto_id, quantidade, preco_unit FROM itens_pedido WHERE pedido_id = %s",
            (pedido_id,),
        ).fetchall()
        tela.append({"pedido": pedido, "itens": itens})

    return tela
