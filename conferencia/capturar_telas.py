"""Capturas das telas do AlgoFin para a dissertação (v1.4).

Abre o aplicativo de verdade (Kivy e KivyMD), com dados de exemplo gravados
numa pasta temporária, percorre as telas e fotografa a janela em cada uma. O
leiaute é o de um celular de 360 x 640 dp, como nas capturas anteriores, com
densidade 3 (1080 x 1920 pixels), como num celular de alta resolução. A imagem
é lida da própria janela, depois de desenhada, para sair igual ao que aparece
na tela (sombras e fundo incluídos). Nada é gravado na pasta de dados real.

Uso, na raiz do repositório:
    python conferencia/capturar_telas.py capturas
Em servidor sem tela (GitHub Actions, fluxo "Capturar telas do AlgoFin"):
    xvfb-run -a python conferencia/capturar_telas.py capturas
Requer kivy==2.3.0 e kivymd==1.1.1, as mesmas versões do APK.
"""
import datetime
import json
import os
import sys
import tempfile
import traceback

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_APP = os.path.join(RAIZ, "AlgoFin")
DENSIDADE = 3                       # 1 dp = 3 pixels
LARGURA, ALTURA = 360 * DENSIDADE, 640 * DENSIDADE
REGISTRO = []


def log(mensagem):
    print(mensagem, flush=True)
    REGISTRO.append(mensagem)


# ---------------------------------------------------------------------------
# Dados de exemplo (sem Kivy; usados só durante a captura)
# ---------------------------------------------------------------------------
def preparar_dados(pasta, hoje=None):
    """Perfil com algumas fases concluídas, cofre com moedas e questões
    resolvidas no Módulo IV, para que as telas mostrem estados típicos."""
    if PASTA_APP not in sys.path:
        sys.path.insert(0, PASTA_APP)
    from jogos import NOME_ARQUIVO_JOGOS, Cofrinho, RegistroJogos, salvar_jogos
    from olimpiadas import (NOME_ARQUIVO_PROGRESSO, Progresso, carregar_banco,
                            salvar_progresso)

    hoje = hoje or datetime.date.today()
    perfil = {"nome": "Estudante", "escola": "", "turma": "", "moedas": 70,
              "nivel_modulo1": 4, "nivel_modulo2": 4, "nivel_modulo3": 3}
    with open(os.path.join(pasta, "user_data.json"), "w", encoding="utf-8") as f:
        json.dump(perfil, f, ensure_ascii=False, indent=2)

    cofre = Cofrinho()
    dias = [hoje - datetime.timedelta(days=k) for k in (3, 2, 1, 0)]
    cofre.novo_dia(dias[0].isoformat())
    cofre.depositar(120, 50)
    for dia in dias[1:]:
        cofre.novo_dia(dia.isoformat())
    salvar_jogos(os.path.join(pasta, NOME_ARQUIVO_JOGOS), RegistroJogos(cofre))

    banco = carregar_banco()
    progresso = Progresso(resolvidas=[q["id"] for q in banco.questoes[:12]])
    salvar_progresso(os.path.join(pasta, NOME_ARQUIVO_PROGRESSO), progresso)
    return perfil, cofre


# ---------------------------------------------------------------------------
# Captura (com Kivy)
# ---------------------------------------------------------------------------
def executar(saida):
    os.makedirs(saida, exist_ok=True)
    os.environ.setdefault("KIVY_NO_ARGS", "1")
    os.environ["KIVY_METRICS_DENSITY"] = str(DENSIDADE)
    sys.path.insert(0, PASTA_APP)
    os.chdir(PASTA_APP)

    from kivy.config import Config
    Config.set("graphics", "width", str(LARGURA))
    Config.set("graphics", "height", str(ALTURA))
    Config.set("graphics", "resizable", "0")
    Config.set("input", "mouse", "mouse,disable_multitouch")

    import kivy
    import kivymd
    import main
    from kivy.clock import Clock
    from kivy.core.window import Window
    from kivy.metrics import dp
    from kivy.uix.screenmanager import NoTransition
    from kivy.uix.scrollview import ScrollView

    Window.size = (LARGURA, ALTURA)   # main.py define 360 x 640 para densidade 1
    log(f"Kivy {kivy.__version__}; KivyMD {kivymd.__version__}; "
        f"janela {LARGURA} x {ALTURA}; densidade {DENSIDADE}")
    pasta_dados = tempfile.mkdtemp(prefix="algofin_capturas_")
    preparar_dados(pasta_dados)

    # --- ajudantes ---------------------------------------------------------
    def tela(app):
        return app.gerenciador.current_screen

    def ir(app, nome):
        app.gerenciador.current = nome

    def rolagem(widget):
        for w in widget.walk(restrict=True):
            if isinstance(w, ScrollView):
                return w
        return None

    def area(app):
        """Área rolável visível (no simulador de juros, a da aba aberta)."""
        t = tela(app)
        abas = t.ids.get("sm_juros") if hasattr(t, "ids") else None
        return abas.current_screen if abas is not None else t

    def topo(app):
        sv = rolagem(area(app))
        if sv is not None:
            sv.scroll_y = 1

    def alinhar_no_topo(sv, w, margem):
        """Rola até o elemento ficar no alto da área visível (mesma conta do
        ScrollView.scroll_to, mas sempre alinhando pelo topo)."""
        topo_w = sv.parent.to_widget(*w.to_window(w.right, w.top))[1]
        dy = sv.top - (topo_w + margem)
        _, dsy = sv.convert_distance_to_scroll(0, dy)
        sv.scroll_y = max(0.0, min(1.0, sv.scroll_y - dsy))

    def rolar_para(trecho, exato=False):
        def ajuste(app):
            base = area(app)
            sv = rolagem(base)
            for w in base.walk(restrict=True):
                texto = str(getattr(w, "text", "") or "")
                if (texto == trecho) if exato else (trecho in texto):
                    if sv is not None:
                        alinhar_no_topo(sv, w, dp(24))
                    return
            log(f"  aviso: texto não encontrado: {trecho!r}")
        return ajuste

    def preparar_tabela(app):
        ir(app, "juros")
        t = tela(app)
        t.ids.sm_juros.current = "aba_financiamento"
        t.ids.input_sac_capital.text = "1200"
        t.ids.input_sac_taxa.text = "2"
        t.ids.input_sac_tempo.text = "6"
        t.gerar_tabela("SAC")

    def preparar_simulador(app):
        ir(app, "juros")
        t = tela(app)
        t.ids.sm_juros.current = "aba_pratica"
        t.ids.input_capital.text = "1.000"
        t.ids.input_taxa.text = "1"
        t.ids.input_tempo.text = "12"
        t.ids.input_previsao.text = "1.120"
        t.simular_juros()

    def preparar_desafio(app):
        ir(app, "desafios")
        tela(app).abrir("ALGOFIN")

    def escolher_correta(app):
        t = tela(app)
        t.escolher_alternativa(t.rodada.questao["correta"])

    def preparar_banco(app):
        ir(app, "banco")
        t = tela(app)
        t.valor = 10
        t.depositar()

    def preparar_corrida(app):
        ir(app, "corrida")
        tela(app).mudar_palpite(-6)

    def preparar_duelo(app):
        t = tela(app)
        t._campos[0].text = "Ana"
        t._campos[1].text = "Beto"
        t.acao()

    def abrir_menu(app):
        ir(app, "inicial")
        app.root.ids.nav_drawer.set_state("open")

    # (arquivo, preparo, ajuste depois do desenho, espera em segundos)
    passos = [
        ("fig1_inicial.png", lambda a: ir(a, "inicial"), topo, 2.0),
        ("fig2_trilhas.png", None, rolar_para("Trilhas modulares"), 1.0),
        ("jogos_tela_inicial.png", None, rolar_para("Jogos", exato=True), 1.0),
        ("fig3_poupanca.png", lambda a: ir(a, "poupanca"), topo, 2.0),
        ("modulo1.png", lambda a: ir(a, "modulo1"), topo, 1.5),
        ("fig4_modulo2.png", lambda a: ir(a, "modulo2"), topo, 1.5),
        ("modulo3.png", lambda a: ir(a, "modulo3"), topo, 1.5),
        ("fig5_amortizacao_tabela.png", preparar_tabela, topo, 2.0),
        ("fig5_amortizacao_como_ler.png", None, rolar_para("Como ler esta tabela?"), 1.0),
        ("simulador_juros.png", preparar_simulador, rolar_para("Montante final"), 2.0),
        ("modulo4.png", lambda a: ir(a, "desafios"), topo, 1.5),
        ("fig6_desafio.png", preparar_desafio, topo, 2.0),
        ("desafio_justificativa.png", escolher_correta, topo, 1.5),
        ("fig7_tutor.png", lambda a: ir(a, "tutor_ia"), None, 1.5),
        ("banco.png", preparar_banco, topo, 2.0),
        ("banco_projecao.png", None, rolar_para("Quanto o cofre vai render?"), 1.0),
        ("corrida_largada.png", preparar_corrida, topo, 1.5),
        ("corrida_resultado.png", lambda a: tela(a).acao(), topo, 6.0),
        ("corrida_explicacao.png", None, rolar_para("passaram à frente"), 1.0),
        ("duelo_inicio.png", lambda a: ir(a, "duelo"), topo, 1.5),
        ("duelo_questao.png", preparar_duelo, topo, 1.5),
        ("menu_lateral.png", abrir_menu, None, 2.0),
    ]

    class AppCaptura(main.AlgoFinApp):
        @property
        def user_data_dir(self):
            return pasta_dados

        def on_start(self):
            super().on_start()
            self.gerenciador = self.root.ids.screen_manager
            self.gerenciador.transition = NoTransition()
            self.passos = list(passos)
            Clock.schedule_once(self._proximo, 3.0)
            Clock.schedule_once(lambda dt: self._fim("tempo esgotado"), 300)

        def _proximo(self, *args):
            if not self.passos:
                self._fim("concluído")
                return
            nome, preparo, ajuste, espera = self.passos.pop(0)
            try:
                if preparo is not None:
                    preparo(self)
            except Exception:
                log(f"ERRO ao preparar {nome}:\n{traceback.format_exc()}")
            Clock.schedule_once(lambda dt: self._ajustar(nome, ajuste), espera)

        def _ajustar(self, nome, ajuste):
            try:
                if ajuste is not None:
                    ajuste(self)
            except Exception:
                log(f"ERRO ao ajustar {nome}:\n{traceback.format_exc()}")
            Clock.schedule_once(lambda dt: self._capturar(nome), 0.6)

        def _capturar(self, nome):
            """Lê a imagem da janela logo depois de um quadro desenhado (evento
            on_flip, o mesmo usado nos testes gráficos do próprio Kivy)."""
            caminho = os.path.join(saida, nome)
            estado = {"feito": False}

            def ao_desenhar(*args):
                if estado["feito"]:
                    return
                estado["feito"] = True
                Window.unbind(on_flip=ao_desenhar)
                try:
                    gerado = Window.screenshot(name=caminho)
                    if gerado and os.path.abspath(gerado) != caminho:
                        os.replace(gerado, caminho)   # o Kivy acrescenta um número ao nome
                    log(f"ok {nome}")
                except Exception:
                    log(f"ERRO ao fotografar a janela em {nome}:\n{traceback.format_exc()}")
                    self._exportar(nome, caminho)
                Clock.schedule_once(self._proximo, 0.3)

            def sem_quadro(*args):
                if estado["feito"]:
                    return
                estado["feito"] = True
                Window.unbind(on_flip=ao_desenhar)
                log(f"  aviso: nenhum quadro desenhado em {nome}; exportando o widget")
                self._exportar(nome, caminho)
                Clock.schedule_once(self._proximo, 0.3)

            Window.bind(on_flip=ao_desenhar)
            Window.canvas.ask_update()
            Clock.schedule_once(sem_quadro, 3.0)

        def _exportar(self, nome, caminho):
            try:
                self.root.export_to_png(caminho)
                log(f"ok {nome} (exportado; sombras podem sair erradas)")
            except Exception:
                log(f"ERRO ao exportar {nome}:\n{traceback.format_exc()}")

        def _fim(self, motivo):
            if getattr(self, "_encerrado", False):
                return
            self._encerrado = True
            log(f"fim: {motivo}")
            with open(os.path.join(saida, "capturas.log"), "w", encoding="utf-8") as f:
                f.write("\n".join(REGISTRO) + "\n")
            self.stop()

    AppCaptura().run()


if __name__ == "__main__":
    executar(os.path.abspath(sys.argv[1] if len(sys.argv) > 1
                             else os.path.join(RAIZ, "capturas")))
