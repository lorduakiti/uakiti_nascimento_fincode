# Dicionário de dados: `multinational_balance.sqlite3`

Meridian Table Foods (grupo de alimentos fictício, US GAAP, moeda de apresentação USD), benchmark de fechamento e consolidação de FY2025, dataset v1. Gerado por `benchmark/build_data_dictionary.py`; não edite manualmente.

Entidades: US01 (USD, controladora), UK01 (GBP), DE01 (EUR), FR01 (EUR), BR01 (BRL), JP01 (JPY). Datas de balanço: 2024-12-31 (abertura) e 2025-12-31 (fechamento).

## Convenções

- **Mecanismo:** SQLite, tabelas `STRICT`, criadas pelas migrações em `data/multinational_balance.sql`
  (aplicadas com `py -3.15 benchmark/migrate.py`). Dados carregados por `py -3.15 benchmark/build_db.py --rebuild`.
- **Tipos:** toda coluna numérica é `REAL` (não há colunas `INTEGER`). Identificadores, datas ISO
  (`YYYY-MM-DD`), moedas ISO 4217 e flags `Y`/`N` são `TEXT`.
- **Sinais:** `data_trial_balances`, `data_opening_translated_equity` e `data_ppe_rollforward_lc` usam débito positivo,
  crédito negativo. `data_equity_events`, `data_intercompany_balances` e `data_intercompany_transactions` contêm valores
  positivos; as colunas de tipo indicam a direção.
- **Taxas de câmbio (FX):** USD por uma unidade de moeda (`usd_per_unit`). Os valores são ilustrativos, não dados de mercado.
- **Precisão:** os valores em moeda local são exatos até os centavos (JPY: iene inteiro); todo valor sobrevive ao
  ciclo float -> CSV -> float sem alterações.
- **Nomes:** toda tabela de dados começa com `data_`, e seu arquivo CSV tem o mesmo nome
  (`data_entities` -> `data/data_entities.csv`).
- **Exportação CSV** (`py -3.15 benchmark/export_csv.py`): um `data/<table>.csv` por tabela, UTF-8 sem BOM,
  delimitador vírgula, separador decimal `.`, sem separador de milhar, quebras de linha LF, NULL como campo vazio,
  floats escritos sem arredondamento em notação simples.
- **Submissão:** apenas os arquivos `.csv` vão para a pasta `data/` do ZIP (gerado por
  `py -3.15 benchmark/package_submission.py`); este arquivo, o arquivo `.sql` e o arquivo `.sqlite3` ficam de fora.

## Migrações aplicadas

- `0001` create_reference_tables
- `0002` create_ledger_tables
- `0003` create_subledger_tables
- `0004` create_control_views

## Views

- `v_trial_balance_totals`: uma linha por entidade e balancete com `line_count` e `total_lc` (deve ser 0).

## Tabelas

### `data_entities`

Entidades jurídicas no escopo da consolidação.

- **CSV:** `data/data_entities.csv`
- **Linhas:** 6

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `entity_id` | TEXT | sim | PK | Código da entidade (US01, UK01, DE01, FR01, BR01, JP01). |
| `entity_name` | TEXT | sim |  | Razão social (fictícia). |
| `country_code` | TEXT | sim |  | Código de país ISO 3166-1 alfa-2. |
| `functional_currency` | TEXT | sim |  | Moeda funcional ISO 4217 (a moeda local para todas as entidades). |
| `parent_entity_id` | TEXT | não | FK -> data_entities.entity_id | Controladora direta; vazio para a controladora final US01. |
| `ownership_pct` | REAL | sim |  | Participação acionária da controladora, 0 < x <= 1 (1.0 = 100%). |
| `formation_date` | TEXT | sim |  | Data em que a controladora constituiu a entidade (YYYY-MM-DD). |

### `data_chart_of_accounts`

Plano de contas do grupo utilizado por todos os balancetes.

- **CSV:** `data/data_chart_of_accounts.csv`
- **Linhas:** 25

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `account_id` | TEXT | sim | PK | Código da conta. |
| `account_name` | TEXT | sim |  | Nome da conta (sem vírgulas). |
| `account_type` | TEXT | sim |  | ASSET, LIABILITY, EQUITY, REVENUE ou EXPENSE. A conta 1510 é uma conta redutora do ativo (contra-asset). |
| `statement` | TEXT | sim |  | BS (balance sheet) ou IS (income statement). |
| `is_intercompany` | TEXT | sim |  | Y quando a conta registra apenas saldos ou fluxos intragrupo. |

### `data_fx_rates`

Taxas de câmbio cotadas como USD por uma unidade de moeda (valores ilustrativos).

- **CSV:** `data/data_fx_rates.csv`
- **Linhas:** 19

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `currency` | TEXT | sim | PK | Moeda ISO 4217; linhas de USD são 1.0. |
| `rate_type` | TEXT | sim | PK | CLOSING (data do balanço), AVERAGE (média de FY2025) ou SPOT (data do evento). |
| `rate_date` | TEXT | sim | PK | Data da taxa; para AVERAGE, o último dia do período. |
| `period_start` | TEXT | não |  | Primeiro dia do período da média; preenchido apenas para AVERAGE. |
| `usd_per_unit` | REAL | sim |  | USD por 1 unidade da moeda. |

### `data_trial_balances`

Balancetes em moeda local, débito positivo e crédito negativo (cada um soma zero).

- **CSV:** `data/data_trial_balances.csv`
- **Linhas:** 161

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `entity_id` | TEXT | sim | PK, FK -> data_entities.entity_id | Código da entidade. |
| `period_end` | TEXT | sim | PK | 2024-12-31 ou 2025-12-31. |
| `tb_stage` | TEXT | sim |  | POST_CLOSING (2024: demonstração de resultado já encerrada em retained earnings) ou PRE_CLOSING (2025: contas de resultado abertas, 3100 contém o saldo inicial, 3150 contém os dividendos de FY2025 declarados). |
| `account_id` | TEXT | sim | PK, FK -> data_chart_of_accounts.account_id | Código da conta (data_chart_of_accounts). |
| `currency` | TEXT | sim |  | Moeda de amount_lc (a moeda funcional da entidade). |
| `amount_lc` | REAL | sim |  | Saldo em moeda local, débito positivo, crédito negativo. |

### `data_opening_translated_equity`

Patrimônio líquido de cada entidade em USD em 2024-12-31 conforme reportado no ano anterior (débito positivo, crédito negativo).

- **CSV:** `data/data_opening_translated_equity.csv`
- **Linhas:** 18

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `entity_id` | TEXT | sim | PK, FK -> data_entities.entity_id | Código da entidade. |
| `as_of` | TEXT | sim | PK | 2024-12-31. |
| `component` | TEXT | sim | PK | SHARE_CAPITAL (taxas históricas), RETAINED_EARNINGS ou CTA (cumulative translation adjustment; um valor devedor, ou seja, positivo, é uma perda). |
| `amount_usd` | REAL | sim |  | Valor em USD; os três componentes somam o patrimônio líquido de 2024 em moeda local multiplicado pela taxa de fechamento de 2024. |

### `data_equity_events`

Dividendos e aportes de capital de FY2025.

- **CSV:** `data/data_equity_events.csv`
- **Linhas:** 4

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `event_id` | TEXT | sim | PK | Identificador do evento. |
| `entity_id` | TEXT | sim | FK -> data_entities.entity_id | DIVIDEND: a entidade que o declara e paga. CAPITAL_CONTRIBUTION: a entidade que recebe o novo capital social. |
| `event_type` | TEXT | sim |  | DIVIDEND ou CAPITAL_CONTRIBUTION. |
| `event_date` | TEXT | sim |  | Data de declaração, que também é a data de pagamento. |
| `counterparty_entity_id` | TEXT | não | FK -> data_entities.entity_id | Acionista recebedor (DIVIDEND) ou aportante (CAPITAL_CONTRIBUTION); vazio = acionistas externos. |
| `currency` | TEXT | sim |  | Moeda de amount (a moeda funcional da entidade). |
| `amount` | REAL | sim |  | Valor positivo em currency. |

### `data_intercompany_balances`

Confirmações de saldos intercompany em cada data de balanço.

- **CSV:** `data/data_intercompany_balances.csv`
- **Linhas:** 2

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `as_of` | TEXT | sim | PK | Data do balanço patrimonial. |
| `creditor_entity_id` | TEXT | sim | PK, FK -> data_entities.entity_id | Entidade detentora do valor a receber. |
| `debtor_entity_id` | TEXT | sim | PK, FK -> data_entities.entity_id | Entidade detentora do valor a pagar. |
| `instrument` | TEXT | sim | PK | LOAN ou TRADE. |
| `denomination_currency` | TEXT | sim |  | Moeda contratual do saldo. |
| `amount` | REAL | sim |  | Valor positivo na moeda de denominação. |
| `maturity_date` | TEXT | não |  | Vencimento contratual; vazio para saldos comerciais. |

### `data_intercompany_transactions`

Fluxos intercompany de resultado de FY2025 (uniformes ao longo do ano).

- **CSV:** `data/data_intercompany_transactions.csv`
- **Linhas:** 3

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `transaction_id` | TEXT | sim | PK | Identificador da transação. |
| `period_start` | TEXT | sim |  | Primeiro dia do período. |
| `period_end` | TEXT | sim |  | Último dia do período. |
| `seller_entity_id` | TEXT | sim | FK -> data_entities.entity_id | Vendedor (SALE_OF_GOODS) ou credor (INTEREST). |
| `buyer_entity_id` | TEXT | sim | FK -> data_entities.entity_id | Comprador (SALE_OF_GOODS) ou tomador (INTEREST). |
| `transaction_type` | TEXT | sim |  | SALE_OF_GOODS (faturado na moeda do comprador, liquidado na data da fatura) ou INTEREST. |
| `denomination_currency` | TEXT | sim |  | Moeda de amount. |
| `amount` | REAL | sim |  | Total positivo de FY2025 na moeda de denominação. |

### `data_ppe_rollforward_lc`

Roll-forward do sub-razão de ativo imobilizado em moeda local (débito positivo, crédito negativo).

- **CSV:** `data/data_ppe_rollforward_lc.csv`
- **Linhas:** 48

| Coluna | Tipo | Obrigatória | Chave | Descrição |
|---|---|---|---|---|
| `entity_id` | TEXT | sim | PK, FK -> data_entities.entity_id | Código da entidade. |
| `period_start` | TEXT | sim |  | 2025-01-01. |
| `period_end` | TEXT | sim | PK | 2025-12-31. |
| `component` | TEXT | sim | PK | GROSS (custo, conta 1500) ou ACCUMULATED_DEPRECIATION (conta 1510). |
| `movement` | TEXT | sim | PK | OPENING, ADDITIONS (apenas GROSS), DEPRECIATION (apenas ACCUMULATED_DEPRECIATION), DISPOSALS (zero em FY2025) ou CLOSING. |
| `currency` | TEXT | sim |  | Moeda de amount_lc. |
| `amount_lc` | REAL | sim |  | Valor em moeda local; OPENING + movimentações = CLOSING. |
