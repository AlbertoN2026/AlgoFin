"""Execução das telas do AlgoFin com um Kivy simulado (sem interface gráfica).

O Kivy e o KivyMD são substituídos, só durante este teste, por imitações
mínimas (widgets que guardam filhos e eventos, propriedades simples, diálogos
que não abrem janela). Assim é possível:
  - criar todas as telas registradas em main.TELAS pelo carregamento sob
    demanda e executar o código de entrada e saída de cada uma;
  - percorrer o Módulo IV como um estudante: escolher a olimpíada, a
    alternativa e a justificativa, receber moedas e gravar o progresso;
  - conferir as telas alteradas na v1.3 (descontos sucessivos, imposto de
    renda, evolução dos juros, botão voltar do Android).
Não substitui o roteiro no aparelho (Apêndice C), que confere o desenho das
telas; confere a lógica dos controladores.
"""
import copy
import importlib
import os
import sys
import tempfile
import types
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RAIZ, "AlgoFin")


# ---------------------------------------------------------------------------
# Imitação mínima do Kivy / KivyMD
# ---------------------------------------------------------------------------
class _Prop:
    def __init__(self, default=None, *args, **kwargs):
        self.default = default

    def __set_name__(self, dono, nome):
        self.nome = nome

    def __get__(self, obj, cls):
        if obj is None:
            return self
        if self.nome not in obj.__dict__:
            obj.__dict__[self.nome] = copy.copy(self.default)
        return obj.__dict__[self.nome]

    def __set__(self, obj, valor):
        obj.__dict__[self.nome] = valor


class _Ids(dict):
    def __getattr__(self, nome):
        if nome.startswith("__"):
            raise AttributeError(nome)
        return self.setdefault(nome, Widget())


class Widget:
    def __init__(self, **kwargs):
        self.children = []
        self._eventos = {}
        self.ids = _Ids()
        for k, v in kwargs.items():
            setattr(self, k, v)

    def add_widget(self, w, *a, **k):
        self.children.append(w)

    def remove_widget(self, w):
        self.children.remove(w)

    def clear_widgets(self, *a):
        self.children = []

    def bind(self, **kwargs):
        for k, v in kwargs.items():
            self._eventos.setdefault(k, []).append(v)

    def setter(self, nome):
        return lambda inst, valor: setattr(inst, nome, valor)

    def disparar(self, evento, *args):
        for cb in self._eventos.get(evento, []):
            cb(self, *args)


class _Screen(Widget):
    def __init__(self, **kwargs):
        self.manager = None
        self.name = ""
        super().__init__(**kwargs)


class _ScreenManager(Widget):
    def __init__(self, **kwargs):
        self.screens = []
        self._current = None
        super().__init__(**kwargs)

    @property
    def current(self):
        return self._current

    @current.setter
    def current(self, valor):
        anterior = self.current_screen
        self._current = valor
        self.on_current(self, valor)
        tela = self.get_screen(valor)
        if anterior is not None and anterior is not tela and hasattr(anterior, "on_leave"):
            anterior.on_leave()
        for evento in ("on_pre_enter", "on_enter"):
            if hasattr(tela, evento):
                getattr(tela, evento)()

    @property
    def current_screen(self):
        for s in self.screens:
            if s.name == self._current:
                return s
        return None

    def on_current(self, instance, valor):
        self.get_screen(valor)

    def has_screen(self, nome):
        return any(s.name == nome for s in self.screens)

    def get_screen(self, nome):
        for s in self.screens:
            if s.name == nome:
                return s
        raise LookupError(f"tela {nome!r} inexistente")

    def add_widget(self, tela, *a, **k):
        tela.manager = self
        self.screens.append(tela)


class _Dialogo:
    abertos = []

    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)
        self.aberto = False

    def open(self):
        self.aberto = True
        _Dialogo.abertos.append(self)

    def dismiss(self, *a):
        self.aberto = False


class _Animacao:
    def __init__(self, **kwargs):
        self.repeat = False

    def __add__(self, outra):
        return self

    def start(self, w):
        pass

    @staticmethod
    def cancel_all(*a, **k):
        pass


class _Relogio:
    @staticmethod
    def schedule_once(cb, tempo=0):
        cb(0)


class _AppFalso:
    """Faz o papel de AlgoFinApp nas telas (moedas, níveis, avisos)."""

    def __init__(self, pasta):
        self.user_data_dir = pasta
        self.moedas = 0
        self.nivel_modulo1 = self.nivel_modulo2 = self.nivel_modulo3 = 1
        self.user_name, self.escola, self.turma = "Estudante", "", ""
        self.progresso_olimpiadas = 0
        self.texto_olimpiadas = ""
        self.avisos = []
        self.gravacoes = 0
        self.theme_cls = types.SimpleNamespace(primary_color=(0, 0, 1, 1))

    def save_data(self):
        self.gravacoes += 1
        return True

    def avisar(self, texto):
        self.avisos.append(texto)


_APP = {"atual": None}


class _MDApp:
    @staticmethod
    def get_running_app():
        return _APP["atual"]


def _modulos_falsos():
    def mod(nome, **attrs):
        m = types.ModuleType(nome)
        m.__dict__.update(attrs)
        return m

    props = dict(StringProperty=_Prop, NumericProperty=_Prop, ListProperty=_Prop,
                 BooleanProperty=_Prop, ObjectProperty=_Prop, DictProperty=_Prop)
    janela = types.SimpleNamespace(size=(360, 640), bind=lambda **k: None,
                                   create_window=lambda: None)
    construtor = types.SimpleNamespace(load_file=lambda *a, **k: None,
                                       load_string=lambda *a, **k: Widget())
    widgets = {n: type(n, (Widget,), {}) for n in (
        "MDCard", "MDLabel", "MDIcon", "MDBoxLayout", "MDGridLayout", "MDFlatButton",
        "MDRaisedButton", "MDIconButton", "MDSpinner", "MDTextField")}
    return {
        "kivy": mod("kivy"),
        "kivy.properties": mod("kivy.properties", **props),
        "kivy.clock": mod("kivy.clock", Clock=_Relogio),
        "kivy.metrics": mod("kivy.metrics", dp=lambda v: v),
        "kivy.animation": mod("kivy.animation", Animation=_Animacao),
        "kivy.lang": mod("kivy.lang", Builder=construtor),
        "kivy.utils": mod("kivy.utils", platform="linux"),
        "kivy.core": mod("kivy.core"),
        "kivy.core.window": mod("kivy.core.window", Window=janela),
        "kivy.uix": mod("kivy.uix"),
        "kivy.uix.widget": mod("kivy.uix.widget", Widget=Widget),
        "kivy.uix.screenmanager": mod("kivy.uix.screenmanager",
                                      SlideTransition=lambda **k: types.SimpleNamespace(is_active=False, **k)),
        "kivy.app": mod("kivy.app", App=_MDApp),
        "kivymd": mod("kivymd"),
        "kivymd.app": mod("kivymd.app", MDApp=_MDApp),
        "kivymd.uix": mod("kivymd.uix"),
        "kivymd.uix.screen": mod("kivymd.uix.screen", MDScreen=_Screen),
        "kivymd.uix.screenmanager": mod("kivymd.uix.screenmanager",
                                        MDScreenManager=_ScreenManager),
        "kivymd.uix.card": mod("kivymd.uix.card", MDCard=widgets["MDCard"]),
        "kivymd.uix.label": mod("kivymd.uix.label", MDLabel=widgets["MDLabel"],
                                MDIcon=widgets["MDIcon"]),
        "kivymd.uix.boxlayout": mod("kivymd.uix.boxlayout", MDBoxLayout=widgets["MDBoxLayout"]),
        "kivymd.uix.gridlayout": mod("kivymd.uix.gridlayout",
                                     MDGridLayout=widgets["MDGridLayout"]),
        "kivymd.uix.button": mod("kivymd.uix.button", MDFlatButton=widgets["MDFlatButton"],
                                 MDRaisedButton=widgets["MDRaisedButton"],
                                 MDIconButton=widgets["MDIconButton"]),
        "kivymd.uix.dialog": mod("kivymd.uix.dialog", MDDialog=_Dialogo),
        "kivymd.uix.snackbar": mod("kivymd.uix.snackbar",
                                   Snackbar=lambda **k: types.SimpleNamespace(open=lambda: None)),
        "kivymd.uix.spinner": mod("kivymd.uix.spinner", MDSpinner=widgets["MDSpinner"]),
        "kivymd.uix.textfield": mod("kivymd.uix.textfield", MDTextField=widgets["MDTextField"]),
        "requests": mod("requests", exceptions=types.SimpleNamespace(
            ConnectionError=OSError, Timeout=OSError, RequestException=OSError)),
    }


_SALVOS = {}
_PREFIXOS_APP = ("main", "screens", "olimpiadas", "tema", "links", "modelo_financeiro",
                 "config_segura")


def setUpModule():
    for nome, m in _modulos_falsos().items():
        _SALVOS[nome] = sys.modules.get(nome)
        sys.modules[nome] = m
    for nome in list(sys.modules):          # módulos do app já importados com o Kivy real
        if nome.split(".")[0] in _PREFIXOS_APP:
            _SALVOS.setdefault(nome, sys.modules.pop(nome))
    sys.path.insert(0, APP)


def tearDownModule():
    sys.path.remove(APP)
    for nome in list(sys.modules):
        if nome.split(".")[0] in _PREFIXOS_APP:
            del sys.modules[nome]
    for nome, m in _SALVOS.items():
        if m is None:
            sys.modules.pop(nome, None)
        else:
            sys.modules[nome] = m


def tocar(cartao):
    cartao.disparar("on_release")


def textos(widget):
    """Todos os textos de um widget e de seus filhos."""
    lista = [getattr(widget, "text", "")]
    for f in widget.children:
        lista += textos(f)
    return lista


class TestTelas(unittest.TestCase):

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        _APP["atual"] = _AppFalso(self.pasta)
        self.app = _APP["atual"]
        _Dialogo.abertos.clear()
        self.main = importlib.import_module("main")
        desafios = importlib.import_module("screens.desafios")
        desafios.ESTADO.update({"banco": None, "progresso": None, "erro": "",
                                "questoes": [], "nova_rodada": False})
        self.gerenciador = self.main.GerenciadorTelas()

    def ir(self, nome):
        self.gerenciador.current = nome
        return self.gerenciador.current_screen

    def test_todas_as_telas_abrem_e_fecham(self):
        for nome in self.main.TELAS:
            with self.subTest(tela=nome):
                tela = self.ir(nome)
                if nome == "desafio_questao":
                    # sem olimpíada escolhida, a tela devolve o estudante à entrada
                    self.assertEqual(tela.name, "desafios")
                    tela = self.gerenciador.get_screen(nome)
                self.assertEqual(tela.name, nome)
                self.assertEqual(type(tela).__name__, self.main.TELAS[nome][1])
        self.assertEqual(len(self.gerenciador.screens), len(self.main.TELAS))
        self.ir("inicial")              # sai da última tela (on_leave)

    def test_cada_tela_e_criada_uma_vez(self):
        for _ in range(2):
            self.ir("modulo1")
            self.ir("inicial")
        self.assertEqual([s.name for s in self.gerenciador.screens], ["modulo1", "inicial"])

    def test_botao_voltar_do_android(self):
        raiz = Widget()
        raiz.ids.nav_drawer.state = "close"
        raiz.ids.screen_manager = self.gerenciador
        tecla = lambda: self.main.AlgoFinApp.tecla(types.SimpleNamespace(root=raiz),  # noqa: E731
                                                    None, 27)
        self.ir("inicial")
        self.assertFalse(tecla())                     # na inicial, fecha o app
        self.ir("orcamento")
        self.assertTrue(tecla())
        self.assertEqual(self.gerenciador.current, "modulo1")
        self.ir("poupanca")                           # tela sem voltar(): usa o registro
        self.assertTrue(tecla())
        self.assertEqual(self.gerenciador.current, "inicial")
        raiz.ids.nav_drawer.state = "open"
        raiz.ids.nav_drawer.set_state = lambda estado: setattr(raiz.ids.nav_drawer, "state", estado)
        self.assertTrue(tecla())
        self.assertEqual(raiz.ids.nav_drawer.state, "close")

    # ------------------------------------------------------------------
    # Módulo IV percorrido como um estudante
    # ------------------------------------------------------------------
    def _abrir_competicao(self, posicao):
        hub = self.ir("desafios")
        cartoes = hub.ids.lista_competicoes.children
        self.assertEqual(len(cartoes), 5)            # 4 olimpíadas + simulado
        tocar(cartoes[posicao])
        tela = self.gerenciador.current_screen
        self.assertEqual(tela.name, "desafio_questao")
        return tela

    def test_modulo_iv_acerto_completo(self):
        tela = self._abrir_competicao(1)              # OBMF
        self.assertEqual(tela.titulo, "OBMF")
        q = tela.rodada.questao
        opcoes = tela.ids.box_opcoes.children
        self.assertEqual(len(opcoes), len(q["alternativas"]))
        tocar(opcoes[q["correta"]])
        self.assertEqual(tela.rodada.etapa, "justificativa")
        cartoes = tela.ids.box_opcoes.children
        self.assertEqual(len(cartoes), 1 + len(q["justificativas"]))
        posicao = tela.rodada.ordem_justificativas.index(q["justificativa_correta"])
        tocar(cartoes[1 + posicao])
        self.assertEqual(tela.rodada.resultado, "completa")
        self.assertEqual(self.app.moedas, 10)
        self.assertIn("Alternativa e justificativa corretas", tela.retorno_texto)
        self.assertEqual(tela.texto_botao, "PRÓXIMA")
        self.assertTrue(os.path.exists(os.path.join(self.pasta, "olimpiadas.json")))
        self.assertGreater(self.app.progresso_olimpiadas, 0)
        # repetir a mesma questão não dá moedas de novo
        tela.rodada.tentar_de_novo()
        tela.renderizar()
        tocar(tela.ids.box_opcoes.children[q["correta"]])
        posicao = tela.rodada.ordem_justificativas.index(q["justificativa_correta"])
        tocar(tela.ids.box_opcoes.children[1 + posicao])
        self.assertEqual(self.app.moedas, 10)
        indice = tela.rodada.indice
        tela.acao_principal()                         # próxima
        self.assertEqual(tela.rodada.indice, indice + 1)
        self.assertEqual(tela.rodada.etapa, "alternativa")

    def test_modulo_iv_acerto_sem_justificativa_e_erro(self):
        tela = self._abrir_competicao(0)              # OLITEF
        q = tela.rodada.questao
        tocar(tela.ids.box_opcoes.children[q["correta"]])
        errada = next(i for i in tela.rodada.ordem_justificativas
                      if i != q["justificativa_correta"])
        tocar(tela.ids.box_opcoes.children[1 + tela.rodada.ordem_justificativas.index(errada)])
        self.assertEqual(tela.rodada.resultado, "sem_justificativa")
        self.assertEqual(self.app.moedas, 0)
        self.assertIn("razão escolhida", tela.retorno_texto)
        tela.acao_principal()                         # próxima questão
        q2 = tela.rodada.questao
        errada = (q2["correta"] + 1) % len(q2["alternativas"])
        tocar(tela.ids.box_opcoes.children[errada])
        tocar(tela.ids.box_opcoes.children[1])
        self.assertEqual(tela.rodada.resultado, "errada")
        self.assertEqual(tela.texto_botao, "TENTAR DE NOVO")
        tela.acao_principal()
        self.assertEqual(tela.rodada.etapa, "alternativa")
        tela.mostrar_dica()
        self.assertIn(q2["dica"], tela.retorno_texto)
        tela.ver_solucao()
        self.assertIn(f"alternativa {'ABCDE'[q2['correta']]}", tela.retorno_texto)
        # relatório do professor registra o acerto com justificativa equivocada
        hub = self.ir("desafios")
        hub.abrir_relatorio()
        self.assertIn(q["fonte"], _Dialogo.abertos[-1].text)

    def test_modulo_iv_trocar_alternativa_e_simulado(self):
        tela = self._abrir_competicao(4)              # simulado
        self.assertEqual(tela.rodada.total, 5)
        tocar(tela.ids.box_opcoes.children[0])
        self.assertEqual(tela.texto_botao, "TROCAR ALTERNATIVA")
        tela.acao_principal()
        self.assertEqual(tela.rodada.etapa, "alternativa")

    # ------------------------------------------------------------------
    # Telas alteradas na v1.3
    # ------------------------------------------------------------------
    def test_descontos_sucessivos(self):
        tela = self.ir("descontos")
        tela.atualizar_preco(100)
        tela.atualizar_desconto(20)
        tela.atualizar_desconto2(10)
        self.assertAlmostEqual(tela.preco_final_calc, 72)
        self.assertAlmostEqual(tela.desconto_total_calc, 28)
        tela.etapa_atual = 2
        self.assertTrue(tela._validar(tela.etapas[2]))
        tela.etapa_atual = 0
        tela.atualizar_preco(300)
        tela.atualizar_desconto(15)
        self.assertFalse(tela._validar(tela.etapas[0]))   # 2º desconto precisa ser 0
        tela.atualizar_desconto2(0)
        self.assertTrue(tela._validar(tela.etapas[0]))
        self.assertAlmostEqual(tela.preco_final_calc, 255)

    def test_imposto_de_renda(self):
        tela = self.ir("condicionais3")
        tela.atualizar_salario(5000)
        self.assertTrue(tela.condicao_texto.startswith("ELIF"))
        self.assertEqual(tela.reducao_texto, "IF (rendimento <= 5.000,00)")
        self.assertAlmostEqual(tela.imposto_calc, 0, places=6)
        tela.atualizar_salario(10000)
        self.assertTrue(tela.condicao_texto.startswith("ELSE"))
        self.assertAlmostEqual(tela.imposto_calc, 1674.29, places=2)
        self.assertEqual(len(tela.etapas), 4)

    def test_evolucao_no_simulador_de_juros(self):
        tela = self.ir("juros")
        tela.ids.input_capital.text = "1.000"
        tela.ids.input_taxa.text = "1"
        tela.ids.input_tempo.text = "12"
        tela.ids.input_previsao.text = "1.120"
        tela.simular_juros()
        self.assertTrue(tela.ids.lbl_resultado_juros.text.startswith(
            "Montante final: R$ 1.126,83"))
        self.assertTrue(any("R$ 6,83 abaixo do montante" in t
                            for t in textos(tela.ids.container_evolucao)))
        self.assertEqual(len(tela.ids.container_evolucao.children), 1)
        self.assertIn("1.126,83", textos(tela.ids.container_evolucao))
        tela.ids.input_tempo.text = "12,5"
        tela.simular_juros()
        self.assertEqual(tela.ids.container_evolucao.children, [])

    def test_consumo_exige_as_necessidades(self):
        tela = self.ir("consumo")
        tela.processar_escolha("descartar")           # material escolar (necessidade)
        tela.proximo_item()
        tela.processar_escolha("descartar")           # tênis (desejo)
        tela.proximo_item()
        tela.processar_escolha("comprar")             # lanche (necessidade)
        self.assertEqual(_Dialogo.abertos[-1].title, "Etapa Reiniciada")

    def test_questoes_da_olitef_no_modulo_ii(self):
        tela = self.ir("problemasolitef")
        q = tela.questao_atual
        self.assertRegex(tela.titulo_questao, r"(OLITEF|OBMF) 20\d\d")
        tocar(tela.ids.action_container.children[q["correta"]])
        self.assertEqual(tela.acertos_val, 1)

    def test_bebras_modulo_i_sem_ciclo_impossivel(self):
        tela = self.ir("bebras")
        rota = next(q for q in tela.banco_questoes if q["titulo"] == "A Rota do Dinheiro")
        self.assertIn("O Banco B não deve a ninguém", rota["enunciado"])

    def test_otimizacao_registra_conclusao_do_modulo_iii(self):
        tela = self.ir("otimizacao3")
        tela.dialog = _Dialogo()
        tela.etapa_atual = len(tela.etapas) - 1
        tela.avancar_etapa()
        self.assertEqual(self.app.nivel_modulo3, 11)

    def test_materiais_listam_os_guias(self):
        from links import MATERIAIS
        tela = self.ir("materias")
        tela.on_kv_post(None)
        self.assertEqual(len(tela.ids.lista_materiais.children), len(MATERIAIS))


if __name__ == "__main__":
    unittest.main()
