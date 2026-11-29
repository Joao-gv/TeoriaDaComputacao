import json
class AFD:

    def __init__(self, alfabeto, estados, inicial, finais, delta):
        self.alfabeto = alfabeto
        self.estados = estados
        self.inicial = inicial
        self.finais = finais
        self.delta = delta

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