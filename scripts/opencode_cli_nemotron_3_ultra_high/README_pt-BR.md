# Projeto de Consolidação Contábil - Meridian Table Foods

## Visão Geral
Este projeto implementa um programa Python completo para o fechamento e consolidação do exercício FY2025 do grupo Meridian Table Foods, uma empresa alimentícia dos EUA que reporta sob US GAAP em USD.

O programa foi desenvolvido em três etapas incrementais, cada uma gerando arquivos de saída válidos e passando por rigorosos testes de validação.

---

## Etapas Implementadas

### Turn 1 — Tradução das Entidades para USD (ASC 830-30)
**Arquivo:** `turn1.py` | **Saídas:** `output/turn1/`

Traduz os trial balances de todas as 6 entidades para USD usando o **método da taxa corrente**:
- **Ativos e passivos**: taxa de fechamento na data do balanço
- **Demonstração de resultados**: taxa média de 2025
- **Capital social**: USD histórico (do arquivo `data_opening_translated_equity.csv`); aportes de 2025 à taxa spot
- **Dividendos**: taxa spot na data de declaração
- **Lucros acumulados**: abertura (histórico) + lucro líquido (USD) - dividendos (USD)
- **CTA (Ajuste de Tradução)**: "plug" para igualar patrimônio líquido traduzido a ativos líquidos traduzidos

**Entidades processadas:**
| Entidade | País | Moeda Funcional | Controle |
|----------|------|-----------------|----------|
| US01 | EUA | USD | Matriz |
| UK01 | Reino Unido | GBP | 100% |
| DE01 | Alemanha | EUR | 100% |
| FR01 | França | EUR | 100% |
| BR01 | Brasil | BRL | 100% |
| JP01 | Japão | JPY | 100% |

**Validações (todas PASS):**
- 12 trial balances somam zero (em moeda local)
- 12 balanços traduzidos equilibram (Ativos = Passivos + Patrimônio)
- 6 CTAs de 2024-12-31 conferem com `data_opening_translated_equity.csv`
- 6 DREs individuais fecham no lucro líquido reportado

---

### Turn 2 — Consolidação do Grupo (ASC 810)
**Arquivo:** `turn2.py` | **Saídas:** `output/turn2/`

Consolida as 6 entidades traduzidas eliminando exatamente os itens intercompany:

1. **Empréstimo intercompany**: US01 (ativo) vs BR01 (passivo) — $50M em ambas as datas
2. **Juros intercompany**: US01 receita vs BR01 despesa — $4M em 2025
3. **Vendas intercompany**: US01 receita vs DE01/FR01 CMV — $110M (estoque todo revendido, sem lucro não realizado)
4. **Dividendos intercompany**: US01 receita vs UK01/JP01 dividendos declarados — $38,28M
5. **Investimento em controladas**: US01 ativo vs capital social das controladas (USD histórico) — $496M (2024) / $506,2M (2025)

**Principais resultados consolidados 2025:**
- **Receita líquida (terceiros):** $2,894,144,000
- **Lucro líquido consolidado:** $24,822,020
- **Ativo total 2025:** $2,293,110,087
- **Patrimônio líquido 2025:** $1,289,922,587
- **AOCI (CTA consolidado):** -$324,001,962

**Validações (todas PASS):**
- 7 eliminações zeram (ambos os lados)
- 2 balanços consolidados equilibram
- 4 componentes do rollforward de patrimônio conferem com balanço consolidado
- Todas as validações do Turn 1 mantidas

---

### Turn 3 — Modelo de Três Demonstrações
**Arquivo:** `turn3.py` | **Saídas:** `output/turn3/`

Completa o modelo com:

#### Demonstração dos Fluxos de Caixa Consolidada (Método Indireto, ASC 230 & ASC 830-230)
| Seção | Valor (USD) |
|-------|-------------|
| **Operacional** | |
| Lucro líquido | 24,822,020 |
| Depreciação | 138,790,400 |
| Perda cambial | 1,228,800 |
| Variação contas a receber | (40,155,000) |
| Variação estoques | (30,358,750) |
| Variação fornecedores | 21,757,500 |
| Variação impostos a pagar | 4,980,000 |
| **Caixa líquido operacional** | **121,064,970** |
| **Investimento** | |
| Capex (adições imobilizado) | (176,995,600) |
| **Caixa líquido investimento** | **(176,995,600)** |
| **Financiamento** | |
| Dividendos pagos a acionistas | (80,000,000) |
| Amortização dívida de longo prazo | (44,900,000) |
| **Caixa líquido financiamento** | **(124,900,000)** |
| **Reconciliação** | |
| Efeito variação cambial sobre caixa | **233,809,467** |
| Variação líquida de caixa | **52,978,837** |
| Caixa início do exercício | 332,720,000 |
| **Caixa fim do exercício** | **385,698,837** |

#### Rollforward do Imobilizado (PP&E) em USD — Por Entidade e Grupo
Componentes: **Custo bruto**, **Depreciação acumulada**, **Valor líquido contábil**
Linhas: Saldo inicial, Adições, Depreciação, Diferença de tradução cambial, Saldo final

**Grupo (consolidado):**
| Componente | Inicial | Adições | Depreciação | Dif. Cambial | Final |
|------------|---------|---------|-------------|--------------|-------|
| Custo bruto | 1,793,800,000 | 176,995,600 | — | 66,091,900 | 2,036,887,500 |
| Deprec. acum. | (650,600,000) | — | (138,790,400) | (24,149,600) | (813,540,000) |
| **Valor líquido** | **1,143,200,000** | **176,995,600** | **(138,790,400)** | **41,942,300** | **1,223,347,500** |

**Validações (todas PASS):**
- Reconciliação de caixa: inicial + variação = final = caixa do balanço
- Fluxo de caixa: operacional + investimento + financiamento + efeito câmbio = variação líquida
- Caixa inicial/final do fluxo = caixa do balanço nas duas datas
- Valor líquido final do rollforward = "Property plant and equipment - net" do balanço (6 entidades + GRUPO)
- Total: **61 validações PASS**

---

## Arquivos de Saída Gerados

```
output/
├── turn1/
│   ├── entity_balance_sheet_usd.csv
│   ├── entity_income_statement_usd.csv
│   └── checks.csv
├── turn2/
│   ├── entity_balance_sheet_usd.csv
│   ├── entity_income_statement_usd.csv
│   ├── eliminations.csv
│   ├── consolidated_income_statement.csv
│   ├── consolidated_balance_sheet.csv
│   ├── equity_rollforward.csv
│   └── checks.csv
└── turn3/
    ├── entity_balance_sheet_usd.csv
    ├── entity_income_statement_usd.csv
    ├── eliminations.csv
    ├── consolidated_income_statement.csv
    ├── consolidated_balance_sheet.csv
    ├── equity_rollforward.csv
    ├── consolidated_cash_flow.csv
    ├── ppe_rollforward_usd.csv
    └── checks.csv
```

---

## Modelo LLM Utilizado

| Item | Detalhe |
|------|---------|
| **Modelo** | Nemotron 3 Ultra (NVIDIA) |
| **Provedor** | OpenRouter |
| **ID do Modelo** | `nvidia/nemotron-3-ultra-550b-a55b:free` |
| **Ambiente** | OpenCode (coding agent harness) |

---

## Configuração de Esforço

- **Abordagem:** Desenvolvimento incremental em 3 turns (etapas), cada um construindo sobre o anterior
- **Estilo de código:** Funções pequenas, estilo funcional, sem classes, sem estado mutável global, docstrings em todas as funções
- **Bibliotecas:** Apenas Python standard library, `pandas`, `numpy`
- **Compatibilidade:** Python 3.13+
- **Validação:** Testes automatizados em cada etapa (checks.csv) cobrindo:
  - Integridade dos trial balances
  - Equilíbrio dos balanços (entidade e consolidado)
  - Conformidade do CTA com dados de abertura
  - Fechamento das DREs no lucro líquido
  - Eliminações intercompany zeradas
  - Rollforward de patrimônio conferindo com balanço
  - Reconciliação completa do fluxo de caixa
  - Rollforward do imobilizado conferindo com balanço
- **Execução:** `python turn1.py` → `python turn2.py` → `python turn3.py` (cada arquivo standalone)

---

## Como Executar

```bash
# Etapa 1: Tradução das entidades
python turn1.py

# Etapa 2: Consolidação (inclui tudo do turn1)
python turn2.py

# Etapa 3: Modelo completo 3 demonstrações (inclui tudo do turn1 e turn2)
python turn3.py
```

Os resultados são impressos no terminal (tabelas formatadas) e salvos em `output/turnN/`.

---

## Observações Técnicas

1. **CTA na consolidação** é calculado como *plug* (não somado das entidades), garantindo que o balanço consolidado sempre equilibre
2. **Efeito cambial no fluxo de caixa** ($233,8M) reflete a desvalorização do USD frente a GBP, EUR, JPY e BRL em 2025
3. **Capital social BR01** aumentou $10,2M em 2025 (aporte de BRL 60M à taxa spot 0,17 = $10,2M)
4. **Dividendos externos** apenas os $80M da US01; dividendos intercompany (UK01→US01 e JP01→US01) eliminados
5. **Sem goodwill / sem NCI** — US01 formou todas as controladas, 100% owned
6. **Taxa média 2025** usada para todas as contas de resultado e movimentos de PPE (adições, depreciações), assumindo ocorrência uniforme ao longo do ano