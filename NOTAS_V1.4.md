# AlgoFin v1.4 — jogos

A v1.4 acrescenta três jogos ao AlgoFin sem mudar o visual da v1.3: a paleta
(`tema.py`), os cartões, as transições e as telas existentes ficaram como estavam.
Os cálculos das tabelas do SAC e do Price e o Módulo IV também não mudaram.

## 1. O que entrou

| Jogo | Conteúdo matemático | Processo do Pensamento Computacional |
|---|---|---|
| **Banco AlgoFin** | Juros compostos: o cofre rende 1% a cada dia de uso; o empréstimo cobra 5%. Projeção para 7 e 30 dias, tempo para dobrar, arredondamento ao centésimo | Algoritmo iterativo (um passo por dia de uso: saldo = saldo × 1,01) |
| **Corrida dos Juros** | Juros simples (progressão aritmética) contra juros compostos (progressão geométrica); mês da ultrapassagem | Previsão antes da execução; algoritmo com laço e condição de parada |
| **Duelo no mesmo celular** | Questões reais de olimpíadas em dois níveis (alternativa e justificativa) | Justificar a resposta; comparar raciocínios |

Detalhes que importam para o professor:

- **Moedas.** A carteira são as moedas que o estudante já ganhava (fases e olimpíadas).
  No Banco elas passam a render; a Corrida dá moedas só na primeira corrida de cada
  cenário (15 pelo palpite exato, 8 até 2 meses de diferença, 3 até 5 meses). O Duelo
  não dá moedas e não altera o progresso do Módulo IV, porque as questões são
  respondidas em dupla.
- **Dia de uso.** Os juros do cofre e da dívida são aplicados uma vez em cada nova data
  em que o aplicativo é aberto; os dias sem uso não contam e, se o relógio do aparelho
  voltar no tempo, nada acontece. A tela avisa que, na poupança de verdade, o
  rendimento é mensal e bem menor.
- **Arredondamento.** O cofre guarda centésimos de moeda (números inteiros) e
  arredonda ao centésimo a cada dia, como um banco faz com centavos. Com menos de meia
  moeda, o juro do dia arredonda para zero e o saldo não cresce; a tela explica isso.
- **Corrida.** Os 10 cenários vão da ultrapassagem no mês 5 (12% simples contra 10%
  compostos) à do mês 40 (3% contra 2%). As contas usam frações exatas; a corrida
  continua 3 meses depois da ultrapassagem.
- **Duelo.** Em cada rodada, os dois jogadores recebem questões diferentes da mesma
  olimpíada. Pontuação: 2 (alternativa e justificativa corretas), 1 (alternativa
  correta com justificativa equivocada), 0 (errada); desempate pelo número de questões
  completas.
- **Arquivo.** Os dados dos jogos ficam em `jogos.json` (gravação atômica), separado do
  perfil (`user_data.json`) e do progresso das olimpíadas (`olimpiadas.json`).

## 2. Arquivos

Novos: `AlgoFin/jogos.py` (lógica, sem Kivy), `AlgoFin/screens/banco.py`,
`corrida.py`, `duelo.py`, `jogos_comum.py`, `AlgoFin/kv/banco.kv`, `corrida.kv`,
`duelo.kv`, `conferencia/test_jogos.py`, este arquivo.

Alterados: `main.py` (três telas no registro, três itens no menu lateral, resumo do
cofre na abertura), `kv/inicial.kv` (seção "Jogos"), `kv/componentes.kv` (cartão
`JogoCard`, no formato do cartão "Materiais de apoio"), `kv/sobre.kv` (versão 1.4),
`buildozer.spec` (versão 1.4), `conferencia/test_telas_simuladas.py` e
`conferencia/test_estrutura_app.py` (testes dos jogos), `README.md`.

## 3. Testes

139 testes automatizados (antes 118), todos aprovados. Os novos conferem:

- o cofre e a dívida dia a dia, inclusive o arredondamento, o troco do pagamento e a
  leitura de um arquivo corrompido;
- o tempo para dobrar calculado pelo aplicativo (70 dias de uso) contra a fórmula
  fechada, o menor n com 1,01ⁿ ≥ 2;
- o mês da ultrapassagem de cada cenário, por frações exatas e, de forma independente,
  por logaritmos, e que os juros compostos não perdem mais a liderança depois dele;
- o Duelo jogado do começo ao fim nas telas, com o placar, a cor da vez e o resultado.

O Kivy não está disponível no ambiente onde a v1.4 foi preparada; o desenho das telas
precisa ser conferido no aparelho (roteiro abaixo).

## 4. Roteiro de conferência no aparelho (v1.4)

| Item (Tabela 24) | O que fazer | Esperado | Situação |
|---|---|---|---|
| F30 | Abrir o aplicativo e o menu lateral | Seção "Jogos" com três cartões; o do Banco mostra o saldo do cofre; os três jogos no menu | a conferir |
| F31 | Banco: depositar 10 moedas | Carteira diminui 10; cofre aumenta 10; retorno verde; botões cabem na largura | a conferir |
| F32 | Banco: abrir o aplicativo no dia seguinte | Cofre rende 1%; extrato registra o rendimento | a conferir |
| F33 | Banco: pegar 10 moedas emprestadas e pagar | Dívida aparece no cartão e some após o pagamento; troco vai para o cofre | a conferir |
| F34 | Corrida: dar um palpite e largar | Carros deslizam; botões travados durante a corrida; resultado e explicação aparecem | a conferir |
| F35 | Corrida: sair no meio e voltar | A corrida recomeça, sem prêmio | a conferir |
| F36 | Duelo: digitar os nomes e jogar 3 rodadas | Teclado abre; cor do placar muda a cada vez; botão "PASSAR PARA ..." cabe | a conferir |
| F37 | Duelo: botão voltar do Android no meio da partida | Pede confirmação antes de sair | a conferir |
| F38 | Fechar o aplicativo por completo e reabrir | Cofre, dívida e corridas premiadas mantidos | a conferir |

## 5. Capturas das telas para a dissertação

As figuras do Capítulo 5 foram feitas na v1.2-defesa. Para trocá-las por capturas
da v1.4, há um fluxo próprio no GitHub:

1. Na aba **Actions**, escolha **Capturar telas do AlgoFin** e clique em **Run workflow**.
2. Ao terminar (alguns minutos), baixe o artefato **AlgoFin-capturas** no fim da página da execução.

O fluxo abre o aplicativo de verdade (Kivy 2.3.0 e KivyMD 1.1.1) numa tela virtual de
360 x 640, com dados de exemplo numa pasta temporária, e grava cada tela ampliada três
vezes (1080 x 1920), além de `capturas.log`. O mesmo script roda num computador com o
Kivy instalado: `python conferencia/capturar_telas.py capturas`.

## 6. Para a dissertação

A dissertação descreve a v1.4 na Seção 5.3.5 (Jogos), nas linhas novas da Tabela 8,
na Seção 6.2 (139 testes), na Tabela 20 (`test_jogos.py`) e no roteiro de conferência
da Tabela 24 (itens F30 a F38, "a conferir" até a verificação no aparelho).
