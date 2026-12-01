# Fechamento Contábil e Consolidação FY2025 — Meridian Table Foods

Este repositório contém o pipeline em Python desenvolvido para o fechamento anual de **FY2025** e a consolidação das demonstrações financeiras da **Meridian Table Foods** em dólares norte-americanos (**USD**), em conformidade com os princípios contábeis norte-americanos (**US GAAP**).

---

## 1. Visão Geral e Estrutura do Grupo

A **Meridian Table Foods** é um grupo empresarial sediado nos Estados Unidos que consolida seis entidades operacionais (100% detidas pela controladora, sem ágio/*goodwill* e sem participação de não controladores):

| `entity_id` | País | Moeda Funcional | Participação Societária |
| :--- | :--- | :--- | :--- |
| **US01** | Estados Unidos | USD | Controladora (*parent*) |
| **UK01** | Reino Unido | GBP | 100% detida por US01 |
| **DE01** | Alemanha | EUR | 100% detida por US01 |
| **FR01** | França | EUR | 100% detida por US01 |
| **BR01** | Brasil | BRL | 100% detida por US01 |
| **JP01** | Japão | JPY | 100% detida por US01 |

---

## 2. O Que Foi Feito (Evolução Incremental)

O projeto foi construído de forma incremental em três scripts independentes e autossuficientes (`turn1.py`, `turn2.py` e `turn3.py`), escritos em estilo funcional (funções pequenas e puras, sem classes ou estado global mutável, utilizando apenas biblioteca padrão do Python, `pandas` e `numpy`).

### Etapa 1: Conversão dos Balancetes para USD (`turn1.py` — ASC 830-30)
- Implementação do **método da taxa corrente** (*current-rate method*) para todas as entidades:
  - **Ativos e Passivos:** convertidos pela taxa de fechamento (*CLOSING*) em `2024-12-31` e `2025-12-31`.
  - **Contas de Resultado (DRE 2025):** convertidas pela taxa média (*AVERAGE*) do exercício de 2025.
  - **Capital Social e Eventos de Patrimônio:** capital inicial mantido ao custo histórico em USD; aportes de capital e dividendos declarados convertidos pela taxa à vista (*SPOT*) da data do evento.
  - **Lucros Acumulados e CTA:** apuração pós-encerramento em `2025-12-31` e cálculo do Ajuste Acumulado de Conversão (*Cumulative Translation Adjustment* — CTA) como diferença entre o ativo líquido convertido e o patrimônio histórico/movimentado.
- Validações automáticas de soma zero nos balancetes locais, equilíbrio patrimonial em USD e reconciliação exata com o CTA de abertura de `2024-12-31`.

### Etapa 2: Consolidação do Grupo em USD (`turn2.py` — ASC 810)
- Agregação das demonstrações convertidas das seis entidades e aplicação dos lançamentos de eliminação intercompanhia:
  1. **Empréstimo intercompanhia:** eliminação do mútuo entre `US01` (ativo) e `BR01` (passivo) em `2024-12-31` e `2025-12-31`.
  2. **Juros intercompanhia:** eliminação da receita financeira de `US01` contra a despesa financeira de `BR01` em 2025.
  3. **Vendas intercompanhia de mercadorias:** eliminação da receita intercompanhia de `US01` contra o custo das mercadorias vendidas (`COGS`) de `DE01` e `FR01` (sem lucro não realizado em estoques no encerramento).
  4. **Dividendos intercompanhia:** eliminação da receita de dividendos de `US01` contra os dividendos declarados por `UK01` e `JP01`.
  5. **Investimento em controladas:** eliminação da conta de investimento em `US01` contra o capital social histórico em USD das cinco subsidiárias em ambas as datas-base.
- Geração da **DRE Consolidada**, **Balanço Patrimonial Consolidado** (apresentando o CTA do grupo em *Accumulated other comprehensive income* — AOCI) e **Demonstração das Mutações do Patrimônio Líquido** (`equity_rollforward.csv`).

### Etapa 3: Modelo Completo das Três Demonstrações (`turn3.py` — ASC 230 e ASC 830-230)
- **Demonstração dos Fluxos de Caixa Consolidada (`consolidated_cash_flow.csv`):**
  - Elaborada pelo **método indireto** a partir do lucro líquido consolidado (`Net income`).
  - Ajustes de itens não caixa (depreciação e perda cambial não realizada sobre o empréstimo em USD da `BR01`) e variações de capital de giro convertidas às taxas médias de 2025.
  - Fluxos de investimento (`Capital expenditures`), financiamento (captações/amortizações de dívida de longo prazo e dividendos pagos a acionistas externos) e linha dedicada ao **efeito das variações cambiais sobre caixa e equivalentes de caixa**, reconciliando o saldo inicial ao saldo final de caixa no balanço consolidado.
- **Movimentação do Imobilizado em USD (`ppe_rollforward_usd.csv`):**
  - Conciliação detalhada por entidade e para o consolidado (`GROUP`), segregando **Custo Bruto** (*Gross cost*), **Depreciação Acumulada** (*Accumulated depreciation*) e **Valor Contábil Líquido** (*Net book value*), evidenciando adições, depreciação e **diferença de conversão cambial** entre `2024-12-31` e `2025-12-31`.
- **Bateria Completa de Validação (`checks.csv`):**
  - 100 verificações automatizadas cobrindo integridade dos balancetes locais, equilíbrio dos balanços individuais e consolidados, partida dobrada das eliminações, amarração da mutação do PL, reconciliação do fluxo de caixa e amarração do imobilizado líquido com o balanço patrimonial.

---

## 3. Estrutura de Arquivos

### Dados de Entrada (`data/`)
- `data_entities.csv`: Cadastro das 6 entidades, moedas funcionais e estrutura societária.
- `data_chart_of_accounts.csv`: Plano de contas padrão do grupo (25 contas entre Balanço e DRE).
- `data_trial_balances.csv`: Balancetes em moeda local em `2024-12-31` (pós-encerramento) e `2025-12-31` (pré-encerramento).
- `data_fx_rates.csv`: Taxas de câmbio (`CLOSING`, `AVERAGE` e `SPOT`) expressas em USD por unidade de moeda local.
- `data_opening_translated_equity.csv`: Patrimônio líquido convertido em USD em `2024-12-31`.
- `data_equity_events.csv`: Eventos de dividendos e aportes de capital ocorridos em 2025.
- `data_intercompany_balances.csv`: Saldos intercompanhia em aberto nas datas de fechamento.
- `data_intercompany_transactions.csv`: Transações intercompanhia de vendas e juros em 2025.
- `data_ppe_rollforward_lc.csv`: Sub-razão de movimentação do ativo imobilizado em moeda local.

### Arquivos de Saída (`output/turn3/`)
| Arquivo | Descrição |
| :--- | :--- |
| `entity_balance_sheet_usd.csv` | Balanços patrimoniais individuais convertidos para USD (`2024-12-31` e `2025-12-31`). |
| `entity_income_statement_usd.csv` | Demonstrações de resultado individuais de 2025 convertidas para USD. |
| `eliminations.csv` | Lançamentos de eliminação de consolidação (débito positivo, crédito negativo). |
| `consolidated_income_statement.csv` | Demonstração do Resultado Consolidada de 2025 em USD. |
| `consolidated_balance_sheet.csv` | Balanço Patrimonial Consolidado em USD (`2024-12-31` e `2025-12-31`). |
| `equity_rollforward.csv` | Demonstração das Mutações do Patrimônio Líquido Consolidado de 2025. |
| `consolidated_cash_flow.csv` | Demonstração dos Fluxos de Caixa Consolidada de 2025 (método indireto). |
| `ppe_rollforward_usd.csv` | Movimentação do Ativo Imobilizado em USD por entidade e consolidado (`GROUP`). |
| `checks.csv` | Relatório completo de validações contábeis e amarrações (`PASS`/`FAIL`). |

---

## 4. Requisitos e Execução

- **Requisitos:** Python **3.13** ou superior, `pandas` e `numpy`.
- **Execução** (a partir da raiz do projeto, onde se encontra a pasta `data/`):

```bash
python turn3.py
```

O script exibirá todas as tabelas formatadas no terminal e salvará os arquivos CSV com precisão de duas casas decimais em `output/turn3/`.

---

## 5. Modelo LLM e Configuração de Esforço

- **Modelo LLM utilizado:** **Gemini 3 Flash** (ambiente Web, tier *Paid*)
- **Configuração de esforço (*Effort Level*):** **`1.00`** (nível máximo configurado, habilitando raciocínio analítico aprofundado para validação das regras contábeis US GAAP sob ASC 830-30, ASC 810 e ASC 230, reconciliação de efeitos cambiais e estruturação modular do código).