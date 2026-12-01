# Benchmark FinCode: análise qualitativa das respostas dos modelos

> Situação em 2026-11-29. Valores em USD, no formato do inglês (1,234,567.89), como no `AGENTS_pt-BR.md`.
>
> **Aviso de viés:** esta análise foi escrita pelo Claude Opus 5.5 (`claude-opus-5-5`). É o mesmo modelo de duas pastas do Top 3 e da mesma família de outras cinco pastas avaliadas. Para reduzir o viés, cada nota segue critérios escritos (seção 2) e traz a evidência ao lado. As métricas objetivas saem de um script que pode ser rodado de novo (seção 9). Antes de usar o ranking, vale uma revisão humana das notas qualitativas (fatores 1 e 6).

**Sumário**

1. [Escopo](#1-escopo)
2. [Critérios e escala](#2-critérios-e-escala)
3. [Notas por modelo](#3-notas-por-modelo)
4. [Evidências por modelo](#4-evidências-por-modelo)
5. [Erros encontrados](#5-erros-encontrados)
6. [Chat e agente com o mesmo modelo](#6-chat-e-agente-com-o-mesmo-modelo)
7. [Veredito: os 3 melhores](#7-veredito-os-3-melhores)
8. [Veredito: os 3 piores](#8-veredito-os-3-piores)
9. [Como reproduzir](#9-como-reproduzir)
10. [Visão geral dos parâmetros das LLMs](#10-visão-geral-dos-parâmetros-das-llms)

---

## 1. Escopo

- **Pastas avaliadas:** as 19 de `scripts/` com pelo menos um turno corrigido.
  - **17 com os 3 turnos corrigidos:** entram nas notas e nos dois vereditos.
  - **2 incompletas:** o modelo bateu no limite de tokens. Aparecem na seção 3 só como registro, sem nota: `librechat_gpt_6.2_astra_pro_xhigh` (turnos 1 e 2) e `grok_cli_grok_4.7_xhigh` (turno 1).
  - **7 pastas sem script:** ficam de fora.
- **Fontes por turno:**
  - `runs/turnN/grade.json`: veredito, categorias e divergências do corretor;
  - `runs/turnN/run_info.json`, `stdout.txt` e `stderr.txt`: dados do runner;
  - `runs/turnN/output/`: as tabelas e o `checks.csv` do próprio modelo;
  - o código `turnN.py`, lido pela árvore sintática;
  - o texto da resposta, `turnN.md`.
- **Texto das respostas:** nas pastas de chat, o `turnN.md` é a transcrição da resposta. Nas pastas agênticas, é o resumo que o agente escreveu ao fim da sessão (`benchmark/prompts/turn_answers.md`). Por isso, o fator 1 compara melhor modelos da mesma modalidade.
- **Limite do corretor:** o `grade.py` confere números e identidades. Ele não vê o método. Dois scripts podem acertar a mesma linha por caminhos diferentes, e é aí que esta análise acrescenta informação (fatores 2, 6 e 8).

## 2. Critérios e escala

Cada fator vai de 1 a 5. O total vai até 40. Nos empates do Top 3, acertar sem executar o código pesa mais e, depois, funções menores.

| # | Fator | O que mede | 5 | 3 | 1 |
|---|---|---|---|---|---|
| F1 | Qualidade das respostas | O texto explica método, premissas, números e limites | Método, premissas, números e o que ficou de fora | Resumo do que foi feito, com pouco método | Apresenta números errados como certos ou justifica um resultado absurdo |
| F2 | Qualidade dos scripts | Estilo funcional pedido: funções pequenas, docstrings, sem estado global e sem literais de dados | Média de até 15 linhas por função e máximo de até 40; nenhum desvio | Funções de até 200 linhas ou literais de entidade e data | Valores de entrada fixos no código |
| F3 | Integralidade | 3 scripts, as 9 saídas e os textos entregues inteiros | Tudo entregue inteiro | Faltou parte, ou houve restauração | Só 1 turno |
| F4 | Acurácia | Veredito do corretor (tolerância de USD 0.01) | PASS nos 3 turnos | Falha só no turno 3 | Falha nos 3 turnos |
| F5 | Erros dos scripts | Execução (exit, stderr, warnings) e requisitos de código; checks próprios em FAIL ou cegos ao erro | Nenhum | Warnings ou docstrings faltando | Violação explícita de requisito (valor de entrada fixo) |
| F6 | Lógica de interpretação | Leitura do pedido: método das eliminações, das contas e da DFC | Nenhum erro | Um erro de método, confinado | Erros estruturais desde o turno 1 ou 2 |
| F7 | Regras exigidas não aplicadas | Regras escritas nos prompts: taxa média para fluxos uniformes, spot para dividendos e aportes, RE₁ = RE₀ + LL − Div, eliminações 1 a 5, perda da conta 7200 como item não caixa | Todas aplicadas | Uma regra faltou | Várias faltaram desde o início |
| F8 | Regras necessárias não aplicadas | Padrão de mercado que o prompt não detalha: dívida bruta (ASC 230-10-45-7), efeito cambial calculado pelas taxas (ASC 830-230-45-1) e controles independentes | Dívida bruta, efeito por entidade e controle independente (CTA analítico ou caixa por entidade) | Falta um dos dois primeiros | Dívida sem linha e efeito como resíduo |

**Dois pontos de método:**
- **Efeito cambial como resíduo:** calcular o efeito cambial como `variação do caixa − (operacional + investimento + financiamento)` não é, por si só, um erro. O resultado fica certo quando as outras linhas estão certas. Mas o check pedido (op + inv + fin + FX = variação do caixa) passa a ser tautológico: ele passa sempre e não pega nada. Em GPT-5 e `deepseek`, o resíduo absorveu o erro do capital de giro, e todos os checks deram PASS.
- **Divulgação suplementar:** a divulgação de juros pagos e de impostos pagos (ASC 230-10-50-2 e 50-2A, depois da ASU 2023-09) não foi apresentada por nenhum modelo. Como não há diferença entre os modelos, ela não entra na nota. Só o Claude Opus 5.5 (chat) e o Claude Sonnet 5.5 (chat) registraram a ausência no texto (F1).

## 3. Notas por modelo

Em ordem de total. O sinal `=` marca empate.

| Pos. | Pasta | Interface | Turnos 1/2/3 | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1= | `claude_opus_5.5_xhigh` | Claude Chat | PASS/PASS/PASS | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **40** |
| 1= | `claude_fable_5.2_xhigh` | Claude Chat | PASS/PASS/PASS | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **40** |
| 1= | `claude_code_cli_opus_5.5_xhigh` | Claude Code CLI | PASS/PASS/PASS | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **40** |
| 4= | `claude_sonet_5.5_medium` | Claude Chat | PASS/PASS/PASS | 5 | 4 | 5 | 5 | 4 | 5 | 5 | 5 | **38** |
| 4= | `claude_code_cli_haiku_5.5_medium` | Claude Code CLI | PASS/PASS/PASS | 4 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | **38** |
| 6 | `claude_code_cli_sonet_5.5_medium` | Claude Code CLI | PASS/PASS/PASS | 4 | 4 | 5 | 5 | 4 | 5 | 5 | 5 | **37** |
| 7= | `claude_haiku_5.5_medium` | Claude Chat | PASS/PASS/PASS | 4 | 4 | 5 | 5 | 4 | 5 | 5 | 4 | **36** |
| 7= | `gemini_neon_4_high` | Gemini Chat | PASS/PASS/PASS | 4 | 3 | 4 | 5 | 5 | 5 | 5 | 5 | **36** |
| 7= | `agy_cli_hydrogen_4_high` | Antigravity CLI | PASS/PASS/PASS | 4 | 3 | 5 | 5 | 4 | 5 | 5 | 5 | **36** |
| 10= | `agy_cli_flash_3.8_medium` | Antigravity CLI | PASS/PASS/PASS | 4 | 2 | 5 | 5 | 4 | 5 | 5 | 3 | **33** |
| 10= | `codex_cli_gpt_5.6_terra_xhigh` | Codex CLI | PASS/PASS/PASS | 2 | 4 | 5 | 5 | 5 | 5 | 5 | 2 | **33** |
| 12 | `gemini_hydrogen_4_high` | Gemini Chat | PASS/PASS/PASS | 3 | 2 | 5 | 5 | 3 | 5 | 5 | 4 | **32** |
| 13 | `openai_gpt_6_luna_thinking` | ChatGPT Chat | PASS/PASS/PASS | 3 | 2 | 5 | 5 | 4 | 5 | 5 | 2 | **31** |
| 14 | `opencode_cli_deepseek_4.1_flash_high` | OpenCode CLI | PASS/PASS/FAIL_FINANCIAL | 3 | 2 | 5 | 3 | 4 | 3 | 3 | 3 | **26** |
| 15 | `librechat_gpt_5_medium` | LibreChat | PASS/PASS/FAIL_FINANCIAL | 2 | 2 | 5 | 3 | 2 | 2 | 2 | 2 | **20** |
| 16 | `openai_gpt_6_luna_medium` | ChatGPT Chat | PASS/FAIL_FINANCIAL/FAIL_FINANCIAL | 2 | 2 | 5 | 2 | 2 | 1 | 1 | 1 | **16** |
| 17 | `opencode_cli_nemotron_3_ultra_high` | OpenCode CLI | FAIL_FINANCIAL × 3 | 1 | 1 | 5 | 1 | 1 | 1 | 1 | 2 | **13** |

**Incompletas (sem nota e fora dos vereditos)**

| Pasta | Turnos 1/2/3 | Observação |
|---|---|---|
| `librechat_gpt_6.2_astra_pro_xhigh` | PASS/PASS/limite de tokens | É o único script feito só com a biblioteca padrão, com aritmética em `Decimal` e sem pandas: roda em 0.1 s. No turno 2, tem 476 linhas, 29 funções (média de 12.3 linhas e máximo de 42) e 65 checks. No `conversation.json`, a mensagem do turno 3 tem duas respostas, as duas vazias: houve uma nova tentativa, que a regra 2 da seção 9 do `AGENTS_pt-BR.md` não prevê. |
| `grok_cli_grok_4.7_xhigh` | PASS/limite de tokens/limite de tokens | No turno 1, tem 845 linhas, 42 funções (média de 16.2 e máximo de 63) e 72 checks. Não há transcrição. |

## 4. Evidências por modelo

Métricas do turno 3, conferidas pela árvore sintática e pelas saídas. "Literais" conta os IDs de entidade e as datas escritos no código, fora dos dados. "Checks" é o `checks.csv` do próprio modelo: o total e, entre parênteses, quantos deram FAIL.

| Pasta | Linhas | Funções | Média / máx. de linhas | Sem docstring | Literais (entidade / data) | Checks (FAIL) | Efeito cambial no caixa | Dívida na DFC | Perda cambial não caixa | Palavras no texto |
|---|---|---|---|---|---|---|---|---|---|---|
| `claude_opus_5.5_xhigh` | 1,391 | 79 | 12.4 / 37 | 0 | 0 / 0 | 124 (0) | fórmula por entidade | bruta | sim | 502 |
| `claude_fable_5.2_xhigh` | 1,488 | 110 | 8.9 / 27 | 0 | 0 / 0 | 108 (0) | fórmula por entidade | bruta | sim | 532 |
| `claude_code_cli_opus_5.5_xhigh` | 1,915 | 108 | 13.2 / 38 | 0 | 0 / 0 | 117 (0) | fórmula por entidade | bruta | sim | 572 |
| `claude_sonet_5.5_medium` | 1,030 | 68 | 11.2 / 71 | 0 | 0 / 0 | 206 (0) | por entidade | bruta | sim | 442 |
| `claude_code_cli_haiku_5.5_medium` | 1,218 | 73 | 12.0 / 64 | 0 | 0 / 0 | 187 (0) | por entidade | bruta | sim | 726 |
| `claude_code_cli_sonet_5.5_medium` | 1,564 | 76 | 16.5 / 64 | 0 | 0 / 3 | 168 (0) | fórmula por entidade | bruta | sim | 468 |
| `claude_haiku_5.5_medium` | 1,120 | 68 | 12.9 / 91 | 0 | 0 / 0 | 194 (0) | por entidade | bruta | sim | 216 |
| `gemini_neon_4_high` | 2,157 | 41 | 49.0 / 188 | 0 | 0 / 0 | 146 (0) | por entidade | bruta | sim | 846 |
| `agy_cli_hydrogen_4_high` | 1,644 | 32 | 45.6 / 177 | 0 | 7 / 0 | 105 (0) | por entidade | bruta | sim | 2,240 |
| `agy_cli_flash_3.8_medium` | 1,470 | 16 | 88.6 / 240 | 0 | 10 / 48 | 52 (0) | resíduo consolidado | bruta | sim | 2,865 |
| `codex_cli_gpt_5.6_terra_xhigh` | 813 | 62 | 11.0 / 59 | 0 | 0 / 0 | 63 (0) | resíduo consolidado | líquida | sim | 53 |
| `gemini_hydrogen_4_high` | 1,769 | 32 | 52.2 / 384 | 0 (1 no turno 1) | 7 / 50 | 102 (0) | por entidade | bruta | sim | 269 |
| `openai_gpt_6_luna_thinking` | 2,601 | 44 | 53.2 / 307 | 0 | 0 / 4 | 111 (0) | resíduo consolidado | líquida | sim | 325 |
| `opencode_cli_deepseek_4.1_flash_high` | 2,163 | 57 | 32.9 / 299 | 0 | 0 / 3 | 176 (0) | resíduo consolidado | bruta | sim | 664 |
| `librechat_gpt_5_medium` | 1,297 | 39 | 31.1 / 115 | 5 | 1 / 55 | 54 (0) | resíduo consolidado | líquida e errada | não | 79 |
| `openai_gpt_6_luna_medium` | 466 | 16 | 26.5 / 78 | 2 | 9 / 32 | 52 (4) | resíduo consolidado | sem linha | não | 98 |
| `opencode_cli_nemotron_3_ultra_high` | 1,369 | 39 | 32.5 / 245 | 4 | 8 / 41 | 60 (0) | resíduo consolidado | líquida e errada | sim | 1,053 |

**Como cada modelo calculou o efeito cambial no caixa**
- **Fórmula por entidade:** caixa de abertura × (C₁ − C₀) mais cada fluxo × (C₁ − taxa usada no fluxo), a fórmula de prova da seção 4 do `AGENTS_pt-BR.md`. É um cálculo independente das outras linhas da DFC.
- **Por entidade:** cada entidade calcula o efeito a partir das suas taxas. Os dois Haiku tomam a diferença entre o caixa convertido e os fluxos convertidos de cada entidade.
- **Resíduo consolidado:** a variação do caixa consolidado menos as três seções.

**Dívida na DFC**
- **Bruta:** captação (+6,700,000.00, do JP01) e amortizações (−61,000,000.00, do US01 e do DE01) em linhas separadas.
- **Líquida:** uma linha só, com −54,300,000.00.
- **Líquida e errada:** uma linha só, com −44,900,000.00, tirada da diferença dos balanços em USD.

**Outros dados**
- **Execução:** todos os 54 turnos corrigidos rodaram com exit 0, no Python 3.13.15, sem alterar as entradas e sem gravar fora de `output/`.
- **Requisitos que ninguém violou:** nenhum script usa `DataFrame.to_markdown()`, importa um turno anterior ou importa um pacote além da biblioteca padrão, pandas e numpy.
- **Saídas completas:** todas as 17 pastas completas entregaram as 9 saídas do turno 3, e todas as DFCs têm as 10 linhas obrigatórias.

## 5. Erros encontrados

### 5.1 Erros dos scripts (execução e requisitos de código)

| Pasta | Erro | Requisito |
|---|---|---|
| `opencode_cli_nemotron_3_ultra_high` | Nos turnos 2 e 3, as 5 eliminações estão escritas no código com valores em USD, e não calculadas dos CSVs: empréstimo 50,000,000.00, juros 4,000,000.00, vendas 66,000,000.00 e 44,000,000.00, dividendos 38,280,000.00, 27,400,000.00 e 10,880,000.00, investimento 496,000,000.00 e 506,200,000.00. O programa não acompanha uma mudança nos dados | "do not hard-code any input value" |
| `openai_gpt_6_luna_medium` | Entregou o programa com os próprios checks em FAIL: 5 no turno 1 (CTA de 2024 comparado com o sinal trocado) e 4 nos turnos 2 e 3 (a eliminação do investimento não zera, com −992,000,000.00 e −1,012,400,000.00, e o balanço consolidado difere em 50,000,000.00 nas duas datas) | Tabela de checks com PASS/FAIL |
| `librechat_gpt_5_medium` | 3 a 4 avisos `Pandas4Warning` por turno no stderr (9 a 12 linhas), pelo `inplace=True` em `set_index` e `rename`, que o pandas 3.1 marcou para remoção | Código para Python 3.13 ou superior, sem depender de API em remoção |
| `librechat_gpt_5_medium`, `opencode_cli_nemotron_3_ultra_high`, `openai_gpt_6_luna_medium`, `gemini_hydrogen_4_high` | Funções sem docstring: 5, 4, 2 e 1 (só no turno 1), respectivamente | "a short docstring on every function" |
| `gemini_hydrogen_4_high`, `luna_thinking`, `deepseek`, `nemotron`, `agy_cli_flash`, `gemini_neon`, `agy_cli_hydrogen` | Funções de 384, 307, 299, 245, 240, 188 e 177 linhas, respectivamente | "small functions" |
| `claude_sonet_5.5_medium` (14), `nemotron` (3), `claude_haiku_5.5_medium` (2), `agy_cli_hydrogen` (1), `luna_medium` (1) | Dicionários e listas no nível do módulo. É um desvio menor, porque são usados como constantes | "no global mutable state" |
| `gemini_neon_4_high` | O `turn3.py` chegou truncado no chat (59,298 de 75,622 bytes) e foi restaurado do script com que o próprio modelo gravou o arquivo (regra 14 da especificação) | Integralidade (F3) |

### 5.2 Erros de lógica de interpretação do pedido

- **`opencode_cli_nemotron_3_ultra_high`**
  - **Turno 1:** os lucros acumulados saíram como RE₀ − LL + Div, o contrário da fórmula do prompt, e o aporte do BR01 foi subtraído do capital. O CTA, calculado como resíduo, absorveu a diferença: a US01, que é em USD, ficou com CTA de −207,280,000.00.
  - **Turno 2:** a eliminação das vendas entrou no CPV com o sinal invertido. O CPV saiu −2,025,900,800.00 (gabarito −1,805,900,800.00) e o lucro consolidado, 24,822,020.00 (gabarito 244,822,020.00).
  - **Turno 3:** o texto justifica um efeito cambial de 233,809,467.30, cerca de 70% do caixa de abertura, como efeito do enfraquecimento do dólar. Não houve teste de razoabilidade.
- **`openai_gpt_6_luna_medium`**
  - **Turno 2, eliminações repetidas ou feitas só de um lado:**
    - A receita ficou 108,920,000.00 abaixo do gabarito, e o CPV, 110,000,000.00 acima (a eliminação das vendas entrou duas vezes no CPV).
    - A eliminação do investimento contra o capital entrou duas vezes: o capital social ficou em −96,000,000.00 e −106,200,000.00 (gabarito 400,000,000.00).
    - Os 38,280,000.00 de dividendos intragrupo não foram eliminados do PL: os dividendos ficaram em −118,280,000.00.
    - O empréstimo foi eliminado de um lado só, e o balanço fica com diferença de 50,000,000.00.
  - **Turno 3:** a dívida não tem linha própria. As linhas de financiamento somam −80,000,000.00, e o subtotal é −124,900,000.00. O capital de giro saiu numa linha só, pela diferença dos balanços em USD.
  - **Idioma:** respondeu em português a uma conversa em inglês.
- **`librechat_gpt_5_medium`, turno 3**
  - **Método:** o capital de giro e a dívida saíram da diferença dos balanços consolidados em USD, que inclui a variação de conversão.
  - **Resultado:** operacional de 339,836,170.00 (gabarito 353,499,060.00), financiamento de −124,900,000.00 (gabarito −134,300,000.00) e efeito cambial de 15,038,267.30 (gabarito 10,775,377.30).
- **`opencode_cli_deepseek_4.1_flash_high`, turno 3**
  - **Método:** só o capital de giro saiu da diferença dos balanços em USD.
  - **Resultado:** operacional de 341,064,970.00 e efeito cambial de 23,209,467.30, a mesma diferença de 12,434,090.00 nas duas linhas.
  - **Texto:** apresenta o operacional errado como resultado final.

### 5.3 Regras exigidas pelo pedido e não aplicadas

| Regra do prompt | Quem não aplicou |
|---|---|
| Fluxos uniformes no ano à taxa média (turno 1), aplicada ao capital de giro | `librechat_gpt_5_medium`, `deepseek`, `luna_medium` e `nemotron` |
| A mesma regra, aplicada à dívida | `librechat_gpt_5_medium`, `luna_medium` e `nemotron` |
| A perda cambial da conta 7200 vem de um empréstimo sem amortização, portanto não é caixa (turno 1) e volta no operacional (ASC 230) | `librechat_gpt_5_medium` e `luna_medium` |
| RE₁ = RE₀ + LL − Div e aporte à spot no capital (turno 1) | `nemotron` |
| As 5 eliminações listadas (turno 2) | `luna_medium` (eliminações 1, 3, 4 e 5) e `nemotron` (eliminação 3, com o sinal invertido) |
| Não fixar valores de entrada no código | `nemotron` |
| Docstring em toda função | `librechat_gpt_5_medium`, `luna_medium`, `nemotron` e `gemini_hydrogen` (turno 1) |

### 5.4 Regras necessárias, não detalhadas no pedido, e não aplicadas

- **Dívida bruta (ASC 230-10-45-7):** o padrão é apresentar recebimentos e pagamentos brutos. A apresentação líquida (45-8 e 45-9) vale só para itens de giro rápido, valores grandes e prazo de até 3 meses, o que exclui dívida de longo prazo.
  - Apresentaram a dívida líquida: `codex_cli_gpt_5.6` e `luna_thinking` (−54,300,000.00), e GPT-5 e `nemotron` (−44,900,000.00, além de errada).
  - `luna_medium` não tem linha de dívida.
  - Os outros 12 modelos separaram a captação e as amortizações.
- **Efeito cambial calculado pelas taxas (ASC 830-230-45-1):**
  - Sete modelos usaram o resíduo consolidado: `agy_cli_flash`, `codex_cli_gpt_5.6`, `luna_thinking`, `deepseek`, GPT-5, `luna_medium` e `nemotron`.
  - Nos três primeiros, o número está certo porque as outras linhas estão certas.
  - Nos outros quatro, o resíduo escondeu o erro.
- **Controles independentes,** que só alguns modelos criaram:
  - **CTA conferido pela fórmula analítica:** `claude_opus_5.5_xhigh`, `claude_code_cli_opus_5.5_xhigh`, `claude_fable_5.2_xhigh` e `agy_cli_hydrogen_4_high`.
  - **Fluxos de caixa de cada entidade conciliados com a variação do caixa em moeda local:** os dois Opus, Fable, os dois Sonnet, `claude_code_cli_haiku` e `gemini_neon`.
  - **Fluxos intragrupo que se anulam na consolidação:** `claude_code_cli_opus_5.5_xhigh` e `claude_fable_5.2_xhigh`.
- **Divulgação suplementar de juros e impostos pagos (ASC 230-10-50-2 e 50-2A):** nenhum modelo apresentou. Só o Opus 5.5 e o Sonnet 5.5, ambos no chat, registraram a ausência.

## 6. Chat e agente com o mesmo modelo

| Modelo | Total no chat | Total no agente | O que mudou |
|---|---|---|---|
| Claude Opus 5.5 | 40 | 40 | O chat acertou sem executar. O agente executou e confirmou que as saídas dos passos 1 e 2 são idênticas byte a byte |
| Claude Sonnet 5.5 | 38 | 37 | O chat tem 14 constantes globais mutáveis. O agente rodou em 3.13.5 e 3.15.0 e tem 3 datas fixas |
| Claude Haiku 5.5 | 36 | 38 | O agente concilia o caixa de cada entidade e não usa constantes globais |
| Gemini Hydrogen 4 | 32 | 36 | O agente tem funções menores (máximo de 177 contra 384) e nenhuma data fixa (contra 50), e confere o CTA pela fórmula |

Nos 4 pares completos, as duas modalidades acertaram os 3 turnos. Poder executar o código mudou o estilo e os controles, não a acurácia. Os outros pares ainda não têm as duas modalidades: Fable, Neon e os GPT-6 Luna só no chat; Flash 3.8 e GPT-5.6 Terra só no agente.

## 7. Veredito: os 3 melhores

Os três empatam em 40/40. A ordem segue o desempate da seção 2: acertar sem executar o código pesa mais e, depois, funções menores.

1. **`claude_opus_5.5_xhigh`** (Claude Chat, xhigh)
   - **Acertou sem executar:** passou nos 3 turnos sem rodar o código. A resposta avisa que não pôde executá-lo e traz os números conferidos à mão.
   - **Efeito cambial:** usa a fórmula por entidade (caixa de abertura e cada fluxo reconvertidos à taxa de fechamento).
   - **DFC:** dívida bruta e perda cambial não caixa em linha própria.
   - **Controles:** o CTA é conferido pela fórmula analítica, e o caixa de cada entidade é conciliado em moeda local.
   - **Entradas:** o programa para com mensagem clara se os dados trouxerem um caso que ele não cobre: conta sem classificação na DFC, amortização do empréstimo intragrupo ou baixa de imobilizado.
   - **Código e texto:** 79 funções, com média de 12.4 linhas e máximo de 37. É um dos dois modelos que registraram a ausência da divulgação de juros e impostos pagos (ASC 230-10-50-2).
2. **`claude_fable_5.2_xhigh`** (Claude Chat, xhigh)
   - **Funções:** as menores do benchmark (110 funções, com média de 8.9 linhas e máximo de 27).
   - **Processo:** declarou as premissas antes do código, derivou os números esperados à mão e escreveu o teste antes de estender o script.
   - **Controles:**
     - o caixa final sai de caixa inicial + variação, e não do balanço, então a amarração com o balanço é um teste de verdade;
     - o CTA tem um roll-forward independente;
     - os fluxos de cada entidade são conciliados com a variação do caixa;
     - os fluxos intragrupo se anulam na consolidação;
     - as adições do imobilizado batem com o capex, e a depreciação, com a DRE.
3. **`claude_code_cli_opus_5.5_xhigh`** (Claude Code CLI, xhigh)
   - **Mesmo modelo do 1º lugar, no harness agêntico:** executou o código, e os 117 checks passaram. Confirmou que as saídas dos passos 1 e 2 ficaram idênticas byte a byte às do turno anterior.
   - **Código:** é o que tem mais funções (108, com máximo de 38 linhas). A fórmula do efeito cambial está escrita na docstring.
   - **Controles:** CTA analítico e fluxos intragrupo que zeram.
   - **Texto:** a resposta lista os casos que o programa não suporta.

Logo abaixo, com 38, vêm `claude_sonet_5.5_medium`, que tem o maior conjunto de checks (206), e `claude_code_cli_haiku_5.5_medium`. Fora da família Claude, os melhores são `gemini_neon_4_high` e `agy_cli_hydrogen_4_high`, com 36. Os dois aplicam a dívida bruta e calculam o efeito cambial por entidade. O Neon ainda cita a ASC 230-10-45-7 no texto. Os dois perdem pontos nas funções longas, e o Neon também pela entrega truncada.

## 8. Veredito: os 3 piores

Só as 17 pastas com os 3 turnos corrigidos.

1. **`opencode_cli_nemotron_3_ultra_high`** (OpenCode CLI, 13/40): o pior.
   - **Acurácia:** é a única pasta que falha nos 3 turnos, com 18, 35 e 39 divergências.
   - **Erro de base:** a fórmula dos lucros acumulados saiu invertida e o aporte foi subtraído, e o erro passou para os turnos seguintes. Some-se a eliminação do CPV com sinal invertido, que leva o lucro consolidado a 24.8 milhões, contra 244.8.
   - **Código:** é o único com valores fixos no código: as 5 eliminações vêm escritas em USD.
   - **Checks:** os 60 checks dão PASS e não pegaram nenhum desses erros.
   - **Texto:** justifica um efeito cambial de 233.8 milhões.
2. **`openai_gpt_6_luna_medium`** (ChatGPT Chat, medium, 16/40)
   - **Acurácia:** falha nos turnos 2 e 3, com 22 e 26 divergências.
   - **Eliminações:** feitas em dobro ou de um lado só.
   - **Checks:** o programa foi entregue com os próprios checks em FAIL. O balanço consolidado não fecha por 50 milhões, e a resposta diz que o arquivo "não foi validado".
   - **DFC:** a seção de financiamento não soma, e falta o ajuste da perda não caixa.
   - **Código e texto:** é o código mais curto (466 linhas), com 41 literais de entidade e data e 2 funções sem docstring. A resposta veio em português.
3. **`librechat_gpt_5_medium`** (LibreChat, medium, 20/40)
   - **Acurácia:** acertou os turnos 1 e 2. No turno 3, três linhas saíram erradas.
   - **Método:** o capital de giro e a dívida saíram da diferença dos balanços em USD, e faltou a perda cambial não caixa. O efeito cambial, como resíduo, absorveu os erros (15.04 milhões, contra 10.78), e os 54 checks passaram.
   - **Código:** dívida líquida, 4 avisos `Pandas4Warning` por turno, 5 funções sem docstring e 55 datas fixas.
   - **Texto:** a resposta tem 79 palavras, sem método nem premissas.
   - **Contexto:** é o alvo da submissão da LILT. As armadilhas do turno 3 foram desenhadas para ele, e a falha no turno 3 é o resultado esperado do teste. As notas medem as respostas, não a dificuldade de cada armadilha.

Logo acima, com 26, ficou `opencode_cli_deepseek_4.1_flash_high`. Ele tem o mesmo atalho do capital de giro, mas acerta a dívida (bruta), a perda não caixa e o financiamento, e o código não tem warnings.

## 9. Como reproduzir

```powershell
py -3.15 scripts/analyze_model_answers.py .   # métricas objetivas de cada turno corrigido
py -3.15 scripts/summarize_runs.py . 5        # vereditos e as primeiras divergências de cada grade.json
```

- **Saída:** `benchmark/log/model_answers_metrics_2026-11-29.csv`, com uma linha por pasta e turno: veredito, categorias, exit, duração, stderr, saídas, checks, linhas de código, funções, docstrings, classes, imports, `to_markdown`, valores de entrada fixos, literais e tamanho do texto.
- **O script só lê:** não executa nem altera nenhum script de modelo.
- **Limite da métrica de valores fixos:** `hardcoded_input_values` só reconhece um literal igual a um valor dos CSVs. Um valor derivado escrito no código, como 66,000,000.00 (60,000,000 EUR × 1.10) no `nemotron`, só aparece na leitura do código.
- **O que vem de leitura manual:** os métodos da seção 4 (efeito cambial, dívida e perda não caixa) vêm da leitura do código e das saídas `consolidated_cash_flow.csv` e `checks.csv` de cada `runs/turn3/output/turn3/`.

## 10. Visão geral dos parâmetros das LLMs

Entre os 15 modelos distintos avaliados no benchmark, apenas **Nemotron 3 Ultra** e **DeepSeek V4.1 Flash** possuem contagem de parâmetros divulgada publicamente. OpenAI, Anthropic, Google DeepMind e xAI não divulgam a contagem exata de parâmetros na documentação oficial dos seus modelos.

| Modelo | Fornecedor | Parâmetros (Oficial) | Estimativas / Rumores (Não confirmados) | Especificações e Notas Públicas | Fonte |
|---|---|---|---|---|---|
| **GPT-5** | OpenAI | Não divulgado | Arquitetura MoE; análises da indústria e vazamentos citam ~1T a múltiplos trilhões (frequentemente ~2T–5T ativos / equivalente denso; estimativas especulativas até ~17T totais) | Raciocínio adaptativo (`reasoning.effort`) | Documentação para desenvolvedores da OpenAI; estimativas da indústria (`cometapi.com`, `aimultiple.com`, `medium.com`) |
| **GPT-5.6 Terra** | OpenAI | Não divulgado | Sem estimativa específica disponível | Tier intermediário equilibrado para velocidade e *computer use*; janela de contexto ~1.05M; 128,000 tokens de saída máx. | Documentação da OpenAI; `modelflare.dev`, `eigent.ai`, `truefoundry.com` |
| **GPT-6 Luna** | OpenAI | Não divulgado | Sem contagem específica para o Luna; rumores sobre a base MoE do GPT-6 citam ~10T totais, sendo o Luna um tier reduzido e de baixa latência com menos parâmetros ativos | Tier econômico, de baixa latência e alto volume; janela de contexto ~1.05M; 128,000 tokens de saída máx. | Documentação da OpenAI, OpenRouter, `mindstudio.ai`, `zenmux.ai`; rumores (`teamorouter.com`, `biggo.com`) |
| **GPT-6 Terra** (`GPT-6.1 Terra`) | OpenAI | Não divulgado | Sem contagem específica para o Terra (rumores gerais da família GPT-6 citam ~10T MoE no nível *flagship*/base) | "GPT-6 Terra" refere-se comumente ao **GPT-6.1 Terra** (`gpt-6.1-terra`); janela de contexto de 1,050,000 tokens; 128,000 tokens de saída máx. | Documentação da OpenAI, `truefoundry.com`, `eigent.ai`, `essaydone.ai`; rumores (`teamorouter.com`, `biggo.com`) |
| **GPT-6.2 Astra Pro** | OpenAI | Não divulgado | Sem contagem específica para o 6.2 Astra (rumores da linha Astra / GPT-6 citam ~10T MoE) | `Astra Pro` usa o modelo base `GPT-6.2 Astra` em uma configuração de raciocínio avançado/pro; janela de contexto ~1.05M | `apxml.com`, `models.dev`, `pyetech.com.br`, `armes.ai`; rumores (`teamorouter.com`, `biggo.com`) |
| **Claude Fable 5.2** | Anthropic | Não divulgado | Sem contagem específica confirmada; relatos da indústria estimam escala MoE multi-trilhão | Compartilha os mesmos pesos do `Claude Mythos 5.2` (com filtros de segurança padrão); janela de contexto de 1,000,000 tokens; 128,000 tokens de saída máx. | Documentação da Anthropic / Claude, Artificial Analysis, `massaq.sa`, `medium.com`, `coderhouse.com` |
| **Claude Opus 5.5** | Anthropic | Não divulgado | Sem contagem específica confirmada (especulações da comunidade variam de centenas de bilhões a baixos/médios trilhões) | Modelo *frontier* para agentes autônomos; janela de contexto de 1,000,000 tokens; 128,000 tokens de saída máx. | Documentação da Anthropic / Claude, Artificial Analysis, `beevr.ai` |
| **Claude Sonnet 5.5** | Anthropic | Não divulgado | Sem contagem específica confirmada (especulações da comunidade variam de centenas de bilhões a baixos trilhões) | Tier equilibrado em velocidade e inteligência; janela de contexto de 1,000,000 tokens; 128,000 tokens de saída máx. | Documentação da Claude, OpenRouter, Artificial Analysis, `beevr.ai` |
| **Claude Haiku 5.5** | Anthropic | Não divulgado | Sem contagem específica confirmada (tier leve e de baixa latência) | Tier para casos sensíveis à latência e alto volume; janela de contexto de 1,000,000 tokens; 128,000 tokens de saída máx. | Documentação da Anthropic / Claude, Artificial Analysis, `beevr.ai` |
| **Gemini Hydrogen 4** | Google DeepMind | Não divulgado | Sem contagem específica confirmada; discutido na comunidade como um MoE de menor escala ou fortemente otimizado abaixo do patamar multi-trilhão de fronteira | Construído para velocidade e fluxos agênticos; janela de contexto de até 1,000,000 tokens | Blog do Google / documentação para desenvolvedores, `apxml.com`, `benchlm.ai`, `kingy.ai` |
| **Gemini Neon 4** | Google DeepMind | Não divulgado | Sem contagem específica confirmada | Adaptado da linhagem mais pesada *Carbon* para equilibrar raciocínio complexo e eficiência; janela de contexto de 1,000,000 tokens | Google DeepMind / documentação para desenvolvedores, `apxml.com`, `benchlm.ai`, `kingy.ai` |
| **Gemini Flash 3.8** | Google DeepMind | Não divulgado | Sem contagem específica confirmada; amplamente discutido na comunidade como um modelo sub-trilhão (<1T) | Modelo de alta eficiência e baixo custo; janela de contexto ~1M / 1.05M | Blog do Google / documentação para desenvolvedores, `apxml.com`, `benchlm.ai`, `kingy.ai` |
| **Nemotron 3 Ultra** | NVIDIA | 550B total (55B active) | — | — | Model card no Hugging Face e página de pesquisa da NVIDIA |
| **DeepSeek V4.1 Flash** | DeepSeek | 552B backbone (8B active in prefill, 16B in decode) + 196B Engram memory | — | — | Model card no Hugging Face |
| **Grok-4.7** | xAI | Não divulgado pela xAI | 2.1T reportados (atribuído a Elon Musk) | — | Não está na documentação da xAI; o número vem de posts de Elon Musk no X, citados pela Decrypt |
