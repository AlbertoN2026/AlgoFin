"""Peças de interface reutilizadas pelas telas criadas em Python.

Seguem o mesmo padrão já usado (e conferido no aparelho) nas telas da v1.2:
cartões verticais cuja altura acompanha o conteúdo e rótulos cuja altura
acompanha a textura do texto.
"""
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDIcon, MDLabel

import tema as T


def rotulo(texto, estilo="Body2", cor=None, negrito=False, alinhamento="left",
           marcacao=True):
    """MDLabel que quebra linhas e cresce conforme o texto."""
    lbl = MDLabel(text=texto, font_style=estilo, bold=negrito, halign=alinhamento,
                  markup=marcacao, size_hint_y=None)
    if cor is not None:
        lbl.theme_text_color = "Custom"
        lbl.text_color = cor
    lbl.bind(texture_size=lambda inst, tam: setattr(inst, "height", tam[1]))
    return lbl


def cartao(fundo=T.CARTAO, borda=None, raio=T.RAIO_PEQUENO, elevacao=1,
           padding="14dp", spacing="6dp", ao_tocar=None):
    """MDCard vertical cuja altura acompanha o conteúdo."""
    c = MDCard(orientation="vertical", padding=padding, spacing=spacing,
               size_hint_y=None, radius=[raio], elevation=elevacao,
               md_bg_color=fundo)
    if borda is not None:
        c.line_color = borda
    c.bind(minimum_height=c.setter("height"))
    if ao_tocar is not None:
        c.ripple_behavior = True
        c.bind(on_release=lambda *_: ao_tocar())
    return c


def barra_progresso(fracao, cor=T.PRIMARIA, fundo=T.BORDA, altura="8dp"):
    """Barra horizontal simples: parte preenchida + parte vazia."""
    fracao = max(0.0, min(1.0, float(fracao)))
    caixa = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=altura,
                        md_bg_color=fundo, radius=[dp(4)])
    caixa.add_widget(MDBoxLayout(size_hint_x=fracao, md_bg_color=cor,
                                 radius=[dp(4)]))
    caixa.add_widget(Widget(size_hint_x=1.0 - fracao))
    return caixa


def linha_icone_titulo(icone, titulo, cor, lado_direito=""):
    """Linha com ícone colorido, título em negrito e um texto curto à direita."""
    linha = MDBoxLayout(orientation="horizontal", spacing="12dp",
                        size_hint_y=None, height="40dp")
    linha.add_widget(MDIcon(icon=icone, theme_text_color="Custom", text_color=cor,
                            font_size="30sp", size_hint=(None, None),
                            size=("40dp", "40dp"), halign="center", valign="middle"))
    linha.add_widget(MDLabel(text=f"[b]{titulo}[/b]", markup=True,
                             font_style="Subtitle1", valign="middle"))
    if lado_direito:
        linha.add_widget(MDLabel(text=lado_direito, markup=True, font_style="Caption",
                                 halign="right", valign="middle",
                                 theme_text_color="Custom", text_color=cor,
                                 size_hint_x=None, width="72dp"))
    return linha
