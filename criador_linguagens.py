"""Assistente interativo para criar, validar e salvar novas linguagens em JSON."""

import json
import re
from pathlib import Path

from modelos.afd import AFD
from modelos.afn import AFN
from modelos.ap import AP
from modelos.mt import MT


class CriacaoCancelada(Exception):
    """Sinaliza que o usuário cancelou a criação da linguagem."""


def normalizar_nome_arquivo(texto):
    """Converte o nome informado em um identificador seguro para arquivo .json."""
    nome = texto.strip()
    if nome.lower().endswith(".json"):
        nome = nome[:-5]
    nome = re.sub(r"[\s\-]+", "_", nome)
    nome = re.sub(r"[^a-zA-Z0-9_]", "", nome)
    nome = nome.strip("_")
    if not nome:
        raise ValueError("Nome inválido. Use letras, números ou '_'.")
    return nome


def _ler_entrada(mensagem):
    """Lê uma linha do usuário, cancelando se digitar 'cancelar'."""
    texto = input(mensagem).strip()
    if texto.lower() == "cancelar":
        raise CriacaoCancelada()
    return texto


def _ler_confirmacao(mensagem, padrao=True):
    """Lê uma resposta sim/não (s/n)."""
    sufixo = "(S/n)" if padrao else "(s/N)"
    while True:
        resposta = _ler_entrada(f"{mensagem} {sufixo}: ").lower()
        if not resposta:
            return padrao
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Responda com 's' ou 'n'.")


def _ler_conjunto(mensagem, permitir_vazio=False):
    """Lê tokens únicos separados por espaço preservando a ordem de inserção."""
    while True:
        texto = _ler_entrada(mensagem)
        if not texto:
            if permitir_vazio:
                return []
            print("Informe ao menos um item.")
            continue

        itens = []
        vistos = set()
        for item in texto.split():
            if item not in vistos:
                vistos.add(item)
                itens.append(item)
        return itens


def _ler_subconjunto(mensagem, universo, permitir_vazio=False):
    """Lê tokens que devem pertencer ao conjunto universo."""
    conjunto_valido = set(universo)
    while True:
        itens = _ler_conjunto(mensagem, permitir_vazio=permitir_vazio)
        invalidos = [item for item in itens if item not in conjunto_valido]
        if invalidos:
            print(f"Itens inválidos (não declarados): {', '.join(invalidos)}")
            continue
        return itens


def _ler_item_valido(mensagem, universo, padrao=None):
    """Lê um único item pertencente ao conjunto universo."""
    conjunto_valido = set(universo)
    while True:
        texto = _ler_entrada(mensagem)
        if not texto and padrao is not None and padrao in conjunto_valido:
            return padrao
        if texto in conjunto_valido:
            return texto
        print(f"Valor inválido. Opções válidas: {', '.join(universo)}")


def _ler_nome_arquivo(pasta_destino):
    """Solicita e valida o nome do arquivo .json de destino."""
    while True:
        texto = _ler_entrada("Nome da linguagem/arquivo (ex: termina_em_aba): ")
        try:
            nome = normalizar_nome_arquivo(texto)
        except ValueError as erro:
            print(erro)
            continue

        caminho = pasta_destino / f"{nome}.json"
        if caminho.exists():
            if not _ler_confirmacao(
                f"O arquivo '{caminho.name}' já existe. Sobrescrever?", padrao=False
            ):
                continue
        return caminho


def _coletar_transicoes(texto_ajuda, parsear_linha):
    """Executa o loop genérico de leitura de transições com ajuda e desfazer."""
    print("\nInforme as transições (uma por linha).")
    print("Comandos: 'fim' conclui | 'desfazer' remove a última | 'ajuda' mostra exemplos | 'cancelar' sai.")
    print(texto_ajuda)

    historico = []
    while True:
        linha = _ler_entrada("> ")
        comando = linha.lower()

        if not linha:
            continue
        if comando == "fim":
            return historico
        if comando == "ajuda":
            print(texto_ajuda)
            continue
        if comando == "desfazer":
            if historico:
                removida = historico.pop()
                print(f"Transição removida: {removida['texto']}")
            else:
                print("Nenhuma transição para desfazer.")
            continue

        try:
            entrada = parsear_linha(linha, historico)
        except ValueError as erro:
            print(f"Erro na transição: {erro}")
            continue

        historico.append({"texto": linha, "dados": entrada})


def _dividir_seta(linha):
    """Divide uma regra no formato '<esquerda> -> <direita>'."""
    partes = linha.split("->")
    if len(partes) != 2:
        raise ValueError("Use '->' separando origem e destino.")
    esquerda = partes[0].strip().split()
    direita = partes[1].strip().split()
    if not esquerda or not direita:
        raise ValueError("Os dois lados de '->' devem ser preenchidos.")
    return esquerda, direita


def _expandir_simbolos_afd(token, alfabeto, faltantes_estado):
    """Expande um token de símbolo do AFD (literal, '*' ou lista separada por vírgula)."""
    if token in alfabeto:
        return [token]
    if token == "*":
        if not faltantes_estado:
            raise ValueError("Não há símbolos restantes sem transição para este estado.")
        return list(faltantes_estado)
    if "," in token:
        simbolos = [parte for parte in token.split(",") if parte]
        if simbolos and all(s in alfabeto for s in simbolos):
            return simbolos
    raise ValueError(f"Símbolo inválido para o alfabeto: {token}")


def _montar_delta_afd(estados, alfabeto, historico):
    """Constrói o dicionário de transições de AFD a partir do histórico."""
    delta = {}
    for item in historico:
        for chave, destino in item["dados"]:
            delta[chave] = destino
    return delta


def _preencher_faltantes_afd(estados, alfabeto, delta):
    """Oferece direcionar transições ausentes de um AFD para um estado de erro."""
    faltantes = [
        (estado, simbolo)
        for estado in estados
        for simbolo in alfabeto
        if (estado, simbolo) not in delta
    ]
    if not faltantes:
        return True

    print(f"\nExistem {len(faltantes)} transição(ões) ausente(s) no AFD.")
    if not _ler_confirmacao(
        "Deseja enviar automaticamente as transições ausentes para um estado de erro?",
        padrao=True,
    ):
        return False

    nome_erro = _ler_entrada("Nome do estado de erro [Enter usa 'erro']: ") or "erro"
    if nome_erro not in estados:
        estados.append(nome_erro)

    for estado in estados:
        for simbolo in alfabeto:
            if (estado, simbolo) not in delta:
                delta[(estado, simbolo)] = nome_erro
    return True


def _construir_afd():
    """Coleta dados de um AFD e retorna (instancia, dicionario_json)."""
    alfabeto = _ler_conjunto("Alfabeto (ex: 0 1): ")
    estados = _ler_conjunto("Estados (ex: q0 q1 q2): ")
    inicial = _ler_item_valido("Estado inicial: ", estados)
    finais = _ler_subconjunto(
        "Estados finais (separados por espaço, ou Enter para nenhum): ",
        estados,
        permitir_vazio=True,
    )

    conjunto_estados = set(estados)
    conjunto_alfabeto = set(alfabeto)
    texto_ajuda = (
        "Formato AFD: <estado> <simbolo> -> <destino>\n"
        "  Exemplos: q0 0 -> q1 | q0 0,1 -> q0 | q1 * -> erro"
    )

    def parsear_afd(linha, historico):
        esquerda, direita = _dividir_seta(linha)
        if len(esquerda) != 2 or len(direita) != 1:
            raise ValueError("Use: <estado> <simbolo> -> <destino>")
        estado, token_simbolo = esquerda
        destino = direita[0]
        if estado not in conjunto_estados:
            raise ValueError(f"Estado de origem inválido: {estado}")
        if destino not in conjunto_estados:
            raise ValueError(f"Estado de destino inválido: {destino}")

        delta_atual = _montar_delta_afd(estados, alfabeto, historico)
        faltantes_estado = [
            s for s in alfabeto if (estado, s) not in delta_atual
        ]
        simbolos = _expandir_simbolos_afd(
            token_simbolo, conjunto_alfabeto, faltantes_estado
        )
        return [((estado, s), destino) for s in simbolos]

    historico = []
    while True:
        novas = _coletar_transicoes(texto_ajuda, parsear_afd)
        historico.extend(novas)
        delta = _montar_delta_afd(estados, alfabeto, historico)

        if not _preencher_faltantes_afd(estados, alfabeto, delta):
            if _ler_confirmacao("Deseja informar mais transições agora?", padrao=True):
                continue

        try:
            automato = AFD(
                alfabeto=set(alfabeto),
                estados=set(estados),
                inicial=inicial,
                finais=set(finais),
                delta=delta,
            )
            break
        except ValueError as erro:
            print(f"AFD inválido: {erro}")
            if not _ler_confirmacao("Deseja ajustar adicionando mais transições?", padrao=True):
                raise

    delta_json = {}
    for estado in estados:
        transicoes_estado = {}
        for simbolo in alfabeto:
            if (estado, simbolo) in delta:
                transicoes_estado[simbolo] = delta[(estado, simbolo)]
        delta_json[estado] = transicoes_estado

    dados_json = {
        "alfabeto": alfabeto,
        "estados": estados,
        "inicial": inicial,
        "finais": finais,
        "delta": delta_json,
    }
    return automato, dados_json


def _construir_afn():
    """Coleta dados de um AFN e retorna (instancia, dicionario_json)."""
    alfabeto = _ler_conjunto("Alfabeto (ex: 0 1): ")
    estados = _ler_conjunto("Estados (ex: q0 q1 q2): ")
    iniciais = _ler_subconjunto(
        "Estados iniciais (separados por espaço): ", estados, permitir_vazio=False
    )
    finais = _ler_subconjunto(
        "Estados finais (separados por espaço, ou Enter para nenhum): ",
        estados,
        permitir_vazio=True,
    )

    conjunto_estados = set(estados)
    conjunto_alfabeto = set(alfabeto)
    texto_ajuda = (
        "Formato AFN: <estado> <simbolo> -> <destino1> [destino2 ...]\n"
        "  Use '-' ou 'vazio' no destino para conjunto vazio.\n"
        "  Exemplos: q0 0 -> q0 q1 | q1 1 -> q2 | q2 0 -> -"
    )

    def parsear_afn(linha, _historico):
        esquerda, direita = _dividir_seta(linha)
        if len(esquerda) != 2:
            raise ValueError("Use: <estado> <simbolo> -> <destinos...>")
        estado, simbolo = esquerda
        if estado not in conjunto_estados:
            raise ValueError(f"Estado de origem inválido: {estado}")
        if simbolo not in conjunto_alfabeto:
            raise ValueError(f"Símbolo inválido: {simbolo}")

        if len(direita) == 1 and direita[0].lower() in ("-", "vazio"):
            destinos = []
        else:
            destinos = []
            for token in direita:
                for destino in (token.split(",") if "," in token and token not in conjunto_estados else [token]):
                    if destino not in conjunto_estados:
                        raise ValueError(f"Estado de destino inválido: {destino}")
                    if destino not in destinos:
                        destinos.append(destino)

        return (estado, simbolo), destinos

    historico = _coletar_transicoes(texto_ajuda, parsear_afn)
    delta = {}
    for item in historico:
        chave, destinos = item["dados"]
        atuais = delta.setdefault(chave, set())
        atuais.update(destinos)

    automato = AFN(
        alfabeto=alfabeto,
        estados=estados,
        iniciais=iniciais,
        finais=finais,
        delta=delta,
    )

    delta_json = {}
    for estado in estados:
        transicoes_estado = {}
        for simbolo in alfabeto:
            if (estado, simbolo) in delta:
                transicoes_estado[simbolo] = sorted(delta[(estado, simbolo)])
        if transicoes_estado:
            delta_json[estado] = transicoes_estado

    dados_json = {
        "alfabeto": alfabeto,
        "estados": estados,
        "iniciais": iniciais,
        "finais": finais,
        "delta": delta_json,
    }
    return automato, dados_json


def _construir_ap():
    """Coleta dados de um AP determinístico (DPDA) e retorna (instancia, dicionario_json)."""
    alfabeto = _ler_conjunto("Alfabeto de entrada (ex: a b): ")
    estados = _ler_conjunto("Estados (ex: inicial le_a le_b aceita): ")
    alfabeto_pilha = _ler_conjunto("Alfabeto da pilha (ex: $ A): ")
    inicial = _ler_item_valido("Estado inicial: ", estados)
    padrao_pilha = "$" if "$" in alfabeto_pilha else None
    prompt_pilha = (
        "Símbolo inicial da pilha [Enter usa '$']: "
        if padrao_pilha
        else "Símbolo inicial da pilha: "
    )
    simbolo_inicial = _ler_item_valido(prompt_pilha, alfabeto_pilha, padrao=padrao_pilha)
    finais = _ler_subconjunto(
        "Estados finais (separados por espaço, ou Enter para nenhum): ",
        estados,
        permitir_vazio=True,
    )

    conjunto_estados = set(estados)
    conjunto_alfabeto = set(alfabeto)
    conjunto_pilha = set(alfabeto_pilha)
    texto_ajuda = (
        "Formato AP: <estado> <entrada|eps> <topo> -> <destino> <substituir... | ->\n"
        "  Use 'eps' para transição vazia e '-' para desempilhar (lista vazia).\n"
        "  'substituir' vai da base para o topo da pilha.\n"
        "  Exemplos: inicial a $ -> le_a $ A | le_a b A -> le_b - | le_b eps $ -> aceita $"
    )

    def parsear_ap(linha, historico):
        esquerda, direita = _dividir_seta(linha)
        if len(esquerda) != 3 or len(direita) < 2:
            raise ValueError("Use: <estado> <entrada|eps> <topo> -> <destino> <substituir...>")

        estado, token_entrada, topo = esquerda
        destino = direita[0]
        tokens_substituir = direita[1:]

        if estado not in conjunto_estados:
            raise ValueError(f"Estado de origem inválido: {estado}")

        if token_entrada in conjunto_alfabeto:
            entrada = token_entrada
        elif token_entrada.lower() in ("eps", "epsilon", "ε"):
            entrada = None
        else:
            raise ValueError(f"Símbolo de entrada inválido: {token_entrada}")

        if topo not in conjunto_pilha:
            raise ValueError(f"Símbolo de pilha inválido: {topo}")
        if destino not in conjunto_estados:
            raise ValueError(f"Estado de destino inválido: {destino}")

        if len(tokens_substituir) == 1 and tokens_substituir[0].lower() in ("-", "vazio"):
            substituir = []
        else:
            for simb in tokens_substituir:
                if simb not in conjunto_pilha:
                    raise ValueError(f"Símbolo inválido na substituição da pilha: {simb}")
            substituir = tokens_substituir

        chave = (estado, entrada, topo)
        chaves_existentes = {item["dados"][0] for item in historico}
        if chave in chaves_existentes:
            raise ValueError(f"Transição duplicada para ({estado}, {token_entrada}, {topo}).")

        # Checa conflito de determinismo imediatamente para feedback rápido.
        for item in historico:
            est_ant, ent_ant, topo_ant = item["dados"][0]
            if est_ant == estado and topo_ant == topo:
                if (entrada is None) != (ent_ant is None):
                    raise ValueError(
                        f"Conflito de determinismo: já existe transição para ({estado}, {topo}) com "
                        f"{'epsilon' if ent_ant is None else ent_ant}."
                    )

        return chave, (destino, substituir)

    historico = _coletar_transicoes(texto_ajuda, parsear_ap)
    delta = {item["dados"][0]: item["dados"][1] for item in historico}

    automato = AP(
        alfabeto=alfabeto,
        estados=estados,
        alfabeto_pilha=alfabeto_pilha,
        inicial=inicial,
        simbolo_inicial=simbolo_inicial,
        finais=finais,
        delta=delta,
    )

    delta_json = [
        {
            "estado": estado,
            "entrada": entrada,
            "topo": topo,
            "destino": destino,
            "substituir": substituir,
        }
        for (estado, entrada, topo), (destino, substituir) in delta.items()
    ]

    dados_json = {
        "alfabeto": alfabeto,
        "estados": estados,
        "alfabeto_pilha": alfabeto_pilha,
        "inicial": inicial,
        "simbolo_inicial": simbolo_inicial,
        "finais": finais,
        "delta": delta_json,
    }
    return automato, dados_json


def _ler_branco_mt(alfabeto_entrada):
    """Lê o símbolo branco da MT garantindo que não pertença ao alfabeto de entrada."""
    conjunto_entrada = set(alfabeto_entrada)
    padrao_disponivel = "_" not in conjunto_entrada
    prompt = (
        "Símbolo branco [Enter usa '_']: "
        if padrao_disponivel
        else "Símbolo branco (não pode estar no alfabeto de entrada): "
    )
    while True:
        texto = _ler_entrada(prompt)
        if not texto and padrao_disponivel:
            return "_"
        tokens = texto.split()
        if len(tokens) != 1:
            print("Informe exatamente um símbolo para o branco.")
            continue
        branco = tokens[0]
        if branco in conjunto_entrada:
            print("O símbolo branco não pode pertencer ao alfabeto de entrada.")
            continue
        return branco


def _construir_mt():
    """Coleta dados de uma Máquina de Turing determinística e retorna (instancia, json)."""
    alfabeto_entrada = _ler_conjunto("Alfabeto de entrada (ex: 0 1): ")
    branco = _ler_branco_mt(alfabeto_entrada)
    extras_fita = _ler_conjunto(
        "Símbolos extras da fita além da entrada e do branco (Enter para nenhum): ",
        permitir_vazio=True,
    )
    alfabeto_fita = []
    vistos_fita = set()
    for simbolo in alfabeto_entrada + extras_fita + [branco]:
        if simbolo not in vistos_fita:
            vistos_fita.add(simbolo)
            alfabeto_fita.append(simbolo)

    estados = _ler_conjunto("Estados (ex: q0 q1 aceita rejeita): ")
    inicial = _ler_item_valido("Estado inicial: ", estados)
    padrao_aceitacao = "aceita" if "aceita" in estados else None
    prompt_aceitacao = (
        "Estado de aceitação [Enter usa 'aceita']: "
        if padrao_aceitacao
        else "Estado de aceitação: "
    )
    aceitacao = _ler_item_valido(prompt_aceitacao, estados, padrao=padrao_aceitacao)

    estados_rejeicao = [e for e in estados if e != aceitacao]
    padrao_rejeicao = "rejeita" if "rejeita" in estados_rejeicao else None
    prompt_rejeicao = (
        "Estado de rejeição [Enter usa 'rejeita']: "
        if padrao_rejeicao
        else "Estado de rejeição: "
    )
    rejeicao = _ler_item_valido(
        prompt_rejeicao, estados_rejeicao, padrao=padrao_rejeicao
    )

    conjunto_estados = set(estados)
    conjunto_fita = set(alfabeto_fita)
    estados_parada = {aceitacao, rejeicao}
    texto_ajuda = (
        "Formato MT: <estado> <ler> -> <proximo_estado> <escrever> <L|R|S>\n"
        "  Movimentos: L (esquerda), R (direita), S (parado).\n"
        "  Exemplo: q0 0 -> q1 X R"
    )

    def parsear_mt(linha, historico):
        esquerda, direita = _dividir_seta(linha)
        if len(esquerda) != 2 or len(direita) != 3:
            raise ValueError(
                "Use: <estado> <ler> -> <proximo_estado> <escrever> <L|R|S>"
            )

        estado, ler = esquerda
        proximo, escrever, movimento_raw = direita
        movimento = movimento_raw.upper()

        if estado not in conjunto_estados:
            raise ValueError(f"Estado de origem inválido: {estado}")
        if estado in estados_parada:
            raise ValueError(
                f"Não pode haver transições saindo do estado de parada: {estado}"
            )
        if ler not in conjunto_fita:
            raise ValueError(f"Símbolo lido inválido para a fita: {ler}")
        if proximo not in conjunto_estados:
            raise ValueError(f"Estado de destino inválido: {proximo}")
        if escrever not in conjunto_fita:
            raise ValueError(f"Símbolo escrito inválido para a fita: {escrever}")
        if movimento not in ("L", "R", "S"):
            raise ValueError(f"Movimento inválido: {movimento_raw}. Use L, R ou S.")

        chave = (estado, ler)
        chaves_existentes = {item["dados"][0] for item in historico}
        if chave in chaves_existentes:
            raise ValueError(f"Transição duplicada para ({estado}, {ler}).")

        return chave, (proximo, escrever, movimento)

    historico = _coletar_transicoes(texto_ajuda, parsear_mt)
    delta = {item["dados"][0]: item["dados"][1] for item in historico}

    automato = MT(
        alfabeto_entrada=alfabeto_entrada,
        alfabeto_fita=alfabeto_fita,
        branco=branco,
        estados=estados,
        inicial=inicial,
        aceitacao=aceitacao,
        rejeicao=rejeicao,
        delta=delta,
    )

    delta_json = [
        {
            "estado": estado,
            "ler": ler,
            "proximo_estado": proximo,
            "escrever": escrever,
            "movimento": movimento,
        }
        for (estado, ler), (proximo, escrever, movimento) in delta.items()
    ]

    dados_json = {
        "alfabeto_entrada": alfabeto_entrada,
        "alfabeto_fita": alfabeto_fita,
        "branco": branco,
        "estados": estados,
        "inicial": inicial,
        "aceitacao": aceitacao,
        "rejeicao": rejeicao,
        "delta": delta_json,
    }
    return automato, dados_json


# Registro extensível por modelo.
PERFIS_MODELOS = {
    "afd": {
        "titulo": "AFD",
        "pasta": "afd",
        "classe": AFD,
        "construir": _construir_afd,
        "mostrar_fita": False,
    },
    "afn": {
        "titulo": "AFN",
        "pasta": "afn",
        "classe": AFN,
        "construir": _construir_afn,
        "mostrar_fita": False,
    },
    "ap": {
        "titulo": "Autômato de Pilha Determinístico (AP)",
        "pasta": "ap",
        "classe": AP,
        "construir": _construir_ap,
        "mostrar_fita": False,
    },
    "mt": {
        "titulo": "Máquina de Turing (MT)",
        "pasta": "mt",
        "classe": MT,
        "construir": _construir_mt,
        "mostrar_fita": True,
    },
}


def _testar_palavras_antes_de_salvar(titulo, automato, mostrar_fita=False):
    """Permite testar palavras no autômato recém-criado antes de gravar em disco."""
    print(
        "\nTeste rápido (Enter testa a palavra vazia | "
        "[salvar] grava o arquivo | [cancelar] descarta):"
    )
    while True:
        palavra = input("Palavra de teste: ")
        comando = palavra.strip().lower()
        if comando == "salvar":
            return True
        if comando == "cancelar":
            return False
        aceita = automato.aceita(palavra)
        resultado = "aceita" if aceita else "rejeita"
        print(f"O {titulo} {resultado} a palavra {palavra!r}.")
        if mostrar_fita and aceita:
            print(f"Conteúdo da fita após a aceitação: {automato.conteudo_fita!r}")


def criar_linguagem(modelo_chave, pasta_exemplos):
    """Executa o assistente interativo e retorna o Path do JSON salvo, ou None."""
    if modelo_chave not in PERFIS_MODELOS:
        raise ValueError(f"Modelo não suportado pelo assistente: {modelo_chave}")

    perfil = PERFIS_MODELOS[modelo_chave]
    pasta_destino = Path(pasta_exemplos) / perfil["pasta"]
    pasta_destino.mkdir(parents=True, exist_ok=True)

    print(f"\n=== Criar nova linguagem ({perfil['titulo']}) ===")
    print("Digite 'cancelar' a qualquer momento para voltar sem salvar.\n")

    try:
        caminho = _ler_nome_arquivo(pasta_destino)
        automato, dados_json = perfil["construir"]()
        if not _testar_palavras_antes_de_salvar(
            perfil["titulo"],
            automato,
            mostrar_fita=perfil.get("mostrar_fita", False),
        ):
            print("Criação descartada.")
            return None
    except CriacaoCancelada:
        print("Criação cancelada.")
        return None
    except ValueError as erro:
        print(f"Não foi possível validar o {perfil['titulo']}: {erro}")
        return None

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados_json, arquivo, indent=4, ensure_ascii=False)
        arquivo.write("\n")

    print(f"Linguagem salva com sucesso em: {caminho}")
    return caminho
