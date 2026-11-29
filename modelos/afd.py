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