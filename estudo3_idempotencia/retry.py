import random
import time


def tentar_de_novo(funcao, tentativas=5, espera_inicial=0.1):
    """
    Chama funcao(). Se der TimeoutError, espera um pouco e tenta de novo.
    A espera máxima dobra a cada tentativa (0,1s, 0,2s, 0,4s...) e o tempo sorteado
    dentro dela evita que todos os clientes tentem exatamente juntos.
    """
    espera = espera_inicial

    for tentativa in range(1, tentativas + 1):
        try:
            return funcao()
        except TimeoutError:
            if tentativa == tentativas:
                raise  # acabaram as tentativas, deixa o erro subir

            time.sleep(random.uniform(0, espera))
            espera = espera * 2
