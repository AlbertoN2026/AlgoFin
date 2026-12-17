"""Conferência das funções do Model acrescentadas na v1.3.

- evolucao_juros: tabela mês a mês do simulador de juros (Seção 5.3.2),
  conferida contra a Tabela 6 da dissertação e contra a aritmética exata;
- imposto_renda_mensal: fase "Estruturas Condicionais" (Módulo III), com a
  tabela progressiva mensal e a redução da Lei nº 15.270/2025.
"""
import os
import sys
import unittest
from fractions import Fraction as F

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "AlgoFin"))

from modelo_financeiro import (  # noqa: E402
    TABELA_IR_MENSAL, evolucao_juros, formata_numero, imposto_renda_mensal,
    montante_composto)

# Tabela 6 da dissertação: R$ 1.000,00 a 1% ao mês
TABELA_6 = {
    0: ("1.000,00", "1.000,00", "0,00", None),
    1: ("1.010,00", "1.010,00", "0,00", "10,00"),
    2: ("1.020,00", "1.020,10", "0,10", "10,10"),
    3: ("1.030,00", "1.030,30", "0,30", "10,20"),
    12: ("1.120,00", "1.126,83", "6,83", "11,16"),
    24: ("1.240,00", "1.269,73", "29,73", "12,57"),
    60: ("1.600,00", "1.816,70", "216,70", "17,99"),
    120: ("2.200,00", "3.300,39", "1.100,39", "32,68"),
}


class TestEvolucaoJuros(unittest.TestCase):

    def test_reproduz_tabela_6(self):
        linhas = {l[0]: l for l in evolucao_juros(1000, 0.01, 120)}
        for mes, (simples, compostos, diferenca, acrescimo) in TABELA_6.items():
            with self.subTest(mes=mes):
                _, s, c, d, a = linhas[mes]
                self.assertEqual(formata_numero(s), simples)
                self.assertEqual(formata_numero(c), compostos)
                self.assertEqual(formata_numero(d), diferenca)
                self.assertEqual(None if a is None else formata_numero(a), acrescimo)

    def test_meses_selecionados(self):
        self.assertEqual([l[0] for l in evolucao_juros(1000, 0.01, 30)],
                         [0, 1, 2, 3, 12, 24, 30])
        self.assertEqual([l[0] for l in evolucao_juros(1000, 0.01, 2)], [0, 1, 2])
        self.assertEqual([l[0] for l in evolucao_juros(1000, 0.01, 0)], [0])

    def test_confere_com_aritmetica_exata(self):
        for mes, s, c, d, a in evolucao_juros(1500, 0.015, 48):
            exato_c = F(1500) * F(1015, 1000) ** mes
            exato_s = F(1500) * (1 + F(15, 1000) * mes)
            self.assertLess(abs(F(c) - exato_c) / exato_c, F(1, 10 ** 12))
            self.assertLess(abs(F(s) - exato_s), F(1, 10 ** 9))

    def test_mesma_recorrencia_do_simulador(self):
        ultima = evolucao_juros(1000, 0.01, 12)[-1]
        self.assertEqual(ultima[2], montante_composto(1000, 0.01, 12))

    def test_taxa_zero_e_negativos(self):
        for _, s, c, d, a in evolucao_juros(1000, 0, 24):
            self.assertEqual((s, c, d), (1000, 1000, 0))
        with self.assertRaises(ValueError):
            evolucao_juros(-1, 0.01, 12)


class TestImpostoRenda(unittest.TestCase):

    def test_tabela_e_continua(self):
        # nos limites das faixas, as duas fórmulas vizinhas dão o mesmo imposto
        for (limite, a1, d1), (_, a2, d2) in zip(TABELA_IR_MENSAL, TABELA_IR_MENSAL[1:]):
            esquerda = F(str(limite)) * F(str(a1)) / 100 - F(str(d1))
            direita = F(str(limite)) * F(str(a2)) / 100 - F(str(d2))
            self.assertLess(abs(esquerda - direita), F(1, 100), limite)

    def test_exemplo_da_receita_federal(self):
        # Rendimento de R$ 4.500,00 com desconto simplificado: base 3.892,80,
        # imposto pela tabela de R$ 200,39, zerado pela redução
        r = imposto_renda_mensal(4500)
        self.assertEqual(formata_numero(r["base"]), "3.892,80")
        self.assertEqual(formata_numero(r["imposto_tabela"]), "200,39")
        self.assertEqual(formata_numero(r["imposto"]), "0,00")

    def test_missoes_da_fase(self):
        casos = {2000: (0, 0, "0,00", "0,00"),
                 5000: (3, 0, "312,89", "0,00"),
                 10000: (4, 2, "1.674,29", "1.674,29")}
        for rendimento, (faixa, bloco, tabela, final) in casos.items():
            with self.subTest(rendimento=rendimento):
                r = imposto_renda_mensal(rendimento)
                self.assertEqual(r["faixa"], faixa)
                self.assertEqual(r["bloco_reducao"], bloco)
                self.assertEqual(formata_numero(r["imposto_tabela"]), tabela)
                self.assertEqual(formata_numero(r["imposto"]), final)

    def test_isencao_ate_5000_e_transicao(self):
        for rendimento in range(1000, 5001, 100):
            self.assertEqual(formata_numero(imposto_renda_mensal(rendimento)["imposto"]),
                             "0,00", rendimento)
        anterior = 0
        for rendimento in range(5000, 10001, 50):
            imposto = imposto_renda_mensal(rendimento)["imposto"]
            self.assertGreaterEqual(imposto + 1e-9, anterior, rendimento)  # nunca diminui
            anterior = imposto
        r = imposto_renda_mensal(7400)
        self.assertEqual(r["reducao"], 0)


if __name__ == "__main__":
    unittest.main()
