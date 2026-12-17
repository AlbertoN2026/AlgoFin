"""Conferência do Módulo IV (Olimpíadas): banco de questões, gabaritos e lógica.

1. O banco é válido (campos, índices, ids únicos, sem colchetes que quebrem a
   marcação do Kivy) e tem questões de cada olimpíada.
2. Os gabaritos das questões com cálculo são refeitos aqui, em aritmética
   exata (fractions) quando possível: a alternativa marcada como correta
   precisa conter o valor calculado, e as alternativas numéricas erradas não.
3. Gabaritos oficiais (OLITEF) conferem com as letras publicadas nas provas.
4. A avaliação de dois níveis, a rodada e o progresso funcionam como descrito.
"""
import json
import os
import random
import sys
import tempfile
import unittest
from fractions import Fraction as F

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "AlgoFin"))

import olimpiadas as ol  # noqa: E402
from modelo_financeiro import formata_numero, prestacao_price  # noqa: E402

BANCO = ol.carregar_banco()


def brl(valor):
    """Valor exato -> texto exibido (R$ com duas casas, meio para cima)."""
    return formata_numero(valor, 2)


def correta(id_questao):
    q = BANCO.por_id(id_questao)
    return q["alternativas"][q["correta"]]


# Gabaritos oficiais publicados nas provas da OLITEF (letra da alternativa)
GABARITO_OFICIAL = {
    "olitef-2025-n1-q01": "D", "olitef-2025-n1-q04": "B", "olitef-2025-n1-q05": "C",
    "olitef-2025-n1-q06": "D", "olitef-2025-n1-q07": "B", "olitef-2025-n1-q08": "E",
    "olitef-2025-n1-q17": "C", "olitef-2025-n1-q18": "B", "olitef-2025-n1-q20": "C",
    "olitef-2024-n1-q01": "D", "olitef-2024-n1-q03": "E", "olitef-2024-n1-q05": "A",
    "olitef-2024-n1-q07": "D", "olitef-2024-n1-q08": "B", "olitef-2024-n1-q12": "A",
    "olitef-2024-n1-q13": "D",
}

# Resoluções refeitas pelo AlgoFin (OBMF e Bebras não trazem gabarito no arquivo)
LETRA_RESOLVIDA = {
    "obmf-2025-2-q01": "E", "obmf-2025-2-q13": "D", "obmf-2025-2-q14": "C",
    "obmf-2025-2-q16": "C", "obmf-2025-2-q17": "A", "obmf-2025-2-q18": "C",
    "obmf-2025-2-q19": "A", "obmf-2025-2-q21": "B", "obmf-2025-2-q22": "D",
    "obmf-2025-2-q24": "C", "obmf-2025-2-q26": "D", "obmf-2025-2-q27": "B",
    "obmf-2025-2-q28": "C", "obmf-2025-2-q29": "C", "obmf-2025-2-q30": "C",
    "bebras-2023-b-t09": "C", "bebras-2024-b-t06": "C", "bebras-2024-b-t12": "C",
}


class TestBanco(unittest.TestCase):

    def test_banco_valido(self):
        with open(ol.CAMINHO_BANCO, encoding="utf-8") as f:
            self.assertEqual(ol.validar_banco(json.load(f)), [])

    def test_cobertura_das_olimpiadas(self):
        contagem = {c["id"]: len(BANCO.da_competicao(c["id"])) for c in BANCO.competicoes}
        self.assertGreaterEqual(contagem["OLITEF"], 10)
        self.assertGreaterEqual(contagem["OBMF"], 10)
        self.assertGreaterEqual(contagem["BEBRAS"], 3)
        self.assertGreaterEqual(contagem["ALGOFIN"], 2)

    def test_questoes_reais_citam_a_fonte(self):
        for q in BANCO.questoes:
            with self.subTest(q=q["id"]):
                if q["competicao"] in ("OLITEF", "OBMF", "BEBRAS"):
                    self.assertRegex(q["fonte"], r"20\d\d")
                    self.assertRegex(q["fonte"], r"(Questão|Tarefa) \d+")
                    self.assertTrue(q["adaptacao"])
                    self.assertIn(q["gabarito"], ("oficial", "resolvido"))

    def test_desafio_da_figura_6_preservado(self):
        # Item F19 do roteiro (Apêndice C): retorno coerente com 47,62 e 50,00
        q = BANCO.por_id("algofin-inflacao-gaveta")
        self.assertIn("cerca de R$ 50,00", correta(q["id"]))
        self.assertIn("47,62", q["retorno"])
        self.assertIn("R$ 1.050,00", q["retorno"])
        self.assertEqual(ol.letra(q["correta"]), "B")

    def test_validador_detecta_problemas(self):
        dados = json.loads(json.dumps({"competicoes": BANCO.competicoes,
                                       "questoes": BANCO.questoes[:2]}))
        dados["questoes"][1]["id"] = dados["questoes"][0]["id"]
        dados["questoes"][0]["correta"] = 9
        dados["questoes"][0]["enunciado"] = "texto com [b]colchetes"
        erros = ol.validar_banco(dados)
        self.assertTrue(any("repetido" in e for e in erros))
        self.assertTrue(any("fora da lista" in e for e in erros))
        self.assertTrue(any("colchetes" in e for e in erros))


class TestGabaritos(unittest.TestCase):

    def test_gabarito_oficial_olitef(self):
        for id_q, letra in GABARITO_OFICIAL.items():
            with self.subTest(q=id_q):
                q = BANCO.por_id(id_q)
                self.assertEqual(q["gabarito"], "oficial")
                self.assertEqual(ol.letra(q["correta"]), letra)
        ids_olitef = {q["id"] for q in BANCO.da_competicao("OLITEF")}
        self.assertEqual(ids_olitef, set(GABARITO_OFICIAL))

    def test_letras_resolvidas(self):
        for id_q, letra in LETRA_RESOLVIDA.items():
            with self.subTest(q=id_q):
                self.assertEqual(ol.letra(BANCO.por_id(id_q)["correta"]), letra)

    def _so_a_correta_contem(self, id_q, texto):
        q = BANCO.por_id(id_q)
        for i, alt in enumerate(q["alternativas"]):
            if i == q["correta"]:
                self.assertIn(texto, alt, id_q)
            else:
                self.assertNotIn(texto, alt, f"{id_q}: alternativa {ol.letra(i)}")

    # --- OLITEF ---------------------------------------------------------
    def test_olitef_2025_q05_aumento(self):
        investia = 2000 - 1800
        novo_salario = 1900 + 2 * investia
        self._so_a_correta_contem("olitef-2025-n1-q05", brl(novo_salario - 2000))

    def test_olitef_2025_q06_biscoitos(self):
        opcoes = {"3 na loja 1": 3 * F("5.50"), "3 na loja 2": 2 * 4 + 7,
                  "1 na loja 1 e 2 na loja 2": F("5.50") + 2 * 4,
                  "2 na loja 1 e 1 na loja 2": 2 * F("5.50") + 7}
        self.assertEqual(min(opcoes, key=opcoes.get), "1 na loja 1 e 2 na loja 2")
        self.assertIn("1 pacote na loja 1 e 2 pacotes na loja 2", correta("olitef-2025-n1-q06"))
        self.assertIn(brl(min(opcoes.values())), correta("olitef-2025-n1-q06"))

    def test_olitef_2025_q08_meses(self):
        meses = 0
        saldo = 150
        while saldo < 1340:          # o laço da Poupança Interativa
            saldo += 170
            meses += 1
        self.assertEqual(correta("olitef-2025-n1-q08"), f"{meses} meses")

    def test_olitef_2024_q01_juros_compostos(self):
        vania = 10000 * F(11, 10) ** 3
        self._so_a_correta_contem("olitef-2024-n1-q01", brl(vania - 10000))

    def test_olitef_2024_q05_flavia(self):
        flavia = 1000 * F("1.123") ** 6
        self.assertIn(brl(flavia), BANCO.por_id("olitef-2024-n1-q05")["enunciado"])
        self.assertGreater(flavia, 2000)

    def test_olitef_2024_q07_orcamento(self):
        fixas, variaveis = 600 + 250 + 50, 400 + 200 + 180
        proporcao = F(fixas + variaveis, 2000)
        self.assertEqual(proporcao, F(84, 100))
        self.assertIn("84%", correta("olitef-2024-n1-q07"))
        self.assertLess(fixas + variaveis * F(12, 10), 2000)   # alternativa E é falsa

    def test_olitef_2024_q08_aposentadoria(self):
        total = 20 * 12 * 500 + 20 * 12 * 700
        self._so_a_correta_contem("olitef-2024-n1-q08", brl(total))

    # --- OBMF -----------------------------------------------------------
    def test_obmf_q01_icms(self):
        self.assertEqual(round(F("198.75") / F("1169.10") * 100), 17)

    def test_obmf_q13_academia(self):
        self.assertEqual(F(120, 150), F(80, 100))
        self.assertNotEqual(F(90, 150), F(65, 100))
        self.assertNotEqual(F(120 - 90, 90), F(25, 100))
        self.assertNotEqual((150 - 90) * 12, 700)

    def test_obmf_q14_livraria(self):
        equilibrio = F(7800, 50 - 20)
        self.assertEqual(equilibrio, 260)
        self._so_a_correta_contem("obmf-2025-2-q14", "260 livros")
        self.assertIn(brl(260 * 50), correta("obmf-2025-2-q14"))
        self.assertNotEqual(F(7800 + 4200, 30), 350)          # D é falsa
        self.assertNotEqual(350 * 30 - 7800, 3000)            # E é falsa

    def test_obmf_q16_credito(self):
        totais = {"cheque": 600, "cartao": 5 * 110, "pessoal": 10 * 65, "avo": 2 * 260}
        self.assertEqual(min(totais, key=totais.get), "avo")
        alternativa_b = BANCO.por_id("obmf-2025-2-q16")["alternativas"][1]
        self.assertNotIn(brl(totais["pessoal"]), alternativa_b)  # B foi tornada falsa

    def test_obmf_q17_notas(self):
        solucoes = [(x, 40 - x) for x in range(41) if 10 * x + 20 * (40 - x) == 700]
        self.assertEqual(solucoes, [(10, 30)])

    def test_obmf_q18_festa(self):
        lucro = lambda x, y: F(9, 10) * (30 * x + 50 * y) - 2500  # noqa: E731
        self._so_a_correta_contem("obmf-2025-2-q18", brl(lucro(100, 50)))
        self.assertNotIn(brl(lucro(200, 100)),
                         BANCO.por_id("obmf-2025-2-q18")["alternativas"][4])

    def test_obmf_q19_confeitaria(self):
        bolos = F(200, 4 * 6 * 5) * (6 * 8 * 10)
        self._so_a_correta_contem("obmf-2025-2-q19", brl(bolos * F(3000, 200)))

    def test_obmf_q21_bonus(self):
        ana = F(10000 * 8, 20)
        self.assertIn(f"Ana R$ {brl(ana)} e Bruno R$ {brl(10000 - ana)}",
                      correta("obmf-2025-2-q21"))

    def test_obmf_q22_viagem(self):
        custo = F(520, 14) * F("5.80") + 3 * 7
        self._so_a_correta_contem("obmf-2025-2-q22", brl(custo))

    def test_obmf_q24_preco_medio(self):
        self._so_a_correta_contem("obmf-2025-2-q24", brl(F(100 * 15 + 200 * 18, 300)))

    def test_obmf_q26_equilibrio(self):
        x = F(500, 20 - 10)
        self.assertIn(f"{x} camisetas", correta("obmf-2025-2-q26"))

    def test_obmf_q27_rendimentos(self):
        texto = correta("obmf-2025-2-q27")
        for taxa in (6, 13, 15):
            self.assertIn(brl(F(10000 * taxa, 100)), texto)
        self.assertIn("CDB rende mais", texto)

    def test_obmf_q28_cupons(self):
        self.assertEqual(F(3 + 2, 10), F(1, 2))
        self.assertIn(brl(F(10, 100) * 300), correta("obmf-2025-2-q28"))

    def test_obmf_q29_ganho_real(self):
        real = F(108, 105) - 1
        reais = 3000 * F(108, 100) / F(105, 100) - 3000
        texto = correta("obmf-2025-2-q29")
        self.assertIn(formata_numero(real * 100, 2), texto)
        self.assertIn(brl(reais), texto)

    def test_obmf_q30_aquario(self):
        self._so_a_correta_contem("obmf-2025-2-q30", brl(4 * 150 + 250))

    # --- Bebras ---------------------------------------------------------
    def test_bebras_2023_t09_fila(self):
        castores = [("André", 5, 0), ("Beto", 10, 0), ("Carlos", 7, 4),
                    ("Daniel", 12, 10), ("Elias", 9, 10)]
        relogio, fila, ordem = 0, list(castores), []
        while fila:
            esperando = [c for c in fila if c[2] <= relogio]
            if not esperando:
                relogio = min(c[2] for c in fila)
                continue
            c = min(esperando, key=lambda c: c[1])
            ordem.append(c[0])
            relogio += c[1]
            fila.remove(c)
        self.assertEqual(correta("bebras-2023-b-t09"), ", ".join(ordem) + ".")

    def test_bebras_2024_t06_robo(self):
        def executar(seq):
            pos, carregando, entregues = 0, None, []
            for cmd in seq.split("-"):
                if cmd.startswith("T"):
                    pos = int(cmd[1:])
                elif cmd == "P" and pos in (1, 2) and carregando is None:
                    carregando = pos
                elif cmd == "S" and carregando is not None:
                    if pos == 4:
                        entregues.append(carregando)
                    carregando = None
            return sorted(entregues) == [1, 2]
        q = BANCO.por_id("bebras-2024-b-t06")
        validas = [i for i, s in enumerate(q["alternativas"]) if executar(s)]
        self.assertEqual(validas, [q["correta"]])

    def test_bebras_2024_t12_trens(self):
        def voltas(trem):
            posicao = {v: i for i, v in enumerate(trem)}
            ordem = sorted(trem)
            return 1 + sum(posicao[b] < posicao[a] for a, b in zip(ordem, ordem[1:]))
        self.assertEqual(voltas([12, 47, 25, 33]), 2)          # exemplo do enunciado
        q = BANCO.por_id("bebras-2024-b-t12")
        contagem = [voltas([int(x) for x in alt.split(", ")]) for alt in q["alternativas"]]
        self.assertEqual(contagem.index(max(contagem)), q["correta"])
        self.assertEqual(contagem.count(max(contagem)), 1)

    # --- Desafios AlgoFin (ligados às tabelas da dissertação) -----------
    def test_algofin_taxa_equivalente(self):
        anual = (F(101, 100) ** 12 - 1) * 100
        self.assertIn(formata_numero(anual, 2), correta("algofin-taxa-equivalente"))

    def test_algofin_descontos_sucessivos(self):
        total = 1 - F(8, 10) * F(9, 10)
        self.assertEqual(correta("algofin-descontos-sucessivos"), f"{int(total * 100)}%")

    def test_algofin_parcelado_sem_juros(self):
        enunciado = BANCO.por_id("algofin-parcelado-sem-juros")["enunciado"]
        for taxa in ("1.5", "1.9", "2"):
            pmt = prestacao_price(1080, float(taxa) / 100, 10)
            self.assertIn(brl(pmt), enunciado)
        self.assertLess(prestacao_price(1080, 0.019, 10), 120)
        self.assertGreater(prestacao_price(1080, 0.02, 10), 120)

    def test_algofin_sac(self):
        queda = F(2, 100) * F(1200, 6)
        self.assertEqual(correta("algofin-sac-padrao"), f"R$ {brl(queda)}")

    def test_algofin_tempo_para_dobrar(self):
        meses = next(n for n in range(1, 500) if F(101, 100) ** n >= 2)
        self.assertEqual(correta("algofin-tempo-dobrar"), f"{meses} meses")


class TestLogica(unittest.TestCase):

    def setUp(self):
        self.q = BANCO.por_id("olitef-2025-n1-q05")

    def test_avaliar_dois_niveis(self):
        q = self.q
        errada = (q["correta"] + 1) % len(q["alternativas"])
        just_errada = (q["justificativa_correta"] + 1) % len(q["justificativas"])
        self.assertEqual(ol.avaliar(q, q["correta"], q["justificativa_correta"]), "completa")
        self.assertEqual(ol.avaliar(q, q["correta"], just_errada), "sem_justificativa")
        self.assertEqual(ol.avaliar(q, errada, q["justificativa_correta"]), "errada")

    def test_rodada_fluxo(self):
        r = ol.Rodada([self.q, BANCO.por_id("obmf-2025-2-q22")], rng=random.Random(1))
        self.assertEqual(r.etapa, "alternativa")
        with self.assertRaises(RuntimeError):
            r.escolher_justificativa(0)
        r.escolher_alternativa(self.q["correta"])
        exibidas = r.justificativas_exibidas()
        self.assertEqual(sorted(i for _, i in exibidas), list(range(len(self.q["justificativas"]))))
        self.assertEqual(r.escolher_justificativa(self.q["justificativa_correta"]), "completa")
        r.proxima()
        self.assertEqual(r.indice, 1)
        self.assertEqual(r.etapa, "alternativa")
        self.assertTrue(r.eh_ultima)
        r.proxima()
        self.assertEqual(r.indice, 0)          # volta ao início

    def test_justificativas_embaralhadas(self):
        posicoes = set()
        for semente in range(30):
            r = ol.Rodada([self.q], rng=random.Random(semente))
            posicoes.add(r.ordem_justificativas.index(self.q["justificativa_correta"]))
        self.assertEqual(posicoes, {0, 1, 2})

    def test_progresso_e_moedas(self):
        p = ol.Progresso()
        self.assertFalse(p.registrar("a", "sem_justificativa"))
        self.assertIn("a", p.parciais)
        self.assertTrue(p.registrar("a", "completa"))       # primeira vez: moedas
        self.assertFalse(p.registrar("a", "completa"))      # repetida: sem moedas
        self.assertIn("a", p.parciais)                      # o professor ainda vê
        self.assertFalse(p.registrar("b", "errada"))
        self.assertEqual(p.resolvidas, {"a"})

    def test_progresso_gravacao_e_leitura(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "sub", ol.NOME_ARQUIVO_PROGRESSO)
            self.assertEqual(ol.carregar_progresso(caminho)[1], "")      # primeiro uso
            p = ol.Progresso(["x"], ["y"], ["z"])
            self.assertTrue(ol.salvar_progresso(caminho, p))
            lido, aviso = ol.carregar_progresso(caminho)
            self.assertEqual((lido.resolvidas, lido.parciais, lido.solucoes_vistas),
                             ({"x"}, {"y"}, {"z"}))
            self.assertEqual(aviso, "")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write("{corrompido")
            lido, aviso = ol.carregar_progresso(caminho)
            self.assertEqual(lido.resolvidas, set())
            self.assertTrue(aviso)
            self.assertEqual([n for n in os.listdir(os.path.dirname(caminho))
                              if n.endswith(".tmp")], [])

    def test_falha_de_gravacao_devolve_false(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = os.path.join(pasta, "arquivo")
            open(arquivo, "w").close()
            # o "diretório" é um arquivo: a gravação precisa falhar sem exceção
            self.assertFalse(ol.salvar_progresso(os.path.join(arquivo, "p.json"),
                                                 ol.Progresso()))

    def test_resumo_e_relatorio(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, ol.NOME_ARQUIVO_PROGRESSO)
            p = ol.Progresso(["olitef-2025-n1-q05", "inexistente"], ["obmf-2025-2-q22"])
            ol.salvar_progresso(caminho, p)
            resolvidas, total = ol.resumo_progresso(caminho)
            self.assertEqual((resolvidas, total), (1, len(BANCO)))
            self.assertIn(f"1 de {len(BANCO)} resolvidas", ol.texto_resumo(1, len(BANCO)))
            relatorio = ol.relatorio_professor(BANCO, p)
            self.assertIn("OBMF 2025.2 · 6º e 7º anos · Questão 22", relatorio)
            self.assertIn("OLITEF: 1 de", relatorio)


if __name__ == "__main__":
    unittest.main()
