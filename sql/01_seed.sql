INSERT INTO clientes (nome, email, criado_em)
SELECT 'Cliente ' || i, 'Cliente' || i || '@Exemplo.com', now() - random() * interval '3 years'
FROM generate_series(1, 100000) i;

INSERT INTO produtos (nome, preco)
SELECT 'Produto ' || i, round((random() * 490 + 10)::numeric, 2)
FROM generate_series(1, 1000) i;

INSERT INTO estoque (produto_id, quantidade)
SELECT id, 100 FROM produtos;

INSERT INTO pedidos (cliente_id, status, total, criado_em)
SELECT CASE WHEN random() < 0.01 THEN 1 ELSE 1 + floor(random() * 100000)::int END,
       CASE WHEN r < 0.02 THEN 'pendente' WHEN r < 0.72 THEN 'pago' ELSE 'enviado' END,
       round((random() * 990 + 10)::numeric, 2),
       now() - random() * interval '365 days'
FROM (SELECT random() AS r FROM generate_series(1, 1000000)) s;

INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unit)
SELECT p, 1 + floor(random() * 1000)::int, 1 + floor(random() * 5)::int,
       round((random() * 490 + 10)::numeric, 2)
FROM generate_series(1, 1000000) p, generate_series(1, 2) k;

INSERT INTO pagamentos (pedido_id, valor, status)
SELECT id, total, 'aprovado' FROM pedidos WHERE status = 'pago' AND id <= 100000;

ANALYZE;
