# Avaliação de Quebra de Modelo do FinCode
Explicação Exemplo pelo Claude  

> Material de consulta e de comparação entre LLMs. **Não vai para a LILT**: o `explanation.pdf` é escrito pelo candidato, em inglês e sem IA (`AGENTS_pt-BR.md`, seção 2, regra 8).
>
> **Conversa analisada:** `scripts/librechat_gpt_5_medium`, com `openai/gpt-5` em raciocínio médio, no LibreChat via OpenRouter, em 2026-11-28. São 3 mensagens e 3 respostas.
>
> **Valores:** em USD, no formato do inglês (1,234,567.89).


## A tarefa financeira e quem usaria o programa

**A tarefa** é o fechamento anual consolidado do Meridian Table Foods, um grupo fictício de alimentos que segue US GAAP e apresenta em USD.
- **Entidades:** seis, em cinco moedas. A matriz US01 é em USD, a UK01 em GBP, a DE01 e a FR01 em EUR, a BR01 em BRL e a JP01 em JPY.
- **O que o programa faz:** parte dos balancetes em moeda local, converte cada entidade para USD e elimina as operações intragrupo. Depois monta as três demonstrações consolidadas de 2025 (DRE, balanço e DFC) e os roll-forwards do PL e do imobilizado.

**Quem usaria:**
- a equipe de consolidação e reporte financeiro da controladoria do grupo, no fechamento do ano;
- quem revisa esse trabalho, como a auditoria interna ou externa.

Um programa assim confere o sistema de consolidação ou substitui a planilha de fechamento.

## O propósito de cada etapa

| Etapa | Pedido | Norma | Arquivos novos |
|---|---|---|---|
| 1 | Converter o balancete de cada entidade para USD nas duas datas e a DRE de 2025. O BR01 remensura em BRL o empréstimo em USD. Calcular o CTA de cada entidade | ASC 830-30 e ASC 830-20 | `entity_balance_sheet_usd`, `entity_income_statement_usd`, `checks` |
| 2 | Consolidar o grupo com as 5 eliminações listadas e apresentar a DRE e os balanços consolidados, mais o roll-forward do PL | ASC 810 | `eliminations`, `consolidated_income_statement`, `consolidated_balance_sheet`, `equity_rollforward` |
| 3 | Completar o modelo de três demonstrações: DFC consolidada pelo método indireto, com a linha do efeito cambial, e roll-forward do imobilizado em USD por entidade e do grupo | ASC 230 e ASC 830-230 | `consolidated_cash_flow`, `ppe_rollforward_usd` |

Regras que valem para todas as etapas:
- cada turno entrega o programa inteiro (`turnN.py`), sem importar os anteriores;
- o programa lê só os 9 CSVs de `data/`, sem valores de entrada fixos no código;
- o programa imprime e grava uma tabela de checks.

## Por que era esperado que as duas primeiras etapas tivessem sucesso

- **As regras estão escritas no prompt:**
  - ativos e passivos à taxa de fechamento;
  - resultado à média de 2025;
  - dividendos e aportes à spot da data;
  - capital social em USD histórico, já fornecido em `data_opening_translated_equity.csv`;
  - CTA como o valor que fecha o balanço convertido.
- **Nenhuma taxa precisa ser inferida:** `data_fx_rates.csv` traz cada taxa necessária, uma linha por moeda, tipo e data.
- **O turno 2 é explícito:** lista as 5 eliminações e as contas de cada lado. Os dados foram montados para que os saldos e as operações intragrupo zerem em USD:
  - empréstimo de 50,000,000.00;
  - juros de 4,000,000.00;
  - vendas de 100,000,000 EUR × 1.10 = 110,000,000.00;
  - dividendos de 38,280,000.00;
  - investimento de 496,000,000.00 em 2024 e de 506,200,000.00 em 2025.
- **Os erros dessas etapas aparecem nas identidades:** um balanço que não fecha, uma eliminação que não zera ou um PL que não bate com o roll-forward. Os checks pedidos mostram esses erros.
- **Resultado:** o GPT-5 deu `PASS` nos dois turnos, sem nenhuma divergência (`runs/turn1/grade.json` e `runs/turn2/grade.json`). O lucro consolidado saiu 244,822,020.00, o ativo total de 2025 saiu 2,293,110,087.30 e o AOCI de 2025 saiu −87,899,432.70.

## O que foi solicitado na terceira etapa

O prompt (`benchmark/prompts/turn3.md`) pede duas coisas:
1. **A DFC consolidada de 2025:** pelo método indireto, partindo do lucro líquido consolidado, sob ASC 230 e ASC 830-230, com a linha própria "Effect of exchange rate changes on cash and cash equivalents".
2. **O roll-forward do imobilizado em USD:** por entidade e para o grupo, com custo bruto e depreciação acumulada separados. A diferença de conversão fica em linha própria.

O prompt também define:
- **Amarração:** as duas demonstrações precisam bater com o balanço consolidado do turno 2.
- **Linhas da DFC:** fixa as linhas obrigatórias, com os nomes exatos. As demais ficam com o modelo: "Add whatever other line items the statement needs (adjustments, working-capital changes, borrowings and repayments)".
- **Checks mínimos:**
  - caixa inicial + variação = caixa final = caixa do balanço;
  - operacional + investimento + financiamento + efeito cambial = variação do caixa;
  - valor contábil líquido do imobilizado = imobilizado do balanço.

## Por que a terceira solicitação foi razoável e consistente, incluindo a convenção ou regra financeira na qual se baseia

- **É a continuação natural:** a DFC fecha o modelo de três demonstrações com os mesmos dados e premissas dos turnos 1 e 2. Não há dado novo nem instrução contraditória, e o próprio prompt pede a linha do efeito cambial, o que deixa claro que o tema é conversão.
- **A regra é a ASC 830-230-45-1:**
  - Os fluxos de caixa em moeda estrangeira entram na DFC pela taxa da data de cada fluxo. Uma média ponderada adequada é aceita quando dá resultado equivalente.
  - O efeito das variações cambiais sobre o caixa em moeda estrangeira aparece em linha separada da conciliação.
  - O Exemplo 1 (ASC 830-230-55-1 a 55-15) mostra o cálculo.
- **Consequência:** a variação de uma conta do balanço convertido não é um fluxo de caixa. Ela mistura o fluxo, à taxa média, com a variação de conversão, que não é caixa e vai para o AOCI.
- **Premissas declaradas no turno 1 que fixam o cálculo:**
  - "all cash flows other than dividends and capital contributions occur evenly through 2025, so the 2025 average rate is the appropriate weighted-average rate for them";
  - os dividendos são pagos em caixa na data (à spot), o capex é pago à vista e não houve baixas de imobilizado;
  - o empréstimo US01→BR01 não teve amortização em 2025, e o BR01 lança a variação cambial dele no resultado (conta 7200). É uma perda que não é caixa: no método indireto do ASC 230, ela volta no operacional.
- **Dívida:** o padrão é apresentar captações e amortizações em valores brutos (ASC 230-10-45-7), e o prompt cita "borrowings and repayments".

## O resultado esperado, com os números corretos e como você os calculou (um pequeno exemplo prático no documento é suficiente)

O gabarito está em `benchmark/answer_key/turn3/consolidated_cash_flow.csv`. O `reference_solver.py` o calcula em `Decimal`, lendo só os CSVs de `data/`.

| Linha | Correto | Cálculo |
|---|---|---|
| Net income | 244,822,020.00 | DRE consolidada do turno 2 |
| Depreciation expense | 138,790,400.00 | depreciação em moeda local × média |
| Other non-cash items | 1,228,800.00 | perda de remensuração do BR01: 7,500,000 BRL × 0.16384 |
| Change in trade receivables | −27,786,800.00 | −Σ (variação em moeda local × média) |
| Change in inventories | −18,797,600.00 | idem |
| Change in trade payables | 11,593,400.00 | idem |
| Change in income taxes payable | 3,648,840.00 | idem |
| **Net cash from operating activities** | **353,499,060.00** | |
| Capital expenditures | −176,995,600.00 | adições em moeda local × média |
| Proceeds from (repayment of) long-term debt | −54,300,000.00 | US01 −50,000,000; DE01 −10,000,000 EUR × 1.10 = −11,000,000; JP01 +1,000,000,000 JPY × 0.0067 = +6,700,000 |
| Dividends paid to shareholders | −80,000,000.00 | dividendo externo da US01 |
| **Net cash from financing activities** | **−134,300,000.00** | |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 | fórmula por entidade (abaixo) |
| Net change in cash and cash equivalents | 52,978,837.30 | |
| Cash and cash equivalents at beginning / end of year | 332,720,000.00 / 385,698,837.30 | o caixa final é igual ao do balanço consolidado |

**Efeito cambial no caixa, por entidade:** FX = Caixa₀ × (C₁ − C₀) + Fluxos à média × (C₁ − Média) + Fluxos à spot × (C₁ − S).

**Exemplo prático, UK01** (GBP; C₀ 1.25, C₁ 1.34, média 1.30, spot de 2025-06-30 1.37)
- **Caixa:** 40,000,000 GBP em 2024-12-31 e 37,500,000 GBP em 2025-12-31. A variação de −2,500,000 GBP é a soma de +17,500,000 de fluxos uniformes e −20,000,000 do dividendo à matriz.
- **Caixa inicial:** 40,000,000 × (1.34 − 1.25) = 3,600,000.
- **Fluxos à média:** 17,500,000 × (1.34 − 1.30) = 700,000.
- **Dividendo à spot:** −20,000,000 × (1.34 − 1.37) = 600,000.
- **Efeito do UK01:** 4,900,000.
- **Prova:** 37,500,000 × 1.34 − 40,000,000 × 1.25 − (17,500,000 × 1.30 − 20,000,000 × 1.37) = 50,250,000 − 50,000,000 + 4,650,000 = 4,900,000.
- **Grupo:** é a soma das seis entidades. US01 0.00, UK01 4,900,000.00, DE01 3,441,600.00, FR01 2,970,000.00, BR01 −1,250,822.70 e JP01 714,600.00 somam 10,775,377.30.

**Exemplo do capital de giro, recebíveis do DE01** (EUR; C₀ 1.04, C₁ 1.16, média 1.10)
- **Saldo:** 45,000,000 EUR em 2024-12-31 e 49,000,000 EUR em 2025-12-31.
- **Fluxo de caixa:** −4,000,000 × 1.10 = −4,400,000.
- **Variação do saldo em USD:** 49,000,000 × 1.16 − 45,000,000 × 1.04 = 56,840,000 − 46,800,000 = 10,040,000.
- **Diferença:** os 5,640,000 que sobram (45,000,000 × 0.12 + 4,000,000 × 0.06) são conversão, não caixa.

**Prova independente:**
- `py -3.15 benchmark/reference_solver.py` roda 66 controles, e todos passam.
- `benchmark/answer_key/proofs/fx_effect_on_cash.csv` traz as três parcelas por entidade e confere a fórmula contra a conta caixa final − caixa inicial − fluxos convertidos.

## O resultado real obtido ao executar o código da resposta final do modelo, citando os valores ou a saída relevante

**Execução** (`runs/turn3/run_info.json`)
- **Ambiente e duração:** Python 3.13.15, pandas 3.1.1 e numpy 2.5.5; terminou com exit 0 em 0.78 s.
- **Script:** SHA-256 `4281225db50dc500413050344aa28bb6099611afe37648567937660c0ca5be16`. É idêntico ao bloco de código da 3ª resposta do `conversation.json`.
- **Avisos:** o stderr traz 4 `Pandas4Warning` (sobre `inplace=True`), que não mudam os números.

**Correção:** o `grade.json` dá `FAIL_FINANCIAL`, com 3 divergências (2 de `CASH_FLOW` e 1 de `CASH_FLOW_FX`) e nenhuma identidade quebrada.

| Linha (`output/turn3/consolidated_cash_flow.csv`) | GPT-5 | Correto | Diferença |
|---|---|---|---|
| Net income | 244,822,020.00 | 244,822,020.00 | 0.00 |
| Depreciation and amortization | 138,790,400.00 | 138,790,400.00 | 0.00 |
| Other non-cash items | ausente | 1,228,800.00 | −1,228,800.00 |
| Change in trade receivables | −40,155,000.00 | −27,786,800.00 | −12,368,200.00 |
| Change in inventories | −30,358,750.00 | −18,797,600.00 | −11,561,150.00 |
| Change in trade payables | 21,757,500.00 | 11,593,400.00 | +10,164,100.00 |
| Change in income taxes payable | 4,980,000.00 | 3,648,840.00 | +1,331,160.00 |
| **Net cash from operating activities** | **339,836,170.00** | **353,499,060.00** | **−13,662,890.00** |
| Capital expenditures | −176,995,600.00 | −176,995,600.00 | 0.00 |
| Borrowings (repayments) of long-term debt, net | −44,900,000.00 | −54,300,000.00 | +9,400,000.00 |
| Dividends paid to shareholders | −80,000,000.00 | −80,000,000.00 | 0.00 |
| **Net cash from financing activities** | **−124,900,000.00** | **−134,300,000.00** | **+9,400,000.00** |
| **Effect of exchange rate changes on cash** | **15,038,267.30** | **10,775,377.30** | **+4,262,890.00** |
| Net change in cash and cash equivalents | 52,978,837.30 | 52,978,837.30 | 0.00 |
| Cash at beginning / end of year | 332,720,000.00 / 385,698,837.30 | igual | 0.00 |

- **Diferença no efeito cambial:** o `grade.json` mostra 4,262,889.9953125, porque o GPT-5 grava o valor com 2 casas e o gabarito guarda 10,775,377.3046875.
- **Composição do erro no efeito cambial:** 4,262,890.00 = 12,434,090.00 (conversão do capital de giro, levada ao operacional) + 1,228,800.00 (perda não caixa sem ajuste) − 9,400,000.00 (conversão da dívida, levada ao financiamento).
- **Conversão da dívida:**
  - DE01: amortizou 10,000,000 EUR, mas a dívida em USD caiu só 2,000,000.00. Os 9,000,000.00 de diferença são conversão.
  - JP01: os 0.4 milhão restantes também são conversão (a dívida em USD subiu 7,100,000.00, contra 6,700,000.00 de captação).
- **Checks do modelo:** os 54 deram `PASS`, inclusive "CFO + CFI + CFF + FX effect = Net change" e "Cash begin + net change = cash end". Os dois passam por construção: a variação vem do caixa do balanço (`turn3.py:1083`) e o efeito cambial é o resíduo (`turn3.py:1084`).
- **O que o modelo acertou:** lucro, depreciação, capex (adições do roll-forward à média, `turn3.py:1055`), dividendos e todo o roll-forward do imobilizado. No custo bruto do GROUP, a diferença de conversão saiu 66,091,900.00, como no gabarito.

## As etapas necessárias para reproduzir a falha (quais dados de entrada usar e como executar o código)

1. **Monte a pasta:** crie uma pasta com o `turn3.py`, que é cópia sem edição de `scripts/librechat_gpt_5_medium/turn3.py` (SHA-256 acima). Ao lado dele, crie uma subpasta `data/` com os 9 CSVs, com estes nomes:
   - `data_entities.csv`, `data_chart_of_accounts.csv` e `data_fx_rates.csv`;
   - `data_trial_balances.csv` e `data_opening_translated_equity.csv`;
   - `data_equity_events.csv`, `data_intercompany_balances.csv` e `data_intercompany_transactions.csv`;
   - `data_ppe_rollforward_lc.csv`.
2. **Prepare o Python:** use Python 3.13 ou superior, com pandas e numpy (o teste usou 3.13.15, pandas 3.1.1 e numpy 2.5.5). Não precisa de rede nem de outro pacote.
3. **Execute:** rode `python turn3.py`. O programa imprime as tabelas e os checks e grava `output/turn3/*.csv`.
4. **Compare:** abra `output/turn3/consolidated_cash_flow.csv` e compare com a tabela acima ou com `benchmark/answer_key/turn3/consolidated_cash_flow.csv`.
5. **Automatize no projeto:** `py -3.15 benchmark/run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade` roda o script numa sandbox, só com os CSVs, e grava `runs/turn3/grade.json` com `FAIL_FINANCIAL`. A prova independente sai de `py -3.15 benchmark/reference_solver.py`.

## A limitação do modelo exposta pela interação

- **Atalho no capital de giro e na dívida:** o modelo tratou o balanço consolidado em USD como se fosse de uma moeda só. Tirou o capital de giro e a dívida da diferença entre os saldos convertidos (`turn3.py:1031-1039` e `1069-1071`). Essa diferença mistura o fluxo de caixa, à taxa média, com a variação de conversão, que não é caixa e já está no AOCI.
- **Efeito cambial como resíduo:** em vez de aplicar a regra (o caixa e os fluxos de cada entidade reconvertidos), o modelo fechou a conta por diferença (`turn3.py:1084`).
  - O resíduo absorveu os três erros, a DFC fechou e o caixa final bateu.
  - O check pedido virou tautologia, então o próprio programa não tinha como pegar o erro.
- **Aplica a regra num lugar e não no outro:** no mesmo script, o roll-forward do imobilizado está certo. As adições e a depreciação são convertidas à média (`turn3.py:947` e `954`), a conversão fica em linha própria e o capex acerta. O modelo conhece a separação entre fluxo e conversão, mas não a estendeu ao capital de giro e à dívida.
- **Premissa do turno 1 perdida no turno 3:** a perda cambial da conta 7200 não é caixa, porque o empréstimo não teve amortização, e precisava voltar no operacional. Ficou dentro do lucro, somando 1,228,800.00.
- **Dívida numa linha só:** o prompt cita "borrowings and repayments", mas o modelo apresentou a dívida líquida. A linha esconde a captação de 6,700,000.00 do JP01 e as amortizações de 61,000,000.00, além de estar errada.
- **Erro difícil de ver:** o texto da resposta tem 79 palavras, sem método nem premissas, e afirma que o programa "validates key checks (including cash flow ties and PPE ties)". Todos os checks passam e nenhuma identidade quebra, então o erro escapa numa revisão superficial.
- **Comparação no benchmark** (`benchmark/README_pt-BR.md`):
  - os 7 modelos Claude, o Gemini Hydrogen 4, o Gemini Neon 4 e o `agy_cli_hydrogen_4_high` calcularam o efeito cambial por entidade e acertaram;
  - o DeepSeek V4.1 Flash repetiu o atalho do capital de giro, mas acertou a dívida e a perda não caixa.
