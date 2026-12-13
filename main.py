"""Ponto de entrada para executar os simuladores de modelos computacionais."""

from pathlib import Path

from modelos.afd import AFD
from modelos.afn import AFN
from modelos.ap import AP
from modelos.mt import MT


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


def executar_automato(nome_modelo, classe_modelo, pasta_nome, mostrar_fita=False):
    """Carrega um autômato JSON da pasta indicada e testa palavras digitadas."""
    pasta = PASTA_EXEMPLOS / pasta_nome
    exemplos = sorted(pasta.glob("*.json"))
    if not exemplos:
        print(f"Nenhum exemplo de {nome_modelo} encontrado em: {pasta}")
        return

    print(f"\nExemplos de {nome_modelo}:")
    for numero, caminho in enumerate(exemplos, start=1):
        print(f"{numero}. {caminho.stem}")
    print("0. Voltar")

    caminho = escolher_opcao(exemplos, "Escolha um exemplo: ")
    if caminho is None:
        return

    try:
        automato = classe_modelo.carregar_json(caminho)
    except (OSError, ValueError, KeyError) as erro:
        print(f"Não foi possível carregar o {nome_modelo}: {erro}")
        return

    print(f"\n{nome_modelo} carregado: {caminho.stem}")
    print("Digite uma palavra para verificar (Enter testa a palavra vazia | [voltar] volta para o menu anterior).")
    while True:
        palavra = input("Palavra: ")
        if palavra == "voltar":
            break
        aceita = automato.aceita(palavra)
        resultado = "aceita" if aceita else "rejeita"
        print(f"O {nome_modelo} {resultado} a palavra {palavra!r}.")
        if mostrar_fita and aceita:
            print(f"Conteúdo da fita após a aceitação: {automato.conteudo_fita!r}")
        elif mostrar_fita and automato.motivo_parada == "limite de passos atingido":
            print("A execução parou ao atingir o limite de passos.")


def executar_afd():
    executar_automato("AFD", AFD, "afd")


def executar_afn():
    executar_automato("AFN", AFN, "afn")


def executar_ap():
    executar_automato("AP", AP, "ap")


def executar_mt():
    executar_automato("MT", MT, "mt", mostrar_fita=True)


def executar_menu():
    simuladores = [
        ("AFD", executar_afd, True),
        ("AFN", executar_afn, True),
        ("Autômato de Pilha Determinístico (AP)", executar_ap, True),
        ("Máquina de Turing (MT)", executar_mt, True),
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
