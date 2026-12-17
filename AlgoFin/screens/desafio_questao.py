"""Módulo IV (Olimpíadas): resolução de uma questão em dois níveis.

Etapa 1: o estudante escolhe a alternativa. Etapa 2: escolhe a razão que a
sustenta. Só então o aplicativo mostra o retorno, que distingue o acerto
completo do acerto sustentado por uma justificativa equivocada.
"""
from kivy.clock import Clock
from kivy.properties import ListProperty, StringProperty
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen

import tema as T
from olimpiadas import GABARITOS, MOEDAS_POR_QUESTAO, Rodada, letra
from screens.componentes import cartao, rotulo
from screens.desafios import ESTADO, estado_olimpico, salvar_progresso_olimpico


def _cor(hexa, texto):
    return f"[color=#{hexa}]{texto}[/color]"


class DesafioQuestaoScreen(MDScreen):
    titulo = StringProperty("Olimpíadas")
    progresso_texto = StringProperty("")
    status_texto = StringProperty("")
    fonte_texto = StringProperty("")
    tema_texto = StringProperty("")
    nota_texto = StringProperty("")
    enunciado_texto = StringProperty("")
    etapa_texto = StringProperty("")
    retorno_texto = StringProperty("")
    retorno_fundo = ListProperty(list(T.DESTAQUE_CLARO))
    texto_botao = StringProperty("PULAR")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.rodada = None

    # ------------------------------------------------------------------
    # Entrada na tela
    # ------------------------------------------------------------------
    def on_pre_enter(self, *args):
        estado = estado_olimpico()
        if estado.get("nova_rodada") or self.rodada is None:
            questoes = estado.get("questoes") or []
            if not questoes:
                # sem lista escolhida: volta à entrada do módulo (fora da transição)
                Clock.schedule_once(lambda dt: setattr(self.manager, "current", "desafios"))
                return
            self.rodada = Rodada(questoes)
            self.titulo = estado.get("titulo") or "Olimpíadas"
            estado["nova_rodada"] = False
        self.mostrar_questao()

    def mostrar_questao(self):
        r = self.rodada
        q = r.questao
        self.progresso_texto = f"Questão {r.indice + 1} de {r.total}"
        self.fonte_texto = q["fonte"]
        self.tema_texto = q["tema"]
        nota = GABARITOS.get(q.get("gabarito", "oficial"), "")
        if q.get("adaptacao"):
            nota = f"{q['adaptacao']} {nota}."
        self.nota_texto = nota
        self.enunciado_texto = q["enunciado"]
        self.retorno_texto = ""
        self._atualizar_status()
        self.renderizar()
        self.ids.rolagem.scroll_y = 1

    def _atualizar_status(self):
        progresso = ESTADO["progresso"]
        if self.rodada.questao["id"] in progresso.resolvidas:
            self.status_texto = _cor(T.HEX_SUCESSO, "[b]Resolvida[/b]")
        else:
            self.status_texto = ""

    # ------------------------------------------------------------------
    # Opções da etapa atual
    # ------------------------------------------------------------------
    def renderizar(self):
        r = self.rodada
        q = r.questao
        caixa = self.ids.box_opcoes
        caixa.clear_widgets()

        if r.etapa == "alternativa":
            self.etapa_texto = "1. Escolha a alternativa:"
            self.texto_botao = "PULAR"
            for i, texto in enumerate(q["alternativas"]):
                c = cartao(borda=T.BORDA,
                           ao_tocar=lambda i=i: self.escolher_alternativa(i))
                c.add_widget(rotulo(f"[b]{letra(i)})[/b] {texto}", cor=T.TEXTO))
                caixa.add_widget(c)

        elif r.etapa == "justificativa":
            self.etapa_texto = (f"2. Por que a alternativa [b]{letra(r.alternativa)}[/b]? "
                                "Escolha a razão que sustenta a sua resposta:")
            self.texto_botao = "TROCAR ALTERNATIVA"
            escolhida = cartao(fundo=T.PRIMARIA_CLARA, elevacao=0)
            escolhida.add_widget(rotulo(
                f"Sua alternativa: [b]{letra(r.alternativa)})[/b] "
                f"{q['alternativas'][r.alternativa]}", estilo="Caption", cor=T.PRIMARIA))
            caixa.add_widget(escolhida)
            for texto, indice in r.justificativas_exibidas():
                c = cartao(borda=T.BORDA,
                           ao_tocar=lambda j=indice: self.escolher_justificativa(j))
                c.add_widget(rotulo(texto, cor=T.TEXTO))
                caixa.add_widget(c)

        else:  # retorno: mostra as alternativas marcadas
            self.etapa_texto = "Alternativas:"
            mostrar_correta = r.solucao_vista or r.resultado in ("completa",
                                                                 "sem_justificativa")
            for i, texto in enumerate(q["alternativas"]):
                fundo, cor = T.CARTAO, T.TEXTO
                if mostrar_correta and i == q["correta"]:
                    fundo, cor = T.SUCESSO_CLARO, T.SUCESSO
                elif i == r.alternativa and r.resultado == "errada":
                    fundo, cor = T.ERRO_CLARO, T.ERRO
                c = cartao(fundo=fundo, elevacao=0)
                c.add_widget(rotulo(f"[b]{letra(i)})[/b] {texto}", cor=cor))
                caixa.add_widget(c)

    # ------------------------------------------------------------------
    # Respostas
    # ------------------------------------------------------------------
    def escolher_alternativa(self, indice):
        if self.rodada.etapa != "alternativa":
            return
        self.rodada.escolher_alternativa(indice)
        self.retorno_texto = ""
        self.renderizar()

    def escolher_justificativa(self, indice_banco):
        r = self.rodada
        if r.etapa != "justificativa":
            return
        resultado = r.escolher_justificativa(indice_banco)
        q = r.questao
        progresso = ESTADO["progresso"]
        novo = progresso.registrar(q["id"], resultado)
        salvar_progresso_olimpico()

        if resultado == "completa":
            premio = ""
            if novo:
                app = MDApp.get_running_app()
                app.moedas += MOEDAS_POR_QUESTAO
                app.save_data()
                premio = f" +{MOEDAS_POR_QUESTAO} moedas"
            self._retorno(
                _cor(T.HEX_SUCESSO, f"[b]Alternativa e justificativa corretas!{premio}[/b]")
                + f"\n{q['retorno']}", T.SUCESSO_CLARO)
            self.texto_botao = "PRÓXIMA"
        elif resultado == "sem_justificativa":
            self._retorno(
                _cor(T.HEX_AVISO, "[b]A alternativa está certa, mas a razão escolhida "
                                  "não sustenta a resposta.[/b]")
                + "\nCompare a razão que você escolheu com a explicação abaixo:\n"
                + q["retorno"], T.AVISO_CLARO)
            self.texto_botao = "PRÓXIMA"
        else:
            if indice_banco == q["justificativa_correta"]:
                orientacao = ("A sua razão está no caminho certo: refaça as contas com "
                              "calma e confira qual alternativa corresponde a ela.")
            else:
                orientacao = "Releia o enunciado ou toque em DICA DA TEORIA."
            self._retorno(
                _cor(T.HEX_ERRO, f"[b]Ainda não: a alternativa {letra(r.alternativa)} "
                                 "não é a correta.[/b]") + f"\n{orientacao}",
                T.ERRO_CLARO)
            self.texto_botao = "TENTAR DE NOVO"
        self._atualizar_status()
        self.renderizar()

    def _retorno(self, texto, fundo):
        self.retorno_fundo = list(fundo)
        self.retorno_texto = texto

    def mostrar_dica(self):
        q = self.rodada.questao
        self._retorno(_cor(T.HEX_AVISO, "[b]Dica da Teoria:[/b]") + f" {q['dica']}",
                      T.DESTAQUE_CLARO)

    def ver_solucao(self):
        r = self.rodada
        q = r.questao
        r.ver_solucao()
        ESTADO["progresso"].registrar_solucao_vista(q["id"])
        salvar_progresso_olimpico()
        self._retorno(f"[b]Solução: alternativa {letra(q['correta'])}.[/b]\n"
                      f"{q['retorno']}\n\nPara a questão contar como resolvida, "
                      "tente de novo mais tarde, escolhendo também a justificativa.",
                      T.PRIMARIA_CLARA)
        self.texto_botao = "PRÓXIMA"
        self.renderizar()

    def acao_principal(self):
        r = self.rodada
        if r.etapa == "justificativa":            # trocar a alternativa
            r.tentar_de_novo()
            self.retorno_texto = ""
            self.renderizar()
        elif r.etapa == "retorno" and r.resultado == "errada" and not r.solucao_vista:
            r.tentar_de_novo()                       # tentar de novo
            self.retorno_texto = ""
            self.renderizar()
        else:                                        # pular ou próxima
            if r.eh_ultima:
                MDApp.get_running_app().avisar(
                    "Fim da lista: voltando à primeira questão.")
            r.proxima()
            self.mostrar_questao()

    def voltar(self):
        self.manager.current = "desafios"
