import importlib
import json
import os
import tempfile

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import NumericProperty, StringProperty
from kivy.uix.screenmanager import SlideTransition
from kivy.utils import platform
from kivymd.app import MDApp
from kivymd.uix.button import MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.snackbar import Snackbar

from olimpiadas import NOME_ARQUIVO_PROGRESSO, resumo_progresso, texto_resumo
from screens.inicial import InicialScreen  # noqa: F401  (registra a classe no kv)
import tema as T

PASTA_APP = os.path.dirname(os.path.abspath(__file__))
PASTA_KV = os.path.join(PASTA_APP, "kv")

# Configuração de janela para computador
if platform != 'android':
    Window.size = (360, 640)

# ---------------------------------------------------------------------------
# Registro das telas (carregamento sob demanda)
# nome: (módulo Python, classe, arquivo .kv ou None, tela anterior)
# Cada tela só é importada, desenhada e criada na primeira vez em que é aberta;
# na abertura do aplicativo, apenas a tela inicial é montada.
# ---------------------------------------------------------------------------
TELAS = {
    'inicial': ('screens.inicial', 'InicialScreen', 'inicial.kv', None),
    'perfil': ('screens.perfil', 'PerfilScreen', 'perfil.kv', 'inicial'),
    'sobre': ('screens.sobre', 'SobreScreen', 'sobre.kv', 'inicial'),
    'materias': ('screens.materias', 'MateriasScreen', 'materias.kv', 'inicial'),
    'tutor_ia': ('screens.tutor_ia', 'TutorScreen', 'tutor_ia.kv', 'inicial'),
    'poupanca': ('screens.poupanca', 'PoupancaScreen', 'poupanca.kv', 'inicial'),
    'juros': ('screens.juros', 'JurosScreen', 'juros.kv', 'inicial'),
    # Módulo I
    'modulo1': ('screens.modulo1', 'Modulo1Screen', 'modulo1.kv', 'inicial'),
    'planejamento': ('screens.planejamento', 'PlanejamentoScreen', None, 'modulo1'),
    'orcamento': ('screens.orcamento', 'OrcamentoScreen', 'orcamento.kv', 'modulo1'),
    'consumo': ('screens.consumo', 'ConsumoScreen', 'consumo.kv', 'modulo1'),
    'porcentagem': ('screens.porcentagem', 'PorcentagemScreen', 'porcentagem.kv', 'modulo1'),
    'algoritmos': ('screens.algoritmos', 'AlgoritmosScreen', 'algoritmos.kv', 'modulo1'),
    'padroes': ('screens.padroes', 'PadroesScreen', 'padroes.kv', 'modulo1'),
    'decomposicao': ('screens.decomposicao', 'DecomposicaoScreen', 'decomposicao.kv', 'modulo1'),
    'abstracao': ('screens.abstracao', 'AbstracaoScreen', 'abstracao.kv', 'modulo1'),
    'bebras': ('screens.bebras', 'BebrasScreen', 'bebras.kv', 'modulo1'),
    # Módulo II
    'modulo2': ('screens.modulo2', 'Modulo2Screen', 'modulo2.kv', 'inicial'),
    'jurossimples': ('screens.jurossimples', 'JurosSimplesScreen', 'jurossimples.kv', 'modulo2'),
    'descontos': ('screens.descontos', 'DescontosScreen', 'descontos.kv', 'modulo2'),
    'inflacao': ('screens.inflacao', 'InflacaoScreen', 'inflacao.kv', 'modulo2'),
    'planejamentofin': ('screens.planejamentofin', 'PlanejamentoFinScreen', 'planejamentofin.kv', 'modulo2'),
    'simulacaoinv': ('screens.simulacaoinv', 'SimulacaoInvScreen', 'simulacaoinv.kv', 'modulo2'),
    'comparacaocen': ('screens.comparacaocen', 'ComparacaoCenScreen', 'comparacaocen.kv', 'modulo2'),
    'algoritmosmod2': ('screens.algoritmosmod2', 'AlgoritmosMod2Screen', 'algoritmosmod2.kv', 'modulo2'),
    'modelagemcomp': ('screens.modelagemcomp', 'ModelagemCompScreen', 'modelagemcomp.kv', 'modulo2'),
    'problemasolitef': ('screens.problemasolief', 'ProblemasOlitefScreen', 'problemasolitef.kv', 'modulo2'),
    # Módulo III
    'modulo3': ('screens.modulo3', 'Modulo3Screen', 'modulo3.kv', 'inicial'),
    'juroscompostos3': ('screens.juroscompostos3', 'JurosCompostos3Screen', 'juroscompostos3.kv', 'modulo3'),
    'amortizacao': ('screens.amortizacao', 'AmortizacaoScreen', 'amortizacao.kv', 'modulo3'),
    'equivalencia': ('screens.equivalencia', 'EquivalenciaScreen', 'equivalencia.kv', 'modulo3'),
    'custooportunidade': ('screens.custooportunidade', 'CustoOportunidadeScreen', 'custooportunidade.kv', 'modulo3'),
    'analiseinvest': ('screens.analiseinvest', 'AnaliseInvestScreen', 'analiseinvest.kv', 'modulo3'),
    'algoritmositerativos': ('screens.algoritmosinterativos', 'AlgoritmosIterativosScreen', 'algoritmosinterativos.kv', 'modulo3'),
    'condicionais3': ('screens.condicionais3', 'Condicionais3Screen', 'condicionais3.kv', 'modulo3'),
    'simulacoes3': ('screens.simulacoes3', 'Simulacoes3Screen', 'simulacoes3.kv', 'modulo3'),
    'problemas3': ('screens.problemas3', 'Problemas3Screen', 'problemas3.kv', 'modulo3'),
    'otimizacao3': ('screens.otimizacao3', 'Otimizacao3Screen', 'otimizacao3.kv', 'modulo3'),
    # Módulo IV
    'desafios': ('screens.desafios', 'DesafiosScreen', 'desafios.kv', 'inicial'),
    'desafio_questao': ('screens.desafio_questao', 'DesafioQuestaoScreen', 'desafio_questao.kv', 'desafios'),
    # Jogos (v1.4)
    'banco': ('screens.banco', 'BancoScreen', 'banco.kv', 'inicial'),
    'corrida': ('screens.corrida', 'CorridaScreen', 'corrida.kv', 'inicial'),
    'duelo': ('screens.duelo', 'DueloScreen', 'duelo.kv', 'inicial'),
}

# Telas montadas em segundo plano logo depois da abertura, uma por vez, para
# que a primeira visita aos módulos seja imediata.
PREPARAR_DEPOIS = ('modulo1', 'modulo2', 'modulo3', 'desafios', 'juros')

_KV_CARREGADOS = set()


def carregar_kv(arquivo):
    """Carrega um arquivo .kv uma única vez (carregar duas vezes duplicaria as regras)."""
    if arquivo and arquivo not in _KV_CARREGADOS:
        Builder.load_file(os.path.join(PASTA_KV, arquivo))
        _KV_CARREGADOS.add(arquivo)


class GerenciadorTelas(MDScreenManager):
    """Gerenciador de telas que cria cada tela na primeira vez que ela é pedida.

    As telas continuam sendo abertas atribuindo o nome a ``manager.current``.
    A transição é curta (0,22 s), para que a navegação pareça imediata."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.transition = SlideTransition(duration=T.DURACAO_TRANSICAO)

    def on_current(self, *args):
        # O Kivy chama on_current(instância, valor) sempre que 'current' muda;
        # a tela é criada antes que o ScreenManager a procure.
        nome = args[-1] if args else self.current
        if nome and not self.has_screen(nome):
            self.criar_tela(nome)
        super().on_current(*args)

    def criar_tela(self, nome):
        modulo, classe, arquivo_kv, _ = TELAS[nome]
        carregar_kv(arquivo_kv)
        tela = getattr(importlib.import_module(modulo), classe)(name=nome)
        self.add_widget(tela)
        return tela

    def preparar(self, nome):
        """Cria a tela sem mostrá-la (usado em segundo plano)."""
        if not self.has_screen(nome):
            self.criar_tela(nome)


# A base do aplicativo: menu lateral e gerenciador de telas
ROOT_KV = '''
#:import T tema

MDNavigationLayout:
    GerenciadorTelas:
        id: screen_manager

        InicialScreen:
            name: 'inicial'

    MDNavigationDrawer:
        id: nav_drawer
        radius: (0, 16, 16, 0)

        MDNavigationDrawerMenu:
            MDNavigationDrawerHeader:
                title: "AlgoFin"
                title_color: T.PRIMARIA
                text: "Educação Financeira e Computação"
                spacing: "8dp"
                padding: "12dp", 0, 0, "36dp"

            MDNavigationDrawerItem:
                icon: "home"
                text: "Início"
                on_release: screen_manager.current = 'inicial'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "puzzle-outline"
                text: "Módulo I: Poupança e PC"
                on_release: screen_manager.current = 'modulo1'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "chart-line"
                text: "Módulo II: Juros e Descontos"
                on_release: screen_manager.current = 'modulo2'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "bank-outline"
                text: "Módulo III: Juros e Amortização"
                on_release: screen_manager.current = 'modulo3'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "trophy-outline"
                text: "Módulo IV: Olimpíadas"
                on_release: screen_manager.current = 'desafios'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "piggy-bank-outline"
                text: "Banco AlgoFin"
                on_release: screen_manager.current = 'banco'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "flag-checkered"
                text: "Corrida dos Juros"
                on_release: screen_manager.current = 'corrida'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "account-multiple-outline"
                text: "Duelo"
                on_release: screen_manager.current = 'duelo'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "file-document-outline"
                text: "Materiais de apoio"
                on_release: screen_manager.current = 'materias'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "account-circle"
                text: "Perfil"
                on_release: screen_manager.current = 'perfil'; nav_drawer.set_state("close")
            MDNavigationDrawerItem:
                icon: "information"
                text: "Sobre"
                on_release: screen_manager.current = 'sobre'; nav_drawer.set_state("close")
'''


if platform == 'android':
    Window.create_window()

# Perfil e progresso: valores padrão (Código 2 da dissertação)
PADRAO = {"nome": "Estudante", "escola": "", "turma": "",
          "moedas": 0, "nivel_modulo1": 1, "nivel_modulo2": 1,
          "nivel_modulo3": 1}
CAMPOS = ("escola", "turma", "moedas",
          "nivel_modulo1", "nivel_modulo2", "nivel_modulo3")


class AlgoFinApp(MDApp):

    user_name = StringProperty(PADRAO["nome"])
    escola = StringProperty(PADRAO["escola"])
    turma = StringProperty(PADRAO["turma"])
    nivel_modulo1 = NumericProperty(1)
    nivel_modulo2 = NumericProperty(1)
    nivel_modulo3 = NumericProperty(1)
    moedas = NumericProperty(0)
    aviso_dados = StringProperty("")
    # Módulo IV (o progresso fica em arquivo próprio: olimpiadas.json)
    progresso_olimpiadas = NumericProperty(0)
    texto_olimpiadas = StringProperty("")
    # Jogos (v1.4; o registro fica em arquivo próprio: jogos.json)
    texto_banco = StringProperty("No cofre: 0,00 moedas")
    jogos = None

    def build(self):
        self.title = "AlgoFin"
        self.icon = "icone.png"
        self.theme_cls.primary_palette = T.PALETA_KIVYMD
        self.theme_cls.primary_hue = T.TOM_KIVYMD
        self.theme_cls.accent_palette = T.PALETA_DESTAQUE_KIVYMD
        self.theme_cls.accent_hue = T.TOM_DESTAQUE_KIVYMD
        self.load_data()
        self.atualizar_resumo_olimpiadas()
        self.atualizar_banco()

        # Componentes comuns e tela inicial; as demais telas são carregadas sob demanda
        carregar_kv("componentes.kv")
        carregar_kv(TELAS['inicial'][2])
        return Builder.load_string(ROOT_KV)

    def on_start(self):
        Window.bind(on_keyboard=self.tecla)
        # Aviso de leitura (arquivo corrompido) só depois que a tela existe
        if self.aviso_dados:
            Clock.schedule_once(lambda dt: self.avisar(self.aviso_dados), 1)
        self._fila_preparo = list(PREPARAR_DEPOIS)
        Clock.schedule_once(self._preparar_proxima, 2.0)

    def _preparar_proxima(self, *args):
        if not self._fila_preparo:
            return
        gerenciador = self.root.ids.screen_manager
        transicao = getattr(gerenciador, "transition", None)
        if getattr(transicao, "is_active", False):
            # Durante uma troca de tela, adia o preparo para não engasgar a animação
            Clock.schedule_once(self._preparar_proxima, 0.5)
            return
        gerenciador.preparar(self._fila_preparo.pop(0))
        Clock.schedule_once(self._preparar_proxima, 0.6)

    # ------------------------------------------------------------------
    # Botão "voltar" do Android (e Esc no computador)
    # ------------------------------------------------------------------
    def tecla(self, janela, codigo, *args):
        if codigo != 27:
            return False
        menu = self.root.ids.nav_drawer
        if menu.state == "open":
            menu.set_state("close")
            return True
        gerenciador = self.root.ids.screen_manager
        atual = gerenciador.current
        if atual == 'inicial':
            return False          # na tela inicial, o botão fecha o aplicativo
        voltar = getattr(gerenciador.current_screen, "voltar", None)
        if callable(voltar):
            voltar()
        else:
            gerenciador.current = TELAS.get(atual, (None, None, None, 'inicial'))[3] or 'inicial'
        return True

    def ir_para(self, nome):
        self.root.ids.screen_manager.current = nome

    def atualizar_banco(self):
        """Lê o registro dos jogos e marca o dia de uso (juros do cofre)."""
        from screens.jogos_comum import registro_jogos
        registro_jogos(self)

    def atualizar_resumo_olimpiadas(self):
        caminho = os.path.join(self.user_data_dir, NOME_ARQUIVO_PROGRESSO)
        resolvidas, total = resumo_progresso(caminho)
        self.progresso_olimpiadas = resolvidas / total if total else 0
        self.texto_olimpiadas = texto_resumo(resolvidas, total)

    # ------------------------------------------------------------------
    # Persistência (Código 2 da dissertação)
    # ------------------------------------------------------------------
    def pegar_caminho_json(self):
        # Diretório de dados do app: gravável no Android e no Windows
        return os.path.join(self.user_data_dir, "user_data.json")

    def load_data(self):
        dados = dict(PADRAO)              # valores padrão sempre definidos
        self.aviso_dados = ""
        caminho = self.pegar_caminho_json()
        if os.path.exists(caminho):
            try:
                with open(caminho, "r", encoding="utf-8") as f:
                    lidos = json.load(f)
                if not isinstance(lidos, dict):
                    raise ValueError("formato inválido")
                for chave, padrao in PADRAO.items():
                    valor = lidos.get(chave, padrao)
                    # aceita só o tipo esperado (texto ou número inteiro)
                    if isinstance(padrao, str) and isinstance(valor, str):
                        dados[chave] = valor
                    elif (isinstance(padrao, int) and isinstance(valor, (int, float))
                          and not isinstance(valor, bool)):
                        dados[chave] = int(valor)
            except (OSError, ValueError):   # inclui JSON inválido
                self.aviso_dados = ("Não foi possível ler seu progresso; "
                                    "começamos de novo.")
        self.user_name = dados["nome"]
        for chave in CAMPOS:
            setattr(self, chave, dados[chave])

    def save_data(self):
        dados = {"nome": self.user_name}
        dados.update({chave: getattr(self, chave) for chave in CAMPOS})
        caminho = self.pegar_caminho_json()
        temporario = None
        try:
            pasta = os.path.dirname(caminho)
            os.makedirs(pasta, exist_ok=True)
            fd, temporario = tempfile.mkstemp(dir=pasta, suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False, indent=2)
            os.replace(temporario, caminho)   # gravação atômica
            return True
        except OSError:
            if temporario and os.path.exists(temporario):
                try:
                    os.remove(temporario)
                except OSError:
                    pass
            self.aviso_dados = ("Seu progresso não pôde ser salvo "
                                "neste aparelho.")
            self.avisar(self.aviso_dados)
            return False

    def avisar(self, texto):
        """Mensagem curta na parte de baixo da tela."""
        try:
            Snackbar(text=texto).open()
        except Exception:
            print(texto)

    def confirmar_recomecar(self, modulo):
        """Pede confirmação antes de apagar o progresso de um módulo."""
        def recomecar(*_):
            dialogo.dismiss()
            setattr(self, f"nivel_modulo{modulo}", 1)
            self.save_data()

        dialogo = MDDialog(
            title=f"Recomeçar o Módulo {'I' * modulo if modulo < 4 else modulo}?",
            text="As fases deste módulo voltarão a ficar bloqueadas. "
                 "As moedas e os outros módulos não mudam.",
            buttons=[
                MDFlatButton(text="CANCELAR", on_release=lambda *_: dialogo.dismiss()),
                MDFlatButton(text="RECOMEÇAR", on_release=recomecar),
            ],
        )
        dialogo.open()


if __name__ == '__main__':
    AlgoFinApp().run()
