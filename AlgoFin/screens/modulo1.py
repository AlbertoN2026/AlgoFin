from kivymd.uix.screen import MDScreen


class Modulo1Screen(MDScreen):
    """Módulo I: Poupança Interativa e fases de Pensamento Computacional.

    Os cadeados das fases acompanham app.nivel_modulo1 diretamente no kv
    (componente TopicoCard), sem precisar forçar atualização ao abrir a tela."""

    def abrir_planejamento(self):
        self.manager.current = 'planejamento'

    def abrir_orcamento(self):
        self.manager.current = 'orcamento'

    def abrir_consumo(self):
        self.manager.current = 'consumo'

    def abrir_porcentagem(self):
        self.manager.current = 'porcentagem'

    def abrir_algoritmos(self):
        self.manager.current = 'algoritmos'

    def abrir_padroes(self):
        self.manager.current = 'padroes'

    def abrir_decomposicao(self):
        self.manager.current = 'decomposicao'

    def abrir_abstracao(self):
        self.manager.current = 'abstracao'

    def abrir_bebras(self):
        self.manager.current = 'bebras'

    def voltar(self):
        self.manager.current = 'inicial'
