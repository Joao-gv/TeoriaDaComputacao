"""Ponto de entrada para executar os simuladores de modelos computacionais."""

from pathlib import Path

from modelos.afd import AFD


RAIZ_PROJETO = Path(__file__).resolve().parent
PASTA_EXEMPLOS = RAIZ_PROJETO / "exemplos"


def escolher_opcao(opcoes, mensagem):
    """Mostra opções numeradas e retorna a opção escolhida (ou None para sair)."""
    while True:
        escolha = input(mensagem).strip()
        if escolha == "0":
            return None
        if escolha.isdigit() and 1 <= int(escolha) <= len(opcoes):
            return opcoes[int(escolha) - 1]
        print("Opção inválida. Tente novamente.")


def executar_afd():
    pasta_afd = PASTA_EXEMPLOS / "afd"
    exemplos = sorted(pasta_afd.glob("*.json"))
    if not exemplos:
        print(f"Nenhum exemplo de AFD encontrado em: {pasta_afd}")
        return

    print("\nExemplos de AFD:")
    for numero, caminho in enumerate(exemplos, start=1):
        print(f"{numero}. {caminho.stem}")
    print("0. Voltar")

    caminho = escolher_opcao(exemplos, "Escolha um exemplo: ")
    if caminho is None:
        return

    try:
        afd = AFD.carregar_json(caminho)
    except (OSError, ValueError, KeyError) as erro:
        print(f"Não foi possível carregar o AFD: {erro}")
        return

    print(f"\nAFD carregado: {caminho.stem}")
    print("Digite uma palavra para verificar (Enter testa a palavra vazia; :q volta).")
    while True:
        palavra = input("Palavra: ")
        if palavra == ":q":
            break
        resultado = "aceita" if afd.aceita(palavra) else "rejeita"
        print(f"O AFD {resultado} a palavra {palavra!r}.")


def executar_menu():
    simuladores = [
        ("AFD", executar_afd, True),
        ("AFN", None, False),
        ("Autômato de Pilha (AP)", None, False),
        ("Máquina de Turing (MT)", None, False),
    ]

    while True:
        print("\n=== Simuladores de Modelos Computacionais ===")
        for numero, (nome, _, pronto) in enumerate(simuladores, start=1):
            estado = "" if pronto else " (em desenvolvimento)"
            print(f"{numero}. {nome}{estado}")
        print("0. Sair")

        escolha = escolher_opcao(simuladores, "Selecione o modelo: ")
        if escolha is None:
            print("Encerrando...")
            return

        nome, executar, pronto = escolha
        if pronto:
            executar()
        else:
            print(f"O simulador de {nome} ainda não foi implementado.")


if __name__ == "__main__":
    executar_menu()
