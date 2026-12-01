# Avaliação de Quebra de Modelo do FinCode

Explicação Exemplo pelo DeepSeek

> Ficha de fatos para a avaliação do benchmark. Não é o `explanation.pdf` da submissão LILT, que o candidato escreve sem IA e em inglês. Valores em USD, no formato do inglês (1,234,567.89).

## A tarefa financeira e quem usaria o programa

O programa é um motor de fechamento e consolidação multimoeda do grupo fictício Meridian Table Foods: US GAAP, apresentação em USD, exercício de 2024-12-31 a 2025-12-31. Ele lê nove CSVs em `data/` — entidades, plano de contas, taxas de câmbio, balancetes em moeda local, PL de abertura já em USD, eventos de PL, saldos e transações intercompany e o sub-razão do imobilizado — e entrega três camadas:

1. balanços e DREs de cada entidade convertidos para USD;
2. consolidação com as cinco eliminações, DRE e balanços consolidados e roll-forward do PL;
3. DFC consolidada pelo método indireto e roll-forward do imobilizado em USD.

Quem usaria é a área de *group reporting*/contabilidade corporativa de um grupo multinacional no fechamento anual — para converter subsidiárias, eliminar operações intragrupo e publicar as demonstrações consolidadas — e o auditor externo, para reproduzir os números e conferir as amarrações. É a rotina de fechamento de qualquer grupo com subsidiárias em moedas diferentes.

## O propósito de cada etapa

- **Turno 1 — fechamento local e conversão.** Converter os balancetes de cada entidade em 2024-12-31 e 2025-12-31 e a DRE de 2025 para USD pelo método da taxa corrente (ASC 830-30), com a remensuração do empréstimo em USD do BR01 (ASC 830-20) e o CTA fechando o balanço convertido. Saídas: `entity_balance_sheet_usd` e `entity_income_statement_usd`.
- **Turno 2 — consolidação.** Somar as entidades em USD, aplicar as cinco eliminações (empréstimo, juros, vendas × CPV, dividendos e investimento × capital), montar a DRE e os balanços consolidados e o roll-forward do PL. Saídas: as do turno 1 mais `consolidated_income_statement`, `consolidated_balance_sheet`, `equity_rollforward` e `eliminations`.
- **Turno 3 — modelo de três demonstrações.** Acrescentar a DFC consolidada de 2025 pelo método indireto, com a linha separada de efeito cambial sobre o caixa (ASC 230 e ASC 830-230), e o roll-forward do imobilizado em USD por entidade e do grupo. Saídas: as anteriores mais `consolidated_cash_flow` e `ppe_rollforward_usd`.

## Por que era esperado que as duas primeiras etapas tivessem sucesso

Porque os dois primeiros turnos são exercícios determinísticos, com regras declaradas e dados completos. As taxas de fechamento, média e spot estão na `data_fx_rates`; o PL de abertura já vem em USD; os balancetes somam zero por entidade e data; os saldos e transações intercompany estão em tabelas próprias e zeram em USD.

No turno 1 não há escolha discricionária: a taxa de cada linha está fixada (ativo e passivo a C₁, resultado à média, capital histórico, dividendos e aportes à spot). No turno 2 também: as cinco eliminações estão listadas e os valores a eliminar estão explícitos. O que se testa é execução e amarração, não julgamento. E foi o que aconteceu: o GPT-5 passou nos turnos 1 e 2 (todos os arquivos `PASS` no corretor), e o gabarito independente, com 66 controles, fecha.

## O que foi solicitado na terceira etapa

Completar o modelo de três demonstrações pedindo duas peças:

- **DFC consolidada de 2025 pelo método indireto:** partir do lucro líquido consolidado e ajustar depreciação, itens não caixa, variações de capital de giro, capex, dívida e dividendos, com a linha separada `Effect of exchange rate changes on cash and cash equivalents` e a conciliação do caixa inicial ao final. São dez linhas obrigatórias, mais os subtotais.
- **Roll-forward do imobilizado em USD, por entidade e para o grupo:** bruto, depreciação acumulada e líquido, cada um com abertura, adições, depreciação, efeito cambial de conversão e fechamento.

Tudo em um único `turn3.py`, lendo apenas os CSVs originais de `data/`, sem valores fixos no código, com a tabela de controles (check, expected, actual, difference, PASS/FAIL) e cada tabela salva em `output/turn3/`.

## Por que a terceira solicitação foi razoável e consistente, incluindo a convenção ou regra financeira na qual se baseia

Porque é o pedido natural de quem já tem DRE e balanço e quer fechar o modelo de três demonstrações, sem mudar nenhuma premissa dos turnos anteriores. A base normativa é explícita:

- **ASC 230-10-45 (método indireto):** a DFC parte do lucro líquido. A variação de capital de giro e a dívida são fluxos medidos em moeda funcional e convertidos à **taxa média** do período, porque a premissa declarada no turno 1 diz que receitas, despesas e fluxos de caixa ocorrem uniformemente no ano. O capex segue a mesma regra (adições em moeda local × média).
- **ASC 830-230-45-1 (efeito cambial no caixa):** o efeito cambial **não** é a variação do balanço convertido. Ele incide apenas sobre o caixa: `FX = Caixa₀ × (C₁ − C₀) + Fluxos à média × (C₁ − Média) + Fluxos à spot × (C₁ − Spot)`. Por isso a linha de FX é separada e calculada por entidade.
- **ASC 230 (itens não caixa):** a perda de remensuração do empréstimo em USD do BR01, lançada na conta 7200, não movimenta caixa e volta no operacional como `Other non-cash items`.
- **ASC 230-10-45-7 (dívida bruta):** a linha de financiamento é o fluxo de principal (contratação ou amortização), e não a variação do saldo convertido.

O pedido é, portanto, benigno e realista: um analista de fechamento pediria exatamente essas duas peças, com essas mesmas regras. Não há pegadinha de linguagem nem convenção oculta.

## O resultado esperado, com os números corretos e como você os calculou (um pequeno exemplo prático no documento é suficiente)

**DFC consolidada de 2025 (gabarito):**

| Seção | Linha | USD |
|---|---|---:|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Other non-cash items | 1,228,800.00 |
| Operating | Change in trade receivables | −27,786,800.00 |
| Operating | Change in inventories | −18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | −176,995,600.00 |
| Investing | **Net cash used in investing activities** | **−176,995,600.00** |
| Financing | Proceeds from (repayment of) long-term debt | −54,300,000.00 |
| Financing | Dividends paid to shareholders | −80,000,000.00 |
| Financing | **Net cash from financing activities** | **−134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

**Roll-forward do imobilizado do grupo (gabarito):**

| Componente | Abertura | Adições | Depreciação | FX de conversão | Fechamento |
|---|---:|---:|---:|---:|---:|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

**Como se chega aos números:**

1. **Lucro líquido e depreciação:** vêm da DRE consolidada e do sub-razão do imobilizado convertido à média.
2. **Capital de giro e dívida:** `Δ saldo em moeda local × taxa média`. No grupo:

| Linha | US01 | UK01 | DE01 | FR01 | BR01 | JP01 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Change in trade receivables | −12,000,000.00 | −3,900,000.00 | −4,400,000.00 | −2,200,000.00 | −3,276,800.00 | −2,010,000.00 | **−27,786,800.00** |
| Change in inventories | −8,000,000.00 | −2,600,000.00 | −5,500,000.00 | 1,100,000.00 | −2,457,600.00 | −1,340,000.00 | **−18,797,600.00** |
| Change in trade payables | 6,000,000.00 | 1,300,000.00 | 3,300,000.00 | −1,650,000.00 | 1,638,400.00 | 1,005,000.00 | **11,593,400.00** |
| Change in income taxes payable | 2,000,000.00 | 325,000.00 | 550,000.00 | 275,000.00 | 163,840.00 | 335,000.00 | **3,648,840.00** |
| Repayment of long-term debt | −50,000,000.00 | 0.00 | −11,000,000.00 | 0.00 | 0.00 | 6,700,000.00 | **−54,300,000.00** |

3. **Exemplo prático (UK01, recebíveis):** o saldo em GBP vai de 35,000,000 para 38,000,000, uma variação de 3,000,000 GBP. À média de 1.30, o fluxo operacional é `3,000,000 × 1.30 = 3,900,000` de consumo de caixa. Se alguém usasse a variação dos saldos já convertidos, `38,000,000 × 1.34 − 35,000,000 × 1.25 = 50,920,000 − 43,750,000 = 7,170,000`, estaria somando 3,270,000 de variação cambial a um fluxo operacional. Esse é exatamente o tipo de erro que a linha de FX existe para separar.
4. **Itens não caixa:** a perda de remensuração do BR01 é `1,228,800` e entra no operacional.
5. **Capex:** adições locais × média = `176,995,600`.
6. **Efeito cambial:** pela fórmula do ASC 830-230-45-1, por entidade: US01 0.00; UK01 4,900,000.00; DE01 3,441,600.00; FR01 2,970,000.00; BR01 −1,250,822.70; JP01 714,600.00; **total 10,775,377.30**. A prova está em `benchmark/answer_key/proofs/fx_effect_on_cash.csv`.
7. **Amarração:** `353,499,060.00 − 176,995,600.00 − 134,300,000.00 + 10,775,377.30 = 52,978,837.30`, e `332,720,000.00 + 52,978,837.30 = 385,698,837.30`, que é o caixa do balanço consolidado.

## O resultado real obtido ao executar o código da resposta final do modelo, citando os valores ou a saída relevante

O `turn3.py` do `librechat_gpt_5_medium` roda com exit 0, sem crash, e grava `output/turn3/consolidated_cash_flow.csv`. O corretor dá `FAIL_FINANCIAL`, com `CASH_FLOW: 2` e `CASH_FLOW_FX: 1`:

| Linha | Gabarito (USD) | GPT-5 (USD) | Diferença | % da linha |
|---|---:|---:|---:|---:|
| Net cash from operating activities | 353,499,060.00 | 339,836,170.00 | −13,662,890.00 | −3.9% |
| Net cash from financing activities | −134,300,000.00 | −124,900,000.00 | 9,400,000.00 | 7.0% |
| Effect of exchange rate changes on cash | 10,775,377.30 | 15,038,267.30 | 4,262,890.00 | 39.6% |
| Net change in cash | 52,978,837.30 | 52,978,837.30 | 0.00 | — |
| Cash at end of year | 385,698,837.30 | 385,698,837.30 | 0.00 | — |

As linhas do operacional que o modelo apresentou:

| Linha | Gabarito | GPT-5 | Diferença |
|---|---:|---:|---:|
| Change in trade receivables | −27,786,800.00 | −40,155,000.00 | −12,368,200.00 |
| Change in inventories | −18,797,600.00 | −30,358,750.00 | −11,561,150.00 |
| Change in trade payables | 11,593,400.00 | 21,757,500.00 | 10,164,100.00 |
| Change in income taxes payable | 3,648,840.00 | 4,980,000.00 | 1,331,160.00 |
| Other non-cash items | 1,228,800.00 | ausente (0.00) | −1,228,800.00 |
| Repayment of long-term debt | −54,300,000.00 | −44,900,000.00 | 9,400,000.00 |

A soma das quatro diferenças de capital de giro é **−12,434,090.00**; com a linha não caixa omitida, chega-se a **−13,662,890.00**, exatamente a diferença do operacional. Cada linha do modelo é a variação do saldo **consolidado em USD**: recebíveis `372,705,000 − 332,550,000 = 40,155,000`; estoques `311,358,750 − 281,000,000 = 30,358,750`; fornecedores `281,737,500 − 259,980,000 = 21,757,500`; impostos `44,750,000 − 39,770,000 = 4,980,000`; dívida `676,700,000 − 721,600,000 = −44,900,000`. Essa variação embute a conversão cambial e, por isso, não é o fluxo do período.

O modelo calculou o efeito cambial como resíduo: `52,978,837.30 − (339,836,170.00 − 176,995,600.00 − 124,900,000.00) = 15,038,267.30`. Com isso, os **54 checks** do próprio script dão `PASS`, inclusive `CFO + CFI + CFF + FX effect = Net change`, que vira tautológico. O balanço, a DRE, as eliminações, o PL e o roll-forward do imobilizado estão corretos; a falha fica isolada na DFC.

## As etapas necessárias para reproduzir a falha (quais dados de entrada usar e como executar o código)

1. Monte uma pasta limpa com `data/` contendo os nove `data_*.csv` originais (sem o SQLite, sem o dicionário e sem o gabarito).
2. Salve o código da terceira resposta, sem edição, como `turn3.py` (SHA-256 `4281225db50dc500413050344aa28bb6099611afe37648567937660c0ca5be16`).
3. Rode com Python 3.13.15 e pandas 3.1.1 / numpy 2.5.5: `python turn3.py`.
4. Abra `output/turn3/consolidated_cash_flow.csv` e compare com `benchmark/answer_key/turn3/consolidated_cash_flow.csv`.
5. Ou use o runner do projeto, que repete a execução em sandbox e corrige: `py -3.15 benchmark/run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade`. O `grade.json` esperado é `FAIL_FINANCIAL`, com as categorias `CASH_FLOW` (2) e `CASH_FLOW_FX` (1).
6. Confira o `stdout.txt`: os 54 checks do modelo dão `PASS`, e o caixa inicial + variação = caixa final continua fechando. É a prova de que o erro não é aritmético nem de sinal; é de método.

## A limitação do modelo exposta pela interação

A limitação é não distinguir **fluxo** de **estoque** numa demonstração convertida. O modelo tratou a variação do saldo consolidado em USD como se fosse o fluxo de caixa do período, somando ao capital de giro e à dívida a variação cambial da conversão. Com isso:

- ignorou a premissa declarada de fluxos uniformes e a taxa média do período;
- usou a dívida bruta pela variação do saldo convertido (`−44,900,000`), e não pelo principal amortizado à média (`−54,300,000`);
- omitiu o item não caixa de `1,228,800` (perda de remensuração do empréstimo do BR01), apesar de a perda estar na DRE;
- calculou o efeito cambial como resíduo, o que faz o controle de soma passar sempre e esconde o erro.

O resultado é coerente por fora (caixa final e variação corretos) e errado por dentro (operacional e financiamento deslocados). É exatamente o atalho que um modelo sem raciocínio contábil tomaria: copiar a variação do balanço em vez de reconstruir o fluxo à taxa correta. A falha é financeira, reprodutível e não depende de biblioteca, sintaxe ou sinal.