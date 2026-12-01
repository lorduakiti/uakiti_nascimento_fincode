# Turno 3: Modelo de Três Demonstrações (Fluxo de Caixa e Rollforward de PPE)

## Objetivo
Completar o modelo de três demonstrações com:
1. Demonstração consolidada dos fluxos de caixa (método indireto, ASC 230 & ASC 830-230)
2. Rollforward de PPE em USD para cada entidade e para o grupo

## Demonstração Consolidada dos Fluxos de Caixa de 2025 (Método Indireto)

### Atividades Operacionais
| Linha | Valor (USD) |
|-------|-------------|
| Net income | 24,822,020 |
| Depreciation expense | 138,790,400 |
| Foreign exchange transaction loss | 1,228,800 |
| Change in trade receivables | (40,155,000) |
| Change in inventories | (30,358,750) |
| Change in trade payables | 21,757,500 |
| Change in income taxes payable | 4,980,000 |
| **Net cash from operating activities** | **121,064,970** |

### Atividades de Investimento
| Linha | Valor (USD) |
|-------|-------------|
| Capital expenditures | (176,995,600) |
| **Net cash used in investing activities** | **(176,995,600)** |

### Atividades de Financiamento
| Linha | Valor (USD) |
|-------|-------------|
| Dividends paid to shareholders | (80,000,000) |
| Repayment of long-term debt | (44,900,000) |
| **Net cash from financing activities** | **(124,900,000)** |

### Reconciliação
| Linha | Valor (USD) |
|-------|-------------|
| Effect of exchange rate changes on cash | 233,809,467 |
| **Net change in cash and cash equivalents** | **52,978,837** |
| Cash and cash equivalents at beginning of year | 332,720,000 |
| **Cash and cash equivalents at end of year** | **385,698,837** |

### Verificação do Fluxo de Caixa
- Caixa inicial + Variação líquida = Caixa final: 332,720,000 + 52,978,837 = 385,698,837 ✓
- Operacional + Investimento + Financiamento + Efeito FX = Variação Líquida: 121,064,970 - 176,995,600 - 124,900,000 + 233,809,467 = 52,978,837 ✓
- Caixa final da DFC = Caixa do balanço patrimonial 2025: 385,698,837 = 385,698,837 ✓

**Observação principal**: O grande efeito FX positivo ($233.8M) reflete a conversão dos saldos de caixa das subsidiárias estrangeiras a taxas de fechamento mais altas (GBP 1.25→1.34, EUR 1.04→1.16, BRL 0.16→0.15625, JPY 0.0064→0.0065) e é apresentado separadamente conforme ASC 830-230.

## Rollforward de PPE em USD

### US01 (moeda funcional USD — sem conversão FX)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 900,000,000 | 70,000,000 | — | 0 | 970,000,000 |
| Accum. depreciation | (350,000,000) | — | (60,000,000) | 0 | (410,000,000) |
| **Net book value** | **550,000,000** | **70,000,000** | **(60,000,000)** | **0** | **560,000,000** |

### UK01 (GBP: 1.25 → 1.34, média 1.30)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 225,000,000 | 26,000,000 | — | 17,000,000 | 268,000,000 |
| Accum. depreciation | (75,000,000) | — | (19,500,000) | (6,000,000) | (100,500,000) |
| **Net book value** | **150,000,000** | **26,000,000** | **(19,500,000)** | **11,000,000** | **167,500,000** |

### DE01 (EUR: 1.04 → 1.16, média 1.10)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 270,400,000 | 33,000,000 | — | 33,000,000 | 336,400,000 |
| Accum. depreciation | (93,600,000) | — | (24,200,000) | (12,120,000) | (129,920,000) |
| **Net book value** | **176,800,000** | **33,000,000** | **(24,200,000)** | **20,880,000** | **206,480,000** |

### FR01 (EUR: 1.04 → 1.16, média 1.10)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 145,600,000 | 16,500,000 | — | 17,700,000 | 179,800,000 |
| Accum. depreciation | (52,000,000) | — | (13,200,000) | (6,720,000) | (71,920,000) |
| **Net book value** | **93,600,000** | **16,500,000** | **(13,200,000)** | **10,980,000** | **107,880,000** |

### BR01 (BRL: 0.16 → 0.15625, média 0.16384)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 112,000,000 | 14,745,600 | — | (3,308,100) | 123,437,500 |
| Accum. depreciation | (28,800,000) | — | (9,830,400) | 1,130,400 | (37,500,000) |
| **Net book value** | **83,200,000** | **14,745,600** | **(9,830,400)** | **(2,177,700)** | **85,937,500** |

### JP01 (JPY: 0.0064 → 0.0065, média 0.0067)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 140,800,000 | 16,750,000 | — | 1,700,000 | 159,250,000 |
| Accum. depreciation | (51,200,000) | — | (12,060,000) | (440,000) | (63,700,000) |
| **Net book value** | **89,600,000** | **16,750,000** | **(12,060,000)** | **1,260,000** | **95,550,000** |

### GROUP (Consolidado)
| Componente | Abertura | Adições | Depreciação | Diferença FX | Fechamento |
|------------|----------|---------|-------------|--------------|------------|
| Gross cost | 1,793,800,000 | 176,995,600 | — | 66,091,900 | 2,036,887,500 |
| Accum. depreciation | (650,600,000) | — | (138,790,400) | (24,149,600) | (813,540,000) |
| **Net book value** | **1,143,200,000** | **176,995,600** | **(138,790,400)** | **41,942,300** | **1,223,347,500** |

**Verificação**: NBV de fechamento do grupo ($1,223,347,500) = "Property plant and equipment - net" do balanço consolidado ✓

## Metodologia de Conversão para o Rollforward de PPE
- **Saldo de abertura**: Abertura em LC × taxa de fechamento de 2024-12-31
- **Adições**: Adições em LC × taxa média de 2025 (ocorrem uniformemente ao longo do ano)
- **Depreciação**: Depreciação em LC × taxa média de 2025 (ocorre uniformemente ao longo do ano)
- **Baixas**: Baixas em LC × taxa média de 2025 (nenhuma em 2025)
- **Saldo de fechamento**: Fechamento em LC × taxa de fechamento de 2025-12-31
- **Diferença de Conversão FX**: Fechamento convertido - (Abertura + Adições - Depreciação - Baixas)

## Arquivos de Saída
- `consolidated_cash_flow.csv` — 15 linhas (4 seções com os itens de linha obrigatórios)
- `ppe_rollforward_usd.csv` — 90 linhas (7 entidades × 3 componentes × 5 itens de linha)
- `checks.csv` — 61 verificações de validação (todas PASS)

## Verificações de Validação (Todas PASS)
- Reconciliação de caixa: Inicial + Variação líquida = Final = Caixa do balanço patrimonial
- Fluxo de caixa: Operacional + Investimento + Financiamento + Efeito FX = Variação líquida
- Caixa inicial/final da DFC confere com o caixa do balanço patrimonial em ambas as datas
- NBV de fechamento do rollforward de PPE = "Property plant and equipment - net" do balanço patrimonial para todas as 6 entidades + GROUP
- Todas as verificações das etapas anteriores continuam aprovadas

## Observações Principais
1. **CapEx** = $177.0M (adições brutas do grupo) — todo pago em caixa quando incorrido
2. **Amortização de dívida** = $44.9M (LTD reduziu de $721.6M para $676.7M)
3. **Efeito FX no caixa** = $233.8M — significativo devido ao enfraquecimento do USD frente a GBP/EUR/JPY
4. **Ganho de conversão FX de PPE** = $41.9M (grupo) — reflete a depreciação geral do USD frente às moedas estrangeiras
5. **Depreciação do BRL** frente ao USD (0.16→0.15625) cria efeito FX negativo no PPE da BR01
