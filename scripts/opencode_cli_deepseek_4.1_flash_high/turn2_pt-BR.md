# Turno 2: Consolidação sob ASC 810

## Resumo da resposta

As seis entidades convertidas foram consolidadas em um único grupo. O lucro
líquido consolidado de FY2025 é 244,822,020.00, o ativo total consolidado é
2,089,470,000.00 em 2024-12-31 e 2,293,110,087.30 em 2025-12-31, e o patrimônio
líquido total consolidado é 1,068,120,000.00 e 1,289,922,587.30. Todas as 95
verificações de validação foram aprovadas.

## Eliminações aplicadas

Cada lançamento é registrado em `eliminations.csv` com sinais de lançamento
contábil (débito positivo, crédito negativo), de modo que cada lançamento
nomeado zere no líquido. A tabela mostra o montante de cada lançamento.

| Lançamento de eliminação | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Empréstimo intercompany (US01 para BR01) | 50,000,000.00 | 50,000,000.00 |
| Juros intercompany (US01 para BR01) | n/a | 4,000,000.00 |
| Vendas de mercadorias intercompany (US01 para DE01) | n/a | 66,000,000.00 |
| Vendas de mercadorias intercompany (US01 para FR01) | n/a | 44,000,000.00 |
| Dividendo intercompany (UK01 para US01) | n/a | 27,400,000.00 |
| Dividendo intercompany (JP01 para US01) | n/a | 10,880,000.00 |
| Investimento em subsidiárias (UK01) | 120,000,000.00 | 120,000,000.00 |
| Investimento em subsidiárias (DE01) | 120,000,000.00 | 120,000,000.00 |
| Investimento em subsidiárias (FR01) | 66,000,000.00 | 66,000,000.00 |
| Investimento em subsidiárias (BR01) | 100,000,000.00 | 110,200,000.00 |
| Investimento em subsidiárias (JP01) | 90,000,000.00 | 90,000,000.00 |

A eliminação do investimento é registrada subsidiária por subsidiária no CSV; os
valores acima são o total eliminado contra o capital social histórico das
subsidiárias em cada data.

## Demonstração do resultado consolidada de FY2025 (USD)

| Linha | USD |
|---|---:|
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | -1,805,900,800.00 |
| Selling general and administrative expenses | -592,402,000.00 |
| Depreciation expense | -138,790,400.00 |
| Interest expense | -34,123,000.00 |
| Foreign exchange transaction gain (loss) | -1,228,800.00 |
| Income tax expense | -76,876,980.00 |
| Net income | 244,822,020.00 |

## Balanço patrimonial consolidado (USD)

| Linha | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.30 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |
| Total liabilities and equity | 2,089,470,000.00 | 2,293,110,087.30 |

## Rollforward do patrimônio líquido consolidado de FY2025 (USD)

| Componente | Opening balance | Net income | Dividends declared | Other comprehensive income | Closing balance |
|---|---:|---:|---:|---:|---:|
| Share capital | 400,000,000.00 | 0.00 | 0.00 | 0.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 244,822,020.00 | -80,000,000.00 | 0.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | 0.00 | 0.00 | 56,980,567.30 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 244,822,020.00 | -80,000,000.00 | 56,980,567.30 | 1,289,922,587.30 |

O capital social consolidado permanece em USD 400,000,000 porque o capital
social das subsidiárias é eliminado contra o investimento da US01. O aporte de
2025 na BR01 é intercompany e, portanto, não altera o capital social consolidado;
seu efeito de conversão fica em outros resultados abrangentes.

## Validação

`checks.csv` contém **95 verificações, todas PASS**. Elas cobrem:

- cada lançamento de eliminação zera no líquido;
- o balanço patrimonial consolidado fecha em ambas as datas;
- cada saldo de abertura e fechamento do rollforward do patrimônio líquido
  confere com o balanço patrimonial consolidado;
- ativos, passivos e capital social consolidados conferem com as somas das
  entidades menos as eliminações;
- receita, juros, dividendos e investimento eliminados conferem com os saldos
  da controladora;
- receita consolidada, custo das mercadorias vendidas e lucro líquido conferem
  com os totais das entidades menos as eliminações.

## Arquivos de saída

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `checks.csv`
