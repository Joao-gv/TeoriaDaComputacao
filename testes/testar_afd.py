import unittest
from pathlib import Path

from modelos.afd import AFD

ROOT = Path(__file__).resolve().parents[1]

class TestAFD(unittest.TestCase):

    def _verificar_automato(self, arquivo, casos):
        caminho = ROOT / "exemplos" / "afd" / arquivo
        afd = AFD.carregar_json(caminho)

        for palavra, esperado in casos:
            with self.subTest(palavra=palavra):
                self.assertEqual(afd.aceita(palavra), esperado)

    def test_divisiveis_por_3(self):
        self. _verificar_automato(
            "divisiveis_por_3.json",
            [
                ("3", True),
                ("12", True),
                ("15", True),
                ("10", False),
                ("14", False),
            ],
        )

    def test_paridade_a_b(self):
        self. _verificar_automato(
            "paridade_a_b.json",
            [
                ("aa", True),
                ("bb", True),
                ("abab", True),
                ("aab", False),
                ("abb", False),
            ],
        )

    def test_multiplos_de_5_a(self):
        self. _verificar_automato(
            "multiplos_de_5_a.json",
            [
                ("b", True),
                ("bb", True),
                ("aaaaa", True),
                ("aaaab", False),
                ("aaaaaa", False),
            ],
        )


if __name__ == "__main__":
    unittest.main()
