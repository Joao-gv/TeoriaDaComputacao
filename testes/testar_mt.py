import unittest
from pathlib import Path
from unittest.mock import patch

from modelos.mt import MT


ROOT = Path(__file__).resolve().parents[1]


class TestMT(unittest.TestCase):

    def _verificar_maquina(self, arquivo, casos):
        caminho = ROOT / "exemplos" / "mt" / arquivo
        mt = MT.carregar_json(caminho)

        for palavra, esperado, fita_esperada in casos:
            with self.subTest(arquivo=arquivo, palavra=palavra):
                self.assertEqual(mt.aceita(palavra), esperado)
                if esperado:
                    self.assertEqual(mt.conteudo_fita, fita_esperada)

    def test_linguagem_regular_termina_em_01(self):
        self._verificar_maquina(
            "termina_em_01.json",
            [
                ("01", True, "01"),
                ("101", True, "101"),
                ("001", True, "001"),
                ("1101", True, "1101"),
                ("0", False, None),
                ("010", False, None),
                ("11", False, None),
                ("", False, None),
            ],
        )

    def test_linguagem_livre_de_contexto_a_n_b_n(self):
        self._verificar_maquina(
            "a_n_b_n.json",
            [
                ("", True, ""),
                ("ab", True, "XY"),
                ("aabb", True, "XXYY"),
                ("aaabbb", True, "XXXYYY"),
                ("a", False, None),
                ("abb", False, None),
                ("ba", False, None),
                ("aab", False, None),
            ],
        )

    def test_soma_unaria_e_conteudo_final_da_fita(self):
        self._verificar_maquina(
            "soma_unaria.json",
            [
                ("1+1", True, "11"),
                ("11+111", True, "11111"),
                ("+1", True, "1"),
                ("1+", True, "1"),
                ("+", True, ""),
                ("1++1", False, None),
                ("11", False, None),
                ("", False, None),
            ],
        )

    def test_limite_de_passos_retorna_booleano(self):
        mt = MT.carregar_json(ROOT / "exemplos" / "mt" / "termina_em_01.json")

        with patch.object(MT, "LIMITE_PASSOS", 1):
            resultado = mt.aceita("01")

        self.assertIs(resultado, False)
        self.assertEqual(mt.motivo_parada, "limite de passos atingido")


if __name__ == "__main__":
    unittest.main()
