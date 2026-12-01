# Fechamento e Consolidação Contábil FY2025 — Meridian Table Foods

Este projeto implementa, em Python funcional e autônomo (utilizando apenas biblioteca padrão, `pandas` e `numpy`), o processo completo de fechamento e consolidação do exercício de 2025 (**FY2025**) do grupo **Meridian Table Foods** sob **US GAAP** em **USD**, abrangendo a controladora `US01` (Estados Unidos) e cinco subsidiárias integrais (`UK01`, `DE01`, `FR01`, `BR01` e `JP01`).

---

## Modelo LLM e Configuração Utilizados

- **Modelo LLM**: Google Gemini 4 Hydrogen (seleção de modelo configurada no perfil `High`)
- **Configuração de esforço (*Effort Level*)**: `0.50`

---

## O que foi feito

O pipeline foi construído de forma incremental em três entregas autônomas (`turn1.py`, `turn2.py` e `turn3.py`), lendo exclusivamente os arquivos originais em `data/`:

### 1. Etapa 1 — Conversão dos Balancetes para USD (`turn1.py` / `turn1.md`)
- **Norma aplicada**: **ASC 830-30** (método da taxa corrente, moeda funcional igual à moeda local de cada entidade).
- **Regras de conversão**:
  - Ativos e passivos convertidos pela taxa de fechamento de `2024-12-31` e `2025-12-31` (com a conta `1510` de depreciação acumulada deduzida em `Property plant and equipment - net`).
  - Contas de resultado de 2025 convertidas pela taxa média anual de 2025.
  - Capital social (`Share capital`) mantido pelo histórico em USD de `2024-12-31` somado aos aportes de capital de 2025 convertidos à taxa *spot* da data do evento (`BR01`: BRL 60.000.000 × 0,17 = USD 10.200.000,00).
  - Lucros acumulados (`Retained earnings`) em `2025-12-31` apurados como saldo inicial em USD + lucro líquido em USD − dividendos convertidos à taxa *spot* da data de declaração (`UK01`: USD 27.400.000,00; `JP01`: USD 10.880.000,00; `US01`: USD 80.000.000,00).
  - Ajuste acumulado de conversão (`Cumulative translation adjustment` — CTA) calculado para igualar o patrimônio líquido convertido ao ativo líquido convertido.
- **Validação**: Todas as **42 verificações** da etapa passaram (`PASS`), confirmando soma zero de todos os balancetes, fechamento dos balanços em ambas as datas, correspondência exata do CTA de abertura de `2024-12-31`, reconciliação da movimentação do CTA em 2025 e conciliação do sub-razão de imobilizado (`data_ppe_rollforward_lc.csv`) com os balancetes locais.

### 2. Etapa 2 — Consolidação do Grupo em USD (`turn2.py` / `turn2.md`)
- **Norma aplicada**: **ASC 810** (consolidação integral das seis entidades 100% controladas, com CTA apresentado como `Accumulated other comprehensive income`).
- **Eliminações intercompany (`eliminations.csv`, em convenção Débito `+` / Crédito `-`)**:
  1. **Empréstimo intercompany**: `US01` a receber vs. `BR01` a pagar (`USD 50.000.000,00` em `2024-12-31` e `2025-12-31`).
  2. **Juros intercompany**: Receita de juros de `US01` vs. despesa de juros de `BR01` (`USD 4.000.000,00` em 2025).
  3. **Vendas intercompany de mercadorias**: Receita intercompany de `US01` vs. CMV de `DE01` e `FR01` (`EUR 100.000.000 × 1,10 = USD 110.000.000,00`, sem lucro não realizado em estoque).
  4. **Dividendos intercompany**: Receita de dividendos de `US01` vs. dividendos declarados por `UK01` e `JP01` (`USD 38.280.000,00`).
  5. **Investimento em subsidiárias**: Investimento em `US01` vs. capital social histórico em USD das subsidiárias (`USD 496.000.000,00` em `2024-12-31` e `USD 506.200.000,00` em `2025-12-31`).
- **Principais resultados consolidados (FY2025)**:
  - **Lucro líquido consolidado**: `USD 244.822.020,00` (`Receita`: `USD 2.894.144.000,00`).
  - **Ativo total = Passivo + PL consolidado**: `USD 2.089.470.000,00` (`2024-12-31`) e `USD 2.293.110.087,3046875` (`2025-12-31`).
  - **Patrimônio líquido consolidado**: `USD 1.068.120.000,00` (`2024-12-31`) e `USD 1.289.922.587,3046875` (`2025-12-31`), totalmente reconciliado na movimentação do PL (`equity_rollforward.csv`).
- **Validação**: Todas as **63 verificações** das etapas 1 e 2 passaram (`PASS`), salvas em `output/turn2/`.

### 3. Etapa 3 — Modelo Completo das Três Demonstrações (`turn3.py` / `turn3.md`)
- **Demonstração Consolidada dos Fluxos de Caixa (`consolidated_cash_flow.csv`)**:
  - Elaborada pelo **método indireto** sob **ASC 230** e **ASC 830-230**.
  - **Atividades operacionais**: `USD 353.499.060,00` (partindo do lucro líquido consolidado de `USD 244.822.020,00`, com ajuste da depreciação de `USD 138.790.400,00`, da perda cambial não caixa de `BR01` sobre o empréstimo em USD de `USD 1.228.800,00` e das variações de capital de giro à taxa média de 2025).
  - **Atividades de investimento**: `USD -176.995.600,00` (`Capital expenditures` às taxas médias de 2025; o aporte intercompany de `US01` em `BR01` é eliminado na consolidação).
  - **Atividades de financiamento**: `USD -134.300.000,00` (apresentação bruta de captações de dívida de `USD 6.700.000,00`, amortizações de `USD -61.000.000,00` e dividendos pagos a acionistas externos de `USD -80.000.000,00`).
  - **Efeito cambial sobre caixa e equivalentes**: `USD 10.775.377,3046875`, conciliando o caixa inicial de `USD 332.720.000,00` ao caixa final de `USD 385.698.837,3046875` (variação líquida de `USD 52.978.837,3046875`).
- **Movimentação de Imobilizado em USD (`ppe_rollforward_usd.csv`)**:
  - Detalhada por entidade (`US01`, `UK01`, `DE01`, `FR01`, `BR01`, `JP01`) e consolidado (`GROUP`), separando `Gross cost`, `Accumulated depreciation` e `Net book value`, com saldo inicial, adições, depreciação, diferença de conversão cambial (`Foreign exchange translation difference`) e saldo final.
  - Saldo final consolidado (`GROUP`): custo bruto `USD 2.036.887.500,00`, depreciação acumulada `USD -813.540.000,00` e valor contábil líquido `USD 1.223.347.500,00`, conciliando com o balanço consolidado.
- **Validação**: Todas as **105 verificações** das etapas 1, 2 e 3 passaram (`PASS`), salvas em `output/turn3/`.

---

## Estrutura de Arquivos do Projeto

- `data/` — Bases CSV originais de entrada (`data_entities.csv`, `data_chart_of_accounts.csv`, `data_trial_balances.csv`, `data_fx_rates.csv`, `data_opening_translated_equity.csv`, `data_equity_events.csv`, `data_intercompany_balances.csv`, `data_intercompany_transactions.csv`, `data_ppe_rollforward_lc.csv`).
- `turn1.py`, `turn2.py`, `turn3.py` — Scripts Python autônomos de cada etapa.
- `turn1.md`, `turn2.md`, `turn3.md` — Respostas finais formatadas em Markdown com metodologia, tabelas, validações e código de cada etapa.
- `output/turn2/` — Arquivos CSV gerados pela etapa 2 (`entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv`, `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv`, `equity_rollforward.csv`, `checks.csv`).
- `output/turn3/` — Arquivos CSV gerados pela etapa 3 (os mesmos da etapa 2 mais `consolidated_cash_flow.csv`, `ppe_rollforward_usd.csv` e `checks.csv` atualizado com 105 verificações).

---

## Como Executar

Requer **Python 3.13+** com `pandas` e `numpy` instalados (verificado no ambiente com Python 3.15.0, pandas 3.1.0 e numpy 2.5.4):

```bash
python turn1.py
python turn2.py
python turn3.py
```

Cada script imprime todas as tabelas formatadas e o quadro de validações no terminal e grava os arquivos CSV correspondentes em `output/turn1/`, `output/turn2/` e `output/turn3/`.
