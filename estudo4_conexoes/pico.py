import sys

from common.carga import rodar_ao_mesmo_tempo
from common.db import conectar

# Uso: pico.py [quantas_requisicoes] [segundos_que_cada_uma_segura_a_conexao]
REQUISICOES = 200
SEGUNDOS = 0.5
if len(sys.argv) > 1:
    REQUISICOES = int(sys.argv[1])
if len(sys.argv) > 2:
    SEGUNDOS = float(sys.argv[2])


def atender_requisicao(numero):
    """Cada requisição abre a sua própria conexão."""
    with conectar() as conexao:
        conexao.execute("SELECT pg_sleep(%s)", (SEGUNDOS,))


def main():
    ok, erros, segundos = rodar_ao_mesmo_tempo(atender_requisicao, REQUISICOES)
    print(f"{len(ok)}/{REQUISICOES} requisições ok | {len(erros)} falharam | {segundos:.1f}s")

    # conta quantas vezes apareceu cada mensagem de erro
    vezes_por_mensagem = {}
    for erro in erros:
        mensagem = str(erro).strip().splitlines()[0][:90]
        vezes_por_mensagem[mensagem] = vezes_por_mensagem.get(mensagem, 0) + 1

    for mensagem, vezes in vezes_por_mensagem.items():
        print(f"  {vezes}x {mensagem}")


if __name__ == "__main__":
    main()
