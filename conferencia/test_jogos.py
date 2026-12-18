"""Conferência dos jogos da v1.4 (jogos.py), sem interface gráfica.

1. Banco AlgoFin: juros compostos por dia de uso em centésimos de moeda,
   depósito, saque, empréstimo, pagamento com troco, projeção, tempo para
   dobrar (comparado com a fórmula fechada) e leitura/gravação do arquivo.
2. Corrida dos Juros: o mês da ultrapassagem é conferido de duas formas
   independentes (frações exatas e logaritmos com folga), a liderança não
   volta para os juros simples depois da ultrapassagem e o prêmio é dado uma
   única vez por cenário.
3. Duelo: pares da mesma olimpíada, alternância de jogadores, pontuação 2/1/0,
   desempate e fim da partida.
"""
import json
import math
import os
import random
import sys
import tempfile
import unittest
from fractions import Fraction as F

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "AlgoFin"))

import jogos as jg  # noqa: E402
import olimpiadas as ol  # noqa: E402

BANCO = ol.carregar_banco()


class TestBanco(unittest.TestCase):

    def test_taxa_com_arredondamento_ao_centesimo(self):
        self.assertEqual(jg.aplicar_taxa(10000, 1), 10100)
        self.assertEqual(jg.aplicar_taxa(1050, 1), 1061)       # 10,605 -> 10,61
        self.assertEqual(jg.aplicar_taxa(1049, 1), 1059)       # 10,5949 -> 10,59
        self.assertEqual(jg.aplicar_taxa(49, 1), 49)           # juro de 0,0049 some
        self.assertEqual(jg.aplicar_taxa(50, 1), 51)
        self.assertEqual(jg.aplicar_taxa(2000, 5), 2100)

    def test_formatacao(self):
        self.assertEqual(jg.formatar_moedas(0), "0,00")
        self.assertEqual(jg.formatar_moedas(1234), "12,34")
        self.assertEqual(jg.formatar_moedas(123456789), "1.234.567,89")
        self.assertEqual(jg.formatar_moedas(-5), "-0,05")
        self.assertEqual(jg.reais(F(1000)), "R$ 1.000,00")
        self.assertEqual(jg.reais(F(2005, 1000)), "R$ 2,01")    # meio centavo para cima

    def test_dias_de_uso(self):
        c = jg.Cofrinho()
        self.assertEqual(c.novo_dia("2026-03-02"), (0, 0))    # primeira abertura
        self.assertEqual(c.dias_de_uso, 1)
        c.cofre, c.divida = 10000, 2000
        self.assertEqual(c.novo_dia("2026-03-02"), (0, 0))    # mesmo dia
        self.assertEqual(c.novo_dia("2026-03-09"), (100, 100))  # dias sem uso não contam
        self.assertEqual((c.cofre, c.divida, c.dias_de_uso), (10100, 2100, 2))
        self.assertEqual(c.novo_dia("2026-03-01"), (0, 0))    # relógio voltou
        self.assertEqual(c.ultimo_dia, "2026-03-09")
        self.assertEqual(c.extrato[-2]["descricao"], "Rendimento de 1% no cofre")
        self.assertEqual(c.extrato[-1]["valor"], -100)

    def test_operacoes(self):
        c = jg.Cofrinho()
        carteira = c.depositar(30, 20)
        self.assertEqual((carteira, c.cofre), (10, 2000))
        with self.assertRaises(jg.OperacaoInvalida):
            c.depositar(carteira, 11)
        with self.assertRaises(jg.OperacaoInvalida):
            c.depositar(carteira, 0)
        with self.assertRaises(jg.OperacaoInvalida):
            c.depositar(carteira, True)
        c.cofre = 2037                                        # 20,37 moedas
        self.assertEqual(c.maximo_saque(), 20)
        with self.assertRaises(jg.OperacaoInvalida):
            c.sacar(carteira, 21)
        carteira = c.sacar(carteira, 20)
        self.assertEqual((carteira, c.cofre), (30, 37))

    def test_emprestimo_e_pagamento_com_troco(self):
        c = jg.Cofrinho(ultimo_dia="2026-03-02", dias_de_uso=1)
        carteira = c.emprestar(0, 20)
        self.assertEqual((carteira, c.divida), (20, 2000))
        self.assertEqual(c.maximo_emprestimo(), jg.LIMITE_EMPRESTIMO - 20)
        with self.assertRaises(jg.OperacaoInvalida):
            c.emprestar(carteira, jg.LIMITE_EMPRESTIMO - 19)
        c.novo_dia("2026-03-03")
        c.novo_dia("2026-03-04")
        self.assertEqual(c.divida, 2205)                      # 20 x 1,05^2
        with self.assertRaises(jg.OperacaoInvalida):
            c.pagar(carteira, 25)                             # carteira só tem 20
        carteira += 10
        carteira, troco = c.pagar(carteira, 25)               # paga 22,05 com 23 moedas
        self.assertEqual((carteira, troco, c.divida, c.cofre), (7, 95, 0, 95))
        with self.assertRaises(jg.OperacaoInvalida):
            c.pagar(10, 1)                                    # sem dívida

    def test_pagamento_parcial_exige_carteira(self):
        c = jg.Cofrinho(divida=1000)
        with self.assertRaises(jg.OperacaoInvalida):
            c.pagar(3, 5)
        carteira, troco = c.pagar(5, 4)
        self.assertEqual((carteira, troco, c.divida), (1, 0, 600))

    def test_projecao_e_tempo_para_dobrar(self):
        c = jg.Cofrinho(cofre=10000)
        self.assertEqual(c.projetar(1), 10100)
        self.assertEqual(c.projetar(30), 13477)
        # com 100 moedas, o arredondamento quase não interfere: o resultado
        # coincide com o menor n tal que 1,01^n >= 2 (n = 70)
        n_formula = math.ceil(math.log(2) / math.log(1.01))
        self.assertEqual(n_formula, 70)
        self.assertEqual(c.dias_para_dobrar(), n_formula)
        self.assertIsNone(c.dias_para_dobrar(49))             # não cresce
        self.assertIsNone(jg.Cofrinho().dias_para_dobrar())
        self.assertEqual(c.dias_para_dobrar(2000, jg.TAXA_EMPRESTIMO), 15)

    def test_arquivo(self):
        pasta = tempfile.mkdtemp()
        caminho = os.path.join(pasta, jg.NOME_ARQUIVO_JOGOS)
        reg, aviso = jg.carregar_jogos(caminho)
        self.assertEqual(aviso, "")
        reg.cofrinho.novo_dia("2026-03-02")
        reg.cofrinho.depositar(10, 10)
        reg.corrida.premiados.add("c01")
        reg.duelos = 2
        self.assertTrue(jg.salvar_jogos(caminho, reg))
        lido, aviso = jg.carregar_jogos(caminho)
        self.assertEqual(aviso, "")
        self.assertEqual(lido.como_dict(), reg.como_dict())
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("{quebrado")
        lido, aviso = jg.carregar_jogos(caminho)
        self.assertIn("começamos de novo", aviso)
        self.assertEqual(lido.cofrinho.cofre, 0)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump({"banco": {"cofre": -5}}, f)
        self.assertIn("começamos de novo", jg.carregar_jogos(caminho)[1])
        self.assertFalse(jg.salvar_jogos(os.path.join(caminho, "x", "y.json"), reg))


class TestCorrida(unittest.TestCase):

    def test_mes_da_ultrapassagem_exato(self):
        esperados = {"c01": 5, "c02": 7, "c03": 9, "c04": 12, "c05": 15,
                     "c06": 19, "c07": 20, "c08": 27, "c09": 33, "c10": 40}
        for ident, s, c in jg.CENARIOS:
            with self.subTest(cenario=ident):
                n = jg.mes_da_ultrapassagem(s, c)
                self.assertEqual(n, esperados[ident])
                # conferência independente, por logaritmos (longe da igualdade)
                antes = (n - 1) * math.log(1 + c / 100) - math.log(1 + s * (n - 1) / 100)
                depois = n * math.log(1 + c / 100) - math.log(1 + s * n / 100)
                self.assertLessEqual(antes, 1e-12)
                self.assertGreater(depois, 0)

    def test_compostos_nao_perdem_a_lideranca(self):
        for ident, s, c in jg.CENARIOS:
            n = jg.mes_da_ultrapassagem(s, c)
            for m in range(n, n + 120):
                self.assertGreater(jg.montante_composto(1000, c, m),
                                   jg.montante_simples(1000, s, m), (ident, m))

    def test_mesma_taxa_empata_no_primeiro_mes(self):
        self.assertEqual(jg.montante_composto(1000, 5, 1), jg.montante_simples(1000, 5, 1))
        self.assertEqual(jg.mes_da_ultrapassagem(5, 5), 2)
        with self.assertRaises(ValueError):
            jg.mes_da_ultrapassagem(5, 0)

    def test_premios(self):
        self.assertEqual(jg.premio(20, 20), 15)
        self.assertEqual(jg.premio(18, 20), 8)
        self.assertEqual(jg.premio(25, 20), 3)
        self.assertEqual(jg.premio(26, 20), 0)

    def test_corrida_mes_a_mes(self):
        corrida = jg.Corrida(("cx", 6, 5))
        self.assertEqual(corrida.mes_real, 9)
        self.assertEqual(corrida.posicoes(), (0.0, 0.0))
        self.assertEqual(corrida.lider(), "empate")
        while corrida.avancar():
            if corrida.mes < 9:
                self.assertEqual(corrida.lider(), "simples")
        self.assertEqual(corrida.mes, 9 + jg.MESES_DEPOIS)
        self.assertEqual(corrida.lider(), "composto")
        self.assertEqual(max(corrida.posicoes()), 1.0)
        self.assertFalse(corrida.avancar())
        self.assertEqual([linha[0] for linha in corrida.tabela()], [7, 8, 9, 10, 11])
        corrida.palpite = jg.PALPITE_MAXIMO
        self.assertEqual(corrida.mudar_palpite(5), jg.PALPITE_MAXIMO)

    def test_premio_uma_vez_por_cenario(self):
        reg = jg.RegistroCorrida()
        corrida = jg.Corrida(reg.cenario_atual())
        corrida.palpite = corrida.mes_real
        self.assertEqual(reg.registrar(corrida), 15)
        self.assertEqual(reg.registrar(corrida), 0)
        self.assertEqual((reg.corridas, reg.exatos), (2, 2))
        for _ in range(len(jg.CENARIOS)):
            reg.proximo_cenario()
        self.assertEqual(reg.cenario_atual(), jg.CENARIOS[0])


class TestDuelo(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(7)

    def test_pares_da_mesma_olimpiada(self):
        lista = jg.sortear_pares(BANCO.questoes, 5, self.rng)
        self.assertEqual(len(lista), 10)
        self.assertEqual(len({q["id"] for q in lista}), 10)
        for k in range(0, 10, 2):
            self.assertEqual(lista[k]["competicao"], lista[k + 1]["competicao"])
        with self.assertRaises(ValueError):
            jg.sortear_pares(BANCO.questoes[:3], 2, self.rng)

    def test_partida_completa(self):
        d = jg.Duelo(["Ana", ""], BANCO.questoes, 3, self.rng)
        self.assertEqual(d.nomes, ["Ana", "Jogador 2"])
        jogadas = []
        while True:
            q = d.rodada.questao
            jogador, rodada = d.vez, d.numero_rodada
            if jogador == 0:          # Ana acerta tudo
                d.escolher_alternativa(q["correta"])
                resultado = d.escolher_justificativa(q["justificativa_correta"])
            else:                     # jogador 2: alternativa certa, razão errada
                d.escolher_alternativa(q["correta"])
                errada = next(i for i in range(len(q["justificativas"]))
                              if i != q["justificativa_correta"])
                resultado = d.escolher_justificativa(errada)
            jogadas.append((rodada, jogador, resultado))
            if not d.avancar():
                break
        self.assertEqual([j[:2] for j in jogadas],
                         [(1, 0), (1, 1), (2, 0), (2, 1), (3, 0), (3, 1)])
        self.assertEqual(d.placar, [6, 3])
        self.assertEqual((d.completas, d.parciais), ([3, 0], [0, 3]))
        self.assertTrue(d.fim)
        self.assertEqual(d.etapa, "fim")
        self.assertEqual(d.vencedor(), 0)

    def test_empate_e_desempate(self):
        d = jg.Duelo(["A", "B"], BANCO.questoes, 3, self.rng)
        d.placar, d.completas = [4, 4], [2, 1]
        self.assertEqual(d.vencedor(), 0)
        d.completas = [1, 1]
        self.assertIsNone(d.vencedor())

    def test_regras(self):
        with self.assertRaises(ValueError):
            jg.Duelo(["A", "B"], BANCO.questoes, 4)
        d = jg.Duelo(["Bia", "bia"], BANCO.questoes, 3, self.rng)
        self.assertEqual(d.nomes, ["Bia (1)", "bia (2)"])
        with self.assertRaises(RuntimeError):
            d.avancar()                                   # sem responder
        q = d.rodada.questao
        d.escolher_alternativa((q["correta"] + 1) % len(q["alternativas"]))
        self.assertEqual(d.escolher_justificativa(0), ("errada", 0))
        self.assertEqual(d.proximo_nome(), "bia (2)")


if __name__ == "__main__":
    unittest.main()
