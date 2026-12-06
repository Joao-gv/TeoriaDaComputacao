import unittest
from pathlib import Path
from unittest.mock import patch

from modelos.ap import AP


ROOT = Path(__file__).resolve().parents[1]


class TestAP(unittest.TestCase):

    def _verificar_automato(self, arquivo, casos):
        caminho = ROOT / "exemplos" / "ap" / arquivo
        ap = AP.carregar_json(caminho)

        for palavra, esperado in casos:
            with self.subTest(arquivo=arquivo, palavra=palavra):
                self.assertEqual(ap.aceita(palavra), esperado)

    def test_palindromo_com_separador(self):
        self._verificar_automato(
            "palindromo_com_separador.json",
            [
                ("c", True),
                ("aca", True),
                ("bcb", True),
                ("abcba", True),
                ("bacab", True),
                ("", False),
                ("ac", False),
                ("cab", False),
                ("abca", False),
                ("cba", False),
            ],
        )

    def test_a_n_b_n(self):
        self._verificar_automato(
            "a_n_b_n.json",
            [
                ("", True),
                ("ab", True),
                ("aabb", True),
                ("aaabbb", True),
                ("aaaabbbb", True),
                ("a", False),
                ("b", False),
                ("ba", False),
                ("aab", False),
                ("abb", False),
            ],
        )

    def test_parenteses_balanceados(self):
        self._verificar_automato(
            "parenteses_balanceados.json",
            [
                ("", True),
                ("()", True),
                ("(())", True),
                ("()()", True),
                ("(()())", True),
                ("(", False),
                (")", False),
                ("(()", False),
                ("())", False),
                (")()(", False),
            ],
        )

    def test_rejeita_dpda_nao_deterministico(self):
        with self.assertRaises(ValueError):
            AP(
                alfabeto={"a"},
                estados={"q0", "q1"},
                alfabeto_pilha={"$"},
                inicial="q0",
                simbolo_inicial="$",
                finais={"q1"},
                delta={
                    ("q0", "a", "$"): ("q1", ["$"]),
                    ("q0", None, "$"): ("q1", ["$"]),
                },
            )

    def test_aceita_quando_toda_entrada_foi_lida_em_estado_final(self):
        ap = AP(
            alfabeto=set(),
            estados={"q0", "q1"},
            alfabeto_pilha={"$"},
            inicial="q0",
            simbolo_inicial="$",
            finais={"q1"},
            delta={("q0", None, "$"): ("q1", ["$"])},
        )

        self.assertTrue(ap.aceita(""))

    def test_limite_de_passos_retorna_booleano(self):
        ap = AP.carregar_json(ROOT / "exemplos" / "ap" / "a_n_b_n.json")

        with patch.object(AP, "LIMITE_PASSOS", 1):
            resultado = ap.aceita("ab")

        self.assertIs(resultado, False)


if __name__ == "__main__":
    unittest.main()
