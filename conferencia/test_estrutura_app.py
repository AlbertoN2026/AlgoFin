"""Conferência estática da estrutura do aplicativo (sem precisar do Kivy).

Verifica, em todos os arquivos .py e .kv do AlgoFin:
  1. sintaxe Python e nomes não definidos (uma versão simples do pyflakes);
  2. regras .kv: indentação, cabeçalhos, valores que são expressões Python
     válidas, diretivas #:import que apontam para módulos e nomes existentes;
  3. registro das telas (main.TELAS): módulo, classe e arquivo .kv existem,
     e cada .kv define a regra da classe correspondente;
  4. navegação: todo destino de "current = '...'" e de abrir_fase('...') é uma
     tela registrada;
  5. coerência entre .kv e Python: métodos chamados em root.metodo(...), ids
     usados em self.ids.x, propriedades de app usadas nos .kv e classes de
     widgets usadas nos .kv.

Executar na raiz do repositório:
    python -m unittest discover -s conferencia -p "test_*.py" -v
"""
import ast
import builtins
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RAIZ, "AlgoFin")
PASTA_KV = os.path.join(APP, "kv")
PASTA_TELAS = os.path.join(APP, "screens")

# Widgets do Kivy e do KivyMD 1.1.1 usados nos .kv
WIDGETS_CONHECIDOS = {
    "Widget", "ScrollView", "MDBoxLayout", "MDCard", "MDLabel", "MDIcon",
    "MDTopAppBar", "MDSlider", "MDSeparator", "MDRaisedButton", "MDFlatButton",
    "MDTextField", "MDFillRoundFlatButton", "MDGridLayout", "MDScreen",
    "MDScreenManager", "MDTextButton", "MDRectangleFlatButton", "MDIconButton",
    "MDNavigationLayout", "MDNavigationDrawer", "MDNavigationDrawerMenu",
    "MDNavigationDrawerHeader", "MDNavigationDrawerItem",
    "FloatLayout",          # Kivy; pista da Corrida dos Juros (v1.4)
}
# Propriedades e métodos de MDApp usados nos .kv
APP_BASE = {"theme_cls", "root", "user_data_dir", "title", "icon"}


def ler(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()


def arquivos(pasta, ext):
    return sorted(os.path.join(pasta, n) for n in os.listdir(pasta) if n.endswith(ext))


def todos_py():
    lista = [os.path.join(APP, n) for n in os.listdir(APP) if n.endswith(".py")]
    return sorted(lista + arquivos(PASTA_TELAS, ".py"))


# ---------------------------------------------------------------------------
# 1. Nomes não definidos (análise de escopo simplificada, mas suficiente aqui)
# ---------------------------------------------------------------------------
class _Coletor(ast.NodeVisitor):
    """Coleta nomes definidos num escopo (sem descer em funções e classes internas)."""

    def __init__(self):
        self.definidos = set()

    def visit_FunctionDef(self, no):
        self.definidos.add(no.name)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, no):
        self.definidos.add(no.name)

    def visit_Lambda(self, no):
        pass

    def visit_ListComp(self, no):
        pass

    visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_ListComp

    def visit_Name(self, no):
        if isinstance(no.ctx, (ast.Store, ast.Del)):
            self.definidos.add(no.id)

    def visit_Import(self, no):
        for a in no.names:
            self.definidos.add((a.asname or a.name).split(".")[0])

    def visit_ImportFrom(self, no):
        for a in no.names:
            self.definidos.add(a.asname or a.name)

    def visit_ExceptHandler(self, no):
        if no.name:
            self.definidos.add(no.name)
        self.generic_visit(no)

    def visit_Global(self, no):
        self.definidos.update(no.names)


def _definidos(nos):
    c = _Coletor()
    for n in nos:
        c.visit(n)
    return c.definidos


def _argumentos(args):
    nomes = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
    if args.vararg:
        nomes.append(args.vararg.arg)
    if args.kwarg:
        nomes.append(args.kwarg.arg)
    return set(nomes)


def nomes_indefinidos(fonte, arquivo):
    arvore = ast.parse(fonte, arquivo)
    problemas = []
    base = set(dir(builtins)) | {"__file__", "__name__"}

    def checar(no, escopos):
        if isinstance(no, ast.Name) and isinstance(no.ctx, ast.Load):
            if not any(no.id in e for e in escopos) and no.id not in base:
                problemas.append(f"{os.path.basename(arquivo)}:{no.lineno}: '{no.id}'")
            return
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            for d in no.args.defaults + [d for d in no.args.kw_defaults if d]:
                checar(d, escopos)
            if not isinstance(no, ast.Lambda):
                for dec in no.decorator_list:
                    checar(dec, escopos)
            corpo = no.body if isinstance(no.body, list) else [no.body]
            local = _definidos(corpo) | _argumentos(no.args)
            # escopo de classe não é visível dentro dos métodos
            fora = [e for e in escopos if not getattr(e, "classe", False)]
            for filho in corpo:
                checar(filho, fora + [local])
            return
        if isinstance(no, ast.ClassDef):
            for b in no.bases + no.decorator_list:
                checar(b, escopos)
            local = _EscopoClasse(_definidos(no.body))
            for filho in no.body:
                checar(filho, escopos + [local])
            return
        if isinstance(no, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            alvos = set()
            for g in no.generators:
                checar(g.iter, escopos + [alvos])
                alvos |= _definidos([g.target])
                for cond in g.ifs:
                    checar(cond, escopos + [alvos])
            elementos = [no.key, no.value] if isinstance(no, ast.DictComp) else [no.elt]
            for e in elementos:
                checar(e, escopos + [alvos])
            return
        for filho in ast.iter_child_nodes(no):
            checar(filho, escopos)

    modulo = _definidos(arvore.body)
    for no in arvore.body:
        checar(no, [modulo])
    return problemas


class _EscopoClasse(set):
    classe = True


# ---------------------------------------------------------------------------
# 2. Leitura simplificada dos .kv
# ---------------------------------------------------------------------------
RE_CABECALHO = re.compile(r"^<([A-Za-z_][A-Za-z0-9_]*)(@[A-Za-z_][A-Za-z0-9_+]*)?>:\s*$")
RE_WIDGET = re.compile(r"^([A-Z][A-Za-z0-9_]*):\s*$")
RE_PROP = re.compile(r"^([a-z_][A-Za-z0-9_]*):\s?(.*)$")


def analisar_kv(caminho):
    """Devolve (problemas, regras, widgets_usados, ids, importacoes, propriedades)."""
    problemas, regras, widgets, ids, imports, props = [], {}, set(), set(), {}, []
    nome = os.path.basename(caminho)
    linhas = ler(caminho).splitlines()
    regra_atual = None
    for n, bruta in enumerate(linhas, start=1):
        if not bruta.strip():
            continue
        if bruta.startswith("#:"):
            partes = bruta[2:].split()
            if partes[0] == "import" and len(partes) == 3:
                imports[partes[1]] = partes[2]
            elif partes[0] not in ("set", "include", "kivy"):
                problemas.append(f"{nome}:{n}: diretiva desconhecida")
            continue
        if bruta.lstrip().startswith("#"):
            continue
        if "\t" in bruta:
            problemas.append(f"{nome}:{n}: tabulação na indentação")
            continue
        recuo = len(bruta) - len(bruta.lstrip(" "))
        texto = bruta.strip()
        if recuo % 4:
            problemas.append(f"{nome}:{n}: indentação que não é múltipla de 4")
        if recuo == 0:
            m = RE_CABECALHO.match(texto) or RE_WIDGET.match(texto)
            if not m:
                problemas.append(f"{nome}:{n}: cabeçalho de regra inválido: {texto}")
                continue
            regra_atual = m.group(1)
            regras[regra_atual] = (m.groups()[1] if len(m.groups()) > 1 else None)
            if RE_WIDGET.match(texto):
                widgets.add(regra_atual)
            continue
        if RE_WIDGET.match(texto):
            widgets.add(RE_WIDGET.match(texto).group(1))
            continue
        m = RE_PROP.match(texto)
        if not m:
            problemas.append(f"{nome}:{n}: linha não reconhecida: {texto}")
            continue
        chave, valor = m.group(1), m.group(2).strip()
        if not valor:
            problemas.append(f"{nome}:{n}: propriedade sem valor: {chave}")
            continue
        if chave == "id":
            ids.add(valor)
            continue
        valor_sem_comentario = _sem_comentario(valor)
        modo = "exec" if chave.startswith("on_") else "eval"
        try:
            compile(valor_sem_comentario, f"{nome}:{n}", modo)
        except SyntaxError as e:
            problemas.append(f"{nome}:{n}: expressão inválida em '{chave}': {e.msg}")
            continue
        props.append((n, regra_atual, chave, valor_sem_comentario))
    return problemas, regras, widgets, ids, imports, props


def _sem_comentario(valor):
    """Remove um comentário '# ...' no fim da linha, fora de strings."""
    dentro, aspas = False, ""
    for i, c in enumerate(valor):
        if c in "\"'":
            if not dentro:
                dentro, aspas = True, c
            elif c == aspas:
                dentro = False
        elif c == "#" and not dentro:
            return valor[:i].rstrip()
    return valor


def importar_main_telas():
    """Lê o dicionário TELAS de main.py sem importar o Kivy."""
    arvore = ast.parse(ler(os.path.join(APP, "main.py")))
    for no in arvore.body:
        if isinstance(no, ast.Assign) and getattr(no.targets[0], "id", "") == "TELAS":
            return ast.literal_eval(no.value)
    raise AssertionError("TELAS não encontrado em main.py")


def classes_e_membros(caminho):
    """{classe: (métodos e atributos de classe, bases)} de um módulo."""
    arvore = ast.parse(ler(caminho))
    resultado = {}
    for no in arvore.body:
        if isinstance(no, ast.ClassDef):
            membros = set()
            for item in no.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    membros.add(item.name)
                elif isinstance(item, ast.Assign):
                    for alvo in item.targets:
                        if isinstance(alvo, ast.Name):
                            membros.add(alvo.id)
            resultado[no.name] = membros
    return resultado


class TestEstruturaApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.telas = importar_main_telas()
        cls.kv = {os.path.basename(c): analisar_kv(c) for c in arquivos(PASTA_KV, ".kv")}

    # 1 -------------------------------------------------------------------
    def test_python_sem_nomes_indefinidos(self):
        problemas = []
        for caminho in todos_py() + [os.path.join(RAIZ, "conferencia", n)
                                     for n in os.listdir(os.path.join(RAIZ, "conferencia"))
                                     if n.endswith(".py")]:
            problemas += nomes_indefinidos(ler(caminho), caminho)
        self.assertEqual(problemas, [], "\n".join(problemas))

    # 2 -------------------------------------------------------------------
    def test_kv_bem_formados(self):
        problemas = []
        for nome, (probs, *_rest) in self.kv.items():
            problemas += probs
        self.assertEqual(problemas, [], "\n".join(problemas))

    def test_kv_importacoes_existem(self):
        import importlib
        import sys
        sys.path.insert(0, APP)
        try:
            for nome, (_, _, _, _, imports, _) in self.kv.items():
                for apelido, alvo in imports.items():
                    with self.subTest(kv=nome, importacao=alvo):
                        if alvo.startswith(("kivy", "kivymd")):
                            continue
                        partes = alvo.split(".")
                        try:
                            obj = importlib.import_module(alvo)
                        except ImportError:
                            obj = getattr(importlib.import_module(".".join(partes[:-1])),
                                          partes[-1])
                        self.assertIsNotNone(obj)
        finally:
            sys.path.remove(APP)

    def test_nomes_de_tema_usados_nos_kv_existem(self):
        import importlib
        import sys
        sys.path.insert(0, APP)
        try:
            tema = importlib.import_module("tema")
        finally:
            sys.path.remove(APP)
        faltando = []
        for nome, (_, _, _, _, imports, props) in self.kv.items():
            apelidos = [a for a, alvo in imports.items() if alvo == "tema"]
            for n, _, _, valor in props:
                for a in apelidos:
                    for attr in re.findall(rf"\b{a}\.([A-Z_0-9]+)", valor):
                        if not hasattr(tema, attr):
                            faltando.append(f"{nome}:{n}: {a}.{attr}")
                if "T." in valor and not apelidos:
                    faltando.append(f"{nome}:{n}: usa T. sem '#:import T tema'")
        self.assertEqual(faltando, [], "\n".join(faltando))

    # 3 -------------------------------------------------------------------
    def test_registro_de_telas(self):
        for nome, (modulo, classe, arquivo_kv, anterior) in self.telas.items():
            with self.subTest(tela=nome):
                caminho = os.path.join(APP, *modulo.split(".")) + ".py"
                self.assertTrue(os.path.exists(caminho), caminho)
                self.assertIn(classe, classes_e_membros(caminho))
                fonte = ler(caminho)
                if arquivo_kv:
                    self.assertIn(arquivo_kv, self.kv, f"kv/{arquivo_kv} ausente")
                    self.assertIn(classe, self.kv[arquivo_kv][1],
                                  f"kv/{arquivo_kv} não define <{classe}>")
                else:
                    self.assertIn(f"<{classe}>:", fonte, "regra kv embutida ausente")
                if anterior is not None:
                    self.assertIn(anterior, self.telas)

    def test_cada_kv_de_tela_e_usado_uma_vez(self):
        usados = [t[2] for t in self.telas.values() if t[2]]
        self.assertEqual(len(usados), len(set(usados)), "kv registrado em duas telas")
        sobrando = set(self.kv) - set(usados) - {"componentes.kv"}
        self.assertEqual(sobrando, set(), f"kv sem tela: {sobrando}")

    # 4 -------------------------------------------------------------------
    def test_destinos_de_navegacao_existem(self):
        padroes = [
            re.compile(r"current\s*=\s*['\"]([a-z0-9_]+)['\"]"),
            re.compile(r"['\"]current['\"]\s*,\s*['\"]([a-z0-9_]+)['\"]"),
            re.compile(r"abrir_fase\(\s*['\"]([a-z0-9_]+)['\"]"),
        ]
        abas_internas = {"aba_teoria", "aba_pratica", "aba_financiamento"}
        destinos = set()
        fontes = [ler(c) for c in todos_py()] + [ler(c) for c in arquivos(PASTA_KV, ".kv")]
        for fonte in fontes:
            for p in padroes:
                destinos.update(p.findall(fonte))
        desconhecidos = destinos - set(self.telas) - abas_internas
        self.assertEqual(desconhecidos, set())

    # 5 -------------------------------------------------------------------
    def test_kv_chama_metodos_que_existem(self):
        problemas = []
        for nome, (modulo, classe, arquivo_kv, _) in self.telas.items():
            if not arquivo_kv:
                continue
            caminho = os.path.join(APP, *modulo.split(".")) + ".py"
            membros = classes_e_membros(caminho)[classe]
            dinamicas = {r for r, base in self.kv[arquivo_kv][1].items() if base}
            for n, regra, chave, valor in self.kv[arquivo_kv][5]:
                if regra != classe:
                    continue
                for usado in re.findall(r"\broot\.([a-z_][a-z0-9_]*)", valor):
                    if usado in ("manager", "ids", "name", "width", "height"):
                        continue
                    if usado not in membros and not dinamicas:
                        problemas.append(f"{arquivo_kv}:{n}: root.{usado} não existe em {classe}")
        self.assertEqual(problemas, [], "\n".join(problemas))

    def test_ids_usados_no_python_existem_no_kv(self):
        problemas = []
        for nome, (modulo, classe, arquivo_kv, _) in self.telas.items():
            caminho = os.path.join(APP, *modulo.split(".")) + ".py"
            fonte = ler(caminho)
            usados = set(re.findall(r"self\.ids\.([a-z_][a-z0-9_]*)", fonte))
            if arquivo_kv:
                definidos = self.kv[arquivo_kv][3]
            else:
                definidos = set(re.findall(r"id:\s*([a-z_][a-z0-9_]*)", fonte))
            for i in sorted(usados - definidos):
                problemas.append(f"{os.path.basename(caminho)}: self.ids.{i} sem 'id: {i}'")
        self.assertEqual(problemas, [], "\n".join(problemas))

    def test_propriedades_de_app_usadas_nos_kv_existem(self):
        membros = classes_e_membros(os.path.join(APP, "main.py"))["AlgoFinApp"] | APP_BASE
        problemas = []
        fontes = [(c, ler(c)) for c in arquivos(PASTA_KV, ".kv")]
        fontes.append(("main.py", ler(os.path.join(APP, "main.py"))))
        for caminho, fonte in fontes:
            for usado in set(re.findall(r"\bapp\.([a-z_][a-z0-9_]*)", fonte)):
                if usado not in membros:
                    problemas.append(f"{os.path.basename(caminho)}: app.{usado}")
        self.assertEqual(problemas, [], "\n".join(problemas))

    def test_widgets_usados_nos_kv_sao_conhecidos(self):
        dinamicas = set()
        for nome, (_, regras, _, _, _, _) in self.kv.items():
            dinamicas |= {r for r, base in regras.items() if base}
        telas = {t[1] for t in self.telas.values()} | {"GerenciadorTelas"}
        permitidos = WIDGETS_CONHECIDOS | dinamicas | telas
        problemas = []
        for nome, (_, _, widgets, _, _, _) in self.kv.items():
            for w in sorted(widgets - permitidos):
                problemas.append(f"{nome}: {w}")
        self.assertEqual(problemas, [], "\n".join(problemas))

    def test_classes_dinamicas_definidas_uma_vez_em_componentes(self):
        definicoes = {}
        for nome, (_, regras, _, _, _, _) in self.kv.items():
            for r, base in regras.items():
                if base:
                    definicoes.setdefault(r, []).append(nome)
        for r, onde in definicoes.items():
            with self.subTest(classe=r):
                self.assertEqual(onde, ["componentes.kv"])


if __name__ == "__main__":
    unittest.main()
