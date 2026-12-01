# Turno 2: Consolidação do Grupo em USD (ASC 810)

## Objetivo
Consolidar as seis entidades convertidas sob US GAAP (ASC 810), eliminando itens intercompany e apresentando as demonstrações financeiras consolidadas.

## Eliminações Realizadas

### 1. Empréstimo Intercompany
- **US01** empréstimo intercompany a receber vs **BR01** empréstimo intercompany a pagar
- Valor: $50,000,000 tanto em 2024-12-31 quanto em 2025-12-31
- Denominado em USD, vence em 2028-12-31, sem amortização do principal em 2025

### 2. Juros Intercompany
- **US01** receita de juros (conta 7000) vs **BR01** despesa de juros (conta 7110)
- Valor: $4,000,000 para 2025
- De `data_intercompany_transactions.csv`: US01 → BR01, INTEREST, USD 4,000,000

### 3. Vendas de Mercadorias Intercompany
- **US01** receita intercompany (conta 4100) vs **DE01**/**FR01** COGS (conta 5000)
- US01 → DE01: EUR 60,000,000 @ média 1.1 = $66,000,000
- US01 → FR01: EUR 40,000,000 @ média 1.1 = $44,000,000
- Total: $110,000,000
- Todo o estoque revendido a terceiros → sem lucro não realizado

### 4. Dividendos Intercompany
- **US01** receita de dividendos (conta 7300) vs **UK01**/**JP01** dividendos declarados (conta 3150)
- UK01: GBP 20,000,000 @ spot 1.37 = $27,400,000
- JP01: JPY 1,600,000,000 @ spot 0.0068 = $10,880,000
- Total: $38,280,000
- Eliminados da DRE consolidada; dividendos declarados das subsidiárias estornados para RE

### 5. Investimento em Subsidiárias
- **US01** investimento em subsidiárias (conta 1600) vs capital social das subsidiárias (conta 3000, USD histórico)
- 2024-12-31: $496,000,000
- 2025-12-31: $506,200,000 (inclui aporte de capital da BR01 de BRL 60M @ spot 0.17 = $10.2M)

## Demonstração do Resultado Consolidada de 2025

| Linha | Valor (USD) |
|-------|-------------|
| Revenue (third-party only) | 2,894,144,000 |
| Cost of goods sold | (2,025,900,800) |
| Selling general and administrative expenses | (592,402,000) |
| Depreciation expense | (138,790,400) |
| Interest expense (external only) | (34,123,000) |
| Foreign exchange transaction loss | (1,228,800) |
| Income tax expense | (76,876,980) |
| **Net income** | **24,822,020** |

## Balanço Patrimonial Consolidado

### 2024-12-31
| Linha | Valor (USD) |
|-------|-------------|
| Cash and cash equivalents | 332,720,000 |
| Trade receivables | 332,550,000 |
| Inventories | 281,000,000 |
| Property plant and equipment - net | 1,143,200,000 |
| **Total assets** | **2,089,470,000** |
| Trade payables | 259,980,000 |
| Income taxes payable | 39,770,000 |
| Long-term debt | 721,600,000 |
| **Total liabilities** | **1,021,350,000** |
| Share capital | 298,400,000 |
| Retained earnings | 769,720,000 |
| Accumulated other comprehensive income | 0 |
| **Total equity** | **1,068,120,000** |
| **Total liabilities and equity** | **2,089,470,000** ✓ |

### 2025-12-31
| Linha | Valor (USD) |
|-------|-------------|
| Cash and cash equivalents | 385,698,837 |
| Trade receivables | 372,705,000 |
| Inventories | 311,358,750 |
| Property plant and equipment - net | 1,223,347,500 |
| **Total assets** | **2,293,110,087** |
| Trade payables | 281,737,500 |
| Income taxes payable | 44,750,000 |
| Long-term debt | 676,700,000 |
| **Total liabilities** | **1,003,187,500** |
| Share capital | 323,475,000 |
| Retained earnings | 642,445,625 |
| Accumulated other comprehensive income | (324,001,962) |
| **Total equity** | **1,289,922,587** |
| **Total liabilities and equity** | **2,293,110,087** ✓ |

## Rollforward do Patrimônio Líquido de 2025

| Componente | Abertura | Lucro Líquido | Dividendos | OCI | Fechamento |
|------------|----------|---------------|------------|-----|------------|
| Share capital | 298,400,000 | — | — | — | 323,475,000 |
| Retained earnings | 769,720,000 | 24,822,020 | (80,000,000) | — | 642,445,625 |
| Accumulated OCI | 0 | — | — | (324,001,962) | (324,001,962) |
| **Total equity** | **1,068,120,000** | **24,822,020** | **(80,000,000)** | **(324,001,962)** | **1,289,922,587** |

## Arquivos de Saída
- `eliminations.csv` — 20 linhas (ambos os lados de cada eliminação)
- `consolidated_income_statement.csv` — 8 linhas
- `consolidated_balance_sheet.csv` — 28 linhas (2 datas × 14 itens de linha)
- `equity_rollforward.csv` — 20 linhas (4 componentes × 5 itens de linha)
- Mais os arquivos da Etapa 1

## Verificações de Validação (Todas PASS)
- 7 lançamentos de eliminação zeram no líquido
- 2 balanços patrimoniais consolidados fecham
- 4 saldos de fechamento do rollforward de patrimônio líquido conferem com o balanço consolidado
- Todas as verificações da Etapa 1 continuam aprovadas

## Pontos-Chave
- O CTA na consolidação é calculado como um **plug** (não somado a partir das entidades)
- Apenas dividendos externos: dividendo de $80M da US01 aos acionistas externos
- O aporte de capital da BR01 aumenta o capital social consolidado em $10.2M
- Accumulated OCI = ajuste acumulado de conversão (CTA) no nível do grupo
