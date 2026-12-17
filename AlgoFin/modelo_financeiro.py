"""Model do AlgoFin: Matemática Financeira e formatação no padrão brasileiro.

Funções puras, sem dependência do Kivy: podem ser testadas fora do aplicativo
(ver conferencia/test_modelo_app.py no repositório).

Convenção de exibição (hipótese H6 da dissertação): os cálculos são feitos em
ponto flutuante, sem arredondamento intermediário, e cada valor é arredondado
ao centavo apenas na exibição, com empates para cima (ROUND_HALF_UP).
"""
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

PRAZO_MAXIMO = 600  # meses (50 anos): limite das tabelas de amortização


# ---------------------------------------------------------------------------
# Leitura e formatação de números
# ---------------------------------------------------------------------------
def ler_numero_br(texto):
    """Lê números digitados no padrão brasileiro ou com ponto decimal.

    '1,5' -> 1.5 ; '1.234,56' -> 1234.56 ; '1.000' -> 1000.0 ;
    '1.5' -> 1.5 ; 'R$ 10' -> 10.0 ; '2%' -> 2.0.
    Um único ponto seguido de exatamente três dígitos é lido como separador
    de milhar (padrão brasileiro). Campo vazio ou texto inválido: ValueError.
    """
    t = str(texto).strip()
    for simbolo in ("R$", "%", " "):
        t = t.replace(simbolo, "")
    if not t:
        raise ValueError("campo vazio")
    partes = t.split(".")
    if "," in t:                          # vírgula decimal
        t = t.replace(".", "").replace(",", ".")
    elif len(partes) > 2 or (len(partes) == 2 and len(partes[1]) == 3):
        t = t.replace(".", "")            # ponto de milhar
    return float(t)


def arredonda(valor, casas=2):
    """Arredonda para exibição, com empates para cima (meio para cima).

    Um valor em ponto flutuante é antes aproximado a seis casas decimais, o que
    remove o resíduo das operações: os juros exatos de R$ 3,125 (cenário C5,
    24.ª parcela do SAC) chegam aqui como 3,1249999999999996 e, sem esse passo,
    seriam exibidos como R$ 3,12 em vez de R$ 3,13.
    """
    if isinstance(valor, Fraction):
        d = Decimal(valor.numerator) / Decimal(valor.denominator)
    else:
        d = Decimal(str(valor))
    if isinstance(valor, float):
        d = d.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
    quantum = Decimal(1).scaleb(-casas)
    return d.quantize(quantum, rounding=ROUND_HALF_UP)


def formata_numero(valor, casas=2):
    """1234.5 -> '1.234,50' (separador de milhar e vírgula decimal)."""
    d = arredonda(valor, casas)
    texto = f"{abs(d):,.{casas}f}"        # 1,234.50
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if d < 0 else "") + texto


def formata_brl(valor):
    """1234.5 -> 'R$ 1.234,50' ; -3 -> '-R$ 3,00'."""
    texto = formata_numero(valor, 2)
    if texto.startswith("-"):
        return "-R$ " + texto[1:]
    return "R$ " + texto


def formata_percentual(valor, casas=2):
    """1.5 -> '1,5%' ; 12.6825 -> '12,68%' (sem zeros finais desnecessários)."""
    texto = formata_numero(valor, casas)
    if "," in texto:
        texto = texto.rstrip("0").rstrip(",")
    return texto + "%"


# ---------------------------------------------------------------------------
# Juros compostos
# ---------------------------------------------------------------------------
def montante_composto(capital, taxa, periodos):
    """Recorrência M(k+1) = M(k)(1 + i).
    Invariante: após k voltas do laço, saldo = M(k)."""
    if capital < 0 or taxa < 0 or periodos < 0:
        raise ValueError("valores negativos")
    saldo = capital
    for _ in range(periodos):
        saldo = saldo * (1 + taxa)
    return saldo


def evolucao_juros(capital, taxa, periodos):
    """Evolução mês a mês dos juros simples e compostos (como a Tabela 6 da
    dissertação), nos meses 0 a 3, nos múltiplos de 12 e no último mês.

    Devolve linhas (mês, simples, compostos, diferença, acréscimo do mês nos
    compostos); no mês 0, o acréscimo é None. Os compostos seguem a mesma
    recorrência de montante_composto: M(k+1) = M(k)(1 + i)."""
    if capital < 0 or taxa < 0 or periodos < 0:
        raise ValueError("valores negativos")
    selecionados = {m for m in (0, 1, 2, 3) if m <= periodos}
    selecionados |= set(range(12, periodos + 1, 12))
    selecionados.add(periodos)
    linhas = []
    saldo = capital
    anterior = capital
    for mes in range(periodos + 1):
        if mes > 0:
            anterior = saldo
            saldo = saldo * (1 + taxa)
        if mes in selecionados:
            simples = capital * (1 + taxa * mes)
            acrescimo = saldo - anterior if mes > 0 else None
            linhas.append((mes, simples, saldo, saldo - simples, acrescimo))
    return linhas


def taxa_equivalente(taxa, periodos):
    """Taxa equivalente com juros compostos: (1 + i)^k - 1.
    Mensal -> anual: k = 12 ; anual -> mensal: k = 1/12."""
    if taxa <= -1:
        raise ValueError("taxa inválida")
    return (1 + taxa) ** periodos - 1


# ---------------------------------------------------------------------------
# Sistemas de amortização (mesmas recorrências da implementação de referência,
# em ponto flutuante, sem arredondamento intermediário)
# ---------------------------------------------------------------------------
def _checa_financiamento(pv, i, n):
    if pv <= 0:
        raise ValueError("O valor financiado deve ser maior que zero.")
    if i < 0:
        raise ValueError("A taxa não pode ser negativa.")
    if n != int(n) or n < 1:
        raise ValueError("O prazo deve ser um número inteiro de meses, a partir de 1.")
    if n > PRAZO_MAXIMO:
        raise ValueError(f"Use um prazo de até {PRAZO_MAXIMO} meses.")


def tabela_sac(pv, i, n):
    """SAC: amortização constante A = PV/n; J_k = i·SD_(k-1); P_k = A + J_k.
    Devolve uma lista de linhas (mês, prestação, amortização, juros, saldo)."""
    _checa_financiamento(pv, i, n)
    n = int(n)
    amortizacao = pv / n
    saldo = pv
    linhas = []
    for mes in range(1, n + 1):
        juros = saldo * i
        prestacao = amortizacao + juros
        saldo = saldo - amortizacao
        linhas.append((mes, prestacao, amortizacao, juros, saldo))
    return linhas


def prestacao_price(pv, i, n):
    """PMT = PV·i / [1 - (1+i)^(-n)]; com i = 0, PMT = PV/n."""
    if i == 0:
        return pv / n
    return pv * i / (1 - (1 + i) ** (-n))


def tabela_price(pv, i, n):
    """Price: prestação constante; J_k = i·SD_(k-1); A_k = PMT - J_k.
    Devolve uma lista de linhas (mês, prestação, amortização, juros, saldo)."""
    _checa_financiamento(pv, i, n)
    n = int(n)
    pmt = prestacao_price(pv, i, n)
    saldo = pv
    linhas = []
    for mes in range(1, n + 1):
        juros = saldo * i
        amortizacao = pmt - juros
        saldo = saldo - amortizacao
        linhas.append((mes, pmt, amortizacao, juros, saldo))
    return linhas


# ---------------------------------------------------------------------------
# Imposto de Renda mensal da pessoa física (regras de 2026), usado na fase
# "Estruturas Condicionais" do Módulo III. Simulação didática: usa o desconto
# simplificado mensal no lugar das deduções legais (INSS, dependentes etc.).
# Fontes: tabela progressiva mensal vigente desde maio de 2025 e redução do
# imposto instituída pela Lei nº 15.270/2025 (em vigor desde janeiro de 2026).
# ---------------------------------------------------------------------------
DESCONTO_SIMPLIFICADO_MENSAL = 607.20      # 25% de 2.428,80
TABELA_IR_MENSAL = (                       # (limite da base, alíquota %, parcela a deduzir)
    (2428.80, 0.0, 0.0),
    (2826.65, 7.5, 182.16),
    (3751.05, 15.0, 394.16),
    (4664.68, 22.5, 675.49),
    (None, 27.5, 908.73),
)
REDUCAO_LIMITE_ISENCAO = 5000.00           # até aqui, o imposto mensal é zerado
REDUCAO_MAXIMA = 312.89
REDUCAO_LIMITE_PARCIAL = 7350.00           # acima daqui, não há redução
REDUCAO_A, REDUCAO_B = 978.62, 0.133145    # redução = A - B x rendimento


def imposto_renda_mensal(rendimento):
    """Calcula o IR mensal em dois blocos de decisão, como o algoritmo da fase.

    Bloco 1 (tabela): IF/ELIF/ELSE sobre a base de cálculo.
    Bloco 2 (redução da Lei 15.270/2025): IF/ELIF/ELSE sobre o rendimento.
    Devolve um dicionário com os passos intermediários."""
    if rendimento < 0:
        raise ValueError("rendimento negativo")
    base = max(0.0, rendimento - DESCONTO_SIMPLIFICADO_MENSAL)
    for faixa, (limite, aliquota, deducao) in enumerate(TABELA_IR_MENSAL):
        if limite is None or base <= limite:
            break
    imposto_tabela = max(0.0, base * aliquota / 100 - deducao)
    if rendimento <= REDUCAO_LIMITE_ISENCAO:
        bloco_reducao = 0
        reducao = min(REDUCAO_MAXIMA, imposto_tabela)
    elif rendimento <= REDUCAO_LIMITE_PARCIAL:
        bloco_reducao = 1
        reducao = min(imposto_tabela, max(0.0, REDUCAO_A - REDUCAO_B * rendimento))
    else:
        bloco_reducao = 2
        reducao = 0.0
    return {"base": base, "faixa": faixa, "aliquota": aliquota, "deducao": deducao,
            "imposto_tabela": imposto_tabela, "bloco_reducao": bloco_reducao,
            "reducao": reducao, "imposto": imposto_tabela - reducao}
