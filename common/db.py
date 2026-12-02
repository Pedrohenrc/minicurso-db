import os

import psycopg
from psycopg_pool import ConnectionPool

URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/loja")

# Desliga o "prepared statement" automático do psycopg.
# Sem isso o tempo das queries repetidas muda no meio do teste e atrapalha a comparação.
OPCOES = {"prepare_threshold": None}


def conectar():
    """Abre uma conexão nova com o banco. Use com `with` para ela fechar sozinha."""
    return psycopg.connect(URL, **OPCOES)


def criar_pool(tamanho, timeout=60):
    """Cria um pool com `tamanho` conexões abertas, que são reaproveitadas."""
    return ConnectionPool(
        URL,
        min_size=tamanho,
        max_size=tamanho,
        kwargs=OPCOES,
        timeout=timeout,
        open=True,
    )
