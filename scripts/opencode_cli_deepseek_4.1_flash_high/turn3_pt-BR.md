# Turno 3: Modelo de Três Demonstrações, Fluxo de Caixa e Rollforward de PPE

## Resumo da resposta

O modelo está completo. O caixa consolidado sobe de
332,720,000.00 para
385,698,837.30, uma variação líquida de
52,978,837.30, dos quais
341,064,970.00 vêm das operações.
O rollforward de PPE do grupo vai de 1,143,200,000.00 a 1,223,347,500.00 de
valor contábil líquido. Ambas as demonstrações fecham com o balanço patrimonial
consolidado da etapa 2, e todas as 176 verificações foram aprovadas.

## Demonstração consolidada dos fluxos de caixa de FY2025 (USD)

| Seção | Linha | USD |
|---|---:|---:|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Foreign exchange transaction loss (non-cash) | 1,228,800.00 |
| Operating | Change in trade receivables | -40,155,000.00 |
| Operating | Change in inventories | -30,358,750.00 |
| Operating | Change in trade payables | 21,757,500.00 |
| Operating | Change in income taxes payable | 4,980,000.00 |
| Operating | Net cash from operating activities | 341,064,970.00 |
| Investing | Capital expenditures | -176,995,600.00 |
| Investing | Net cash used in investing activities | -176,995,600.00 |
| Financing | Proceeds from borrowings | 6,700,000.00 |
| Financing | Repayments of long-term debt | -61,000,000.00 |
| Financing | Dividends paid to shareholders | -80,000,000.00 |
| Financing | Net cash from financing activities | -134,300,000.00 |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 23,209,467.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

As entradas de caixa são positivas e as saídas são negativas. O efeito cambial
é o valor que reconcilia os fluxos operacionais, de investimento e de
financiamento convertidos com a variação do caixa consolidado, que é o
tratamento exigido pelo ASC 830-230 para demonstrações convertidas.

## Rollforward de PPE, grupo (USD)

| Linha | Gross cost | Accumulated depreciation | Net book value |
|---|---:|---:|---:|
| Opening balance | 1,793,800,000.00 | -650,600,000.00 | 1,143,200,000.00 |
| Additions | 176,995,600.00 | 0.00 | 176,995,600.00 |
| Depreciation | 0.00 | -138,790,400.00 | -138,790,400.00 |
| Foreign exchange translation difference | 66,091,900.00 | -24,149,600.00 | 41,942,300.00 |
| Closing balance | 2,036,887,500.00 | -813,540,000.00 | 1,223,347,500.00 |

## Rollforward de PPE, valor contábil líquido por entidade (USD)

| Entidade | NBV de abertura | Adições | Depreciação | Conversão FX | NBV de fechamento |
|---|---:|---:|---:|---:|---:|
| US01 | 550,000,000.00 | 70,000,000.00 | -60,000,000.00 | 0.00 | 560,000,000.00 |
| UK01 | 150,000,000.00 | 26,000,000.00 | -19,500,000.00 | 11,000,000.00 | 167,500,000.00 |
| DE01 | 176,800,000.00 | 33,000,000.00 | -24,200,000.00 | 20,880,000.00 | 206,480,000.00 |
| FR01 | 93,600,000.00 | 16,500,000.00 | -13,200,000.00 | 10,980,000.00 | 107,880,000.00 |
| BR01 | 83,200,000.00 | 14,745,600.00 | -9,830,400.00 | -2,177,700.00 | 85,937,500.00 |
| JP01 | 89,600,000.00 | 16,750,000.00 | -12,060,000.00 | 1,260,000.00 | 95,550,000.00 |
| GROUP | 1,143,200,000.00 | 176,995,600.00 | -138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

Os saldos de depreciação acumulada e a depreciação são negativos; o valor
contábil líquido é igual ao custo bruto mais a depreciação acumulada. A
diferença de conversão cambial é mostrada em linha própria para cada componente.

## Validação

`checks.csv` contém **176 verificações, todas PASS**. Além de todas as
verificações das etapas 1 e 2, elas cobrem:

- o caixa no início do ano mais a variação líquida é igual ao caixa no final do
  ano e igual ao caixa do balanço patrimonial consolidado;
- operacional mais investimento mais financiamento mais o efeito cambial é igual
  à variação líquida no caixa;
- o valor contábil líquido de fechamento de cada entidade e do grupo é igual a
  property, plant and equipment - net no balanço patrimonial;
- cada rollforward de PPE fecha verticalmente e o valor contábil líquido é igual
  ao custo bruto mais a depreciação acumulada;
- a depreciação do grupo confere com a demonstração do resultado consolidada e
  os gastos de capital conferem com as adições de PPE.

## Arquivos de saída

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv`
