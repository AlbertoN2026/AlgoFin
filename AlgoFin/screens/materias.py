"""Materiais de apoio: guias em PDF do AlgoFin (abertos no navegador)."""
import webbrowser

from kivymd.uix.screen import MDScreen

import tema as T
from links import MATERIAIS
from screens.componentes import cartao, linha_icone_titulo, rotulo


class MateriasScreen(MDScreen):

    def on_kv_post(self, base_widget):
        lista = self.ids.lista_materiais
        for icone, titulo, descricao, endereco in MATERIAIS:
            c = cartao(ao_tocar=lambda e=endereco: self.abrir(e))
            c.add_widget(linha_icone_titulo(icone, titulo, T.PRIMARIA, "PDF"))
            c.add_widget(rotulo(descricao, estilo="Caption", cor=T.TEXTO_SUAVE))
            lista.add_widget(c)

    def abrir(self, endereco):
        webbrowser.open(endereco)

    def voltar(self):
        self.manager.current = 'inicial'
