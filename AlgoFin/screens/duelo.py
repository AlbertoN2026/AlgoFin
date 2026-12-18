"""Duelo no mesmo celular (v1.4): dois estudantes, questões de olimpíadas.

Os jogadores se alternam: cada um responde, na sua vez, uma questão real de
olimpíada em dois níveis (alternativa e justificativa), e passa o celular.
Em cada rodada, os dois recebem questões diferentes da mesma olimpíada.
Pontuação: 2 (alternativa e justificativa corretas), 1 (alternativa correta
com justificativa equivocada), 0 (errada). Funciona sem internet. O duelo não
altera o progresso do Módulo IV nem dá moedas. A lógica está em jogos.py.
"""
from kivy.properties import BooleanProperty, ListProperty, StringProperty
from kivymd.uix.button import MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.screen import MDScreen
from kivymd.uix.textfield import MDTextField

import tema as T
from jogos import OPCOES_RODADAS, Duelo
from olimpiadas import letra
from screens.componentes import cartao, rotulo
from screens.desafios import estado_olimpico
from screens.jogos_comum import gravar_jogos, registro_jogos

CORES_JOGADORES = (T.MODULO_2, T.MODULO_3)
HEX_JOGADORES = ("F4511E", "5E35B1")
LIMITE_NOME = 16


def _cor(hexa, texto):
    return f"[color=#{hexa}]{texto}[/color]"


class DueloScreen(MDScreen):
    placar_texto = StringProperty("Duelo no mesmo celular")
    vez_texto = StringProperty("")
    placar_fundo = ListProperty(list(T.PRIMARIA))
    texto_acao = StringProperty("COMEÇAR DUELO")
    acao_ativa = BooleanProperty(True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.duelo = None
        self.nomes = ["", ""]
        self.rodadas = OPCOES_RODADAS[0]
        self._campos = []

    def on_pre_enter(self, *args):
        if self.duelo is None:
            self.mostrar_configuracao()

    # ------------------------------------------------------------------
    # Configuração: nomes e número de rodadas
    # ------------------------------------------------------------------
    def mostrar_configuracao(self):
        self.duelo = None
        self.placar_fundo = list(T.PRIMARIA)
        self.placar_texto = "[b]Duelo no mesmo celular[/b]"
        self.vez_texto = ("Cada jogador responde uma questão de olimpíada na sua vez e "
                          "passa o celular. Alternativa e justificativa corretas: "
                          "2 pontos. Alternativa correta com justificativa "
                          "equivocada: 1 ponto.")
        self.texto_acao = "COMEÇAR DUELO"
        self.acao_ativa = True
        caixa = self.ids.conteudo
        caixa.clear_widgets()

        nomes = cartao()
        nomes.add_widget(rotulo("[b]Quem vai jogar?[/b]", estilo="Subtitle2"))
        self._campos = []
        for k in range(2):
            campo = MDTextField(hint_text=f"Nome do jogador {k + 1}",
                                text=self.nomes[k], size_hint_y=None, height="65dp")
            self._campos.append(campo)
            nomes.add_widget(campo)
        caixa.add_widget(nomes)

        caixa.add_widget(rotulo("[b]Quantas rodadas?[/b]", estilo="Subtitle2"))
        for n in OPCOES_RODADAS:
            escolhido = n == self.rodadas
            c = cartao(fundo=T.PRIMARIA_CLARA if escolhido else T.CARTAO,
                       borda=T.PRIMARIA if escolhido else T.BORDA, elevacao=0,
                       ao_tocar=lambda n=n: self.escolher_rodadas(n))
            marca = (" · " + _cor(T.HEX_PRIMARIA, "[b]escolhido[/b]")) if escolhido else ""
            c.add_widget(rotulo(f"[b]{n} rodadas[/b] ({2 * n} questões, "
                                f"{n} para cada jogador){marca}", cor=T.TEXTO))
            caixa.add_widget(c)

        dica = cartao(fundo=T.DESTAQUE_CLARO, elevacao=0)
        dica.add_widget(rotulo(
            "Em cada rodada, os dois recebem questões diferentes da mesma olimpíada. "
            "Depois do duelo, conversem sobre as razões que sustentam cada resposta.",
            estilo="Caption", cor=T.TEXTO_SUAVE))
        caixa.add_widget(dica)

    def _guardar_nomes(self):
        if self._campos:
            self.nomes = [campo.text.strip()[:LIMITE_NOME] for campo in self._campos]

    def escolher_rodadas(self, n):
        self._guardar_nomes()
        self.rodadas = n
        self.mostrar_configuracao()

    def comecar(self):
        self._guardar_nomes()
        banco = estado_olimpico()["banco"]
        if banco is None:
            self.vez_texto = "Não foi possível abrir o banco de questões."
            return
        self.duelo = Duelo(self.nomes, banco.questoes, self.rodadas)
        self.mostrar_questao()

    # ------------------------------------------------------------------
    # Questão da vez
    # ------------------------------------------------------------------
    def _atualizar_placar(self):
        d = self.duelo
        a, b = d.nomes
        self.placar_texto = f"[b]{a}  {d.placar[0]} x {d.placar[1]}  {b}[/b]"
        if d.fim:
            self.placar_fundo = list(T.PRIMARIA)
            self.vez_texto = "Fim do duelo"
        else:
            self.placar_fundo = list(CORES_JOGADORES[d.vez])
            self.vez_texto = (f"Rodada {d.numero_rodada} de {d.rodadas} · "
                              f"vez de [b]{d.nomes[d.vez]}[/b]")

    def mostrar_questao(self):
        d = self.duelo
        r = d.rodada
        q = r.questao
        self._atualizar_placar()
        caixa = self.ids.conteudo
        caixa.clear_widgets()

        fonte = cartao(fundo=T.PRIMARIA_CLARA, elevacao=0)
        fonte.add_widget(rotulo(f"[b]{q['fonte']}[/b]", estilo="Caption", cor=T.PRIMARIA))
        fonte.add_widget(rotulo(q["tema"], estilo="Subtitle2"))
        caixa.add_widget(fonte)

        enunciado = cartao(padding="18dp")
        enunciado.add_widget(rotulo(q["enunciado"], estilo="Body1"))
        caixa.add_widget(enunciado)

        if r.etapa == "alternativa":
            self.texto_acao = "ESCOLHA UMA ALTERNATIVA"
            self.acao_ativa = False
            caixa.add_widget(rotulo("[b]1. Escolha a alternativa:[/b]", estilo="Subtitle2"))
            for i, texto in enumerate(q["alternativas"]):
                c = cartao(borda=T.BORDA, ao_tocar=lambda i=i: self.escolher_alternativa(i))
                c.add_widget(rotulo(f"[b]{letra(i)})[/b] {texto}", cor=T.TEXTO))
                caixa.add_widget(c)

        elif r.etapa == "justificativa":
            self.texto_acao = "ESCOLHA A JUSTIFICATIVA"
            self.acao_ativa = False
            caixa.add_widget(rotulo(
                f"[b]2. Por que a alternativa {letra(r.alternativa)}?[/b] "
                "Escolha a razão que sustenta a sua resposta:", estilo="Subtitle2"))
            for texto, indice in r.justificativas_exibidas():
                c = cartao(borda=T.BORDA,
                           ao_tocar=lambda j=indice: self.escolher_justificativa(j))
                c.add_widget(rotulo(texto, cor=T.TEXTO))
                caixa.add_widget(c)

        else:  # retorno
            caixa.add_widget(self._cartao_retorno(d, q))
            if r.eh_ultima:
                self.texto_acao = "VER RESULTADO"
            else:
                self.texto_acao = f"PASSAR PARA {d.proximo_nome().upper()}"
            self.acao_ativa = True

        self.ids.rolagem.scroll_y = 1

    def _cartao_retorno(self, d, q):
        r = d.rodada
        resultado = d.ultimo_resultado
        if resultado == "completa":
            fundo, titulo = T.SUCESSO_CLARO, "Alternativa e justificativa corretas: +2 pontos!"
        elif resultado == "sem_justificativa":
            fundo, titulo = T.AVISO_CLARO, ("Alternativa correta, mas a razão escolhida "
                                            "não a sustenta: +1 ponto.")
        else:
            fundo, titulo = T.ERRO_CLARO, (f"Não foi desta vez: 0 ponto. A resposta é a "
                                           f"alternativa {letra(q['correta'])}.")
        c = cartao(fundo=fundo, elevacao=0)
        c.add_widget(rotulo(f"[b]{titulo}[/b]", cor=T.TEXTO))
        c.add_widget(rotulo(f"Sua alternativa: {letra(r.alternativa)}) "
                            f"{q['alternativas'][r.alternativa]}", estilo="Caption",
                            cor=T.TEXTO_SUAVE))
        c.add_widget(rotulo(q["retorno"], cor=T.TEXTO))
        return c

    def escolher_alternativa(self, indice):
        if self.duelo is None or self.duelo.etapa != "alternativa":
            return
        self.duelo.escolher_alternativa(indice)
        self.mostrar_questao()

    def escolher_justificativa(self, indice_banco):
        if self.duelo is None or self.duelo.etapa != "justificativa":
            return
        self.duelo.escolher_justificativa(indice_banco)
        self.mostrar_questao()

    # ------------------------------------------------------------------
    # Botão de baixo: começar, passar a vez, novo duelo
    # ------------------------------------------------------------------
    def acao(self):
        if not self.acao_ativa:
            return
        if self.duelo is None:
            self.comecar()
        elif self.duelo.fim:
            self.mostrar_configuracao()
        elif self.duelo.etapa == "retorno":
            if self.duelo.avancar():
                self.mostrar_questao()
            else:
                self.mostrar_resultado()

    def mostrar_resultado(self):
        d = self.duelo
        registro = registro_jogos()
        registro.duelos += 1
        gravar_jogos()
        self._atualizar_placar()
        self.texto_acao = "NOVO DUELO"
        self.acao_ativa = True
        caixa = self.ids.conteudo
        caixa.clear_widgets()

        vencedor = d.vencedor()
        if vencedor is None:
            titulo = "Empate!"
        else:
            titulo = f"Vitória de {d.nomes[vencedor]}!"
        c = cartao(fundo=T.SUCESSO_CLARO, elevacao=0, padding="18dp")
        c.add_widget(rotulo(f"[b]{titulo}[/b]", estilo="H6", alinhamento="center"))
        if (vencedor is not None and d.placar[0] == d.placar[1]):
            c.add_widget(rotulo("Desempate: mais questões com alternativa e "
                                "justificativa corretas.", estilo="Caption",
                                alinhamento="center", cor=T.TEXTO_SUAVE))
        caixa.add_widget(c)

        for k in range(2):
            linha = cartao(borda=CORES_JOGADORES[k], elevacao=0)
            linha.add_widget(rotulo(_cor(HEX_JOGADORES[k], f"[b]{d.nomes[k]}[/b]")
                                    + f": {d.placar[k]} pontos", estilo="Subtitle2"))
            linha.add_widget(rotulo(
                f"{d.completas[k]} de {d.rodadas} com alternativa e justificativa "
                f"corretas · {d.parciais[k]} com a alternativa correta e a razão "
                "equivocada", estilo="Caption", cor=T.TEXTO_SUAVE))
            caixa.add_widget(linha)

        conversa = cartao(fundo=T.DESTAQUE_CLARO, elevacao=0)
        conversa.add_widget(rotulo(
            "[b]Para conversar[/b]: em qual questão a alternativa estava certa, mas a "
            "razão não? Expliquem um ao outro por que a justificativa correta "
            "sustenta a resposta.", cor=T.TEXTO))
        caixa.add_widget(conversa)

    # ------------------------------------------------------------------
    # Saída
    # ------------------------------------------------------------------
    def voltar(self):
        if self.duelo is None or self.duelo.fim:
            self.duelo = None
            self.manager.current = "inicial"
            return

        def sair(*_):
            dialogo.dismiss()
            self.duelo = None
            self.manager.current = "inicial"

        dialogo = MDDialog(
            title="Sair do duelo?",
            text="A partida em andamento e o placar serão perdidos.",
            buttons=[
                MDFlatButton(text="CONTINUAR", on_release=lambda *_: dialogo.dismiss()),
                MDFlatButton(text="SAIR", on_release=sair),
            ],
        )
        dialogo.open()
