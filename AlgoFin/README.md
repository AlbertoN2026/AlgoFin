# AlgoFin

Aplicativo educacional de Matemática Financeira com Pensamento Computacional para os anos finais do Ensino Fundamental. Os modelos de juros e de amortização (SAC e Price) são executados passo a passo e mostrados em tabelas que o estudante pode ler e prever.

Produto educacional da dissertação *Aplicativo Educacional Integrado para o Ensino do Pensamento Computacional e da Educação Financeira nos Anos Finais do Ensino Fundamental*, de Alberto Nairo Silva de Araújo (Mestrado Profissional em Matemática Aplicada e Computacional, IMECC/Unicamp, 2026), orientada pelo Prof. Dr. Arlane Manoel Silva Vieira.

## Módulos

- **Módulo I – Poupança e Pensamento Computacional (6º e 7º anos):** Poupança Interativa (montagem, com blocos, do algoritmo que junta dinheiro até uma meta) e 9 fases: organização financeira, orçamento, consumo, porcentagens, algoritmos, padrões, decomposição, abstração e desafios de lógica no estilo Bebras.
- **Módulo II – Juros e Descontos (8º ano):** simulador de juros com a evolução mês a mês (simples × compostos), conversor de taxas, descontos (inclusive sucessivos), inflação e decisões; a fase 9 traz questões reais da OLITEF e da OBMF.
- **Módulo III – Juros e Amortização (9º ano):** tabelas do SAC e do Price, juros compostos, equivalência de capitais, laços e condicionais (imposto de renda com as regras de 2026).
- **Módulo IV – Desafios de Olimpíadas:** 40 questões, 34 delas de provas reais (OLITEF 2024 e 2025, OBMF 2025.2 e Desafio Bebras 2023 e 2024), com a fonte de cada uma, em formato de dois níveis: o estudante escolhe a alternativa e, depois, a razão que a sustenta. Há simulado, progresso salvo no aparelho e um relatório para o professor com os acertos sustentados por justificativas equivocadas.
- **Tutor IA:** apoio com perguntas, sem entregar a resposta pronta.
- **Materiais de apoio:** Guia do Estudante, material teórico do Módulo I e guias de juros e de amortização (PDF).

### Questões de olimpíadas

O banco fica em `data/desafios_olimpicos.json` (formato descrito em `olimpiadas.py`). Os textos das provas (enunciados e alternativas) foram reescritos para uso educacional, com os dados e os gabaritos preservados; cada questão indica a olimpíada, o ano, o nível e o número. Em duas questões da OBMF, uma alternativa foi ajustada porque, na prova, também era verdadeira (o ajuste está anotado na própria questão). Gabaritos: oficiais nas questões da OLITEF; nas da OBMF e do Bebras (cujos arquivos não trazem gabarito), resolvidos e conferidos por teste automatizado (`conferencia/test_olimpiadas.py`). Para acrescentar uma questão, copie um item do JSON, preencha todos os campos e rode os testes: o validador recusa ids repetidos, índices fora da lista e colchetes (que quebram a marcação do Kivy).

## Como executar no computador

Requer Python 3.10 ou mais recente.

```
pip install kivy==2.3.0 kivymd==1.1.1 requests
python main.py
```

## Tutor IA: chave de acesso

A chave da API do Gemini **não** fica no código. O arquivo `config_segura.py` procura a chave nesta ordem:

1. variável de ambiente `ALGOFIN_API_KEY`;
2. arquivo `.env` na pasta do projeto (copie `.env.example` para `.env` e cole a chave);
3. arquivo `tutor.cfg` na pasta de dados do aplicativo, no aparelho.

No aparelho, o professor toca no ícone de chave, no alto da tela do Tutor IA, cola a chave e toca em **Salvar**; a chave fica gravada só naquele aparelho (arquivo `tutor.cfg`) e não aparece na tela. O mesmo diálogo tem o botão **Remover**.

Sem chave, o tutor mostra um aviso e o restante do aplicativo funciona normalmente. Os arquivos `.env` e `tutor.cfg` estão no `.gitignore` e nunca devem ser enviados ao repositório.

## Conferência dos cálculos

As funções de cálculo do aplicativo ficam em `modelo_financeiro.py`, sem dependência do Kivy. Na raiz do repositório:

```
python -m unittest discover -s conferencia -p "test_*.py" -v
```

O teste `conferencia/test_modelo_app.py` compara todas as linhas das tabelas do SAC e do Price exibidas pelo aplicativo, nos cenários C1 a C5, com a implementação de referência exata (`conferencia/motor_referencia.py`). Desde a v1.3:

- `test_olimpiadas.py` valida o banco do Módulo IV e refaz, em aritmética exata, o cálculo de cada questão com contas;
- `test_modelo_v13.py` confere a evolução mês a mês (Tabela 6 da dissertação) e o imposto de renda de 2026;
- `test_estrutura_app.py` confere, sem o Kivy, a sintaxe dos .py e dos .kv, o registro das telas, os destinos de navegação e os ids;
- `test_telas_simuladas.py` abre todas as telas com um Kivy simulado, percorre o Módulo IV como um estudante e joga os três jogos da v1.4;
- `test_jogos.py` confere a lógica dos jogos: juros por dia de uso do cofre e da dívida (em centésimos de moeda), mês da ultrapassagem na Corrida dos Juros (frações exatas, com conferência independente por logaritmos) e pontuação do Duelo.

## Como gerar o APK

Na aba **Actions** do GitHub, execute o fluxo **Compilar APK AlgoFin**. O APK fica disponível para download como artefato da execução.

Para gerar imagens das telas (as figuras da dissertação), execute o fluxo **Capturar telas do AlgoFin**; as imagens ficam no artefato **AlgoFin-capturas** (script `conferencia/capturar_telas.py`).

## Versões

- **v1.4** — jogos, com o mesmo visual da v1.3 (paleta, cartões e transições não mudaram):
  - **Banco AlgoFin**: as moedas ganhas nas fases e nas olimpíadas podem ir para um cofre que rende juros compostos de 1% a cada dia de uso do aplicativo; o empréstimo (até 50 moedas) cobra 5% por dia de uso. A tela mostra a fórmula, a projeção para 7 e 30 dias, o tempo para dobrar e o extrato. Valores em centésimos de moeda, com arredondamento ao centésimo a cada dia;
  - **Corrida dos Juros**: um capital a juros simples (taxa maior) contra o mesmo capital a juros compostos (taxa menor), em 10 cenários; o estudante dá um palpite sobre o mês da ultrapassagem e acompanha a corrida mês a mês; o resultado traz a tabela em torno da ultrapassagem e a explicação (progressão aritmética contra geométrica). Cada cenário dá moedas uma única vez;
  - **Duelo no mesmo celular**: dois estudantes se alternam respondendo questões reais de olimpíadas em dois níveis, sem internet; em cada rodada, os dois recebem questões da mesma olimpíada. Pontuação 2/1/0; o duelo não altera o progresso do Módulo IV nem dá moedas;
  - os dados dos jogos ficam em `jogos.json` (gravação atômica), separado do perfil e do progresso das olimpíadas; seção "Jogos" na tela inicial e no menu lateral;
  - 139 testes automatizados (antes 118).
- **v1.3** — reorganização do Módulo IV e revisão geral (os cálculos das tabelas do SAC e do Price não mudaram):
  - Módulo IV com questões reais de olimpíadas (OLITEF, OBMF e Bebras), fonte citada, questões de dois níveis (alternativa + justificativa), simulado, progresso salvo (`olimpiadas.json`) e relatório para o professor; a fase 9 do Módulo II passa a usar o mesmo banco;
  - novo visual: paleta verde-petróleo e coral, sem logotipo (`tema.py`, `icone.png`, `presplash.png`), tela inicial com o progresso de cada módulo, fases com título, situação e cadeado, nomes dos módulos uniformizados, menu lateral com todos os módulos, tela "Materiais de apoio";
  - desempenho: as telas são criadas sob demanda (antes, as 40 telas e os 40 arquivos .kv eram montados na abertura); a sombra animada em laço dos balões (21 telas) foi retirada e as animações param ao sair da tela; transições de 0,22 s; logotipo de 2048 px (4,4 MB) retirado;
  - botão "voltar" do Android volta à tela anterior em vez de fechar o aplicativo;
  - alterações propostas na dissertação (Seção 5.3.2): evolução mês a mês no simulador de juros e descontos sucessivos na fase de descontos;
  - correções de conteúdo: valores errados em mensagens (juros do Price, juros em 26 anos, idade na simulação de aposentadoria, rendimento da simulação de investimentos), sequência de juros compostos com aportes (464,10), tarefa de lógica com ciclo de dívidas impossível, alternativa ambígua da questão 26 da OBMF, conceito de risco sistêmico, questões autorais rotuladas como de olimpíadas, tabela do imposto de renda desatualizada (agora com as regras de 2026), fase 10 do Módulo III que não registrava a conclusão, fase de consumo concluída mesmo descartando itens essenciais;
  - link quebrado do guia do SAC corrigido; materiais centralizados em `links.py`; perfil salva o que foi digitado ao sair; tutor envia só as últimas mensagens;
  - 118 testes automatizados (antes 32), inclusive a conferência dos gabaritos e a execução de todas as telas com um Kivy simulado.
- **v1.2-defesa** — ajustes encontrados ao aplicar o roteiro de verificação no aparelho (os cálculos não mudaram):
  - perfil: o teclado não abria para editar nome, escola e turma no Android (o Kivy deixa "não focável" o campo criado como somente leitura);
  - símbolos ausentes na fonte do aplicativo (seta e emojis) apareciam como quadrados; o tutor também remove esses símbolos e as crases das respostas;
  - "em 1 mês" no título da tabela; painéis de resultado das fases Juros Simples e Descontos sem sobreposição de textos;
  - tutor: confirmação após salvar a chave; texto do diálogo da chave dentro do campo;
  - material teórico próprio para a fase 1 do Módulo I.
- **v1.1-defesa** — correções após a conferência descrita na dissertação:
  - valores em reais no padrão brasileiro (R$ 1.234,56) em todas as telas, com arredondamento ao centavo meio para cima, inclusive nos empates exatos (cenário C5);
  - tabelas do SAC e do Price com as cinco colunas visíveis no celular e paginação em português ("Meses 1 a 12 de 120");
  - simulador de juros que aceita vírgula decimal e ponto de milhar e orienta o estudante quando a entrada é inválida; rótulos "Taxa (% ao mês)";
  - conversor de taxas equivalentes (mensal ↔ anual);
  - perfil e progresso com valores padrão, gravação atômica e aviso quando a leitura ou a gravação falham; moedas da Poupança Interativa salvas no perfil;
  - Poupança Interativa: aceita qualquer ordem que respeite as dependências entre os blocos, mostra a execução mês a mês, explica o erro de ordem, botão de desfazer e confirmação antes de apagar;
  - Módulo IV: retorno que explica cada resposta correta, novos desafios sobre inflação e taxas equivalentes;
  - Tutor IA: chave configurada pelo professor no aparelho; mensagem clara sem internet (antes, o aplicativo fechava); botão de envio inteiro visível;
  - textos revistos para o português do Brasil.
- **v1.0-defesa** — versão sem credenciais no código, publicada em 14/10/2026.

## Licença

Código distribuído sob a licença MIT (arquivo `LICENSE`).
