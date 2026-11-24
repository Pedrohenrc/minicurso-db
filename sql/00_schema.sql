CREATE TABLE clientes (
    id        serial PRIMARY KEY,
    nome      text NOT NULL,
    email     text NOT NULL,
    criado_em timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_clientes_email ON clientes (email);

CREATE TABLE produtos (
    id    serial PRIMARY KEY,
    nome  text NOT NULL,
    preco numeric(10,2) NOT NULL
);

CREATE TABLE estoque (
    produto_id int PRIMARY KEY REFERENCES produtos (id),
    quantidade int NOT NULL
);

CREATE TABLE pedidos (
    id         bigserial PRIMARY KEY,
    cliente_id int NOT NULL REFERENCES clientes (id),
    status     text NOT NULL,
    total      numeric(10,2) NOT NULL,
    criado_em  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE itens_pedido (
    id         bigserial PRIMARY KEY,
    pedido_id  bigint NOT NULL REFERENCES pedidos (id),
    produto_id int NOT NULL REFERENCES produtos (id),
    quantidade int NOT NULL,
    preco_unit numeric(10,2) NOT NULL
);

CREATE TABLE pagamentos (
    id        bigserial PRIMARY KEY,
    pedido_id bigint NOT NULL REFERENCES pedidos (id),
    valor     numeric(10,2) NOT NULL,
    status    text NOT NULL,
    criado_em timestamptz NOT NULL DEFAULT now()
);
