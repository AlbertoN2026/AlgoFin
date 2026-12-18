"""Estado compartilhado pelos jogos (v1.4).

O registro dos jogos (cofre, dívida, corridas premiadas e número de duelos)
fica num arquivo próprio, jogos.json, separado do perfil (user_data.json) e do
progresso do Módulo IV (olimpiadas.json). É lido uma única vez e mantido no
objeto do aplicativo.
"""
import datetime
import os

from kivy.clock import Clock
from kivymd.app import MDApp

from jogos import NOME_ARQUIVO_JOGOS, carregar_jogos, salvar_jogos, texto_cofre


def hoje():
    return datetime.date.today().isoformat()


def _caminho(app):
    return os.path.join(app.user_data_dir, NOME_ARQUIVO_JOGOS)


def registro_jogos(app=None):
    """Registro dos jogos; na primeira chamada lê o arquivo e marca o dia de
    uso (os juros do cofre e da dívida são aplicados uma vez por dia de uso)."""
    app = app or MDApp.get_running_app()
    registro = getattr(app, "jogos", None)
    if registro is None:
        registro, aviso = carregar_jogos(_caminho(app))
        app.jogos = registro
        if aviso:
            # na abertura do app a tela ainda não existe: avisa logo depois
            Clock.schedule_once(lambda dt: app.avisar(aviso), 1.5)
        dia_anterior = registro.cofrinho.ultimo_dia
        registro.cofrinho.novo_dia(hoje())
        if registro.cofrinho.ultimo_dia != dia_anterior:
            gravar_jogos(app)
    app.texto_banco = texto_cofre(registro.cofrinho)
    return registro


def gravar_jogos(app=None):
    app = app or MDApp.get_running_app()
    registro = app.jogos
    if not salvar_jogos(_caminho(app), registro):
        app.avisar("Os dados dos jogos não puderam ser salvos neste aparelho.")
    app.texto_banco = texto_cofre(registro.cofrinho)
