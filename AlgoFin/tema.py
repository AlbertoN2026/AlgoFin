"""Paleta e medidas do AlgoFin (v1.3; mantidas na v1.4).

Paleta verde-petróleo e coral, sem logotipo. As cores ficam num só lugar para
que todas as telas usem os mesmos tons: nos arquivos .kv, use
``#:import T tema`` e escreva, por exemplo, ``md_bg_color: T.FUNDO``; nos
arquivos .py, use ``import tema as T``.
Sem dependência do Kivy (pode ser importado pelos testes).
"""

# Cores principais (RGBA, de 0 a 1)
PRIMARIA = (0.0, 0.412, 0.361, 1)          # #00695C  verde-petróleo (Teal 800)
PRIMARIA_CLARA = (0.878, 0.949, 0.945, 1)  # #E0F2F1
SECUNDARIA = (0.149, 0.651, 0.604, 1)      # #26A69A  (Teal 400)
SECUNDARIA_CLARA = (0.698, 0.875, 0.859, 1)  # #B2DFDB
DESTAQUE = (0.957, 0.318, 0.118, 1)        # #F4511E  coral (Deep Orange 600)
DESTAQUE_CLARO = (0.984, 0.914, 0.906, 1)  # #FBE9E7
MOEDA = (0.976, 0.659, 0.145, 1)           # #F9A825  moedas e estrelas

# Superfícies e texto
FUNDO = (0.961, 0.969, 0.965, 1)           # #F5F7F6
CARTAO = (1, 1, 1, 1)
BORDA = (0.867, 0.898, 0.890, 1)           # #DDE5E3
TEXTO = (0.122, 0.165, 0.180, 1)           # #1F2A2E
TEXTO_SUAVE = (0.357, 0.420, 0.439, 1)     # #5B6B70
BRANCO = (1, 1, 1, 1)
BRANCO_SUAVE = (1, 1, 1, 0.78)
BLOQUEADO = (0.910, 0.922, 0.918, 1)
ICONE_BLOQUEADO = (0.62, 0.66, 0.65, 1)

# Estados de resposta
SUCESSO = (0.180, 0.490, 0.196, 1)         # #2E7D32
SUCESSO_CLARO = (0.910, 0.961, 0.914, 1)
ERRO = (0.776, 0.157, 0.157, 1)            # #C62828
ERRO_CLARO = (0.992, 0.925, 0.925, 1)
AVISO = (0.902, 0.318, 0.0, 1)             # #E65100
AVISO_CLARO = (1.0, 0.953, 0.878, 1)

# Uma cor por módulo (a mesma no início, no módulo e nas fases)
MODULO_1 = (0.0, 0.537, 0.482, 1)          # #00897B  verde-petróleo
MODULO_2 = (0.957, 0.318, 0.118, 1)        # #F4511E  coral
MODULO_3 = (0.369, 0.208, 0.694, 1)        # #5E35B1  roxo
MODULO_4 = (0.118, 0.533, 0.898, 1)        # #1E88E5  azul

# Cores usadas nos textos com marcação do Kivy ([color=...])
HEX_SUCESSO = "2E7D32"
HEX_ERRO = "C62828"
HEX_AVISO = "E65100"
HEX_PRIMARIA = "00695C"
HEX_SUAVE = "5B6B70"

# Paletas do KivyMD equivalentes (theme_cls)
PALETA_KIVYMD = "Teal"
TOM_KIVYMD = "800"
PALETA_DESTAQUE_KIVYMD = "DeepOrange"
TOM_DESTAQUE_KIVYMD = "600"

# Medidas
RAIO = 16
RAIO_PEQUENO = 12

# Animações: curtas, para que a navegação pareça imediata
DURACAO_TRANSICAO = 0.22
DURACAO_ENTRADA = 0.3
