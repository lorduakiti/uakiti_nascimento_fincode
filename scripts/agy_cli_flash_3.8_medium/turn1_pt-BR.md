# Meridian Table Foods — Turno 1: Conversão dos Balancetes para USD (ASC 830-30)

## 1. Resumo Executivo e Contexto

A Meridian Table Foods é um grupo alimentício sediado nos EUA que reporta segundo o **US GAAP**, tendo o **USD** como moeda de apresentação. O grupo é composto pela entidade controladora **US01** e por cinco subsidiárias operacionais estrangeiras integrais constituídas pela US01 (sem ágio, sem participação de não controladores). A moeda funcional de cada entidade é a sua moeda local.

| entity_id | Nome da Entidade | País | Moeda Funcional | Participação |
|---|---|---|---|---|
| **US01** | Meridian Table Foods Inc. | Estados Unidos | USD | Controladora |
| **UK01** | Meridian Table UK Ltd | Reino Unido | GBP | 100% |
| **DE01** | Meridian Table Deutschland GmbH | Alemanha | EUR | 100% |
| **FR01** | Meridian Table France SAS | França | EUR | 100% |
| **BR01** | Meridian Table do Brasil Alimentos Ltda | Brasil | BRL | 100% |
| **JP01** | Meridian Table Japan KK | Japão | JPY | 100% |

O objetivo do Turno 1 é converter os balancetes em moeda local de cada entidade estrangeira para USD segundo o **ASC 830-30** (Foreign Currency Matters — Conversão de Demonstrações Financeiras / Método da Taxa Corrente) para o FY2024 (pós-encerramento) e o FY2025 (pré-encerramento), calcular o ajuste acumulado de conversão (*Cumulative Translation Adjustment* — CTA) e produzir as demonstrações financeiras convertidas e as verificações de validação.

---

## 2. Metodologia Contábil segundo o US GAAP ASC 830-30

Segundo o ASC 830-30 (método da taxa corrente):

1. **Conversão do Balanço Patrimonial**:
   - **Ativos e Passivos**: Convertidos pela taxa de câmbio de fechamento vigente em cada data de balanço:
     - 2024-12-31: Taxa de fechamento $R_{\text{close, 2024}}$
     - 2025-12-31: Taxa de fechamento $R_{\text{close, 2025}}$
   - **Share Capital (Capital Social)**: Convertido às taxas de câmbio históricas ($SC_{\text{USD}}$). Para o capital social de abertura, esse valor é fornecido em `data_opening_translated_equity.csv`. Para quaisquer aportes de capital durante o FY2025 (por exemplo, aumento de capital da DE01 de EUR 10,000,000 em 2025-06-30), convertido à taxa spot da transação (1.0200 USD/EUR = USD 10,200,000).
   - **Retained Earnings**:
     - Em 2024-12-31: Lucros acumulados de abertura em USD conforme reportado ($RE_{2024, \text{USD}}$ de `data_opening_translated_equity.csv`).
     - Em 2025-12-31:
       $$\text{Retained Earnings}_{2025, \text{USD}} = \text{Retained Earnings}_{2024, \text{USD}} + \text{Net Income}_{2025, \text{USD}} - \text{Dividends}_{2025, \text{USD}}$$
       em que os dividendos são convertidos à taxa spot na data de declaração/pagamento.
   - **Cumulative Translation Adjustment (CTA)**:
     - Componente do Accumulated Other Comprehensive Income (AOCI) que equilibra o balanço patrimonial:
       $$\text{CTA} = \text{Total Assets}_{\text{USD}} - \text{Total Liabilities}_{\text{USD}} - \text{Share Capital}_{\text{USD}} - \text{Retained Earnings}_{\text{USD}}$$

2. **Conversão da Demonstração do Resultado**:
   - Todas as receitas, despesas, ganhos e perdas do FY2025 são convertidos pela **taxa de câmbio média ponderada** do FY2025 ($R_{\text{avg, 2025}}$).
   - Receitas e ganhos são positivos; despesas e perdas são negativos.
   - $\text{Net Income}_{\text{USD}} = \sum \text{IS Accounts}_{\text{USD}}$.

3. **Taxas de Câmbio Aplicadas**:
   - **GBP**: Fechamento 2024 = 1.2500, Fechamento 2025 = 1.3400, Média 2025 = 1.3000, Spot (dividendo de 2025-09-30) = 1.3200.
   - **EUR**: Fechamento 2024 = 1.0400, Fechamento 2025 = 1.1800, Média 2025 = 1.1000, Spot (aporte de 2025-06-30) = 1.0200.
   - **BRL**: Fechamento 2024 = 0.1600, Fechamento 2025 = 0.15625, Média 2025 = 0.1536.
   - **JPY**: Fechamento 2024 = 0.0064, Fechamento 2025 = 0.0065, Média 2025 = 0.0067, Spot (dividendo de 2025-09-30) = 0.0066.

---

## 3. Demonstrações Financeiras Produzidas

### A. Balanço Patrimonial Convertido em USD (`entity_balance_sheet_usd.csv`)

#### Em 2024-12-31 (Pós-Encerramento)
| Rubrica | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---|---|---|---|---|---|
| Cash and cash equivalents | 180,000,000.00 | 50,000,000.00 | 41,600,000.00 | 20,800,000.00 | 20,800,000.00 | 19,200,000.00 |
| Trade receivables | 150,000,000.00 | 43,750,000.00 | 46,800,000.00 | 26,000,000.00 | 16,000,000.00 | 22,400,000.00 |
| Inventories | 120,000,000.00 | 35,000,000.00 | 41,600,000.00 | 29,120,000.00 | 25,600,000.00 | 25,600,000.00 |
| Property plant and equipment - net | 550,000,000.00 | 150,000,000.00 | 176,800,000.00 | 93,600,000.00 | 83,200,000.00 | 89,600,000.00 |
| Investment in subsidiaries | 496,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Total assets** | **1,546,000,000.00** | **278,750,000.00** | **306,800,000.00** | **169,520,000.00** | **145,600,000.00** | **188,800,000.00** |
| Trade payables | 110,000,000.00 | 37,500,000.00 | 36,400,000.00 | 22,880,000.00 | 20,800,000.00 | 24,000,000.00 |
| Income taxes payable | 20,000,000.00 | 6,250,000.00 | 5,200,000.00 | 3,120,000.00 | 2,400,000.00 | 3,200,000.00 |
| Long-term debt | 600,000,000.00 | 0.00 | 52,000,000.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 40,000,000.00 | 0.00 |
| **Total liabilities** | **730,000,000.00** | **43,750,000.00** | **93,600,000.00** | **26,000,000.00** | **63,200,000.00** | **27,200,000.00** |
| Share capital | 400,000,000.00 | 120,000,000.00 | 104,000,000.00 | 72,000,000.00 | 100,000,000.00 | 100,000,000.00 |
| Retained earnings | 416,000,000.00 | 140,000,000.00 | 131,360,000.00 | 86,000,000.00 | 23,400,000.00 | 103,840,000.00 |
| Cumulative translation adjustment | 0.00 | -25,000,000.00 | -22,160,000.00 | -14,480,000.00 | -41,000,000.00 | -42,240,000.00 |
| **Total equity** | **816,000,000.00** | **235,000,000.00** | **213,200,000.00** | **143,520,000.00** | **82,400,000.00** | **161,600,000.00** |
| **Total liabilities and equity** | **1,546,000,000.00** | **278,750,000.00** | **306,800,000.00** | **169,520,000.00** | **145,600,000.00** | **188,800,000.00** |

#### Em 2025-12-31 (Pré-Encerramento / Convertido)
| Rubrica | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---|---|---|---|---|---|
| Cash and cash equivalents | 201,440,000.00 | 50,250,000.00 | 51,920,000.00 | 34,220,000.00 | 23,436,987.30 | 24,430,000.00 |
| Trade receivables | 162,000,000.00 | 50,920,000.00 | 55,460,000.00 | 33,040,000.00 | 16,875,000.00 | 24,700,000.00 |
| Inventories | 128,000,000.00 | 40,200,000.00 | 44,840,000.00 | 34,220,000.00 | 27,285,000.00 | 28,600,000.00 |
| Property plant and equipment - net | 560,000,000.00 | 167,500,000.00 | 206,480,000.00 | 107,880,000.00 | 85,937,500.00 | 95,550,000.00 |
| Investment in subsidiaries | 506,200,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Total assets** | **1,607,640,000.00** | **308,870,000.00** | **358,857,600.00** | **209,380,000.00** | **163,536,987.30** | **201,025,500.00** |
| Trade payables | 116,000,000.00 | 41,540,000.00 | 44,840,000.00 | 27,140,000.00 | 21,875,000.00 | 26,000,000.00 |
| Income taxes payable | 22,000,000.00 | 7,035,000.00 | 6,737,600.00 | 3,953,000.00 | 2,750,000.00 | 3,705,000.00 |
| Long-term debt | 550,000,000.00 | 0.00 | 47,200,000.00 | 0.00 | 0.00 | 6,500,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| **Total liabilities** | **688,000,000.00** | **48,575,000.00** | **98,777,600.00** | **31,093,000.00** | **74,625,000.00** | **36,205,000.00** |
| Share capital | 400,000,000.00 | 120,000,000.00 | 114,200,000.00 | 72,000,000.00 | 100,000,000.00 | 100,000,000.00 |
| Retained earnings | 519,640,000.00 | 148,812,000.00 | 142,392,000.00 | 92,776,000.00 | 31,902,400.00 | 104,182,000.00 |
| Cumulative translation adjustment | 0.00 | -8,517,000.00 | 3,488,000.00 | 13,511,000.00 | -42,990,412.70 | -39,361,500.00 |
| **Total equity** | **919,640,000.00** | **260,295,000.00** | **260,080,000.00** | **178,287,000.00** | **88,911,987.30** | **164,820,500.00** |
| **Total liabilities and equity** | **1,607,640,000.00** | **308,870,000.00** | **358,857,600.00** | **209,380,000.00** | **163,536,987.30** | **201,025,500.00** |

---

### B. Demonstração do Resultado Convertida em USD (`entity_income_statement_usd.csv`)

Demonstrações do resultado do FY2025 convertidas pela taxa de câmbio média do FY2025 ($R_{\text{avg}}$):

| Rubrica | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---|---|---|---|---|---|
| Revenue | 760,000,000.00 | 286,000,000.00 | 319,000,000.00 | 176,000,000.00 | 138,240,000.00 | 160,800,000.00 |
| Intercompany revenue | 12,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany dividend income | 28,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany interest income | 3,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Cost of goods sold | -450,000,000.00 | -171,600,000.00 | -193,600,000.00 | -107,800,000.00 | -82,944,000.00 | -97,820,000.00 |
| Selling general and administrative expenses | -90,000,000.00 | -54,600,000.00 | -57,200,000.00 | -31,900,000.00 | -23,040,000.00 | -28,810,000.00 |
| Depreciation expense | -60,000,000.00 | -19,500,000.00 | -24,200,000.00 | -13,200,000.00 | -9,830,400.00 | -12,060,000.00 |
| Interest expense | -30,000,000.00 | 0.00 | -2,640,000.00 | 0.00 | 0.00 | -335,000.00 |
| Intercompany interest expense | 0.00 | 0.00 | 0.00 | 0.00 | -3,000,000.00 | 0.00 |
| Foreign exchange transaction gain (loss) | 0.00 | 0.00 | 0.00 | 0.00 | -1,228,800.00 | 0.00 |
| Income tax expense | -35,360,000.00 | -10,088,000.00 | -10,328,000.00 | -5,724,000.00 | -3,694,400.00 | -5,433,000.00 |
| **Net income** | **137,640,000.00** | **30,212,000.00** | **31,032,000.00** | **17,376,000.00** | **14,502,400.00** | **16,342,000.00** |

---

## 4. Verificação e Checagens de Auditoria (`checks.csv`)

Todas as 30 verificações de validação passam com diferença exatamente igual a $0.00$:

1. **Verificação de soma zero do balancete**: Todos os 12 balancetes (6 entidades $\times$ 2 datas) somam zero em moeda local.
2. **Equilíbrio do balanço patrimonial convertido**: $\text{Total Assets} - \text{Total Liabilities and Equity} = 0.00$ para todas as 6 entidades em 2024-12-31 e 2025-12-31.
3. **Amarração do CTA de abertura**: O CTA calculado em 2024-12-31 corresponde exatamente a `data_opening_translated_equity.csv` para todas as 6 entidades:
   - US01: $0.00
   - UK01: -$25,000,000.00
   - DE01: -$22,160,000.00
   - FR01: -$14,480,000.00
   - BR01: -$41,000,000.00
   - JP01: -$42,240,000.00

---

## 5. Instruções de Execução

O programa é autocontido em [turn1.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.py) e pode ser executado via:
```bash
python turn1.py
```
As saídas são gravadas diretamente em `output/turn1/`:
- [entity_balance_sheet_usd.csv](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/output/turn1/entity_balance_sheet_usd.csv)
- [entity_income_statement_usd.csv](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/output/turn1/entity_income_statement_usd.csv)
- [checks.csv](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/output/turn1/checks.csv)
