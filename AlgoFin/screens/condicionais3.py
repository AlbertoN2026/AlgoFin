from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivy.properties import NumericProperty, StringProperty
from kivy.animation import Animation
from kivy.metrics import dp

from modelo_financeiro import TABELA_IR_MENSAL, formata_numero, imposto_renda_mensal

class Condicionais3Screen(MDScreen):
    salario_val = NumericProperty(1000)
    
    condicao_texto = StringProperty("")
    reducao_texto = StringProperty("")
    base_calc = NumericProperty(0)
    aliquota_val = NumericProperty(0)
    imposto_tabela_calc = NumericProperty(0)
    reducao_calc = NumericProperty(0)
    imposto_calc = NumericProperty(0)
    
    etapa_atual = NumericProperty(0)
    titulo_missao = StringProperty("")
    texto_missao = StringProperty("")
    dialog = None

    etapas = [
        {
            "tipo": "slider",
            "titulo": "MISSÃO 1: O Bloco de Isenção",
            "texto": "O algoritmo do imposto começa com um IF que isenta as bases de cálculo menores. Ajuste o rendimento para [b]R$ 2.000,00[/b] e observe o painel.\n\nQual bloco de código foi executado e qual foi o imposto?",
            "validador": lambda s: s == 2000,
            "msg_acerto": "Isso! A base de cálculo é 2.000,00 - 607,20 = R$ 1.392,80, menor que R$ 2.428,80: o computador executou o primeiro IF da tabela. Alíquota 0% e imposto zero."
        },
        {
            "tipo": "slider",
            "titulo": "MISSÃO 2: Dois Blocos em Sequência",
            "texto": "Ajuste o rendimento para [b]R$ 5.000,00[/b]. Primeiro, a tabela calcula um imposto. Depois, um segundo bloco de decisão aplica a redução da Lei 15.270/2025.\n\nQuanto é o imposto pela tabela? E quanto se paga no final?",
            "validador": lambda s: s == 5000,
            "msg_acerto": "Exato! A base de R$ 4.392,80 cai no ELIF de 22,5%, e a tabela dá R$ 312,89. Em seguida, o IF da redução (rendimento até R$ 5.000,00) desconta R$ 312,89, e o imposto final é zero. Um algoritmo pode encadear vários blocos de condicionais."
        },
        {
            "tipo": "slider",
            "titulo": "MISSÃO 3: A Armadilha do Else",
            "texto": "Agora simule um rendimento de [b]R$ 10.000,00[/b] (o máximo).\n\nComo nenhuma das condições anteriores (IF e ELIFs) é verdadeira, em quais blocos o código cai?",
            "validador": lambda s: s == 10000,
            "msg_acerto": "Algoritmo compreendido! A base (R$ 9.392,80) não satisfaz nenhum IF ou ELIF da tabela, e o computador cai no ELSE (27,5%). Na redução, o rendimento passa de R$ 7.350,00 e também cai no ELSE (sem redução): imposto de R$ 1.674,29."
        },
        {
            "tipo": "questao",
            "titulo": "QUESTÃO DE COMPUTAÇÃO",
            "texto": "Por que o ELSE (senão) da tabela não precisa de um teste próprio (por exemplo, ELSE base > 4.664,68)?",
            "opcoes": [
                "Porque o computador não sabe fazer contas com valores maiores que 4.664,68.",
                "Porque o ELSE captura automaticamente tudo o que foi falso nos IFs e ELIFs anteriores.",
                "Porque o imposto de renda não é cobrado de quem ganha acima do limite."
            ],
            "correta": 1,
            "msg_acerto": "Medalha de Programador! O ELSE é o 'caso contrário': se nenhuma das condições anteriores foi verdadeira, o código executa o ELSE por eliminação. Por isso a ordem dos testes importa.\n\nFase 8 desbloqueada"
        }
    ]

    def on_enter(self):
        self.etapa_atual = 0
        self.salario_val = 1000
        self.calcular_resultados()
        self.carregar_etapa()
        
        self.ids.balao_robo.opacity = 0
        anim_entrada = Animation(opacity=1, duration=0.3)
        anim_entrada.start(self.ids.balao_robo)

    def carregar_etapa(self):
        etapa = self.etapas[self.etapa_atual]
        self.titulo_missao = etapa["titulo"]
        self.texto_missao = etapa["texto"]
        self.ids.action_container.clear_widgets()
        
        if etapa["tipo"] == "slider":
            btn = MDRaisedButton(
                text="COMPILAR CÓDIGO", size_hint_x=1, md_bg_color=MDApp.get_running_app().theme_cls.primary_color, on_release=self.validar_missao
            )
            self.ids.action_container.add_widget(btn)
        else:
            letras = ["A) ", "B) ", "C) "]
            for i, opt in enumerate(etapa["opcoes"]):
                card = MDCard(size_hint_y=None, height=dp(72), padding="12dp", radius=[8], md_bg_color=[1, 1, 1, 1], elevation=1, ripple_behavior=True)
                card.bind(on_release=lambda instance, idx=i: self.validar_questao(idx))
                label = MDLabel(text=f"[b]{letras[i]}[/b] {opt}", markup=True, font_style="Caption", theme_text_color="Primary")
                card.add_widget(label)
                self.ids.action_container.add_widget(card)

    def atualizar_salario(self, valor):
        self.salario_val = valor
        self.calcular_resultados()

    def calcular_resultados(self):
        # Regras de 2026 (modelo_financeiro.imposto_renda_mensal): tabela
        # progressiva mensal + redução da Lei 15.270/2025, com o desconto
        # simplificado de R$ 607,20 no lugar das deduções legais.
        r = imposto_renda_mensal(self.salario_val)
        limite = TABELA_IR_MENSAL[r["faixa"]][0]
        if r["faixa"] == 0:
            self.condicao_texto = f"IF (base <= {formata_numero(limite)})"
        elif limite is not None:
            self.condicao_texto = f"ELIF (base <= {formata_numero(limite)})"
        else:
            self.condicao_texto = "ELSE (nenhum teste anterior foi verdadeiro)"
        self.reducao_texto = ("IF (rendimento <= 5.000,00)",
                              "ELIF (rendimento <= 7.350,00)",
                              "ELSE (sem redução)")[r["bloco_reducao"]]
        self.base_calc = r["base"]
        self.aliquota_val = r["aliquota"]
        self.imposto_tabela_calc = r["imposto_tabela"]
        self.reducao_calc = r["reducao"]
        self.imposto_calc = r["imposto"]

    def validar_missao(self, *args):
        etapa = self.etapas[self.etapa_atual]
        if etapa["validador"](self.salario_val):
            self.mostrar_popup("Código Compilado!", etapa["msg_acerto"], True)
        else:
            self.mostrar_popup("Erro no Input", "O rendimento não corresponde ao que foi pedido na missão. Ajuste o controle e tente compilar novamente.", False)

    def validar_questao(self, index_escolhido):
        etapa = self.etapas[self.etapa_atual]
        if index_escolhido == etapa["correta"]:
            self.mostrar_popup("Lógica Impecável!", etapa["msg_acerto"], True)
        else:
            self.mostrar_popup("Erro de Sintaxe", "Lembre-se que o ELSE é acionado unicamente quando todas as opções anteriores são descartadas.", False)

    def mostrar_popup(self, titulo, texto, acertou):
        if self.dialog:
            self.dialog.dismiss()
            self.dialog = None

        acao = self.avancar_etapa if acertou else self.fechar_dialog
        self.dialog = MDDialog(title=titulo, text=texto, buttons=[MDFlatButton(text="OK", on_release=acao)])
        self.dialog.open()

    def fechar_dialog(self, *args):
        self.dialog.dismiss()

    def avancar_etapa(self, *args):
        self.dialog.dismiss()
        if self.etapa_atual < len(self.etapas) - 1:
            self.etapa_atual += 1
            self.carregar_etapa()
        else:
            # Salvando o progresso para a Fase 8!
            app = MDApp.get_running_app()
            if hasattr(app, 'nivel_modulo3') and app.nivel_modulo3 < 8:
                app.nivel_modulo3 = 8
                app.save_data() 
            self.voltar()

    def voltar(self):
        self.manager.current = 'modulo3'

    def on_leave(self, *args):
        # v1.3: interrompe a animação contínua do balão ao sair da tela; antes ela
        # seguia rodando (e se acumulava a cada visita), gastando processamento
        Animation.cancel_all(self.ids.card_fala)
