"""Módulo IV (Olimpíadas): banco de questões, questões de dois níveis e progresso.

Lógica sem dependência do Kivy, para poder ser testada fora do aplicativo
(conferencia/test_olimpiadas.py). As telas (screens/desafios.py) só leem e
mostram o que estas funções devolvem.

Questões de dois níveis (TREAGUST, 1988): o estudante escolhe a alternativa e,
em seguida, a razão que a sustenta. O resultado distingue três casos:
  - "completa": alternativa e justificativa corretas;
  - "sem_justificativa": alternativa correta sustentada por uma razão equivocada
    (o caso que o professor precisa enxergar);
  - "errada": alternativa incorreta.
"""
import json
import os
import random
import tempfile

PASTA_APP = os.path.dirname(os.path.abspath(__file__))
CAMINHO_BANCO = os.path.join(PASTA_APP, "data", "desafios_olimpicos.json")
NOME_ARQUIVO_PROGRESSO = "olimpiadas.json"

LETRAS = "ABCDE"
MOEDAS_POR_QUESTAO = 10
CAMPOS_OBRIGATORIOS = ("id", "competicao", "fonte", "tema", "enunciado",
                       "alternativas", "correta", "justificativas",
                       "justificativa_correta", "dica", "retorno")
GABARITOS = {
    "oficial": "Gabarito oficial da prova",
    "resolvido": "Resolução conferida pelo AlgoFin",
    "autoral": "Problema autoral do AlgoFin",
}


def letra(indice):
    """0 -> 'A', 1 -> 'B', ..."""
    return LETRAS[indice]


# ---------------------------------------------------------------------------
# Banco de questões
# ---------------------------------------------------------------------------
def validar_banco(dados):
    """Devolve a lista de problemas encontrados (lista vazia = banco válido)."""
    erros = []
    if not isinstance(dados, dict):
        return ["o banco deve ser um objeto JSON"]
    competicoes = dados.get("competicoes")
    questoes = dados.get("questoes")
    if not isinstance(competicoes, list) or not competicoes:
        erros.append("lista 'competicoes' ausente ou vazia")
        competicoes = []
    if not isinstance(questoes, list) or not questoes:
        erros.append("lista 'questoes' ausente ou vazia")
        questoes = []
    ids_comp = set()
    for c in competicoes:
        if not isinstance(c, dict) or not c.get("id") or not c.get("nome"):
            erros.append(f"competição inválida: {c!r}")
            continue
        ids_comp.add(c["id"])
    vistos = set()
    for n, q in enumerate(questoes, start=1):
        if not isinstance(q, dict):
            erros.append(f"questão {n}: não é um objeto")
            continue
        rotulo = q.get("id", f"#{n}")
        faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in q]
        if faltando:
            erros.append(f"{rotulo}: campos ausentes {faltando}")
            continue
        if q["id"] in vistos:
            erros.append(f"{rotulo}: id repetido")
        vistos.add(q["id"])
        if q["competicao"] not in ids_comp:
            erros.append(f"{rotulo}: competição desconhecida {q['competicao']!r}")
        alts = q["alternativas"]
        if (not isinstance(alts, list) or not 2 <= len(alts) <= len(LETRAS)
                or not all(isinstance(a, str) and a.strip() for a in alts)):
            erros.append(f"{rotulo}: alternativas inválidas")
        elif len(set(alts)) != len(alts):
            erros.append(f"{rotulo}: alternativas repetidas")
        elif (not isinstance(q["correta"], int) or isinstance(q["correta"], bool)
              or not 0 <= q["correta"] < len(alts)):
            erros.append(f"{rotulo}: índice da alternativa correta fora da lista")
        justs = q["justificativas"]
        if (not isinstance(justs, list) or len(justs) < 2
                or not all(isinstance(j, str) and j.strip() for j in justs)):
            erros.append(f"{rotulo}: justificativas inválidas")
        elif (not isinstance(q["justificativa_correta"], int)
              or not 0 <= q["justificativa_correta"] < len(justs)):
            erros.append(f"{rotulo}: índice da justificativa correta fora da lista")
        for campo in ("enunciado", "dica", "retorno", "fonte", "tema"):
            if not isinstance(q[campo], str) or not q[campo].strip():
                erros.append(f"{rotulo}: campo '{campo}' vazio")
        partes = [q.get("enunciado"), q.get("dica"), q.get("retorno")]
        partes += alts if isinstance(alts, list) else []
        partes += justs if isinstance(justs, list) else []
        texto = " ".join(p for p in partes if isinstance(p, str))
        if "[" in texto or "]" in texto:
            erros.append(f"{rotulo}: colchetes conflitam com a marcação do Kivy")
        if q.get("gabarito", "oficial") not in GABARITOS:
            erros.append(f"{rotulo}: tipo de gabarito desconhecido")
    return erros


class Banco:
    """Banco de questões já validado."""

    def __init__(self, dados):
        erros = validar_banco(dados)
        if erros:
            raise ValueError("banco de questões inválido: " + "; ".join(erros[:5]))
        self.competicoes = list(dados["competicoes"])
        self.questoes = list(dados["questoes"])
        self._por_id = {q["id"]: q for q in self.questoes}

    def __len__(self):
        return len(self.questoes)

    def competicao(self, id_competicao):
        for c in self.competicoes:
            if c["id"] == id_competicao:
                return c
        raise KeyError(id_competicao)

    def da_competicao(self, id_competicao=None):
        """Questões de uma competição, na ordem do banco (None = todas)."""
        if id_competicao is None:
            return list(self.questoes)
        return [q for q in self.questoes if q["competicao"] == id_competicao]

    def por_id(self, id_questao):
        return self._por_id[id_questao]

    def tem(self, id_questao):
        return id_questao in self._por_id


def carregar_banco(caminho=CAMINHO_BANCO):
    """Lê e valida o banco. Levanta OSError ou ValueError se houver problema."""
    with open(caminho, "r", encoding="utf-8") as f:
        return Banco(json.load(f))


# ---------------------------------------------------------------------------
# Avaliação de dois níveis
# ---------------------------------------------------------------------------
def avaliar(questao, alternativa, justificativa):
    """Classifica a resposta: 'completa', 'sem_justificativa' ou 'errada'.

    `alternativa` e `justificativa` são índices na ordem do banco."""
    if alternativa != questao["correta"]:
        return "errada"
    if justificativa != questao["justificativa_correta"]:
        return "sem_justificativa"
    return "completa"


class Rodada:
    """Percurso por uma lista de questões, uma de cada vez.

    Etapas de cada questão: 'alternativa' -> 'justificativa' -> 'retorno'.
    As justificativas são mostradas em ordem embaralhada (a correta não fica
    sempre no mesmo lugar)."""

    def __init__(self, questoes, rng=None):
        if not questoes:
            raise ValueError("rodada sem questões")
        self.questoes = list(questoes)
        self.indice = 0
        self._rng = rng or random.Random()
        self._preparar()

    # estado da questão atual
    def _preparar(self):
        self.etapa = "alternativa"
        self.alternativa = None
        self.justificativa = None
        self.resultado = None
        self.solucao_vista = False
        n = len(self.questao["justificativas"])
        self.ordem_justificativas = list(range(n))
        self._rng.shuffle(self.ordem_justificativas)

    @property
    def questao(self):
        return self.questoes[self.indice]

    @property
    def total(self):
        return len(self.questoes)

    @property
    def eh_ultima(self):
        return self.indice == len(self.questoes) - 1

    def justificativas_exibidas(self):
        """Lista de (texto, índice no banco), na ordem em que aparecem na tela."""
        textos = self.questao["justificativas"]
        return [(textos[i], i) for i in self.ordem_justificativas]

    def escolher_alternativa(self, indice):
        if self.etapa != "alternativa":
            raise RuntimeError("a alternativa já foi escolhida")
        if not 0 <= indice < len(self.questao["alternativas"]):
            raise IndexError(indice)
        self.alternativa = indice
        self.etapa = "justificativa"

    def escolher_justificativa(self, indice_banco):
        if self.etapa != "justificativa":
            raise RuntimeError("escolha primeiro a alternativa")
        if not 0 <= indice_banco < len(self.questao["justificativas"]):
            raise IndexError(indice_banco)
        self.justificativa = indice_banco
        self.resultado = avaliar(self.questao, self.alternativa, indice_banco)
        self.etapa = "retorno"
        return self.resultado

    def ver_solucao(self):
        self.solucao_vista = True
        self.etapa = "retorno"

    def tentar_de_novo(self):
        self._preparar()

    def proxima(self):
        """Avança (volta à primeira depois da última). Devolve o novo índice."""
        self.indice = (self.indice + 1) % len(self.questoes)
        self._preparar()
        return self.indice


# ---------------------------------------------------------------------------
# Progresso (arquivo próprio, separado do perfil do Código 2)
# ---------------------------------------------------------------------------
class Progresso:
    """Questões resolvidas, acertos com justificativa equivocada e soluções vistas."""

    def __init__(self, resolvidas=(), parciais=(), solucoes_vistas=()):
        self.resolvidas = set(resolvidas)
        # acertos sustentados por justificativa equivocada: ficam registrados
        # mesmo que a questão seja resolvida depois (interessa ao professor)
        self.parciais = set(parciais)
        self.solucoes_vistas = set(solucoes_vistas)

    def registrar(self, id_questao, resultado):
        """Registra uma resposta. Devolve True se a questão foi resolvida
        (alternativa e justificativa corretas) pela primeira vez."""
        if resultado == "completa":
            novo = id_questao not in self.resolvidas
            self.resolvidas.add(id_questao)
            return novo
        if resultado == "sem_justificativa" and id_questao not in self.resolvidas:
            self.parciais.add(id_questao)
        return False

    def registrar_solucao_vista(self, id_questao):
        self.solucoes_vistas.add(id_questao)

    def resolvidas_em(self, questoes):
        return sum(1 for q in questoes if q["id"] in self.resolvidas)

    def como_dict(self):
        return {"resolvidas": sorted(self.resolvidas),
                "parciais": sorted(self.parciais),
                "solucoes_vistas": sorted(self.solucoes_vistas)}

    @classmethod
    def de_dict(cls, dados):
        if not isinstance(dados, dict):
            raise ValueError("formato inválido")
        listas = []
        for chave in ("resolvidas", "parciais", "solucoes_vistas"):
            valor = dados.get(chave, [])
            if not isinstance(valor, list):
                raise ValueError(f"'{chave}' deve ser uma lista")
            listas.append([v for v in valor if isinstance(v, str)])
        return cls(*listas)


def carregar_progresso(caminho):
    """Devolve (progresso, aviso). Arquivo ausente: progresso vazio, sem aviso.
    Arquivo ilegível: progresso vazio e um aviso para o estudante."""
    if not os.path.exists(caminho):
        return Progresso(), ""
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            return Progresso.de_dict(json.load(f)), ""
    except (OSError, ValueError):
        return Progresso(), ("Não foi possível ler o progresso das olimpíadas; "
                             "começamos de novo.")


def salvar_progresso(caminho, progresso):
    """Gravação atômica (arquivo temporário + os.replace). Devolve True/False."""
    temporario = None
    try:
        pasta = os.path.dirname(caminho) or "."
        os.makedirs(pasta, exist_ok=True)
        fd, temporario = tempfile.mkstemp(dir=pasta, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(progresso.como_dict(), f, ensure_ascii=False, indent=2)
        os.replace(temporario, caminho)
        return True
    except OSError:
        if temporario and os.path.exists(temporario):
            try:
                os.remove(temporario)
            except OSError:
                pass
        return False


def relatorio_professor(banco, progresso):
    """Texto simples para a avaliação formativa: resolvidas por competição e
    acertos sustentados por justificativas equivocadas."""
    linhas = []
    for c in banco.competicoes:
        qs = banco.da_competicao(c["id"])
        linhas.append(f"{c['nome']}: {progresso.resolvidas_em(qs)} de {len(qs)} resolvidas")
    parciais = [banco.por_id(i) for i in sorted(progresso.parciais) if banco.tem(i)]
    linhas.append("")
    if parciais:
        linhas.append("Alternativa certa, mas justificativa equivocada "
                      "(vale retomar em sala):")
        for q in parciais:
            depois = " - resolvida depois" if q["id"] in progresso.resolvidas else ""
            linhas.append(f"- {q['fonte']} ({q['tema']}){depois}")
    else:
        linhas.append("Nenhum acerto com justificativa equivocada registrado.")
    vistas = [i for i in sorted(progresso.solucoes_vistas)
              if banco.tem(i) and i not in progresso.resolvidas]
    if vistas:
        linhas.append("")
        linhas.append(f"Soluções consultadas sem resolver: {len(vistas)}")
    return "\n".join(linhas)


def resumo_progresso(caminho_progresso, caminho_banco=CAMINHO_BANCO):
    """(resolvidas, total) para a tela inicial, sem montar o banco inteiro.
    Em caso de erro de leitura, devolve (0, 0)."""
    try:
        with open(caminho_banco, "r", encoding="utf-8") as f:
            ids = {q["id"] for q in json.load(f)["questoes"]}
    except (OSError, ValueError, KeyError, TypeError):
        return 0, 0
    progresso, _ = carregar_progresso(caminho_progresso)
    return len(progresso.resolvidas & ids), len(ids)


def texto_resumo(resolvidas, total):
    """Frase do cartão do Módulo IV na tela inicial."""
    if not total:
        return "Questões de olimpíadas em dois níveis: alternativa e justificativa."
    return (f"{total} questões de OLITEF, OBMF e Bebras, em dois níveis: alternativa "
            f"e justificativa. {resolvidas} de {total} resolvidas.")
