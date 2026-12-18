"""Corrida dos Juros (v1.4): juros simples contra juros compostos.

Dois carros saem com o mesmo capital. O dos juros simples tem a taxa maior;
o dos juros compostos, a taxa menor. Antes da largada, o estudante dá um
palpite sobre o mês em que os juros compostos passam à frente. A pista avança
mês a mês; o resultado mostra o mês exato, uma tabela em torno da
ultrapassagem e a explicação (progressão aritmética contra geométrica).
Cada cenário dá moedas uma única vez. A lógica está em jogos.py.
"""
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import BooleanProperty, ListProperty, NumericProperty, StringProperty
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen

import tema as T
from jogos import CAPITAL_CORRIDA, CENARIOS, Corrida, reais
from screens.jogos_comum import gravar_jogos, registro_jogos

DURACAO_CORRIDA = 4.5          # segundos, aproximadamente, para qualquer cenário


def _cor(hexa, texto):
    return f"[color=#{hexa}]{texto}[/color]"


HEX_SIMPLES = "F4511E"         # T.MODULO_2
HEX_COMPOSTO = "5E35B1"        # T.MODULO_3
# tons claros das mesmas cores, legíveis sobre o cartão verde-petróleo
HEX_SIMPLES_CLARO = "FFCCBC"
HEX_COMPOSTO_CLARO = "D1C4E9"


class CorridaScreen(MDScreen):
    cenario_titulo = StringProperty("")
    cenario_texto = StringProperty("")
    mes_texto = StringProperty("Mês 0")
    simples_texto = StringProperty("")
    composto_texto = StringProperty("")
    pos_simples = NumericProperty(0)
    pos_composto = NumericProperty(0)
    palpite = NumericProperty(12)
    correndo = BooleanProperty(False)
    terminou = BooleanProperty(False)
    texto_botao = StringProperty("LARGAR!")
    resultado_texto = StringProperty("")
    resultado_fundo = ListProperty(list(T.SUCESSO_CLARO))
    explicacao_texto = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.corrida = None
        self._evento = None

    def on_pre_enter(self, *args):
        if self.corrida is None or not self.terminou:
            self.preparar()

    def on_leave(self, *args):
        # sair no meio da corrida a cancela (sem prêmio)
        if self.correndo:
            self._parar_relogio()
            self.correndo = False
            self.preparar()

    # ------------------------------------------------------------------
    # Preparação
    # ------------------------------------------------------------------
    def preparar(self):
        registro = registro_jogos().corrida
        cenario = registro.cenario_atual()
        palpite_anterior = self.corrida.palpite if self.corrida else None
        self.corrida = Corrida(cenario)
        if palpite_anterior:
            self.corrida.palpite = palpite_anterior
        c = self.corrida
        numero = CENARIOS.index(cenario) + 1
        self.cenario_titulo = f"Corrida {numero} de {len(CENARIOS)}"
        self.cenario_texto = (
            f"Dois carros saem com {reais(CAPITAL_CORRIDA)}. O "
            + _cor(HEX_SIMPLES_CLARO, "[b]laranja[/b]")
            + f" anda a juros simples de {c.taxa_simples}% ao mês; o "
            + _cor(HEX_COMPOSTO_CLARO, "[b]roxo[/b]")
            + f", a juros compostos de {c.taxa_composta}% ao mês.")
        self.palpite = c.palpite
        self.terminou = False
        self.texto_botao = "LARGAR!"
        self.resultado_texto = ""
        self.explicacao_texto = ""
        self._mostrar_mes()

    def _mostrar_mes(self):
        c = self.corrida
        self.mes_texto = f"Mês {c.mes}"
        if c.mes >= c.mes_real:
            self.mes_texto += " · os juros compostos estão na frente"
        self.simples_texto = (f"[b]Juros simples ({c.taxa_simples}% a.m.)[/b]  "
                              f"{reais(c.simples())}")
        self.composto_texto = (f"[b]Juros compostos ({c.taxa_composta}% a.m.)[/b]  "
                               f"{reais(c.composto())}")

    def mudar_palpite(self, passo):
        if self.correndo or self.terminou:
            return
        self.palpite = self.corrida.mudar_palpite(passo)

    # ------------------------------------------------------------------
    # Corrida
    # ------------------------------------------------------------------
    def acao(self):
        if self.correndo:
            return
        if self.terminou:
            registro = registro_jogos().corrida
            registro.proximo_cenario()
            gravar_jogos()
            self.corrida = None
            self.preparar()
            return
        self.correndo = True
        self.texto_botao = "CORRENDO..."
        self.corrida.mes = 0
        self.pos_simples = self.pos_composto = 0
        self._intervalo = max(0.08, min(0.25, DURACAO_CORRIDA / self.corrida.ultimo_mes))
        self._evento = Clock.schedule_interval(self._passo, self._intervalo)

    def _passo(self, dt):
        continua = self.corrida.avancar()
        alvo_s, alvo_c = self.corrida.posicoes()
        # o carro desliza até a posição do novo mês (só a posição é animada)
        Animation.cancel_all(self, "pos_simples", "pos_composto")
        Animation(pos_simples=alvo_s, pos_composto=alvo_c,
                  duration=self._intervalo).start(self)
        self._mostrar_mes()
        if not continua:
            self._terminar()
            return False
        return True

    def _parar_relogio(self):
        if self._evento is not None:
            self._evento.cancel()
            self._evento = None
        Animation.cancel_all(self, "pos_simples", "pos_composto")

    def _terminar(self):
        self._parar_relogio()
        c = self.corrida
        self.pos_simples, self.pos_composto = c.posicoes()
        self.correndo = False
        self.terminou = True
        self.texto_botao = "PRÓXIMA CORRIDA"
        app = MDApp.get_running_app()
        registro = registro_jogos(app).corrida
        ja_premiado = c.id in registro.premiados
        moedas = registro.registrar(c)
        if moedas:
            app.moedas += moedas
            app.save_data()
        gravar_jogos(app)

        diferenca = abs(c.palpite - c.mes_real)
        texto = f"[b]Os juros compostos passaram à frente no mês {c.mes_real}.[/b]\n"
        if diferenca == 0:
            texto += f"Seu palpite: mês {c.palpite}. Certeiro!"
        else:
            meses = "mês" if diferenca == 1 else "meses"
            texto += f"Seu palpite: mês {c.palpite} ({diferenca} {meses} de diferença)."
        if moedas:
            texto += f" +{moedas} moedas."
        elif ja_premiado:
            texto += " As moedas desta corrida já foram contadas antes."
        else:
            texto += (" Sem moedas desta vez: na primeira corrida de cada cenário, "
                      "palpites a até 5 meses do resultado valem moedas.")
        self.resultado_fundo = list(T.SUCESSO_CLARO if diferenca <= 2 else T.AVISO_CLARO)
        self.resultado_texto = texto
        self.explicacao_texto = self._explicacao(c)

    def _explicacao(self, c):
        linhas = ["[b]Perto da ultrapassagem[/b]"]
        for n, s, k in c.tabela():
            marca = "  (passou à frente)" if n == c.mes_real else ""
            linhas.append(f"Mês {n}: " + _cor(HEX_SIMPLES, reais(s)) + " x "
                          + _cor(HEX_COMPOSTO, reais(k)) + marca)
        aumento = reais(CAPITAL_CORRIDA * c.taxa_simples / 100)
        fator = f"{1 + c.taxa_composta / 100:.2f}".replace(".", ",")
        linhas += [
            "",
            f"Juros simples: o montante cresce sempre {aumento} por mês "
            "(progressão aritmética). Juros compostos: o montante é multiplicado "
            f"por {fator} todo mês (progressão geométrica).",
            "Por isso, mesmo com taxa menor, os juros compostos acabam passando "
            "à frente e não perdem mais a liderança.",
            "",
            "[b]Algoritmo da corrida[/b]: comece no mês 0; repita: avance um mês e "
            "compare os dois montantes; pare quando o montante composto for maior.",
        ]
        return "\n".join(linhas)

    def voltar(self):
        self.manager.current = "inicial"
