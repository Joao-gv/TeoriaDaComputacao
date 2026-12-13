import json


class MT:
    """Máquina de Turing determinística de uma fita, infinita nas duas direções."""

    LIMITE_PASSOS = 100_000

    def __init__(self, alfabeto_entrada, alfabeto_fita, branco, estados,
                 inicial, aceitacao, rejeicao, delta):
        self.alfabeto_entrada = set(alfabeto_entrada)
        self.alfabeto_fita = set(alfabeto_fita)
        self.branco = branco
        self.estados = set(estados)
        self.inicial = inicial
        self.aceitacao = aceitacao
        self.rejeicao = rejeicao
        self.delta = {
            chave: (proximo, escrever, movimento)
            for chave, (proximo, escrever, movimento) in delta.items()
        }
        self.fita = {}
        self.conteudo_fita = ""
        self.estado_final = None
        self.motivo_parada = None
        self.validar()

    def validar(self):
        """Valida a definição formal e as transições da máquina."""
        if not self.alfabeto_entrada.issubset(self.alfabeto_fita):
            raise ValueError("O alfabeto de entrada deve estar contido no alfabeto da fita.")

        if self.branco not in self.alfabeto_fita:
            raise ValueError("O símbolo branco deve pertencer ao alfabeto da fita.")

        if self.branco in self.alfabeto_entrada:
            raise ValueError("O símbolo branco não pode pertencer ao alfabeto de entrada.")

        if self.inicial not in self.estados:
            raise ValueError("O estado inicial não pertence ao conjunto de estados.")

        if self.aceitacao not in self.estados or self.rejeicao not in self.estados:
            raise ValueError("Os estados de aceitação e rejeição devem existir.")

        if self.aceitacao == self.rejeicao:
            raise ValueError("Os estados de aceitação e rejeição devem ser distintos.")

        estados_de_parada = {self.aceitacao, self.rejeicao}
        for (estado, lido), (proximo, escrever, movimento) in self.delta.items():
            if estado not in self.estados:
                raise ValueError(f"Estado de origem inválido: {estado}")

            if estado in estados_de_parada:
                raise ValueError(f"Não pode haver transições saindo do estado de parada: {estado}")

            if lido not in self.alfabeto_fita:
                raise ValueError(f"Símbolo lido inválido: {lido}")

            if proximo not in self.estados:
                raise ValueError(f"Estado de destino inválido: {proximo}")

            if escrever not in self.alfabeto_fita:
                raise ValueError(f"Símbolo escrito inválido: {escrever}")

            if movimento not in {"L", "R", "S"}:
                raise ValueError(f"Movimento inválido: {movimento}")

    def _ler_conteudo_fita(self):
        posicoes = [posicao for posicao, simbolo in self.fita.items()
                    if simbolo != self.branco]
        if not posicoes:
            return ""

        esquerda, direita = min(posicoes), max(posicoes)
        return "".join(
            self.fita.get(posicao, self.branco)
            for posicao in range(esquerda, direita + 1)
        )

    def aceita(self, palavra):
        """Executa a máquina e retorna True se ela alcançar o estado de aceitação.

        O conteúdo final, sem brancos nas extremidades, fica em
        ``conteudo_fita``. Células brancas internas são mantidas.
        """
        self.fita = {indice: simbolo for indice, simbolo in enumerate(palavra)}
        self.conteudo_fita = ""
        self.estado_final = self.inicial
        self.motivo_parada = None
        cabecote = 0
        passos = 0

        if any(simbolo not in self.alfabeto_entrada for simbolo in palavra):
            self.estado_final = self.rejeicao
            self.motivo_parada = "símbolo fora do alfabeto de entrada"
            self.conteudo_fita = self._ler_conteudo_fita()
            return False

        while self.estado_final not in {self.aceitacao, self.rejeicao}:
            if passos >= self.LIMITE_PASSOS:
                self.estado_final = self.rejeicao
                self.motivo_parada = "limite de passos atingido"
                break

            simbolo_lido = self.fita.get(cabecote, self.branco)
            transicao = self.delta.get((self.estado_final, simbolo_lido))
            if transicao is None:
                self.estado_final = self.rejeicao
                self.motivo_parada = "transição ausente"
                break

            proximo, escrever, movimento = transicao
            self.fita[cabecote] = escrever
            self.estado_final = proximo
            if movimento == "L":
                cabecote -= 1
            elif movimento == "R":
                cabecote += 1
            passos += 1

        self.conteudo_fita = self._ler_conteudo_fita()
        return self.estado_final == self.aceitacao

    @classmethod
    def carregar_json(cls, caminho):
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        delta = {}
        for regra in dados["delta"]:
            chave = (regra["estado"], regra["ler"])
            if chave in delta:
                raise ValueError(f"Transição duplicada no JSON: {chave}")
            delta[chave] = (
                regra["proximo_estado"],
                regra["escrever"],
                regra["movimento"],
            )

        return cls(
            alfabeto_entrada=dados["alfabeto_entrada"],
            alfabeto_fita=dados["alfabeto_fita"],
            branco=dados["branco"],
            estados=dados["estados"],
            inicial=dados["inicial"],
            aceitacao=dados["aceitacao"],
            rejeicao=dados["rejeicao"],
            delta=delta,
        )
