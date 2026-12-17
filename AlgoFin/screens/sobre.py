import webbrowser

from kivymd.uix.screen import MDScreen

from links import GUIA_ESTUDANTE


class SobreScreen(MDScreen):
    def abrir_guia(self):
        # Guia do Estudante (Apêndice A da dissertação), aberto no navegador
        webbrowser.open(GUIA_ESTUDANTE)

    def voltar(self):
        self.manager.current = 'inicial'
