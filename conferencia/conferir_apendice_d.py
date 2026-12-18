"""Recalcula os valores do Apêndice D da dissertação (resultados complementares).

- Corrida dos Juros: mês exato da ultrapassagem (frações exatas) e a cota
  floor(1 + 2(s - c)/c^2) + 1 da Proposição D.6.
- Tempo para dobrar: T = ln 2 / ln(1 + i), n* = ceil(T) e as regras de 70 e 72.
- Taxa implícita do parcelamento (PV = 1080, P = 120, n = 10): bissecção em
  [0; 0,05] e método de Newton a partir de zero; primeira parcela no ato.
- Propagação do erro de arredondamento: cota e simulação no Price (cenário C1)
  e no Banco AlgoFin (100 moedas, 30 dias de uso).

Uso: python3 conferencia/conferir_apendice_d.py  (só a biblioteca padrão).
"""
import math
from decimal import ROUND_HALF_UP, Decimal as D, getcontext
from fractions import Fraction as F

getcontext().prec = 50
CENARIOS = [(12, 10), (10, 8), (6, 5), (5, 4), (20, 10), (8, 5), (4, 3), (10, 5), (5, 3), (3, 2)]


def mes_exato(s, c):
    n = 1
    while not (1 + F(c, 100)) ** n > 1 + F(s, 100) * n:
        n += 1
    return n


def cota(s, c):
    return math.floor(1 + 2 * F(s - c, 100) / F(c, 100) ** 2) + 1


def phi(i, n):
    return sum((1 + i) ** (-k) for k in range(1, n + 1))


def main():
    print("Tabela: Corrida dos Juros (s, c, mês exato, cota)")
    for s, c in CENARIOS:
        n, N = mes_exato(s, c), cota(s, c)
        assert n <= N and (1 + F(c, 100)) ** N > 1 + F(s, 100) * N
        print(f"  {s:>2}% {c:>2}%  {n:>3}  {N:>3}")

    print("Tabela: tempo para dobrar (i, T, n*, 70/i, 72/i)")
    for i in ("0.005", "0.01", "0.02", "0.05", "0.10"):
        i = D(i)
        T = D(2).ln() / (1 + i).ln()
        assert (1 + i) ** math.ceil(T) >= 2 > (1 + i) ** (math.ceil(T) - 1)
        print(f"  {i * 100:>5.1f}%  {T:7.2f}  {math.ceil(T):>4}  {70 / (100 * float(i)):6.1f}"
              f"  {72 / (100 * float(i)):6.1f}")

    PV, P, n = D(1080), D(120), 10
    h = lambda i: P * phi(i, n) - PV                                   # noqa: E731
    dh = lambda i: -P * sum(k * (1 + i) ** (-k - 1) for k in range(1, n + 1))  # noqa: E731
    raiz = D(0)
    for _ in range(60):
        raiz -= h(raiz) / dh(raiz)
    print(f"Taxa implícita: {raiz * 100:.6f}% a.m.; {((1 + raiz) ** 12 - 1) * 100:.2f}% a.a.")
    print("Tabela: bissecção em [0; 0,05] (k, a, b, m, sinal de h(m), cota)")
    a, b = D(0), D("0.05")
    for k in range(1, 10):
        m = (a + b) / 2
        q = lambda x: (x * 100).quantize(D("0.0001"), ROUND_HALF_UP)  # noqa: E731
        cota_k = (D("0.05") / 2 ** k * 100).quantize(D("0.0001"), ROUND_HALF_UP)
        assert abs(m - raiz) <= D("0.05") / 2 ** k
        print(f"  {k}  {q(a)}%  {q(b)}%  {q(m)}%  {'+' if h(m) > 0 else '-'}  {cota_k} p.p.")
        if h(m) > 0:
            a = m
        else:
            b = m
    print("Newton a partir de 0 (iterado e erro em pontos percentuais)")
    x = D(0)
    for k in range(5):
        print(f"  i_{k} = {x * 100:.8f}%  erro {abs(x - raiz) * 100:.1e}")
        x_novo = x - h(x) / dh(x)
        assert k == 0 or x_novo >= x
        x = x_novo
    a, b = D(0), D("0.1")
    for _ in range(150):
        m = (a + b) / 2
        if P * (1 + phi(m, n - 1)) - PV > 0:
            a = m
        else:
            b = m
    print(f"Primeira parcela no ato: {a * 100:.2f}% a.m.; {((1 + a) ** 12 - 1) * 100:.1f}% a.a.")

    u, taxa = D("0.005"), D("1.01")
    print(f"Price C1, saldo arredondado todo mês: cota R$ {u * (taxa ** 120 - 1) / (taxa - 1):.2f}")
    pv, i, nn = D(10000), D("0.01"), 120
    pmt = pv * i / (1 - (1 + i) ** (-nn))
    exato, arred, maior = pv, pv, D(0)
    for _ in range(nn):
        exato = exato * (1 + i) - pmt
        arred = (arred * (1 + i) - pmt).quantize(D("0.01"), ROUND_HALF_UP)
        maior = max(maior, abs(arred - exato))
    print(f"  simulação: maior diferença R$ {maior:.2f}; saldo final R$ {arred}")
    print(f"Banco, 30 dias: cota {D('0.5') * (taxa ** 30 - 1) / (taxa - 1):.1f} centésimos")
    x = 10000
    for _ in range(30):
        x = (x * 101 + 50) // 100
    print(f"  100 moedas: app {x / 100:.2f}; exato {D(10000) * taxa ** 30 / 100:.4f}")
    x, dias = 10000, 0
    while x < 20000:
        x, dias = (x * 101 + 50) // 100, dias + 1
    print(f"  100 moedas dobram em {dias} dias de uso")
    print("Dívida com pagamentos abaixo dos juros: 800 + 200 x 1,1^12 =",
          f"{D(800) + 200 * D('1.1') ** 12:.2f}")


if __name__ == "__main__":
    main()
