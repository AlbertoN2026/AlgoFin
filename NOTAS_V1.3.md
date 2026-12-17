# AlgoFin v1.3 — o que mudou e o que atualizar na dissertação

Este documento acompanha a versão 1.3 do aplicativo. A dissertação descreve a etiqueta
**v1.2-defesa**; se a v1.3 for a versão final do produto educacional, os trechos indicados
na Seção 3 precisam ser revistos, e as capturas de tela (Figuras 1 a 7) refeitas.

Os cálculos das tabelas do SAC e do Price **não mudaram**: os testes que comparam o
aplicativo com a implementação de referência exata (cenários C1 a C5) continuam passando.

---

## 1. Resumo das mudanças

### 1.1 Módulo IV reorganizado (questões reais de olimpíadas)

| Antes (v1.2) | Agora (v1.3) |
|---|---|
| 7 questões, quase todas conceituais, com a origem “OLITEF – Caderno Oficial” sem ano nem número | 40 questões: 34 de provas reais e 6 autorais, cada uma com a fonte (olimpíada, ano, nível e número) |
| Uma lista única, percorrida em laço | Entrada por olimpíada (OLITEF, OBMF, Bebras, Desafios AlgoFin) e simulado de 5 questões sorteadas |
| O estudante escolhe a alternativa; a justificativa é dada pelo aplicativo | **Questões de dois níveis** (TREAGUST, 1988): alternativa e, depois, a razão que a sustenta; a questão só conta como resolvida com as duas corretas |
| Moedas só na sessão (repetiam ao reabrir) | Progresso salvo no aparelho (`olimpiadas.json`), moedas só na primeira resolução |
| — | **Relatório para o professor**: resolvidas por olimpíada e lista dos acertos sustentados por justificativas equivocadas |
| — | “Ver solução” (mostra a resposta sem dar moedas) e “Dica da Teoria” em todas as questões |

Fontes usadas (arquivos da pasta “Projeto AlgoFin (Dissertação)” no Drive):
OLITEF 2025 e 2024 (Nível 1, com gabarito oficial), OBMF 2025.2 (6º e 7º anos) e
Desafio Bebras Brasil 2023 e 2024 (Nível B). Os arquivos da OBMF e do Bebras não trazem
gabarito: as respostas foram resolvidas e conferidas por teste automatizado
(`conferencia/test_olimpiadas.py`).

**Direitos autorais.** As provas da OLITEF e do Bebras declaram “Direitos reservados”.
Por isso os textos (enunciados e alternativas) foram **reescritos**, com os dados e os
gabaritos preservados e a fonte citada em cada questão, coerente com a posição da
Seção 2.5 (“adapta o formato de alguns problemas”). As tarefas do Bebras que dependem de
figura não foram incluídas; nenhuma imagem das provas foi copiada. Se quiser usar os
enunciados literais, convém pedir autorização aos organizadores.

**Ajustes de conteúdo nas provas** (anotados na própria questão):
- OBMF 2025.2, questão 16: a alternativa B também era verdadeira (o empréstimo pessoal é
  de fato o mais caro, R$ 650,00); foi reescrita para ficar falsa.
- OBMF 2025.2, questão 18: a alternativa E também era verdadeira (200 Pista e 100 VIP dão
  lucro de R$ 7.400,00); o valor foi trocado para R$ 8.000,00.
- OLITEF 2024, questão 5: a prova informa R$ 2.005,75; o valor de 1.000 × 1,123⁶ é
  R$ 2.005,76 (o texto usa “cerca de R$ 2.005,76”).
- OLITEF 2024, questão 3: a narrativa original usa personagens de um filme (marca
  registrada); o texto adaptado mantém só a situação de compra.

Inventário (letra correta e tipo de gabarito):

| Fonte | Tema | Resp. | Gabarito |
|---|---|---|---|
| OLITEF 2025 · Nível 1 · Q1 | A história do dinheiro | D | oficial |
| OLITEF 2025 · Nível 1 · Q4 | Taxa Selic | B | oficial |
| OLITEF 2025 · Nível 1 · Q5 | Orçamento e investimento | C | oficial |
| OLITEF 2025 · Nível 1 · Q6 | Comparação de preços | D | oficial |
| OLITEF 2025 · Nível 1 · Q7 | Juros simples e compostos | B | oficial |
| OLITEF 2025 · Nível 1 · Q8 | Poupar para uma meta | E | oficial |
| OLITEF 2025 · Nível 1 · Q17 | Inflação e rendimento | C | oficial |
| OLITEF 2025 · Nível 1 · Q18 | Riscos dos investimentos | B | oficial |
| OLITEF 2025 · Nível 1 · Q20 | Renda variável | C | oficial |
| OLITEF 2024 · Nível 1 · Q1 | Juros compostos | D | oficial |
| OLITEF 2024 · Nível 1 · Q3 | Consumo consciente | E | oficial |
| OLITEF 2024 · Nível 1 · Q5 | Juros simples e compostos | A | oficial |
| OLITEF 2024 · Nível 1 · Q7 | Orçamento familiar | D | oficial |
| OLITEF 2024 · Nível 1 · Q8 | Planejamento de longo prazo | B | oficial |
| OLITEF 2024 · Nível 1 · Q12 | Risco de crédito | A | oficial |
| OLITEF 2024 · Nível 1 · Q13 | Risco e retorno | D | oficial |
| OBMF 2025.2 · Q1 | Impostos na nota fiscal | E | resolvido |
| OBMF 2025.2 · Q13 | Porcentagem e base de cálculo | D | resolvido |
| OBMF 2025.2 · Q14 | Ponto de equilíbrio | C | resolvido |
| OBMF 2025.2 · Q16 | Custo do crédito | C | resolvido |
| OBMF 2025.2 · Q17 | Sistemas de equações | A | resolvido |
| OBMF 2025.2 · Q18 | Expressões algébricas e lucro | C | resolvido |
| OBMF 2025.2 · Q19 | Proporcionalidade | A | resolvido |
| OBMF 2025.2 · Q21 | Divisão proporcional | B | resolvido |
| OBMF 2025.2 · Q22 | Custos de uma viagem | D | resolvido |
| OBMF 2025.2 · Q24 | Média ponderada | C | resolvido |
| OBMF 2025.2 · Q26 | Ponto de equilíbrio | D | resolvido |
| OBMF 2025.2 · Q27 | Rendimento de aplicações | B | resolvido |
| OBMF 2025.2 · Q28 | Probabilidade e desconto | C | resolvido |
| OBMF 2025.2 · Q29 | Ganho real e inflação | C | resolvido |
| OBMF 2025.2 · Q30 | Área e custo | C | resolvido |
| Bebras 2023 · Nível B · Tarefa 9 | Filas e escalonamento | C | resolvido |
| Bebras 2024 · Nível B · Tarefa 6 | Sequência de comandos | C | resolvido |
| Bebras 2024 · Nível B · Tarefa 12 | Ordenação | C | resolvido |
| Desafio AlgoFin | Inflação e poder de compra (Figura 6) | B | autoral |
| Desafio AlgoFin | Taxas equivalentes | C | autoral |
| Desafio AlgoFin | Descontos sucessivos | D | autoral |
| Desafio AlgoFin | Juros embutidos (“sem juros”) | E | autoral |
| Desafio AlgoFin | Sistema SAC (Tabela 7) | A | autoral |
| Desafio AlgoFin | Tempo para dobrar | D | autoral |

A fase 9 do Módulo II passou a usar o mesmo banco (questões da OLITEF e da OBMF). As
questões de outras fases que estavam rotuladas como “QUESTÃO OLITEF”, “OBMF” ou “OBMEP”
eram autorais e passaram a se chamar “Questão final (estilo olimpíada)”.

### 1.2 Design

- Paleta única em `AlgoFin/tema.py`: verde-petróleo (cor principal), coral (destaque) e
  fundo cinza-claro, e uma cor por módulo (I verde-petróleo, II coral, III roxo, IV azul),
  usada no início, no módulo e nas fases. As cores que estavam escritas por extenso nas
  telas (azul-claro, cinzas, amarelo-claro) passaram a vir do tema.
- Sem logotipo: o menu lateral mostra só o nome do aplicativo; o ícone do APK é um
  gráfico de barras neutro (`icone.png`) e a tela de abertura mostra só o nome
  (`presplash.png`).
- Tela inicial: boas-vindas com moedas, acesso rápido (Poupança Interativa, Simulador de
  Juros, Olimpíadas, Tutor) e um cartão por módulo com público, descrição e barra de
  progresso.
- Telas dos módulos: cabeçalho com progresso, atividade sempre disponível (Poupança
  Interativa no Módulo I; simulador e tabelas nos Módulos II e III) e fases com número,
  título, situação (bloqueada, disponível, concluída) e cadeado. O título da fase aparece
  mesmo bloqueada (antes: “??? (Conclua a Fase 1)”).
- Nomes dos módulos uniformizados no aplicativo (item 9 da Tabela 11): Módulo I –
  Poupança e Pensamento Computacional; II – Juros e Descontos; III – Juros e Amortização;
  IV – Desafios de Olimpíadas. O menu lateral passou a listar todos os módulos.
- Nova tela “Materiais de apoio” com os quatro guias do AlgoFin.

### 1.3 Desempenho

- **Carregamento sob demanda.** Na v1.2, `main.py` importava as 40 telas, carregava os
  40 arquivos .kv e criava todas as telas na abertura. Agora só a tela inicial é montada;
  as demais são criadas na primeira visita (registro `TELAS` em `main.py`), e as telas
  dos módulos são preparadas em segundo plano logo após a abertura. Isso torna verdadeira
  a frase do Apêndice B.1 (“os layouts dos módulos são carregados sob demanda”).
- Animações contínuas: 21 telas animavam a sombra (elevation) do balão do robô em laço
  infinito, o que obrigava o KivyMD a redesenhar a sombra a cada quadro e deixava a
  navegação lenta nos celulares mais simples. A animação foi retirada; o balão só aparece
  com um esmaecimento de 0,3 s (antes, 0,6 s), e as animações param ao sair da tela.
- Transição entre telas mais curta (0,22 s, antes 0,4 s), e as telas preparadas em
  segundo plano esperam o fim de cada transição, para não engasgar a animação.
- Logotipo retirado (o arquivo de 2048 × 2048 px, com 4,4 MB, era carregado como
  textura no menu).
- Tutor: cada pedido envia só as 11 últimas mensagens.

### 1.4 Alterações propostas na própria dissertação, agora implementadas

- **Evolução mês a mês no simulador de juros** (Seções 5.3.2 e 7.2): abaixo do resultado,
  uma tabela com juros simples, compostos, diferença e acréscimo do mês, nos meses 0 a 3,
  nos múltiplos de 12 e no último mês. Com R$ 1.000,00 a 1% em 120 meses, reproduz a
  Tabela 6 (teste `test_modelo_v13.py`).
- **Previsão antes de executar** (Seção 7.2, em parte): campo opcional “Sua previsão do
  montante”; o aplicativo mostra a diferença e pede que o estudante a explique.
- **Questões de dois níveis no Módulo IV** com registro para o professor (Seções 2.5,
  5.3.4 e 7.2).
- **Descontos sucessivos** (Seção 5.3.2 e item F13): a fase de descontos ganhou o
  2º desconto e uma missão (R$ 100,00 com 20% e 10%: R$ 72,00, desconto de 28%).

### 1.5 Erros corrigidos

| Onde | Problema | Correção |
|---|---|---|
| Módulo III, fase 2 (Amortização) | Mensagem dizia que o Price cobra R$ 745 mil de juros (R$ 300.000,00, 1%, 360 meses) | O valor é R$ 810.901,60; o painel já mostrava o certo |
| Módulo III, fase 1 | “os outros oitocentos e poucos mil reais” | São cerca de R$ 908 mil (1.064.906,95 − 156.000,00) |
| Módulo III, fase 8 | “o dinheiro acabou aos 70 anos” | A simulação mostra 71 anos |
| Módulo II, fase 5 | “ganhou quase 230 reais” de juros | São R$ 275,33 (montante R$ 1.975,33) |
| Módulo I, fase 6 | Sequência 100, 210, 331, ? com resposta “464” | O valor é 464,10; o enunciado passou a explicar a regra (saldo × 1,10 + 100) |
| Módulo I, fase 9 | “Rota do Dinheiro” com dívidas em ciclo (A→C→B→A): nenhuma ordem resolve passando uma vez em cada banco | Cadeia sem ciclo (A deve a C, C deve a B), resposta única A, C, B |
| Módulo III, fase 9 | Questão 26 da OBMF sem a quantidade: “20x − 500 = 10x” (marcada errada) é equivalente à correta | Alternativas com a quantidade, como na prova |
| Módulo III, fase 10 | “Diversificar dilui o risco sistêmico” | Diversificar reduz o risco de cada ativo; o risco sistêmico permanece |
| Módulo III, fase 10 | A conclusão não era registrada (a fase nunca aparecia concluída) | Grava `nivel_modulo3 = 11` |
| Módulo III, fase 7 | Tabela do IR de 2024 apresentada como “o algoritmo da Receita” | Regras de 2026: tabela mensal vigente desde maio de 2025 + redução da Lei 15.270/2025, com desconto simplificado (missão nova com R$ 5.000,00) |
| Módulo I, fase 3 | Descartar um item essencial não impedia concluir a etapa | A etapa é refeita |
| Várias fases | Questões autorais rotuladas como de olimpíadas | Rótulo “estilo olimpíada” |
| Várias fases | Taxas escritas com ponto (“1.0%”, “2.0%”) e sem unidade (“taxa de 5%”) | “1% ao mês”, “5% ao mês” |
| Juros e Amortização | Link do guia do SAC apontava para um arquivo inexistente | Guia de Amortização (SAC) da pasta do projeto |
| Matérias | A tela (sem acesso pelo menu) abria uma apostila de Ensino Médio de outro autor | Tela “Materiais de apoio” com os guias do AlgoFin |
| Perfil | Voltar durante a edição descartava o que foi digitado | Salva antes de sair |
| Android | O botão “voltar” do aparelho fechava o aplicativo | Volta à tela anterior (na tela inicial, fecha) |
| Repositório | O README citava `.env.example`, que não existia | Arquivo criado |

### 1.6 Testes

De 32 para **118 testes automatizados** (todos passam; `python -m unittest discover -s
conferencia -p "test_*.py" -v`). Novos arquivos:
- `test_olimpiadas.py` (44): validação do banco, gabaritos oficiais da OLITEF, cálculo de
  cada questão refeito em aritmética exata, simulação das tarefas do Bebras, lógica de
  dois níveis, progresso e relatório;
- `test_modelo_v13.py` (9): evolução mês a mês (Tabela 6) e imposto de renda de 2026
  (inclusive o exemplo publicado pela Receita: rendimento de R$ 4.500,00, imposto zero);
- `test_estrutura_app.py` (12): sem o Kivy, confere sintaxe dos .py e .kv, nomes não
  definidos, registro das telas, destinos de navegação, ids e propriedades;
- `test_telas_simuladas.py` (14): com um Kivy simulado, abre todas as telas e percorre o
  Módulo IV como um estudante;
- `test_visual_v13.py` (7): ausência do logotipo, ícone e tela de abertura neutros,
  paleta nova (sem as cores antigas e com paletas válidas do KivyMD), constantes do tema
  existentes e importadas, e nenhuma sombra animada nas telas.

Novo fluxo `.github/workflows/testes.yml`: roda os testes a cada envio ao GitHub.

**Limite desta verificação.** O Kivy não estava disponível no ambiente onde a v1.3 foi
preparada: o desenho das telas (tamanhos, quebras de linha, cores) foi conferido só pela
leitura do código. Antes de usar com estudantes, compile o APK e aplique o roteiro da
Seção 4 deste documento.

---

## 2. Arquivos novos e alterados

Novos: `AlgoFin/olimpiadas.py`, `AlgoFin/tema.py`, `AlgoFin/links.py`,
`AlgoFin/screens/componentes.py`, `AlgoFin/screens/desafio_questao.py`,
`AlgoFin/kv/componentes.kv`, `AlgoFin/kv/desafio_questao.kv`, `AlgoFin/.env.example`,
`AlgoFin/icone.png`, `AlgoFin/presplash.png`, os cinco testes acima e
`.github/workflows/testes.yml`. Removido: `AlgoFin/logo.png`.

Reescritos: `main.py` (registro e carregamento sob demanda, botão voltar),
`data/desafios_olimpicos.json` (formato 2), `screens/desafios.py`, `kv/desafios.kv`,
`kv/inicial.kv`, `kv/modulo1.kv` a `kv/modulo3.kv`, `kv/materias.kv`, `kv/sobre.kv`,
`screens/problemasolief.py`, `screens/materias.py`.

Os Códigos 1 e 2 da dissertação continuam válidos: `simular_juros` ganhou duas linhas
(limpar e mostrar a evolução) e a persistência do perfil não mudou; o progresso do
Módulo IV fica em arquivo próprio, gravado da mesma forma (arquivo temporário +
`os.replace`).

---

## 3. Trechos da dissertação a atualizar

| Seção | Texto atual (resumo) | Sugestão |
|---|---|---|
| 2.5 | “o AlgoFin não reproduz provas de olimpíadas: adapta o formato de alguns problemas” | “o AlgoFin reúne questões de provas da OLITEF, da OBMF e do Desafio Bebras, com o texto reescrito, a fonte indicada e o gabarito preservado, e as apresenta no formato de questões de dois níveis (TREAGUST, 1988)...” |
| 5.1 e nota 1 | Módulo IV “apresenta problemas inspirados em olimpíadas”; etiqueta v1.2-defesa | “reúne 40 questões, 34 delas de provas reais...”; etiqueta v1.3 |
| 5.1, Figuras 1 e 2 | Capturas da v1.2 | Refazer as capturas |
| 5.3.2, “Limites e alterações propostas” | Simulador mostra só o valor final; descontos com um único desconto | Registrar que a v1.3 exibe a evolução mês a mês e permite dois descontos sucessivos; o limite passa a ser o número de descontos (dois) |
| 5.3.4 | “O cálculo, porém, é feito pelo estudante fora do aplicativo, que registra apenas a alternativa escolhida, e a justificativa, no formato atual, é dada pelo aplicativo” | O estudante escolhe a alternativa e a razão; o aplicativo registra os acertos com razão equivocada e os mostra ao professor. A justificativa continua sendo escolhida (e não escrita) pelo estudante: o registro escrito segue como tarefa da aula (Encontro 6) |
| 5.3.4, Figura 6 | Captura da v1.2 | Refazer (o desafio da gaveta é o primeiro dos Desafios AlgoFin) |
| Tabela 8, linha “Desafios” | Justificativa “Hoje feita pelo aplicativo; proposta de questões de dois níveis” | “Escolhida pelo estudante (dois níveis); relatório ao professor” |
| 5.3.6 | Processos “menos sustentados quando o aplicativo... registra uma alternativa (simulador de juros e Módulo IV)” | Atualizar: o Módulo IV passa a exigir a escolha da justificativa e o simulador mostra a evolução e compara a previsão |
| 6.4, Tabela 11, item 9 | Nomes uniformizados “no Guia” | Também no aplicativo (v1.3) |
| 7.2 | Recomenda evolução período a período, dois níveis e descontos sucessivos | Mover para o que foi feito; manter a previsão registrada para o professor, o guia do professor e a ponte com a programação |
| Apêndice A (Guia) | Módulos com os nomes da v1.2; “Desafios (Módulo IV): ... com a Dica da Teoria” | Nomes da v1.3; “Desafios de Olimpíadas (Módulo IV): questões reais de olimpíadas; escolha a alternativa e a razão que a justifica” |
| B.1 | “Os layouts dos módulos são carregados sob demanda” | Manter (agora é verdade) e citar o registro `TELAS` de `main.py` |
| B.4 | Persistência do perfil | Acrescentar: o progresso do Módulo IV fica em `olimpiadas.json`, com a mesma gravação atômica |
| B.7 | Divergências encontradas | Pode acrescentar a Tabela 1.5 deste documento (erros de conteúdo nas mensagens) |
| C.1 | Etiqueta v1.2-defesa, commit 2ec6671 | Nova etiqueta e commit; 118 testes |
| C.5, Tabela 24 | F13 “o desconto sucessivo não se aplica”; F19 com uma única escolha | F13 agora se aplica; F19 passa a ter duas escolhas; acrescentar os itens F24 a F27 (Seção 4) |
| Anexo A | Declaração de uso de IA | Se a v1.3 entrar no trabalho final, registrar o apoio na revisão do código e na preparação do banco de questões |

---

## 4. Roteiro de conferência no aparelho (v1.3)

Repetir os itens F01 a F23 da Tabela 24, com estas mudanças, e acrescentar:

| Item | Passos | Resultado esperado |
|---|---|---|
| F13 | Descontos: preço 100, 1º desconto 20%, 2º desconto 10% | Preço final R$ 72,00; desconto total 28% |
| F19 | Módulo IV > Desafios AlgoFin > gaveta: escolher B e a razão correta; depois uma razão errada; abrir a Dica da Teoria | Completa: retorno com R$ 47,62 e R$ 50,00 e +10 moedas; razão errada: aviso de “razão que não sustenta a resposta” |
| F24 | Módulo IV: resolver uma questão de cada olimpíada; abrir o relatório (ícone de prancheta) | Contagens por olimpíada; acertos com razão errada listados |
| F25 | Fechar e reabrir o aplicativo | Questões resolvidas e moedas mantidas; cartão do Módulo IV na tela inicial com o progresso |
| F26 | Botão “voltar” do Android em uma fase, no menu aberto e na tela inicial | Volta ao módulo; fecha o menu; na inicial, fecha o aplicativo |
| F27 | Simulador de juros: capital 1.000, taxa 1, tempo 120, previsão 2.200 | Montante R$ 3.300,39; tabela com os valores da Tabela 6; diferença de R$ 1.100,39 em relação à previsão |
| F28 | Conferir visualmente todas as telas novas (inicial, módulos, olimpíadas, materiais) em um celular pequeno | Textos sem sobreposição, cartões sem corte |
