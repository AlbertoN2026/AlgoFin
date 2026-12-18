"""Banco AlgoFin (v1.4): as moedas guardadas no cofre rendem juros compostos.

A carteira são as moedas do perfil (ganhas nas fases e nas olimpíadas). O
estudante leva moedas da carteira para o cofre, que rende 1% a cada dia de uso
do aplicativo, e pode pegar um empréstimo, cuja dívida cresce 5% a cada dia de
uso. A lógica está em jogos.py (classe Cofrinho).
"""
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen

import tema as T
from jogos import (LIMITE_EMPRESTIMO, TAXA_COFRE, TAXA_EMPRESTIMO,
                   OperacaoInvalida, aplicar_taxa, formatar_moedas)
from screens.jogos_comum import gravar_jogos, registro_jogos

VALORES = (1, 5, 10, 20, 50, 100)


def _cor(hexa, texto):
    return f"[color=#{hexa}]{texto}[/color]"


class BancoScreen(MDScreen):
    cofre_texto = StringProperty("0,00 moedas")
    carteira_texto = StringProperty("")
    divida_texto = StringProperty("")
    dia_texto = StringProperty("")
    valor = NumericProperty(10)
    retorno_texto = StringProperty("")
    retorno_fundo = ListProperty(list(T.SUCESSO_CLARO))
    projecao_texto = StringProperty("")
    extrato_texto = StringProperty("")

    def on_pre_enter(self, *args):
        self.retorno_texto = ""
        self.atualizar()

    # ------------------------------------------------------------------
    # Painel
    # ------------------------------------------------------------------
    def atualizar(self):
        app = MDApp.get_running_app()
        cof = registro_jogos(app).cofrinho
        self.cofre_texto = f"{formatar_moedas(cof.cofre)} moedas"
        self.carteira_texto = f"Carteira: {app.moedas} moedas"
        if cof.divida:
            self.divida_texto = (f"Dívida: {formatar_moedas(cof.divida)} moedas "
                                 f"(cresce {TAXA_EMPRESTIMO}% por dia de uso)")
        else:
            self.divida_texto = "Sem dívidas"
        self.dia_texto = (f"Dia de uso nº {cof.dias_de_uso} · o cofre rende "
                          f"{TAXA_COFRE}% a cada dia em que você abre o AlgoFin")
        self.projecao_texto = self._projecao(cof)
        self.extrato_texto = self._extrato(cof)

    def _projecao(self, cof):
        if cof.cofre == 0 and cof.divida == 0:
            return ("Guarde moedas no cofre para ver quanto elas rendem. "
                    "Com 100 moedas, por exemplo, o cofre teria "
                    f"{formatar_moedas(cof.projetar(7, 10000))} moedas em 7 dias de uso "
                    f"e {formatar_moedas(cof.projetar(30, 10000))} em 30.")
        linhas = []
        if cof.cofre:
            linhas.append("Com o saldo atual e sem novos depósitos:")
            linhas.append(f"• em 7 dias de uso: [b]{formatar_moedas(cof.projetar(7))}[/b] moedas")
            linhas.append(f"• em 30 dias de uso: [b]{formatar_moedas(cof.projetar(30))}[/b] moedas")
            dobra = cof.dias_para_dobrar()
            if dobra:
                linhas.append(f"• o saldo dobra em [b]{dobra}[/b] dias de uso")
            else:
                linhas.append("• com menos de meia moeda, o juro do dia arredonda "
                              "para zero e o saldo não cresce")
        if cof.divida:
            divida_7 = cof.projetar(7, cof.divida, TAXA_EMPRESTIMO)
            linhas.append(_cor(T.HEX_ERRO,
                               f"• se a dívida de {formatar_moedas(cof.divida)} não for "
                               f"paga, ela será de [b]{formatar_moedas(divida_7)}[/b] "
                               "em 7 dias de uso"))
        return "\n".join(linhas)

    def _extrato(self, cof):
        if not cof.extrato:
            return "Nenhuma movimentação ainda."
        linhas = []
        for item in reversed(cof.extrato[-6:]):
            valor = item["valor"]
            sinal = "+" if valor > 0 else "-"
            cor = T.HEX_SUCESSO if valor > 0 else T.HEX_ERRO
            linhas.append(f"Dia {item.get('dia', 0)} · {item['descricao']}: "
                          + _cor(cor, f"[b]{sinal}{formatar_moedas(abs(valor))}[/b]"))
        return "\n".join(linhas)

    # ------------------------------------------------------------------
    # Valor da operação
    # ------------------------------------------------------------------
    def mudar_valor(self, passo):
        atual = VALORES.index(self.valor) if self.valor in VALORES else 2
        self.valor = VALORES[max(0, min(len(VALORES) - 1, atual + passo))]

    # ------------------------------------------------------------------
    # Operações
    # ------------------------------------------------------------------
    def _retorno(self, texto, erro=False):
        self.retorno_fundo = list(T.ERRO_CLARO if erro else T.SUCESSO_CLARO)
        self.retorno_texto = texto

    def _operar(self, operacao):
        app = MDApp.get_running_app()
        cof = registro_jogos(app).cofrinho
        valor = int(self.valor)
        try:
            mensagem = operacao(app, cof, valor)
        except OperacaoInvalida as erro:
            self._retorno(str(erro), erro=True)
            return False
        gravar_jogos(app)
        app.save_data()
        self.atualizar()
        self._retorno(mensagem)
        return True

    def depositar(self):
        def operacao(app, cof, valor):
            app.moedas = cof.depositar(app.moedas, valor)
            juro = aplicar_taxa(cof.cofre, TAXA_COFRE) - cof.cofre
            return (f"Você guardou {valor} moedas. No próximo dia de uso, o cofre "
                    f"rende {TAXA_COFRE}%: +{formatar_moedas(juro)} moeda(s).")
        return self._operar(operacao)

    def sacar(self):
        def operacao(app, cof, valor):
            app.moedas = cof.sacar(app.moedas, valor)
            return (f"Você sacou {valor} moedas. Elas voltaram para a carteira e "
                    "deixam de render.")
        return self._operar(operacao)

    def emprestar(self):
        def operacao(app, cof, valor):
            app.moedas = cof.emprestar(app.moedas, valor)
            juro = aplicar_taxa(cof.divida, TAXA_EMPRESTIMO) - cof.divida
            return (f"Você pegou {valor} moedas emprestadas (limite: "
                    f"{LIMITE_EMPRESTIMO}). A dívida cresce {TAXA_EMPRESTIMO}% por dia "
                    f"de uso: no próximo dia, +{formatar_moedas(juro)}. Compare com os "
                    f"{TAXA_COFRE}% do cofre.")
        return self._operar(operacao)

    def pagar(self):
        def operacao(app, cof, valor):
            app.moedas, troco = cof.pagar(app.moedas, valor)
            texto = "Pagamento feito. "
            texto += ("Dívida quitada!" if cof.divida == 0 else
                      f"Ainda faltam {formatar_moedas(cof.divida)} moedas.")
            if troco:
                texto += f" O troco de {formatar_moedas(troco)} foi para o cofre."
            return texto
        return self._operar(operacao)

    def voltar(self):
        self.manager.current = "inicial"
