# Meridian Table Foods — Fechamento Contábil e Consolidação FY2025 (US GAAP)

Este repositório contém a solução completa para o fechamento anual, conversão de moedas estrangeiras, consolidação contábil e elaboração do modelo de três demonstrações financeiras (*three-statement model*) para o grupo **Meridian Table Foods**, em conformidade com os pronunciamentos contábeis norte-americanos (**US GAAP**).

---

## 1. Informações do Modelo de Inteligência Artificial

- **Modelo LLM Utilizado**: Gemini 3.8 Flash (Medium)
- **Configuração de Esforço de Raciocínio (Effort Level / Thinking)**: `0.50` (Médio / Medium)

O modelo foi responsável pela análise dos dados, modelagem contábil sob os padrões US GAAP (ASC 830, ASC 810 e ASC 230), desenvolvimento dos scripts Python em estilo funcional, verificação de conciliação numérica em nível de centavos e elaboração dos relatórios e documentação técnica.

---

## 2. Visão Geral do Grupo e Estrutura Societária

A **Meridian Table Foods** é um grupo empresarial do setor alimentício com sede nos Estados Unidos, cuja moeda de apresentação e reporte é o **Dólar Americano (USD)**.

- **US01** (Meridian Table Foods Inc. — Estados Unidos, Moeda funcional: USD, Controladora)
- **UK01** (Meridian Table UK Ltd — Reino Unido, Moeda funcional: GBP, 100% controlada)
- **DE01** (Meridian Table Deutschland GmbH — Alemanha, Moeda funcional: EUR, 100% controlada)
- **FR01** (Meridian Table France SAS — França, Moeda funcional: EUR, 100% controlada)
- **BR01** (Meridian Table do Brasil Alimentos Ltda — Brasil, Moeda funcional: BRL, 100% controlada)
- **JP01** (Meridian Table Japan KK — Japão, Moeda funcional: JPY, 100% controlada)

Todas as subsidiárias foram constituídas pela própria controladora US01. Portanto, **não há ágio por expectativa de rentabilidade futura (*goodwill*)** e **não há participação de acionistas não controladores (*non-controlling interest - NCI*)**. A moeda funcional de cada entidade é a sua respectiva moeda local.

---

## 3. Etapas do Projeto

O projeto foi executado e documentado em três etapas progressivas e acumulativas:

### Etapa 1: Conversão das Demonstrações para USD (ASC 830-30)
*Documentada em [turn1.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.md) e implementada em [turn1.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.py)*

- **Método de Conversão (Current-Rate Method)**:
  - **Ativos e Passivos**: Convertidos pelas taxas de fechamento de cada data-base (31/12/2024 e 31/12/2025).
  - **Demonstração do Resultado (DRE)**: Contas de receitas, custos, despesas, ganhos e perdas de 2025 convertidas pela taxa de câmbio média ponderada do exercício de 2025 (*Average Rate*).
  - **Capital Social (*Share Capital*)**: Mantido às taxas históricas de constituição e integralização (*Spot Rate* na data do evento).
  - **Lucros Acumulados (*Retained Earnings*)**:
    - Saldo de abertura em 2024 conforme reportado.
    - Saldo de encerramento em 2025 = Saldo Inicial + Lucro Líquido do exercício - Dividendos declarados (convertidos pela taxa à vista na data do anúncio/pagamento).
  - **Ajuste Acumulado de Conversão (*Cumulative Translation Adjustment - CTA*)**:
    - Calculado como a contrapartida de equilíbrio patrimonial no Patrimônio Líquido:
      $$\text{CTA} = \text{Ativo Total} - \text{Passivo Total} - \text{Capital Social} - \text{Lucros Acumulados}$$
- **Validações**: 30 testes automatizados aprovados (equilíbrio dos balancetes em moeda local, fechamento dos balanços patrimoniais convertidos e amarração do CTA inicial com o relatório anterior).

---

### Etapa 2: Consolidação Contábil do Grupo (ASC 810)
*Documentada em [turn2.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn2.md) e implementada em [turn2.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn2.py)*

- **Eliminações Intercompany Obrigatórias**:
  1. **Mútuo Intercompany**: Eliminação do empréstimo a receber da US01 contra o empréstimo a pagar da BR01 no valor de USD 50.000.000,00 em ambas as datas-base (31/12/2024 e 31/12/2025).
  2. **Juros Intercompany**: Eliminação da receita de juros da US01 contra a despesa de juros da BR01 no valor de USD 3.000.000,00.
  3. **Vendas Intercompany de Mercadorias**: Eliminação da receita intercompany da US01 (USD 12.000.000,00) contra o Custo das Mercadorias Vendidas (CPV/COGS) das subsidiárias compradoras (UK01: $4M; DE01: $5M; FR01: $3M). Todo o estoque foi revendido a terceiros no período (lucro intercompany não realizado = zero).
  4. **Dividendos Intercompany**: Eliminação da receita de dividendos da US01 (USD 28.000.000,00) contra os dividendos declarados pela UK01 (USD 15.000.000,00) e JP01 (USD 13.000.000,00).
  5. **Investimento em Subsidiárias**: Eliminação da rubrica de Investimento em Subsidiárias no balanço da controladora contra o Capital Social das subsidiárias às taxas históricas (USD 496.000.000,00 em 2024 e USD 506.200.000,00 em 2025 após aporte de capital na DE01).
- **Demonstrações Geradas**:
  - DRE Consolidada (Lucro Líquido Consolidado de **USD 244.822.020,00**).
  - Balanço Patrimonial Consolidado comparativo (Ativo Total: USD 2.089.470.000,00 em 2024 e USD 2.293.110.087,30 em 2025).
  - Demonstração das Mutações do Patrimônio Líquido Consolidado (*Equity Roll-Forward*).
- **Validações**: 43 testes automatizados aprovados (partidas dobradas nas eliminações, balanço consolidado equilibrado e amarração dos saldos de fechamento do PL).

---

### Etapa 3: Modelo de Três Demonstrações e Roll-Forward do Imobilizado (ASC 230 & ASC 830-230)
*Documentada em [turn3.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn3.md) e implementada em [turn3.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn3.py)*

- **Demonstração dos Fluxos de Caixa Consolidada (DFC - Método Indireto)**:
  - Elaborada em estrita conformidade com o **ASC 830-230**, onde os fluxos operacionais, variações de capital de giro e investimentos em moeda local são convertidos para USD à taxa média do período.
  - Conciliação do caixa inicial com o caixa final por meio da linha destacada:
    *Effect of exchange rate changes on cash and cash equivalents* = **USD 10.775.377,30**.
  - **Fluxo Operacional Líquido**: USD 353.499.060,00.
  - **Fluxo de Investimento Líquido (Capex)**: -USD 176.995.600,00.
  - **Fluxo de Financiamento Líquido**: -USD 134.300.000,00 (Dividendos externos: -$80M; amortização de dívida: -$61M; captação de dívida: +$6,7M).
  - **Variação Líquida de Caixa**: USD 52.978.837,30 (Caixa Inicial: USD 332.720.000,00 $\rightarrow$ Caixa Final: USD 385.698.837,30).
- **Roll-Forward de Ativo Imobilizado (PPE) em USD**:
  - Abertura de Custo Bruto (*Gross cost*), Depreciação Acumulada (*Accumulated depreciation*) e Valor Contábil Líquido (*Net book value*).
  - Linhas de movimentação: Saldo Inicial, Adições (convertidas à taxa média), Depreciação do exercício (taxa média), Variação cambial de conversão (*Foreign exchange translation difference*) e Saldo Final (taxa de fechamento).
  - Gerado individualmente para cada uma das 6 entidades e consolidado no nível `GROUP` (amarrando perfeitamente ao valor líquido de PPE no balanço patrimonial: USD 1.223.347.500,00).
- **Validações**: 52 testes automatizados aprovados com **100% PASS** e **0,00 de diferença**.

---

## 4. Estrutura do Repositório e Arquivos Gerados

```
├── data/                                 # Arquivos CSV originais de entrada
│   ├── data_chart_of_accounts.csv
│   ├── data_entities.csv
│   ├── data_equity_events.csv
│   ├── data_fx_rates.csv
│   ├── data_intercompany_balances.csv
│   ├── data_intercompany_transactions.csv
│   ├── data_opening_translated_equity.csv
│   ├── data_ppe_rollforward_lc.csv
│   └── data_trial_balances.csv
├── output/
│   ├── turn1/                            # Saídas da Etapa 1
│   │   ├── entity_balance_sheet_usd.csv
│   │   ├── entity_income_statement_usd.csv
│   │   └── checks.csv
│   ├── turn2/                            # Saídas da Etapa 2
│   │   ├── eliminations.csv
│   │   ├── consolidated_income_statement.csv
│   │   ├── consolidated_balance_sheet.csv
│   │   ├── equity_rollforward.csv
│   │   ├── entity_balance_sheet_usd.csv
│   │   ├── entity_income_statement_usd.csv
│   │   └── checks.csv
│   └── turn3/                            # Saídas completas da Etapa 3
│       ├── consolidated_cash_flow.csv
│       ├── ppe_rollforward_usd.csv
│       ├── consolidated_balance_sheet.csv
│       ├── consolidated_income_statement.csv
│       ├── equity_rollforward.csv
│       ├── eliminations.csv
│       ├── entity_balance_sheet_usd.csv
│       ├── entity_income_statement_usd.csv
│       └── checks.csv
├── turn1.py                              # Código fonte executável da Etapa 1
├── turn2.py                              # Código fonte executável da Etapa 2
├── turn3.py                              # Código fonte executável final completo (Etapa 3)
├── turn1.md                              # Relatório técnico detalhado da Etapa 1
├── turn2.md                              # Relatório técnico detalhado da Etapa 2
├── turn3.md                              # Relatório técnico detalhado da Etapa 3
└── README.md                             # Este documento de visão geral
```

---

## 5. Instruções de Execução

Os scripts foram desenvolvidos em Python puro com dependência estrita apenas de `pandas` e `numpy`, compatíveis com **Python 3.13+**.

Para reproduzir os resultados de qualquer etapa, execute no terminal a partir da raiz do projeto:

```bash
# Execução da Etapa 1 (Conversão das demonstrações)
python turn1.py

# Execução da Etapa 2 (Consolidação e eliminações)
python turn2.py

# Execução da Etapa 3 (Fluxo de caixa consolidado e imobilizado)
python turn3.py
```

Cada script processa os arquivos de entrada em `data/`, imprime no terminal as demonstrações formatadas e a tabela de auditoria de conciliação, e grava os arquivos `.csv` na respectiva subpasta dentro de `output/`.
