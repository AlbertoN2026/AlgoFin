"""Módulo IV (Olimpíadas): tela de entrada.

Mostra o progresso, as olimpíadas disponíveis (questões reais, com a fonte
citada) e o simulado. A lógica do banco e do progresso está em olimpiadas.py.
"""
import os
import random

from kivy.properties import NumericProperty, StringProperty
from kivymd.app import MDApp
from kivymd.uix.button import MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.screen import MDScreen

import tema as T
from olimpiadas import (NOME_ARQUIVO_PROGRESSO, Progresso, carregar_banco,
                        carregar_progresso, relatorio_professor, salvar_progresso,
                        texto_resumo)
from screens.componentes import barra_progresso, cartao, linha_icone_titulo, rotulo

CORES = {"OLITEF": T.SUCESSO, "OBMF": T.MODULO_2, "BEBRAS": T.SECUNDARIA,
         "ALGOFIN": T.MOEDA}
TAMANHO_SIMULADO = 5

# Estado compartilhado pelas duas telas do Módulo IV (carregado uma única vez)
ESTADO = {"banco": None, "progresso": None, "caminho": "", "erro": "",
          "selecao": None, "titulo": "", "questoes": [], "nova_rodada": False}


def estado_olimpico():
    """Carrega o banco e o progresso na primeira vez que o módulo é aberto."""
    if ESTADO["banco"] is None and not ESTADO["erro"]:
        app = MDApp.get_running_app()
        try:
            ESTADO["banco"] = carregar_banco()
        except (OSError, ValueError):
            ESTADO["erro"] = ("Não foi possível abrir o banco de questões "
                              "(data/desafios_olimpicos.json).")
            return ESTADO
        ESTADO["caminho"] = os.path.join(app.user_data_dir, NOME_ARQUIVO_PROGRESSO)
        ESTADO["progresso"], aviso = carregar_progresso(ESTADO["caminho"])
        if aviso:
            app.avisar(aviso)
    return ESTADO


def salvar_progresso_olimpico():
    app = MDApp.get_running_app()
    if not salvar_progresso(ESTADO["caminho"], ESTADO["progresso"]):
        app.avisar("O progresso das olimpíadas não pôde ser salvo neste aparelho.")
    banco = ESTADO["banco"]
    resolvidas = ESTADO["progresso"].resolvidas_em(banco.questoes)
    app.progresso_olimpiadas = resolvidas / len(banco)
    app.texto_olimpiadas = texto_resumo(resolvidas, len(banco))


class DesafiosScreen(MDScreen):
    resumo_texto = StringProperty("Carregando questões...")
    moedas_texto = StringProperty("")
    fracao_resolvida = NumericProperty(0)

    def on_pre_enter(self, *args):
        self.atualizar()

    def atualizar(self):
        estado = estado_olimpico()
        lista = self.ids.lista_competicoes
        lista.clear_widgets()
        if estado["erro"]:
            self.resumo_texto = estado["erro"]
            return
        banco, progresso = estado["banco"], estado["progresso"]
        resolvidas = progresso.resolvidas_em(banco.questoes)
        self.fracao_resolvida = resolvidas / len(banco)
        self.resumo_texto = (f"{resolvidas} de {len(banco)} questões resolvidas "
                             f"(alternativa e justificativa corretas).")
        app = MDApp.get_running_app()
        self.moedas_texto = f"Moedas: {app.moedas}"

        for comp in banco.competicoes:
            questoes = banco.da_competicao(comp["id"])
            feitas = progresso.resolvidas_em(questoes)
            cor = CORES.get(comp["id"], T.PRIMARIA)
            c = cartao(ao_tocar=lambda cid=comp["id"]: self.abrir(cid))
            c.add_widget(linha_icone_titulo(comp.get("icone", "trophy-outline"),
                                            comp["nome"], cor,
                                            f"{feitas}/{len(questoes)}"))
            c.add_widget(rotulo(f"{comp['descricao']}.\n{comp.get('detalhe', '')}",
                                estilo="Caption", cor=T.TEXTO_SUAVE))
            c.add_widget(barra_progresso(feitas / len(questoes), cor=cor))
            lista.add_widget(c)

        simulado = cartao(fundo=T.PRIMARIA_CLARA, elevacao=0,
                          ao_tocar=lambda: self.abrir("SIMULADO"))
        simulado.add_widget(linha_icone_titulo(
            "shuffle-variant", "Simulado relâmpago", T.PRIMARIA,
            f"{TAMANHO_SIMULADO} questões"))
        simulado.add_widget(rotulo("Questões sorteadas de todas as olimpíadas. "
                                   "Bom para começar ou revisar uma aula.",
                                   estilo="Caption", cor=T.TEXTO_SUAVE))
        lista.add_widget(simulado)

    def abrir(self, id_competicao):
        estado = estado_olimpico()
        banco = estado["banco"]
        if banco is None:
            return
        if id_competicao == "SIMULADO":
            questoes = random.sample(banco.questoes,
                                     min(TAMANHO_SIMULADO, len(banco)))
            titulo = "Simulado relâmpago"
        else:
            questoes = banco.da_competicao(id_competicao)
            titulo = banco.competicao(id_competicao)["nome"]
        estado["selecao"] = id_competicao
        estado["titulo"] = titulo
        estado["questoes"] = questoes
        estado["nova_rodada"] = True
        self.manager.current = "desafio_questao"

    # ------------------------------------------------------------------
    # Professor: relatório e recomeço
    # ------------------------------------------------------------------
    def abrir_relatorio(self):
        estado = estado_olimpico()
        if estado["banco"] is None:
            return
        texto = relatorio_professor(estado["banco"], estado["progresso"])
        dialogo = MDDialog(
            title="Relatório para o professor",
            text=texto,
            buttons=[MDFlatButton(text="FECHAR",
                                  on_release=lambda *_: dialogo.dismiss())],
        )
        dialogo.open()

    def confirmar_zerar(self):
        def zerar(*_):
            dialogo.dismiss()
            ESTADO["progresso"] = Progresso()
            salvar_progresso_olimpico()
            self.atualizar()

        dialogo = MDDialog(
            title="Recomeçar o Módulo IV?",
            text="As questões voltarão a aparecer como não resolvidas e o relatório "
                 "será apagado. As moedas e os outros módulos não mudam.",
            buttons=[
                MDFlatButton(text="CANCELAR", on_release=lambda *_: dialogo.dismiss()),
                MDFlatButton(text="RECOMEÇAR", on_release=zerar),
            ],
        )
        dialogo.open()

    def voltar(self):
        self.manager.current = "inicial"
