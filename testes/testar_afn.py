import unittest
from pathlib import Path

from modelos.afn import AFN

ROOT = Path(__file__).resolve().parents[1]


class TestAFN(unittest.TestCase):

    def _verificar_automato(self, arquivo, casos):
        caminho = ROOT / "exemplos" / "afn" / arquivo
        afn = AFN.carregar_json(caminho)

        for palavra, esperado in casos:
            with self.subTest(arquivo=arquivo, palavra=palavra):
                self.assertEqual(afn.aceita(palavra), esperado)

    def test_termina_em_01(self):
        self._verificar_automato(
            "termina_em_01.json",
            [
                ("01", True),
                ("101", True),
                ("001", True),
                ("", False),
                ("010", False),
                ("11", False),
                ("02", False),
            ],
        )

    def test_reais_ponto_flutuante(self):
        self._verificar_automato(
            "reais_ponto_flutuante.json",
            [
                ("3.14", True),
                ("+0.5", True),
                ("-12.00", True),
                (".5", False),
                ("12.", False),
                ("12", False),
                ("-1.2.3", False),
                ("", False),
            ],
        )

    def test_sufixo_abc_ou_bca(self):
        self._verificar_automato(
            "sufixo_abc_ou_bca.json",
            [
                ("abc", True),
                ("bca", True),
                ("cabca", True),
                ("bbabc", True),
                ("abcb", False),
                ("bcab", False),
                ("", False),
            ],
        )

    def test_validacao_e_matriz_incidencia(self):
        caminho = ROOT / "exemplos" / "afn" / "termina_em_01.json"
        afn = AFN.carregar_json(caminho)
        i_q0 = afn.indice_estado["q0"]
        j_0 = afn.indice_simbolo["0"]
        self.assertEqual(afn.matriz_incidencia[i_q0][j_0], {"q0", "q1"})

        with self.assertRaises(ValueError):
            AFN({"0"}, {"q0"}, set(), {"q0"}, {})

        with self.assertRaises(ValueError):
            AFN({"0"}, {"q0"}, {"q9"}, {"q0"}, {})

        with self.assertRaises(ValueError):
            AFN({"0"}, {"q0"}, {"q0"}, {"q9"}, {})


if __name__ == "__main__":
    unittest.main()
