import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from criador_linguagens import (
    _expandir_simbolos_afd,
    criar_linguagem,
    normalizar_nome_arquivo,
)
from modelos.afd import AFD
from modelos.afn import AFN
from modelos.ap import AP
from modelos.mt import MT


class TestCriadorLinguagens(unittest.TestCase):

    def test_normalizar_nome_arquivo(self):
        self.assertEqual(normalizar_nome_arquivo("minha linguagem"), "minha_linguagem")
        self.assertEqual(normalizar_nome_arquivo("teste-01.json"), "teste_01")
        with self.assertRaises(ValueError):
            normalizar_nome_arquivo("!!!")

    def test_expandir_simbolos_afd(self):
        alfabeto = {"0", "1", ","}
        self.assertEqual(_expandir_simbolos_afd(",", alfabeto, ["0", "1", ","]), [","])
        self.assertEqual(_expandir_simbolos_afd("0,1", {"0", "1"}, ["0", "1"]), ["0", "1"])
        self.assertEqual(_expandir_simbolos_afd("*", {"0", "1", "2"}, ["1", "2"]), ["1", "2"])
        with self.assertRaises(ValueError):
            _expandir_simbolos_afd("x", {"0", "1"}, ["0", "1"])

    def test_criar_afd_com_estado_erro_automatico(self):
        entradas = [
            "termina_em_a",
            "a b",
            "q0 q1",
            "q0",
            "q1",
            "q0 a -> q1",
            "q1 a -> q1",
            "q1 b -> q0",
            "fim",
            "s",
            "",
            "a",
            "ba",
            "salvar",
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("builtins.input", side_effect=entradas), patch(
                "sys.stdout", new_callable=io.StringIO
            ):
                caminho = criar_linguagem("afd", Path(tmpdir))

            self.assertIsNotNone(caminho)
            self.assertTrue(caminho.exists())
            afd = AFD.carregar_json(caminho)
            self.assertTrue(afd.aceita("a"))
            self.assertTrue(afd.aceita("aba"))
            self.assertFalse(afd.aceita("b"))
            self.assertFalse(afd.aceita("ba"))

    def test_criar_afn_com_desfazer_e_destino_vazio(self):
        entradas = [
            "termina_01.json",
            "0 1",
            "q0 q1 q2",
            "q0",
            "q2",
            "q0 0 -> q0 q1",
            "q0 1 -> q1",
            "desfazer",
            "q0 1 -> q0",
            "q1 1 -> q2",
            "q2 0 -> -",
            "fim",
            "salvar",
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("builtins.input", side_effect=entradas), patch(
                "sys.stdout", new_callable=io.StringIO
            ):
                caminho = criar_linguagem("afn", Path(tmpdir))

            self.assertIsNotNone(caminho)
            self.assertEqual(caminho.name, "termina_01.json")
            afn = AFN.carregar_json(caminho)
            self.assertTrue(afn.aceita("01"))
            self.assertTrue(afn.aceita("101"))
            self.assertFalse(afn.aceita("10"))
            self.assertFalse(afn.aceita(""))

    def test_criar_ap_com_eps_e_desempilhar(self):
        entradas = [
            "an_bn_custom",
            "a b",
            "inicial le_a le_b aceita",
            "$ A",
            "inicial",
            "",
            "inicial aceita",
            "inicial a $ -> le_a $ A",
            "le_a a A -> le_a A A",
            "le_a b A -> le_b -",
            "le_b b A -> le_b -",
            "le_b eps $ -> aceita $",
            "fim",
            "salvar",
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("builtins.input", side_effect=entradas), patch(
                "sys.stdout", new_callable=io.StringIO
            ):
                caminho = criar_linguagem("ap", Path(tmpdir))

            self.assertIsNotNone(caminho)
            ap = AP.carregar_json(caminho)
            self.assertTrue(ap.aceita(""))
            self.assertTrue(ap.aceita("aabb"))
            self.assertFalse(ap.aceita("aab"))
            self.assertFalse(ap.aceita("ba"))

    def test_ap_rejeita_nao_determinismo_e_permite_cancelar(self):
        entradas = [
            "teste_nd",
            "a",
            "q0 q1",
            "$",
            "q0",
            "",
            "q1",
            "q0 a $ -> q1 $",
            "q0 eps $ -> q1 $",
            "cancelar",
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            saida = io.StringIO()
            with patch("builtins.input", side_effect=entradas), patch(
                "sys.stdout", saida
            ):
                caminho = criar_linguagem("ap", Path(tmpdir))

            self.assertIsNone(caminho)
            self.assertIn("Conflito de determinismo", saida.getvalue())
            self.assertFalse((Path(tmpdir) / "ap" / "teste_nd.json").exists())

    def test_criar_mt_com_conteudo_fita_e_validacao(self):
        entradas = [
            "comeca_com_1",
            "0 1",
            "",
            "X",
            "q0 aceita rejeita",
            "q0",
            "",
            "",
            "aceita 0 -> q0 0 R",
            "q0 1 -> aceita X R",
            "q0 0 -> rejeita 0 S",
            "fim",
            "10",
            "salvar",
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            saida = io.StringIO()
            with patch("builtins.input", side_effect=entradas), patch(
                "sys.stdout", saida
            ):
                caminho = criar_linguagem("mt", Path(tmpdir))

            self.assertIsNotNone(caminho)
            self.assertIn("estado de parada", saida.getvalue())
            self.assertIn("Conteúdo da fita após a aceitação: 'X0'", saida.getvalue())

            mt = MT.carregar_json(caminho)
            self.assertTrue(mt.aceita("10"))
            self.assertEqual(mt.conteudo_fita, "X0")
            self.assertFalse(mt.aceita("01"))
            self.assertFalse(mt.aceita(""))


if __name__ == "__main__":
    unittest.main()
