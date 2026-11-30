import json
class AFD:

    def __init__(self, alfabeto, estados, inicial, finais, delta):
        self.alfabeto = alfabeto
        self.estados = estados
        self.inicial = inicial
        self.finais = finais
        self.delta = delta
        self.validar()

    def validar(self):
        """
        O estado inicial deve existir.

        Todo estado final deve existir.

        Toda transição deve usar um estado de origem, um símbolo e um estado de destino válidos.

        Toda combinação possível de estado e símbolo deve ter uma transição.
        """
        if self.inicial not in self.estados:
            raise ValueError("O estado inicial não pertence ao conjunto de estados.")

        if not self.finais.issubset(self.estados):
            raise ValueError("Existem estados finais que não pertencem ao conjunto de estados.")

        for (estado, simbolo), destino in self.delta.items():
            if estado not in self.estados:
                raise ValueError(f"Estado de origem inválido: {estado}")

            if simbolo not in self.alfabeto:
                raise ValueError(f"Símbolo inválido: {simbolo}")

            if destino not in self.estados:
                raise ValueError(f"Estado de destino inválido: {destino}")

        for estado in self.estados:
            for simbolo in self.alfabeto:
                if (estado, simbolo) not in self.delta:
                    raise ValueError(
                        f"Transição ausente: ({estado}, {simbolo})"
                    )

    def aceita(self, palavra):
        estado_atual = self.inicial

        for simbolo in palavra:

            if simbolo not in self.alfabeto:
                return False

            transicao = (estado_atual, simbolo)

            if transicao not in self.delta:
                return False

            estado_atual = self.delta[transicao]

        return estado_atual in self.finais

    @classmethod
    def carregar_json(cls, caminho):
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        delta = {
            (estado, simbolo): destino
            for estado, transicoes in dados["delta"].items()
            for simbolo, destino in transicoes.items()
        }

        return cls(
            alfabeto=set(dados["alfabeto"]),
            estados=set(dados["estados"]),
            inicial=dados["inicial"],
            finais=set(dados["finais"]),
            delta=delta
        )