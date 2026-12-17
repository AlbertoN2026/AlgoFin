"""Endereços dos materiais de apoio do AlgoFin (PDFs no Google Drive do autor,
compartilhados como "qualquer pessoa com o link"). Ficam num só lugar para que
uma troca de arquivo não exija procurar links espalhados pelas telas."""


def _drive(id_arquivo):
    return f"https://drive.google.com/file/d/{id_arquivo}/view?usp=sharing"


GUIA_ESTUDANTE = _drive("1pkXMs4Zajl4ipNrTSj_JmFH2VcwYxgqC")
MATERIAL_MODULO_I = _drive("1wumjhmoVwc4k_vpK9fxP_KLsLz0jPHwV")
GUIA_JUROS = _drive("1q0BBVIQBe0oijaN3paxsF3VWts2Sn9gi")
GUIA_SAC = _drive("1W5A33Hr8TEyjbDE_LXiAITLpgrltDzEB")

# (ícone, título, descrição, endereço) — na ordem em que aparecem na tela
MATERIAIS = (
    ("book-open-page-variant-outline", "Guia do Estudante",
     "Como o aplicativo está organizado, combinados de uso e as habilidades do "
     "Pensamento Computacional.", GUIA_ESTUDANTE),
    ("puzzle-outline", "Material teórico do Módulo I",
     "Orçamento, consumo, porcentagens e os pilares do Pensamento Computacional.",
     MATERIAL_MODULO_I),
    ("chart-line", "Guia de Juros",
     "Juros simples e compostos para o Ensino Fundamental.", GUIA_JUROS),
    ("table-large", "Guia de Amortização (SAC)",
     "Como ler a tabela do SAC: amortização, juros e saldo devedor.", GUIA_SAC),
)
