import random
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivy.properties import NumericProperty, StringProperty
from kivy.animation import Animation

import tema as T
from olimpiadas import letra
from screens.componentes import cartao, rotulo
from screens.desafios import estado_olimpico


class ProblemasOlitefScreen(MDScreen):
    """Módulo II, fase 9: questões reais da OLITEF e da OBMF.

    v1.3: as questões vêm do mesmo banco do Módulo IV (data/desafios_olimpicos.json),
    com a fonte de cada uma; antes, ficavam copiadas neste arquivo, sem fonte e,
    algumas, com alternativas faltando."""
    acertos_val = NumericProperty(0)
    titulo_questao = StringProperty("")
    texto_questao = StringProperty("")

    dialog = None
    questao_atual = None
    questoes_disponiveis = []

    def on_enter(self):
        self.acertos_val = 0
        self.questoes_disponiveis = self._sortear()
        self.carregar_nova_questao()

        self.ids.balao_robo.opacity = 0
        anim_entrada = Animation(opacity=1, duration=0.3)
        anim_entrada.start(self.ids.balao_robo)

    @staticmethod
    def _sortear():
        banco = estado_olimpico()["banco"]
        if banco is None:
            return []
        questoes = banco.da_competicao("OLITEF") + banco.da_competicao("OBMF")
        random.shuffle(questoes)
        return questoes

    def carregar_nova_questao(self):
        # Se as questões acabarem, embaralha de novo (garante o looping)
        if not self.questoes_disponiveis:
            self.questoes_disponiveis = self._sortear()
        if not self.questoes_disponiveis:
            self.titulo_questao = "Banco de questões indisponível"
            self.texto_questao = "Não foi possível abrir as questões. Tente reabrir o aplicativo."
            return

        self.questao_atual = self.questoes_disponiveis.pop(0)
        q = self.questao_atual
        self.titulo_questao = q["fonte"]
        self.texto_questao = q["enunciado"]

        self.ids.action_container.clear_widgets()
        for i, opt in enumerate(q["alternativas"]):
            c = cartao(borda=T.BORDA, ao_tocar=lambda idx=i: self.validar_resposta(idx))
            c.add_widget(rotulo(f"[b]{letra(i)})[/b] {opt}", estilo="Caption", cor=T.TEXTO))
            self.ids.action_container.add_widget(c)

    def validar_resposta(self, index_escolhido):
        q = self.questao_atual
        if index_escolhido == q["correta"]:
            self.acertos_val += 1
            if self.acertos_val >= 5:
                self.mostrar_popup("VOCÊ CONCLUIU O MÓDULO II!",
                                   f"{q['retorno']}\n\nCinco acertos em questões reais de olimpíadas. "
                                   "No Módulo IV, você encontra mais questões, com justificativa.", True)
            else:
                self.mostrar_popup(f"Resposta certa: {letra(q['correta'])}!",
                                   f"{q['retorno']}\n\nFaltam {5 - self.acertos_val} acertos.", False)
        else:
            self.mostrar_popup("Ainda não!",
                               f"A alternativa {letra(index_escolhido)} não é a correta. "
                               f"Dica: {q['dica']}\n\nVamos para outra questão; esta volta mais tarde.",
                               False)
            self.questoes_disponiveis.append(q)

    def mostrar_popup(self, titulo, texto, zerou_modulo):
        if self.dialog:
            self.dialog.dismiss()
            self.dialog = None

        acao = self.finalizar_modulo if zerou_modulo else self.continuar_jogo
        self.dialog = MDDialog(
            title=titulo,
            text=texto,
            buttons=[MDFlatButton(text="OK", on_release=acao)]
        )
        self.dialog.open()

    def continuar_jogo(self, *args):
        self.dialog.dismiss()
        self.carregar_nova_questao()

    def finalizar_modulo(self, *args):
        self.dialog.dismiss()
        app = MDApp.get_running_app()
        if app.nivel_modulo2 < 10:
            app.nivel_modulo2 = 10
            app.save_data()
        self.voltar()

    def voltar(self):
        self.manager.current = 'modulo2'

    def on_leave(self, *args):
        # v1.3: interrompe a animação contínua do balão ao sair da tela; antes ela
        # seguia rodando (e se acumulava a cada visita), gastando processamento
        Animation.cancel_all(self.ids.card_fala)
