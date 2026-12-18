"""Jogos do AlgoFin (v1.4): Banco AlgoFin, Corrida dos Juros e Duelo.

Lógica sem dependência do Kivy, para poder ser testada fora do aplicativo
(conferencia/test_jogos.py). As telas (screens/banco.py, screens/corrida.py e
screens/duelo.py) só leem e mostram o que estas funções devolvem.

- Banco AlgoFin: as moedas guardadas no cofre rendem juros compostos a cada
  dia de uso do aplicativo; o empréstimo cobra juros compostos maiores. Os
  valores são guardados em centésimos de moeda (números inteiros), com
  arredondamento ao centésimo a cada dia, como faz um banco com centavos.
- Corrida dos Juros: um capital a juros simples com taxa maior disputa com o
  mesmo capital a juros compostos com taxa menor. O estudante dá um palpite
  sobre o mês em que os juros compostos passam à frente. As contas usam
  frações exatas (fractions.Fraction), sem erro de arredondamento.
- Duelo: dois estudantes, um celular. Cada um responde, na sua vez, uma
  questão de olimpíada em dois níveis (alternativa e justificativa).
"""
import json
import os
import random
import tempfile
from fractions import Fraction

from olimpiadas import Rodada

NOME_ARQUIVO_JOGOS = "jogos.json"

# ---------------------------------------------------------------------------
# Banco AlgoFin
# ---------------------------------------------------------------------------
TAXA_COFRE = 1               # % por dia de uso
TAXA_EMPRESTIMO = 5          # % por dia de uso
LIMITE_EMPRESTIMO = 50       # moedas (dívida máxima ao pegar emprestado)
TAMANHO_EXTRATO = 12
LIMITE_DIAS_SIMULACAO = 2000


class OperacaoInvalida(ValueError):
    """Operação recusada; a mensagem é mostrada ao estudante."""


def aplicar_taxa(centesimos, taxa_percentual):
    """Um período de juros compostos com arredondamento ao centésimo
    (metade para cima): round(c * (1 + taxa/100)) em aritmética inteira."""
    return (centesimos * (100 + taxa_percentual) + 50) // 100


def formatar_moedas(centesimos):
    """1234 -> '12,34'."""
    sinal = "-" if centesimos < 0 else ""
    centesimos = abs(int(centesimos))
    inteiro, resto = divmod(centesimos, 100)
    milhar = f"{inteiro:,}".replace(",", ".")
    return f"{sinal}{milhar},{resto:02d}"


class Cofrinho:
    """Cofre (poupança) e dívida do estudante, em centésimos de moeda."""

    def __init__(self, cofre=0, divida=0, ultimo_dia="", dias_de_uso=0,
                 extrato=()):
        self.cofre = int(cofre)
        self.divida = int(divida)
        self.ultimo_dia = ultimo_dia
        self.dias_de_uso = int(dias_de_uso)
        self.extrato = list(extrato)[-TAMANHO_EXTRATO:]

    # --- registro ------------------------------------------------------
    def _registrar(self, descricao, valor):
        self.extrato.append({"dia": self.dias_de_uso, "descricao": descricao,
                             "valor": int(valor), "cofre": self.cofre,
                             "divida": self.divida})
        self.extrato = self.extrato[-TAMANHO_EXTRATO:]

    # --- passagem do tempo --------------------------------------------
    def novo_dia(self, hoje):
        """Registra um dia de uso (data ISO 'AAAA-MM-DD').

        A primeira abertura só marca o dia 1. Em cada nova data posterior à
        última, os juros são aplicados uma vez (os dias sem uso não contam).
        Se o relógio do aparelho voltar no tempo, nada acontece.
        Devolve (juros_do_cofre, juros_da_divida) em centésimos."""
        if not self.ultimo_dia:
            self.ultimo_dia = hoje
            self.dias_de_uso = max(self.dias_de_uso, 1)
            return 0, 0
        if hoje <= self.ultimo_dia:
            return 0, 0
        self.ultimo_dia = hoje
        self.dias_de_uso += 1
        antes_cofre, antes_divida = self.cofre, self.divida
        self.cofre = aplicar_taxa(self.cofre, TAXA_COFRE)
        self.divida = aplicar_taxa(self.divida, TAXA_EMPRESTIMO)
        juros_cofre = self.cofre - antes_cofre
        juros_divida = self.divida - antes_divida
        if juros_cofre:
            self._registrar(f"Rendimento de {TAXA_COFRE}% no cofre", juros_cofre)
        if juros_divida:
            self._registrar(f"Juros de {TAXA_EMPRESTIMO}% sobre a dívida",
                            -juros_divida)
        return juros_cofre, juros_divida

    # --- operações (carteira = moedas inteiras do perfil) ---------------
    @staticmethod
    def _conferir_valor(valor):
        if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
            raise OperacaoInvalida("Escolha um valor maior que zero.")

    def depositar(self, carteira, valor):
        """Leva moedas da carteira para o cofre. Devolve a nova carteira."""
        self._conferir_valor(valor)
        if valor > carteira:
            raise OperacaoInvalida(f"Sua carteira tem só {carteira} moedas.")
        self.cofre += valor * 100
        self._registrar("Depósito", valor * 100)
        return carteira - valor

    def maximo_saque(self):
        return self.cofre // 100

    def sacar(self, carteira, valor):
        """Leva moedas inteiras do cofre para a carteira."""
        self._conferir_valor(valor)
        if valor > self.maximo_saque():
            raise OperacaoInvalida(
                f"O cofre permite sacar até {self.maximo_saque()} moedas inteiras.")
        self.cofre -= valor * 100
        self._registrar("Saque", -valor * 100)
        return carteira + valor

    def maximo_emprestimo(self):
        return max(0, (LIMITE_EMPRESTIMO * 100 - self.divida) // 100)

    def emprestar(self, carteira, valor):
        """Empréstimo: as moedas vão para a carteira e viram dívida."""
        self._conferir_valor(valor)
        if valor > self.maximo_emprestimo():
            raise OperacaoInvalida(
                f"O limite de empréstimo é {LIMITE_EMPRESTIMO} moedas; "
                f"agora você pode pegar até {self.maximo_emprestimo()}.")
        self.divida += valor * 100
        self._registrar("Empréstimo recebido", valor * 100)
        return carteira + valor

    def pagar(self, carteira, valor):
        """Paga a dívida com moedas da carteira.

        Se o valor passar da dívida, paga-se só o que falta; como a carteira
        só tem moedas inteiras, o troco (fração de moeda) vai para o cofre.
        Devolve (nova_carteira, troco_em_centesimos)."""
        self._conferir_valor(valor)
        if self.divida == 0:
            raise OperacaoInvalida("Você não tem dívida para pagar.")
        if valor > carteira:
            raise OperacaoInvalida(f"Sua carteira tem só {carteira} moedas.")
        pagamento = min(valor * 100, self.divida)
        moedas_usadas = -(-pagamento // 100)          # arredonda para cima
        troco = moedas_usadas * 100 - pagamento
        self.divida -= pagamento
        self.cofre += troco
        self._registrar("Pagamento da dívida", -pagamento)
        return carteira - moedas_usadas, troco

    # --- simulações ----------------------------------------------------
    def projetar(self, dias, centesimos=None, taxa=TAXA_COFRE):
        """Saldo depois de `dias` dias de uso, repetindo o mesmo passo do
        cofre (algoritmo iterativo: saldo <- arredonda(saldo x 1,01))."""
        saldo = self.cofre if centesimos is None else int(centesimos)
        for _ in range(int(dias)):
            saldo = aplicar_taxa(saldo, taxa)
        return saldo

    def dias_para_dobrar(self, centesimos=None, taxa=TAXA_COFRE):
        """Menor número de dias de uso para o saldo dobrar, ou None.

        Com arredondamento ao centésimo, saldos abaixo de meia moeda não
        crescem (o juro do dia arredonda para zero); por isso há um limite."""
        saldo = self.cofre if centesimos is None else int(centesimos)
        if saldo <= 0:
            return None
        alvo = 2 * saldo
        for dia in range(1, LIMITE_DIAS_SIMULACAO + 1):
            novo = aplicar_taxa(saldo, taxa)
            if novo == saldo:
                return None
            saldo = novo
            if saldo >= alvo:
                return dia
        return None

    # --- arquivo -------------------------------------------------------
    def como_dict(self):
        return {"cofre": self.cofre, "divida": self.divida,
                "ultimo_dia": self.ultimo_dia, "dias_de_uso": self.dias_de_uso,
                "extrato": list(self.extrato)}

    @classmethod
    def de_dict(cls, dados):
        if not isinstance(dados, dict):
            raise ValueError("formato inválido do banco")
        numeros = []
        for chave in ("cofre", "divida", "dias_de_uso"):
            valor = dados.get(chave, 0)
            if not isinstance(valor, int) or isinstance(valor, bool) or valor < 0:
                raise ValueError(f"'{chave}' deve ser um inteiro não negativo")
            numeros.append(valor)
        ultimo = dados.get("ultimo_dia", "")
        if not isinstance(ultimo, str):
            raise ValueError("'ultimo_dia' deve ser texto")
        extrato = [e for e in dados.get("extrato", [])
                   if isinstance(e, dict) and isinstance(e.get("descricao"), str)
                   and isinstance(e.get("valor"), int)]
        return cls(cofre=numeros[0], divida=numeros[1], ultimo_dia=ultimo,
                   dias_de_uso=numeros[2], extrato=extrato)


def texto_cofre(cofrinho):
    """Resumo curto para a tela inicial."""
    texto = f"No cofre: {formatar_moedas(cofrinho.cofre)} moedas"
    if cofrinho.divida:
        texto += f" · dívida: {formatar_moedas(cofrinho.divida)}"
    return texto


# ---------------------------------------------------------------------------
# Corrida dos Juros
# ---------------------------------------------------------------------------
CAPITAL_CORRIDA = 1000       # reais em cada carro
# (identificador, taxa dos juros simples, taxa dos juros compostos), em % a.m.
CENARIOS = (
    ("c01", 12, 10), ("c02", 10, 8), ("c03", 6, 5), ("c04", 5, 4),
    ("c05", 20, 10), ("c06", 8, 5), ("c07", 4, 3), ("c08", 10, 5),
    ("c09", 5, 3), ("c10", 3, 2),
)
MESES_DEPOIS = 3             # a corrida continua alguns meses depois da ultrapassagem
LIMITE_MESES = 600
PALPITE_MINIMO, PALPITE_MAXIMO = 2, 60
PREMIOS = ((0, 15), (2, 8), (5, 3))   # (diferença máxima, moedas)


def montante_simples(capital, taxa, meses):
    """M = C (1 + i n), exato."""
    return Fraction(capital) * (1 + Fraction(taxa, 100) * meses)


def montante_composto(capital, taxa, meses):
    """M = C (1 + i)^n, exato."""
    return Fraction(capital) * (1 + Fraction(taxa, 100)) ** meses


def mes_da_ultrapassagem(taxa_simples, taxa_composta, limite=LIMITE_MESES):
    """Primeiro mês n >= 1 em que C(1 + c)^n > C(1 + s n).

    Existe para quaisquer taxas positivas (uma progressão geométrica de razão
    maior que 1 supera qualquer progressão aritmética) e, depois dele, os
    juros compostos não perdem mais a liderança (convexidade)."""
    if taxa_composta <= 0 or taxa_simples < 0:
        raise ValueError("taxas inválidas")
    i = 1 + Fraction(taxa_composta, 100)
    s = Fraction(taxa_simples, 100)
    potencia = Fraction(1)
    for n in range(1, limite + 1):
        potencia *= i
        if potencia > 1 + s * n:
            return n
    raise ValueError("ultrapassagem além do limite de meses")


def premio(palpite, mes_real):
    """Moedas pelo palpite: exato 15; até 2 meses de diferença 8; até 5, 3."""
    diferenca = abs(int(palpite) - int(mes_real))
    for limite, moedas in PREMIOS:
        if diferenca <= limite:
            return moedas
    return 0


def reais(valor):
    """Fraction ou número -> 'R$ 1.234,56' (arredondado ao centavo)."""
    centavos = int(Fraction(valor) * 100 + Fraction(1, 2))   # metade para cima
    return "R$ " + formatar_moedas(centavos)


class Corrida:
    """Uma corrida: cenário, palpite e posição mês a mês."""

    def __init__(self, cenario):
        self.id, self.taxa_simples, self.taxa_composta = cenario
        self.mes_real = mes_da_ultrapassagem(self.taxa_simples, self.taxa_composta)
        self.ultimo_mes = self.mes_real + MESES_DEPOIS
        self.palpite = min(PALPITE_MAXIMO, max(PALPITE_MINIMO, 12))
        self.mes = 0
        self.terminou = False
        self._maximo = max(self.simples(self.ultimo_mes),
                           self.composto(self.ultimo_mes))

    def simples(self, mes=None):
        return montante_simples(CAPITAL_CORRIDA, self.taxa_simples,
                                self.mes if mes is None else mes)

    def composto(self, mes=None):
        return montante_composto(CAPITAL_CORRIDA, self.taxa_composta,
                                 self.mes if mes is None else mes)

    def mudar_palpite(self, passo):
        self.palpite = min(PALPITE_MAXIMO, max(PALPITE_MINIMO, self.palpite + passo))
        return self.palpite

    def posicoes(self):
        """Frações de 0 a 1 para desenhar os carros na pista: 0 na largada
        (montante igual ao capital) e 1 no maior montante da corrida."""
        trecho = self._maximo - CAPITAL_CORRIDA
        return (float((self.simples() - CAPITAL_CORRIDA) / trecho),
                float((self.composto() - CAPITAL_CORRIDA) / trecho))

    def lider(self):
        s, c = self.simples(), self.composto()
        if c > s:
            return "composto"
        if s > c:
            return "simples"
        return "empate"

    def avancar(self):
        """Avança um mês. Devolve False quando a corrida acaba."""
        if self.terminou:
            return False
        self.mes += 1
        if self.mes >= self.ultimo_mes:
            self.terminou = True
            return False
        return True

    def tabela(self, raio=2):
        """Linhas (mês, simples, composto) em torno da ultrapassagem."""
        inicio = max(1, self.mes_real - raio)
        return [(n, self.simples(n), self.composto(n))
                for n in range(inicio, self.mes_real + raio + 1)]


class RegistroCorrida:
    """Corridas já premiadas (cada cenário dá moedas uma única vez)."""

    def __init__(self, premiados=(), corridas=0, exatos=0, indice=0):
        self.premiados = set(premiados)
        self.corridas = int(corridas)
        self.exatos = int(exatos)
        self.indice = int(indice) % len(CENARIOS)

    def cenario_atual(self):
        return CENARIOS[self.indice]

    def proximo_cenario(self):
        self.indice = (self.indice + 1) % len(CENARIOS)
        return CENARIOS[self.indice]

    def registrar(self, corrida):
        """Registra o fim de uma corrida. Devolve as moedas ganhas (0 se o
        cenário já tinha sido premiado)."""
        self.corridas += 1
        if corrida.palpite == corrida.mes_real:
            self.exatos += 1
        if corrida.id in self.premiados:
            return 0
        moedas = premio(corrida.palpite, corrida.mes_real)
        self.premiados.add(corrida.id)
        return moedas

    def como_dict(self):
        return {"premiados": sorted(self.premiados), "corridas": self.corridas,
                "exatos": self.exatos, "indice": self.indice}

    @classmethod
    def de_dict(cls, dados):
        if not isinstance(dados, dict):
            raise ValueError("formato inválido da corrida")
        premiados = [p for p in dados.get("premiados", []) if isinstance(p, str)]
        numeros = []
        for chave in ("corridas", "exatos", "indice"):
            valor = dados.get(chave, 0)
            if not isinstance(valor, int) or isinstance(valor, bool) or valor < 0:
                raise ValueError(f"'{chave}' deve ser um inteiro não negativo")
            numeros.append(valor)
        return cls(premiados, *numeros)


# ---------------------------------------------------------------------------
# Duelo no mesmo celular
# ---------------------------------------------------------------------------
PONTOS = {"completa": 2, "sem_justificativa": 1, "errada": 0}
OPCOES_RODADAS = (3, 5)


def sortear_pares(questoes, pares, rng=None):
    """Sorteia `pares` pares de questões distintas da mesma olimpíada, para
    que os dois jogadores de cada rodada enfrentem provas equivalentes.
    Devolve a lista intercalada [j1, j2, j1, j2, ...]."""
    rng = rng or random.Random()
    por_competicao = {}
    for q in questoes:
        por_competicao.setdefault(q["competicao"], []).append(q)
    candidatos = []
    for lista in por_competicao.values():
        lista = list(lista)
        rng.shuffle(lista)
        candidatos += [(lista[k], lista[k + 1]) for k in range(0, len(lista) - 1, 2)]
    if len(candidatos) < pares:
        raise ValueError("questões insuficientes para o duelo")
    rng.shuffle(candidatos)
    intercaladas = []
    for primeira, segunda in candidatos[:pares]:
        intercaladas += [primeira, segunda]
    return intercaladas


class Duelo:
    """Partida de dois jogadores que se alternam no mesmo aparelho.

    Pontuação por questão: 2 (alternativa e justificativa corretas),
    1 (alternativa correta com justificativa equivocada), 0 (errada).
    O duelo não altera o progresso do Módulo IV nem dá moedas: as questões
    são respondidas em dupla, e o progresso individual seria distorcido."""

    def __init__(self, nomes, questoes, rodadas=3, rng=None):
        if rodadas not in OPCOES_RODADAS:
            raise ValueError("número de rodadas inválido")
        self.nomes = [(n or "").strip() or f"Jogador {k + 1}"
                      for k, n in enumerate(nomes)]
        if len(self.nomes) != 2:
            raise ValueError("o duelo tem dois jogadores")
        if self.nomes[0].lower() == self.nomes[1].lower():
            self.nomes = [f"{self.nomes[0]} (1)", f"{self.nomes[1]} (2)"]
        self.rodadas = rodadas
        self.rodada = Rodada(sortear_pares(questoes, rodadas, rng), rng=rng)
        self.placar = [0, 0]
        self.completas = [0, 0]
        self.parciais = [0, 0]
        self.ultimo_resultado = None
        self.ultimos_pontos = 0
        self.fim = False

    @property
    def vez(self):
        return self.rodada.indice % 2

    @property
    def numero_rodada(self):
        return self.rodada.indice // 2 + 1

    @property
    def etapa(self):
        return "fim" if self.fim else self.rodada.etapa

    def escolher_alternativa(self, indice):
        self.rodada.escolher_alternativa(indice)

    def escolher_justificativa(self, indice_banco):
        resultado = self.rodada.escolher_justificativa(indice_banco)
        pontos = PONTOS[resultado]
        jogador = self.vez
        self.placar[jogador] += pontos
        if resultado == "completa":
            self.completas[jogador] += 1
        elif resultado == "sem_justificativa":
            self.parciais[jogador] += 1
        self.ultimo_resultado = resultado
        self.ultimos_pontos = pontos
        return resultado, pontos

    def avancar(self):
        """Passa a vez. Devolve False quando a partida termina."""
        if self.rodada.etapa != "retorno":
            raise RuntimeError("responda antes de passar a vez")
        if self.rodada.eh_ultima:
            self.fim = True
            return False
        self.rodada.proxima()
        self.ultimo_resultado = None
        self.ultimos_pontos = 0
        return True

    def proximo_nome(self):
        return self.nomes[1 - self.vez]

    def vencedor(self):
        """Índice do vencedor (0 ou 1); None em caso de empate.
        Desempate: mais questões completas (alternativa e justificativa)."""
        if self.placar[0] != self.placar[1]:
            return 0 if self.placar[0] > self.placar[1] else 1
        if self.completas[0] != self.completas[1]:
            return 0 if self.completas[0] > self.completas[1] else 1
        return None


# ---------------------------------------------------------------------------
# Arquivo único dos jogos (separado do perfil e do progresso do Módulo IV)
# ---------------------------------------------------------------------------
class RegistroJogos:
    def __init__(self, cofrinho=None, corrida=None, duelos=0):
        self.cofrinho = cofrinho or Cofrinho()
        self.corrida = corrida or RegistroCorrida()
        self.duelos = int(duelos)

    def como_dict(self):
        return {"versao": 1, "banco": self.cofrinho.como_dict(),
                "corrida": self.corrida.como_dict(), "duelos": self.duelos}

    @classmethod
    def de_dict(cls, dados):
        if not isinstance(dados, dict):
            raise ValueError("formato inválido")
        duelos = dados.get("duelos", 0)
        if not isinstance(duelos, int) or isinstance(duelos, bool) or duelos < 0:
            raise ValueError("'duelos' deve ser um inteiro não negativo")
        return cls(Cofrinho.de_dict(dados.get("banco", {})),
                   RegistroCorrida.de_dict(dados.get("corrida", {})), duelos)


def carregar_jogos(caminho):
    """Devolve (registro, aviso). Arquivo ausente: registro vazio, sem aviso."""
    if not os.path.exists(caminho):
        return RegistroJogos(), ""
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            return RegistroJogos.de_dict(json.load(f)), ""
    except (OSError, ValueError):
        return RegistroJogos(), ("Não foi possível ler os dados dos jogos; "
                                 "começamos de novo.")


def salvar_jogos(caminho, registro):
    """Gravação atômica (arquivo temporário + os.replace). Devolve True/False."""
    temporario = None
    try:
        pasta = os.path.dirname(caminho) or "."
        os.makedirs(pasta, exist_ok=True)
        fd, temporario = tempfile.mkstemp(dir=pasta, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(registro.como_dict(), f, ensure_ascii=False, indent=2)
        os.replace(temporario, caminho)
        return True
    except OSError:
        if temporario and os.path.exists(temporario):
            try:
                os.remove(temporario)
            except OSError:
                pass
        return False
