import threading
import time
from concurrent.futures import ThreadPoolExecutor


def rodar_ao_mesmo_tempo(funcao, quantidade, largar_juntas=True):
    """
    Chama funcao(0), funcao(1), ... funcao(quantidade - 1), cada uma em uma thread.

    Devolve três coisas: a lista de resultados, a lista de erros e o tempo total (segundos).
    Com largar_juntas=True nenhuma thread começa antes de todas estarem prontas,
    assim elas disputam o banco de verdade.
    """
    resultados = []
    erros = []
    barreira = threading.Barrier(quantidade)

    def tarefa(numero):
        try:
            if largar_juntas:
                barreira.wait()  # espera aqui até a última thread chegar
            resultado = funcao(numero)
            resultados.append(resultado)
        except Exception as erro:
            erros.append(erro)

    inicio = time.perf_counter()
    with ThreadPoolExecutor(quantidade) as executor:
        for numero in range(quantidade):
            executor.submit(tarefa, numero)
    # o `with` só termina quando todas as threads acabam
    segundos = time.perf_counter() - inicio

    return resultados, erros, segundos
