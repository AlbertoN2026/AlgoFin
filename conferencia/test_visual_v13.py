"""Visual da v1.3: paleta nova, ausência de logotipo e telas sem animações pesadas.

Confere, sem abrir janela, que:
  - nenhum arquivo do aplicativo usa o logotipo antigo (logo.png), e que o ícone
    e a tela de abertura neutros existem e estão no buildozer.spec;
  - a paleta (tema.py) não contém mais as cores do logotipo e usa paletas válidas
    do KivyMD;
  - nenhuma tela anima a sombra (elevation) em laço, o que forçava o redesenho
    contínuo da tela no celular;
  - todo arquivo .kv que usa constantes do tema importa o módulo.
"""
import glob
import importlib.util
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RAIZ, "AlgoFin")

PALETAS_KIVYMD = {"Red", "Pink", "Purple", "DeepPurple", "Indigo", "Blue", "LightBlue", "Cyan",
                  "Teal", "Green", "LightGreen", "Lime", "Yellow", "Amber", "Orange",
                  "DeepOrange", "Brown", "Gray", "BlueGray"}


def ler(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


def tema():
    spec = importlib.util.spec_from_file_location("tema_teste", os.path.join(APP, "tema.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestVisualV13(unittest.TestCase):

    def fontes(self):
        return (glob.glob(os.path.join(APP, "*.py")) + glob.glob(os.path.join(APP, "screens", "*.py"))
                + glob.glob(os.path.join(APP, "kv", "*.kv")) + [os.path.join(APP, "buildozer.spec")])

    def test_sem_logotipo(self):
        # Nenhum arquivo usa o logotipo; se o arquivo antigo ficar no repositório,
        # o buildozer.spec o exclui do APK.
        for f in self.fontes():
            texto = ler(f)
            if f.endswith("buildozer.spec"):
                texto = texto.replace("source.exclude_patterns = logo.png", "")
            self.assertNotIn("logo.png", texto, f)
        self.assertIn("source.exclude_patterns = logo.png", ler(os.path.join(APP, "buildozer.spec")))

    def test_icone_e_abertura(self):
        spec = ler(os.path.join(APP, "buildozer.spec"))
        for nome in ("icone.png", "presplash.png"):
            self.assertTrue(os.path.exists(os.path.join(APP, nome)), nome)
            self.assertIn(nome, spec)
        self.assertIn('self.icon = "icone.png"', ler(os.path.join(APP, "main.py")))

    def test_paleta_nova(self):
        t = tema()
        antigas = {(0.106, 0.165, 0.357, 1), (0.122, 0.592, 0.722, 1), (0.851, 0.659, 0.290, 1)}
        cores = {k: v for k, v in vars(t).items() if k.isupper() and isinstance(v, tuple)}
        self.assertTrue(cores)
        for nome, cor in cores.items():
            self.assertNotIn(cor, antigas, nome)
            self.assertEqual(len(cor), 4, nome)
            self.assertTrue(all(0 <= c <= 1 for c in cor), nome)
        self.assertIn(t.PALETA_KIVYMD, PALETAS_KIVYMD)
        self.assertIn(t.PALETA_DESTAQUE_KIVYMD, PALETAS_KIVYMD)
        # as quatro cores de módulo são diferentes entre si
        self.assertEqual(len({t.MODULO_1, t.MODULO_2, t.MODULO_3, t.MODULO_4}), 4)
        # nomes antigos não são mais usados em nenhum arquivo
        for f in self.fontes():
            self.assertIsNone(re.search(r"\bT\.(MARINHO|TURQUESA|DOURADO|HEX_MARINHO)", ler(f)), f)

    def test_constantes_existem(self):
        t = tema()
        for f in self.fontes():
            for nome in set(re.findall(r"\bT\.([A-Z][A-Z0-9_]*)", ler(f))):
                self.assertTrue(hasattr(t, nome), f"{os.path.basename(f)}: T.{nome}")

    def test_sem_sombra_animada(self):
        for f in glob.glob(os.path.join(APP, "screens", "*.py")):
            texto = ler(f)
            self.assertIsNone(re.search(r"Animation\([^)]*elevation", texto), f)
            self.assertNotIn("anim_flutuar", texto, f)

    def test_kv_importa_tema(self):
        for f in glob.glob(os.path.join(APP, "kv", "*.kv")):
            texto = ler(f)
            if re.search(r"\bT\.[A-Z]", texto):
                self.assertIn("#:import T tema", texto, f)

    def test_py_importa_tema(self):
        for f in glob.glob(os.path.join(APP, "screens", "*.py")) + [os.path.join(APP, "main.py")]:
            texto = ler(f)
            codigo = re.sub(r"'''.*?'''", "", texto, flags=re.S)  # ignora o kv embutido
            if re.search(r"\bT\.[A-Z]", codigo):
                self.assertRegex(texto, r"(?m)^import tema as T", f)


if __name__ == "__main__":
    unittest.main()
