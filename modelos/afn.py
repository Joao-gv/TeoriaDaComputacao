import json


class AFN:
    """Autômato Finito Não-Determinístico com função delta em matriz de incidência."""

    def __init__(self, alfabeto, estados, iniciais, finais, delta):
        self.alfabeto = set(alfabeto)
        self.estados = set(estados)
        self.iniciais = set(iniciais)
        self.finais = set(finais)
        self.delta = {
            chave: set(destinos) for chave, destinos in delta.items()
        }
        self.validar()
        self._construir_matriz()

    def validar(self):
        if not self.iniciais:
            raise ValueError("O conjunto de estados iniciais não pode ser vazio.")

        if not self.iniciais.issubset(self.estados):
            raise ValueError("Existem estados iniciais que não pertencem ao conjunto de estados.")

        if not self.finais.issubset(self.estados):
            raise ValueError("Existem estados finais que não pertencem ao conjunto de estados.")

        for (estado, simbolo), destinos in self.delta.items():
            if estado not in self.estados:
                raise ValueError(f"Estado de origem inválido: {estado}")

            if simbolo not in self.alfabeto:
                raise ValueError(f"Símbolo inválido: {simbolo}")

            if not destinos.issubset(self.estados):
                raise ValueError(f"Estados de destino inválidos em ({estado}, {simbolo}): {destinos}")

    def _construir_matriz(self):
        self.estados_ordenados = sorted(self.estados)
        self.alfabeto_ordenado = sorted(self.alfabeto)
        self.indice_estado = {
            estado: i for i, estado in enumerate(self.estados_ordenados)
        }
        self.indice_simbolo = {
            simbolo: j for j, simbolo in enumerate(self.alfabeto_ordenado)
        }

        self.matriz_incidencia = [
            [set() for _ in self.alfabeto_ordenado]
            for _ in self.estados_ordenados
        ]

        for (estado, simbolo), destinos in self.delta.items():
            i = self.indice_estado[estado]
            j = self.indice_simbolo[simbolo]
            self.matriz_incidencia[i][j] = set(destinos)

    def aceita(self, palavra):
        estados_atuais = set(self.iniciais)

        for simbolo in palavra:
            if simbolo not in self.alfabeto:
                return False

            col = self.indice_simbolo[simbolo]
            proximos = set()
            for estado in estados_atuais:
                lin = self.indice_estado[estado]
                proximos.update(self.matriz_incidencia[lin][col])

            if not proximos:
                return False

            estados_atuais = proximos

        return bool(estados_atuais & self.finais)

    @classmethod
    def carregar_json(cls, caminho):
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        delta = {
            (estado, simbolo): set(destinos)
            for estado, transicoes in dados["delta"].items()
            for simbolo, destinos in transicoes.items()
        }

        return cls(
            alfabeto=dados["alfabeto"],
            estados=dados["estados"],
            iniciais=dados["iniciais"],
            finais=dados["finais"],
            delta=delta,
        )
