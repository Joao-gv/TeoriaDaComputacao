import json


class AP:
    """Autômato de Pilha Determinístico (DPDA)."""

    LIMITE_PASSOS = 100_000

    def __init__(self, alfabeto, estados, alfabeto_pilha, inicial,
                 simbolo_inicial, finais, delta):
        self.alfabeto = set(alfabeto)
        self.estados = set(estados)
        self.alfabeto_pilha = set(alfabeto_pilha)
        self.inicial = inicial
        self.simbolo_inicial = simbolo_inicial
        self.finais = set(finais)
        self.delta = {
            chave: (destino, tuple(substituir))
            for chave, (destino, substituir) in delta.items()
        }
        self.validar()

    def validar(self):
        """Valida os componentes do DPDA e a condição de determinismo."""
        if self.inicial not in self.estados:
            raise ValueError("O estado inicial não pertence ao conjunto de estados.")

        if self.simbolo_inicial not in self.alfabeto_pilha:
            raise ValueError("O símbolo inicial da pilha não pertence ao alfabeto da pilha.")

        if not self.finais.issubset(self.estados):
            raise ValueError("Existem estados finais que não pertencem ao conjunto de estados.")

        transicoes_por_estado_topo = {}
        for (estado, entrada, topo), (destino, substituir) in self.delta.items():
            if estado not in self.estados:
                raise ValueError(f"Estado de origem inválido: {estado}")

            if entrada is not None and entrada not in self.alfabeto:
                raise ValueError(f"Símbolo de entrada inválido: {entrada}")

            if topo not in self.alfabeto_pilha:
                raise ValueError(f"Símbolo de pilha inválido: {topo}")

            if destino not in self.estados:
                raise ValueError(f"Estado de destino inválido: {destino}")

            if not set(substituir).issubset(self.alfabeto_pilha):
                raise ValueError(f"Símbolo inválido na substituição da pilha: {substituir}")

            estado_topo = (estado, topo)
            entradas = transicoes_por_estado_topo.setdefault(estado_topo, set())
            if entrada in entradas:
                raise ValueError(f"Mais de uma transição para ({estado}, {entrada}, {topo}).")
            entradas.add(entrada)

        for (estado, topo), entradas in transicoes_por_estado_topo.items():
            if None in entradas and len(entradas) > 1:
                raise ValueError(
                    f"DPDA não determinístico: há transição epsilon e transição de entrada "
                    f"para ({estado}, {topo})."
                )

    def aceita(self, palavra):
        """Simula a palavra e retorna True se terminar em um estado final."""
        estado_atual = self.inicial
        indice = 0
        pilha = [self.simbolo_inicial]
        configuracoes_vistas = set()

        for _ in range(self.LIMITE_PASSOS):
            if indice == len(palavra) and estado_atual in self.finais:
                return True

            configuracao = (estado_atual, indice, tuple(pilha))
            if configuracao in configuracoes_vistas:
                return False
            configuracoes_vistas.add(configuracao)

            if not pilha:
                break

            topo = pilha[-1]
            transicao = None
            consome_entrada = False

            if indice < len(palavra):
                simbolo = palavra[indice]
                if simbolo not in self.alfabeto:
                    return False
                transicao = self.delta.get((estado_atual, simbolo, topo))
                consome_entrada = transicao is not None

            if transicao is None:
                transicao = self.delta.get((estado_atual, None, topo))

            if transicao is None:
                break

            proximo_estado, substituir = transicao
            pilha.pop()
            pilha.extend(substituir)
            estado_atual = proximo_estado
            if consome_entrada:
                indice += 1
        else:
            raise RuntimeError(
                f"A simulação excedeu o limite de {self.LIMITE_PASSOS} passos."
            )

        return indice == len(palavra) and estado_atual in self.finais

    @classmethod
    def carregar_json(cls, caminho):
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        delta = {}
        for regra in dados["delta"]:
            chave = (regra["estado"], regra["entrada"], regra["topo"])
            if chave in delta:
                raise ValueError(f"Transição duplicada no JSON: {chave}")
            delta[chave] = (regra["destino"], regra["substituir"])

        return cls(
            alfabeto=dados["alfabeto"],
            estados=dados["estados"],
            alfabeto_pilha=dados["alfabeto_pilha"],
            inicial=dados["inicial"],
            simbolo_inicial=dados["simbolo_inicial"],
            finais=dados["finais"],
            delta=delta,
        )
