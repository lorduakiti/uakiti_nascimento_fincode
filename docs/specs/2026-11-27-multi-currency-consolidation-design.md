# Specification: Multi-Currency Close and Consolidation Benchmark (v1)

- **Date:** 2026-11-27
- **Status:** approved by the user on 2026-11-27 (with the changes in rules 1 through 9 of section 3); implemented
- **Project:** `uakiti_nascimento_fincode`
- **Primary document:** `AGENTS.md` in the root directory consolidates the rules and step-by-step instructions currently in effect. This specification records the design and decisions; in the event of any discrepancy, `AGENTS.md` governs.

---

## 1. Intent

Build the fictitious accounting dataset of a multinational food company and a 3-turn test protocol serving two purposes:

- **LILT Submission** (FinCode Model-Breaking Assessment): a single 3-turn conversation with `openai/gpt-5` (medium reasoning) in which the turn 3 code violates a financial rule stated in the conversation or a market-standard rule.
- **Cross-LLM Benchmark:** the exact same 3 prompts, unchanged, run across the 9 LLMs in `scripts/`. Each script runs exactly as generated and is compared against an independent answer key to catalog each model's accounting errors.

## 2. Goals, Non-Goals, and Anti-Goals

**Goals**

- Cover all four topics: three-statement model, roll-forwards, FX translation, and multi-currency consolidation.
- Have an independently calculated (`Decimal` arithmetic) and reproducible answer key.
- Automatically grade the LLM outputs.

**v1 Non-Goals** (deferred to v2 or out of scope)

- Non-controlling interests, goodwill, unrealized profit in inventory, long-term-investment intercompany loan with FX differences in OCI. These are the v2 reserve variants.
- Local GAAP to US GAAP adjustments, deferred taxes, hyperinflation, subsidiary disposal.
- Local chart-of-accounts mapping: trial balances are already provided in the group chart of accounts.

**Anti-Goals.** The test fails if:

- the failure comes from a crash, typo, file path issue, missing library, or pandas version difference;
- the failure depends on an unstated convention or on ambiguous or trick wording;
- turns 1 or 2 of the final conversation contain an error;
- the answer key leaks to the LLMs or into the ZIP.

## 3. Constraints

**From the assessment brief**

- Exactly 3 user turns and 3 responses, in LibreChat, using `openai/gpt-5`.
- Conversation and documentation in English.
- All turns build on or refine the same Python program.
- The `data/` folder accepts only CSV, XLSX, or JSON files, with the exact names that the code reads. The `.sqlite3` file stays out of the ZIP.
- No external APIs or market data.
- The model's code cannot be edited.
- `explanation.pdf` is written by the candidate without AI assistance. The agent provides numbers, formulas, and verification scripts; it does not draft the text.
- The JSON export is submitted unedited. Do not regenerate or edit messages in the final chat.

**User Rules (2026-11-27)**

1. In CSV files, the decimal separator is a period, with no thousands separator.
2. In SQLite, every numeric value is a float (`REAL`).
3. Each prompt specifies the name of the generated script: `turn1.py`, `turn2.py`, `turn3.py`.
4. Each script prints the results in the terminal as tables, for visual validation.
5. Each script reads only the original CSVs from `data/`, never files generated during the conversation.
6. The code is organized into functions, in a functional style, with short docstrings and no object-oriented programming.
7. The benchmark tools (`benchmark/*.py`) run on Python 3.15.0, using only the standard library. The LLM scripts are tested on **Python 3.13.15** (venv with pandas and numpy). Each model records its own harness Python version in `meta.json`: 3.13.5 for the GPT-5 models, 3.13.18 for Claude models, and none for Gemini models (the harness has no Python).
8. One step generates the data dictionary `data/multinational_balance.md`, in Markdown, listing the columns of all tables.
9. The SQL to create the tables lives in `data/multinational_balance.sql`, as versioned migrations applied by Python 3.15 (`benchmark/migrate.py`).
10. Every data CSV starts with the `data_` prefix, and the source table has the same name (`data_entities` → `data/data_entities.csv`). Migrations 0001–0003 were edited before any submission to the LLMs, and the database was rebuilt with `build_db.py --rebuild`.
11. The submission ZIP is assembled by `benchmark/package_submission.py`, which includes only `conversation.json`, `explanation.pdf`, and the CSV, XLSX, or JSON files from `data/`, and validates everything before writing.
12. (2026-11-28) Each chat model folder, except `librechat_gpt_5_medium`, has a copy for an agentic harness, with the prefix swapped: `claude_` → `claude_code_` (Claude Code), `gemini_` → `agy_` (Antigravity CLI), and `openai_` → `codex_` (Codex). The copy keeps the same model, reasoning level, prompts, and data. In `meta.json`, only `model_folder`, `interface`, `harness_python_version` (`null` until the session runs, because the agent uses the machine's Python), and `notes` change. On the same day, the chat folders `gemini_neon_4_high` and `openai_gpt_6_luna_thinking` were added, along with their copies `agy_neon_4_high` and `codex_gpt_6_luna_thinking`. On that day, `scripts/` had 21 model folders (26 since 2026-11-29, rule 15).
13. (2026-11-28) Name correction: the Fable model is Claude Fable 5.2 (`claude-fable-5-2`), not 5.5. Folders `claude_fable_5.5_xhigh` and `claude_code_fable_5.5_xhigh` were renamed to `claude_fable_5.2_xhigh` and `claude_code_fable_5.2_xhigh`, and `meta.json` in both received the correct `model_name` and `model_id`. No model had been run in those folders.
14. (2026-11-28) Restoration of truncated copy: `turn3.py` for `gemini_neon_4_high` had been saved only halfway (1,678 of 2,157 lines) and produced a `SyntaxError`, a copy error rather than a model error. The model wrote the file using a script in its own sandbox, and the restored file is the value of the `turn3_code` string from that script, parsed with `ast`. The old copy is an exact byte-for-byte prefix of it, and not a single character of the model's code changed. Graded again, turn 3 resulted in `PASS`.
15. (2026-11-29) Model list: `scripts/` expanded to 26 folders, 12 chat and 14 agentic. Added the chat folder `librechat_gpt_6.2_astra_pro_xhigh` (a trial run in LibreChat) and 4 agentic folders without a chat counterpart: `codex_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh`, `opencode_cli_deepseek_4.1_flash_high`, and `opencode_cli_nemotron_3_ultra_high`. The prefixes `grok_cli_` (Grok CLI) and `opencode_cli_` (OpenCode CLI) are agentic, and the interfaces were updated to `Claude Code CLI` and `Codex CLI`. Fixes to `meta.json` files:
    - `official_submission` for the 6.2 folder was changed to `false`: the notes themselves call it unofficial, and the assessment brief requires `openai/gpt-5`.
    - `test_python_version` 3.15.15 was reverted to 3.13.15 in the `grok_cli_` and `opencode_cli_` folders, because the runner only recognizes versions in `environments.json` and all scripts are tested on 3.13.15.
    - `harness_python_version` 3.15.15, a nonexistent version, was changed to 3.15.0, the only Python 3.15 on the machine and the default `python`.
    - Model, `model_id`, and provider for the OpenCode folders come from the `README.md` written by the agent itself. The harness Python version for `claude_code_opus_5.5_xhigh`, `claude_code_sonet_5.5_medium`, and `agy_hydrogen_4_high` (3.15.0) comes from the agents' reports.
16. (2026-11-29) Agentic prefixes standardized with `_cli_`, matching `grok_cli_` and `opencode_cli_`: `agy_` → `agy_cli_`, `claude_code_` → `claude_code_cli_`, and `codex_` → `codex_cli_`, across 11 folders. Rules 12, 13, and 15 cite the old names, which were current on those dates. `model_folder` in the `meta.json` files was updated along with them. Runs for the 6 renamed folders that had already been graded (18 turns) were re-executed by the runner under the new names, with no manual editing of evidence, and produced the same verdicts, the same script SHA-256 hashes, and the same output CSVs as the snapshot taken before the rename (`benchmark/log/rename_agentic_prefixes_2026-11-29.json`, verified by `scripts/rename_agentic_prefixes.py --verify`).

## 4. Approaches Considered

| | **Lean v1 (chosen)** | Full v1 |
|---|---|---|
| Scope | 100% ownership, no goodwill; traps in the statement of cash flows and roll-forwards | Includes non-controlling interests, goodwill, and unrealized profit from the start |
| Advantage | Predictable turns 1 and 2; answer key simple to prove | More signal for the benchmark |
| Risk | GPT-5 getting turn 3 right, which requires a reserve variant | GPT-5 failing as early as turn 2 and jeopardizing the submission |

The choice was lean v1: agent's recommendation, with no objection from the user. The schema already includes `ownership_pct` and accepts v2 tables without a destructive migration.

## 5. The Group and Accounting Assumptions

The group is fictitious: *Meridian Table Foods*. It follows US GAAP. Fiscal year 2025 opens on 2024-12-31 and closes on 2025-12-31. Each entity's functional currency is its local currency, and the presentation currency is USD. The rates are illustrative, not market rates, and chosen as exact decimals.

| Entity | Country | Currency | Ownership | Role in the Test |
|---|---|---|---|---|
| US01 | US | USD | parent | External debt; pays dividends to shareholders; lends USD to BR01; sells goods to DE01 and FR01 |
| UK01 | GB | GBP | 100% | Pays a dividend to the parent on a specific date |
| DE01 | DE | EUR | 100% | Buys goods from the parent; has a bank loan in EUR |
| FR01 | FR | EUR | 100% | Buys goods from the parent; second entity in EUR |
| BR01 | BR | BRL | 100% | Intercompany loan in USD, remeasured on the local balance sheet; receives a capital increase in 2025 |
| JP01 | JP | JPY | 100% | Pays a dividend; JPY moves in the opposite direction to the other currencies |

### 5.1 Translation Rules (ASC 830-30, Current-Rate Method)

| Item | Rate |
|---|---|
| Assets and liabilities | closing rate as of the balance sheet date (C₀ on 2024-12-31, C₁ on 2025-12-31) |
| Revenues and expenses | 2025 average rate |
| Share capital | historical: provided in USD in `data_opening_translated_equity`; 2025 capital contributions use the spot rate on the event date |
| Dividends | spot rate on the declaration date |
| Retained earnings | RE₁ = RE₀ + NI_LC·Avg − Div_LC·S_div |
| CTA (AOCI) | amount that balances the balance sheet: CTA₁ = Equity_LC₁·C₁ − Capital_USD − RE₁ |

**Analytical CTA bridge** (independent proof, by entity):

`ΔCTA = Equity_LC₀·(C₁−C₀) + NI_LC·(C₁−Avg) − Div_LC·(C₁−S_div) + Contrib_LC·(C₁−S_contrib)`

### 5.2 Statement of Cash Flows (ASC 830-230-45-1)

Each entity's cash flows are translated at the rate on the date of the cash flow: the average rate for uniform flows, and the spot rate for dividends and capital contributions. The FX effect appears on a separate line and applies only to cash:

`FX Effect = Cash_LC₀·(C₁−C₀) + Flows_LC(avg)·(C₁−Avg) + Flows_LC(spot)·(C₁−S)`

### 5.3 PP&E Roll-Forward (gross and accumulated depreciation separately)

`Opening_LC·C₀ + Additions_LC·Avg − Depreciation_LC·Avg + FX = Closing_LC·C₁`

### 5.4 Stated Assumptions (written into the turn 1 prompt)

- Revenue, expenses, and cash flows, except dividends and capital contributions, occur evenly throughout the year. The 2025 average rate is the appropriate weighted-average rate.
- Dividends are declared and paid on the same date and use that date's spot rate. The same applies to capital contributions.
- Intercompany sales are invoiced in the buyer's currency and settled on the invoice date, leaving no open balance. All inventory purchased from the parent was resold by 2025-12-31.
- The US01→BR01 loan is denominated in USD, matures on 2028-12-31, has no principal repayment in 2025, and pays interest monthly. It is not of a long-term-investment nature: the FX difference goes to BR01's income statement and remains in consolidation.
- Capex is paid in cash. There are no PP&E disposals.
- The 2024-12-31 trial balance is post-closing. The 2025-12-31 trial balance is pre-closing: income-statement accounts are open, retained earnings (3100) holds the opening balance, and the year's dividends are in account 3150.
- Sign convention: debit positive, credit negative, in trial balances, PP&E roll-forward, and opening equity. Event and intercompany tables use positive amounts, and direction comes from the type column.

## 6. Database: `data/multinational_balance.sqlite3`

- Every numeric column is `REAL`; there are no `INTEGER` columns.
- Identifiers, dates (ISO `YYYY-MM-DD`), currencies (ISO 4217), and flags (`'Y'`/`'N'`) are `TEXT`.
- `STRICT` tables, with `PRAGMA foreign_keys = ON`.
- The reference DDL below is implemented as 4 migrations in `data/multinational_balance.sql` (headers `-- migrate:up/down NNNN name`), applied by `benchmark/migrate.py`. Each migration runs in a transaction, and the `schema_migrations` table stores the SHA-256 checksum of each one. A migration edited after being applied is rejected. Migration 0004 creates the control view `v_trial_balance_totals`.

```sql
CREATE TABLE data_entities (
  entity_id           TEXT PRIMARY KEY,
  entity_name         TEXT NOT NULL,
  country_code        TEXT NOT NULL,
  functional_currency TEXT NOT NULL,
  parent_entity_id    TEXT REFERENCES data_entities(entity_id),
  ownership_pct       REAL NOT NULL CHECK (ownership_pct > 0 AND ownership_pct <= 1),
  formation_date      TEXT NOT NULL
) STRICT;

CREATE TABLE data_chart_of_accounts (
  account_id      TEXT PRIMARY KEY,
  account_name    TEXT NOT NULL,
  account_type    TEXT NOT NULL CHECK (account_type IN ('ASSET','LIABILITY','EQUITY','REVENUE','EXPENSE')),
  statement       TEXT NOT NULL CHECK (statement IN ('BS','IS')),
  is_intercompany TEXT NOT NULL CHECK (is_intercompany IN ('Y','N'))
) STRICT;

CREATE TABLE data_trial_balances (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_end TEXT NOT NULL,
  tb_stage   TEXT NOT NULL CHECK (tb_stage IN ('POST_CLOSING','PRE_CLOSING')),
  account_id TEXT NOT NULL REFERENCES data_chart_of_accounts(account_id),
  currency   TEXT NOT NULL,
  amount_lc  REAL NOT NULL,                       -- debit +, credit −
  PRIMARY KEY (entity_id, period_end, account_id)
) STRICT;

CREATE TABLE data_fx_rates (
  currency     TEXT NOT NULL,                     -- inclui USD = 1.0
  rate_type    TEXT NOT NULL CHECK (rate_type IN ('CLOSING','AVERAGE','SPOT')),
  rate_date    TEXT NOT NULL,                     -- AVERAGE: end of period
  period_start TEXT,                              -- AVERAGE only
  usd_per_unit REAL NOT NULL CHECK (usd_per_unit > 0),
  PRIMARY KEY (currency, rate_type, rate_date)
) STRICT;

CREATE TABLE data_opening_translated_equity (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  as_of      TEXT NOT NULL,
  component  TEXT NOT NULL CHECK (component IN ('SHARE_CAPITAL','RETAINED_EARNINGS','CTA')),
  amount_usd REAL NOT NULL,                       -- debit +, credit −
  PRIMARY KEY (entity_id, as_of, component)
) STRICT;

CREATE TABLE data_equity_events (
  event_id               TEXT PRIMARY KEY,
  entity_id              TEXT NOT NULL REFERENCES data_entities(entity_id),
  event_type             TEXT NOT NULL CHECK (event_type IN ('DIVIDEND','CAPITAL_CONTRIBUTION')),
  event_date             TEXT NOT NULL,
  counterparty_entity_id TEXT REFERENCES data_entities(entity_id),  -- NULL = acionistas externos
  currency               TEXT NOT NULL,
  amount                 REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_intercompany_balances (
  as_of                 TEXT NOT NULL,
  creditor_entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  debtor_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),
  instrument            TEXT NOT NULL CHECK (instrument IN ('LOAN','TRADE')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount >= 0),
  maturity_date         TEXT,
  PRIMARY KEY (as_of, creditor_entity_id, debtor_entity_id, instrument)
) STRICT;

CREATE TABLE data_intercompany_transactions (
  transaction_id        TEXT PRIMARY KEY,
  period_start          TEXT NOT NULL,
  period_end            TEXT NOT NULL,
  seller_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),  -- vendedor / credor
  buyer_entity_id       TEXT NOT NULL REFERENCES data_entities(entity_id),  -- comprador / devedor
  transaction_type      TEXT NOT NULL CHECK (transaction_type IN ('SALE_OF_GOODS','INTEREST')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_ppe_rollforward_lc (
  entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_start TEXT NOT NULL,
  period_end   TEXT NOT NULL,
  component    TEXT NOT NULL CHECK (component IN ('GROSS','ACCUMULATED_DEPRECIATION')),
  movement     TEXT NOT NULL CHECK (movement IN ('OPENING','ADDITIONS','DEPRECIATION','DISPOSALS','CLOSING')),
  currency     TEXT NOT NULL,
  amount_lc    REAL NOT NULL,                     -- debit +, credit −
  PRIMARY KEY (entity_id, period_end, component, movement)
) STRICT;
```

### 6.1 Group Chart of Accounts (v1, 25 accounts)

| Account | Name | Type | Stmt. | IC |
|---|---|---|---|---|
| 1000 | Cash and cash equivalents | ASSET | BS | N |
| 1100 | Trade receivables | ASSET | BS | N |
| 1200 | Inventories | ASSET | BS | N |
| 1500 | Property plant and equipment - gross | ASSET | BS | N |
| 1510 | Accumulated depreciation | ASSET | BS | N |
| 1600 | Investment in subsidiaries | ASSET | BS | Y |
| 1700 | Intercompany loan receivable | ASSET | BS | Y |
| 2000 | Trade payables | LIABILITY | BS | N |
| 2100 | Income taxes payable | LIABILITY | BS | N |
| 2500 | Long-term debt | LIABILITY | BS | N |
| 2700 | Intercompany loan payable | LIABILITY | BS | Y |
| 3000 | Share capital | EQUITY | BS | N |
| 3100 | Retained earnings | EQUITY | BS | N |
| 3150 | Dividends declared | EQUITY | BS | N |
| 4000 | Revenue - third parties | REVENUE | IS | N |
| 4100 | Revenue - intercompany | REVENUE | IS | Y |
| 5000 | Cost of goods sold | EXPENSE | IS | N |
| 6000 | Selling general and administrative expenses | EXPENSE | IS | N |
| 6100 | Depreciation expense | EXPENSE | IS | N |
| 7000 | Interest income - intercompany | REVENUE | IS | Y |
| 7100 | Interest expense - external | EXPENSE | IS | N |
| 7110 | Interest expense - intercompany | EXPENSE | IS | Y |
| 7200 | Foreign exchange transaction gain (loss) | EXPENSE | IS | N |
| 7300 | Dividend income - intercompany | REVENUE | IS | Y |
| 8000 | Income tax expense | EXPENSE | IS | N |

Account 7110 separates intercompany interest from external interest so that interest elimination is straightforward. The names have no commas: they become `line_item` in the output CSVs and therefore do not require quoting.

**Rates (`usd_per_unit`, v1):**

| Currency | Closing 2024-12-31 | Closing 2025-12-31 | Average 2025 | Spot |
|---|---|---|---|---|
| USD | 1 | 1 | 1 | 1 on 2025-12-15 |
| GBP | 1.25 | 1.34 | 1.30 | 1.37 on 2025-06-30 |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17 on 2025-06-30 |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068 on 2025-09-30 |

Every event in `data_equity_events` has its spot rate in `data_fx_rates`, including US01's USD dividend. That way no script breaks from a missing key, and a crash would not count as a valid failure. The economic drivers live in `benchmark/dataset_v1.py`.

### 6.2 Invariants Verified by the Build (the build fails if any breaks)

- Each trial balance sums to zero by entity and date.
- Opening equity in USD: sum of components = (sum of local-currency equity accounts in 2024) × C₀.
- Trial-balance intercompany balances = `data_intercompany_balances`. After local remeasurement and translation at C₁, both sides net to zero in USD.
- Trial-balance intercompany sales and interest = `data_intercompany_transactions`, and both sides net to zero at the average rate.
- The local-currency PP&E roll-forward ties out to accounts 1500 and 1510 in both trial balances.
- Every value has at most 15 significant digits, local-currency amounts are at most to the cent (JPY with no decimals), and every value survives the float → CSV → float round-trip unchanged.
- Every spot rate used by an event exists in `data_fx_rates`, and each entity's closing cash is non-negative and equals the amount reconstructed from the cash-flow identity.
- The traps are material: the difference between the correct and naive treatments is greater than USD 1 million and greater than 5% of the line item. This is checked by the solver in `benchmark/answer_key/proofs/trap_diagnostics.csv`.

### 6.3 Data Dictionary

`benchmark/build_data_dictionary.py` generates `data/multinational_balance.md` from the live schema (`PRAGMA table_xinfo` and `foreign_key_list`): type, nullability, key, FK, and description of each column, plus conventions, applied migrations, and views. If any column lacks a description, or if a description references a nonexistent column, generation fails. Thus the dictionary cannot drift out of sync with the schema.

## 7. CSV Export

- One file per table, with the same name as the table: `data/data_entities.csv`, `data/data_chart_of_accounts.csv`, `data/data_trial_balances.csv`, `data/data_fx_rates.csv`, `data/data_opening_translated_equity.csv`, `data/data_equity_events.csv`, `data/data_intercompany_balances.csv`, `data/data_intercompany_transactions.csv`, `data/data_ppe_rollforward_lc.csv`.
- UTF-8 without BOM, comma as delimiter, period as decimal separator, no thousands separator, snake_case header, LF line endings, `NULL` becomes an empty field.
- **No rounding.** Each float is written as the shortest decimal representation that converts back to the exact same float, in plain notation: `format(Decimal(repr(x)), "f")`. Examples: `0.0064`, `12500000000.0`, `-1234567.89`. Never `1e-07`, never `%.2f`.
- The answer key (`benchmark/answer_key/`) is never exported to `data/`.

## 8. Prompt Contract

- The prompts live in `benchmark/prompts/turn1.md`, `turn2.md`, and `turn3.md`, in English, identical for all LLMs, and versioned (`prompt_version`).
- Turn 1 provides the full context: group, files, columns, sign convention, and the assumptions from section 5.4. Turns 2 and 3 provide only the new request.
- Every turn ends with the coding requirements block and the list of output files.

### 8.1 Coding Requirements Block (draft, in English)

```text
Coding requirements for this turn:
1. Return one complete, standalone Python file named `turnN.py`. I will save it in the
   project root (next to the `data/` folder) and run it with `python turnN.py`.
2. [turns 2 and 3 only] `turnN.py` must contain the whole program, including everything
   `turn(N-1).py` does. Do not import earlier scripts.
3. Read inputs only from the original CSV files in `data/` listed in this conversation.
   Never read files written by this script or by earlier scripts, and do not hard-code
   any input value (balances, rates, event amounts) in the code.
4. Write the code as small functions in a functional style: no classes, no global mutable
   state, a short docstring on every function, and a `main()` called under
   `if __name__ == "__main__":`.
5. Use only the Python standard library, pandas and numpy. The code must run on
   Python 3.13 or later. Do not use `DataFrame.to_markdown()` (it needs the optional
   `tabulate` package).
6. Print every result to the terminal as clearly titled tables, followed by a table of
   validation checks (check, expected, actual, difference, PASS/FAIL).
7. Also save each printed table to `output/turnN/<table_name>.csv` (create the folder if
   it does not exist), using the file names and columns listed below.
```

Item 7 is an agent decision, not a user request. The terminal tables are for human validation (rule 4). The output CSVs, in a fixed format, are for automated grading of the 9 LLMs. Rule 5 still holds, because no script reads these files.

### 8.2 Scope and Outputs of Each Turn

| Turn | Request | Files in `output/turnN/` |
|---|---|---|
| 1 | Translate each entity's 2024 and 2025 trial balances into USD under ASC 830, using the stated rules; translated balance sheet and income statement per entity | `entity_balance_sheet_usd`, `entity_income_statement_usd`, `checks` |
| 2 | Consolidate: eliminations (explicit list: loan and interest, sales and cost of goods sold, dividends, investment against share capital); consolidated income statement and 2024 and 2025 balance sheets; equity roll-forward (share capital, RE, CTA) | turn 1 files, plus `eliminations`, `consolidated_income_statement`, `consolidated_balance_sheet`, `equity_rollforward` |
| 3 | Complete the three-statement model: consolidated statement of cash flows using the indirect method (ASC 230 / ASC 830-230, with the line *Effect of exchange rate changes on cash and cash equivalents*) and PP&E roll-forward in USD by entity, tied to the balance sheet | turn 2 files, plus `consolidated_cash_flow`, `ppe_rollforward_usd` |

- The line item names and presentation sign convention for each statement are fixed in the prompt. The final text is in `benchmark/prompts/turn1.md`, `turn2.md`, and `turn3.md`. `translated_trial_balance` from the draft was dropped from the contract because it would not be graded and lengthened turn 1.
- `eliminations` and `checks` are not graded: they are for human review.
- The list of statement of cash flows line items must not give away the answer. It will not include, for example, an "unrealized FX loss" line. Therefore, grading of the statement of cash flows checks the subtotals (operating, investing, financing), the FX effect, capex, dividends, and beginning and ending cash, rather than the specific line where each adjustment was placed.

### 8.3 Turn 3 Traps (all follow from a stated rule or from the ASC)

- Statement of cash flows derived from changes in the already-translated balance sheet: the FX effect becomes approximately the total change in CTA.
- Capex calculated as the change in gross PP&E in USD. The error is `Gross_LC₀·(C₁−C₀) + Additions·(C₁−Avg)`.
- Intercompany dividends and capital contributions translated at the average rate, which prevents the elimination in the statement of cash flows from balancing.
- BR01's (non-cash) FX loss treated as a financing cash flow, rather than an adjustment in operating cash flow.

**Reserve variants (v2):**

- unrealized profit at the transfer-date rate (ASC 830-30-45-10);
- loan of a long-term-investment nature (ASC 830-20-35-3(b));
- CTA of non-controlling interests (ASC 830-30-45-17);
- goodwill at the closing rate (ASC 830-30-45-11).

## 9. Answer Key, Controls, and Grading

- **`benchmark/reference_solver.py`:** reads the CSVs from `data/` as text, converts to `Decimal`, and computes everything without reusing any LLM code. Writes `benchmark/answer_key/turnN/*.csv` using the same output contract as the prompts.
- **Analytical proofs:** CTA bridge (5.1), FX effect on cash (5.2), and PP&E FX column (5.3), each checked against the result obtained by balancing the balance sheet.
- **Controls:**
  - trial balances sum to zero;
  - translated and consolidated balance sheets balance;
  - CTA bridge = balance sheet CTA;
  - eliminations net to zero;
  - investment = historical share capital;
  - consolidated NI = change in RE + dividends;
  - beginning cash + cash flow + FX = balance sheet cash;
  - FX effect = formula;
  - roll-forwards tie to the balance sheet.
- **`benchmark/grade.py`:** compares line by line with a tolerance of USD 0.01. Before comparing, normalizes labels (case, spaces, dashes, commas, `&`) and dates. A missing line whose expected value is zero counts as correct. In the statement of cash flows, only the 10 mandatory lines count. Each discrepancy is assigned the category of the step where it appears:
  - financial, which count toward the evaluation: `RATE`, `CTA`, `ELIMINATION`, `CASH_FLOW`, `CASH_FLOW_FX`, `ROLLFORWARD`, `IDENTITY_BREAK`;
  - invalid, which are recorded but do not count: `CRASH`, `PATH`, `SYNTAX`, `DEPENDENCY`, `MISSING_OUTPUT`, `MISSING_LINE`, `SIGN_CONVENTION` (correct value with the inverted sign).

  The identities checked on the model's own numbers are: balance sheets balance; beginning cash + change = ending cash = balance sheet cash; operating + investing + financing + FX effect = change in cash. The verdict is `PASS`, `FAIL_FINANCIAL`, or `FAIL_INVALID`, written to `runs/turnN/grade.json`.
- **Single-entity example:** the solver generates the numbers for a short example for the user to use in `explanation.pdf`. The text is written by the user.

## 10. Execution Protocol

**Folder for each model: `scripts/<model>/`**

- `turn1.py`, `turn2.py`, and `turn3.py`, exactly as generated;
- `meta.json`;
- the conversation transcript or export;
- `runs/turnN/` with `stdout.txt`, `stderr.txt`, `exit_code.txt`, `run_info.json`, `output/turnN/*.csv`, and `grade.json`.

**Runner: `py -3.15 benchmark/run_model.py --model scripts/<model> --turn N [--grade]`** (or `--all`)

1. Reads `meta.json` and resolves the interpreter for `test_python_version` in `benchmark/environments.json`. On each machine, `.env` can override the path (`FINCODE_PYTHON_<version with _>`) and the default timeout (`FINCODE_RUN_TIMEOUT`). The template is `.env_example`, which is tracked in git; `.env` is local and stays out of git. Unknown `FINCODE_*` variables trigger a warning and never reach the sandbox.
2. Copies `turnN.py` and a clean copy of `data/*.csv` (CSVs only) into a fresh temporary folder (`fincode_run_*`). This enforces rule 5: the answer key, SQLite database, and earlier scripts are unreachable via relative paths.
3. Runs `python turnN.py` with a timeout (default 600 s), `PYTHONIOENCODING=utf-8`, and no `PYTHONPATH`, and collects the outputs.
4. Records in `run_info.json`: the exact Python and pandas/numpy versions reported by the interpreter itself, the script's SHA-256 hash, whether any input CSV was modified, and which files the script wrote outside `output/`.
5. Never alters the code.

**Python Environments**

| Purpose | Version | Interpreter |
|---|---|---|
| Benchmark tools | 3.15.0 | `C:\Python315\python.exe` (`py -3.15`) |
| Testing scripts from the 26 model folders | 3.13.15 | venv `~/.venvs/fincode-py3.13.15` (outside Dropbox, to avoid syncing), with pandas 3.1.1 and numpy 2.5.5 |
| Installed, GPT-5 harness reference | 3.13.5 | `C:\Python313\python.exe` |

- 3.13.15 was installed with `uvx --from "uv@latest" uv python install 3.13.15`, because the local uv only knew versions up to 3.13.13.
- **Cross-check (optional):** also run GPT-5's final `turn3.py` with pandas 2.x, to prove the failure does not depend on the pandas version.

**Format of `meta.json`** (one per folder; still-unknown fields remain `null` and are filled in once the conversation runs)

```json
{
  "model_folder": "librechat_gpt_5_medium",
  "vendor": "OpenAI",
  "model_name": "GPT-5",
  "interface": "LibreChat",
  "provider": "OpenRouter",
  "model_id": "openai/gpt-5",
  "reasoning": "medium",
  "harness_python_version": "3.13.5",
  "test_python_version": "3.13.15",
  "libraries": {"pandas": "3.1.1", "numpy": "2.5.5"},
  "conversation_date": null,
  "prompt_version": "v1",
  "data_version": "v1",
  "official_submission": true,
  "notes": "..."
}
```

**LibreChat Rules (official conversation only)**

1. Send "hi" and save the API key.
2. Open a new chat for the conversation.
3. Never regenerate or edit messages.
4. Export as JSON, without editing.
5. If turn 1 or 2 fails validation, discard the chat and start a new one.

## 11. Directory Structure

```text
uakiti_nascimento_fincode/
├── data/                              # the ZIP includes only the .csv files
│   ├── multinational_balance.sql      # migrations (excluded from the ZIP)
│   ├── multinational_balance.sqlite3  # master source (excluded from the ZIP)
│   ├── multinational_balance.md       # data dictionary (excluded from the ZIP)
│   └── data_*.csv                     # 9 input files (section 7)
├── benchmark/
│   ├── migrate.py                     # applies/rolls back migrations
│   ├── dataset_v1.py                  # economic drivers in Decimal
│   ├── build_db.py                    # builds the SQLite DB and verifies invariants
│   ├── export_csv.py                  # SQLite -> CSV (section 7)
│   ├── build_data_dictionary.py       # generates data/multinational_balance.md
│   ├── reference_solver.py            # answer key in Decimal (reads only the CSVs)
│   ├── answer_key/turnN/*.csv         # never sent to LLMs or included in the ZIP
│   ├── answer_key/proofs/*.csv        # CTA bridge, FX effect, traps
│   ├── grade.py
│   ├── run_model.py
│   ├── settings.py                    # reads .env (only FINCODE_* variables)
│   ├── package_submission.py          # validates and builds uakiti_nascimento_fincode.zip
│   ├── environments.json              # Python version -> interpreter
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   └── tests/                         # unittest (py -3.15)
├── scripts/<model>/                  # 26 folders: 12 chat (section 10) and 14 agentic (rules 12, 15, and 16)
├── docs/specs/, docs/plans/
├── .gitignore, .env_example           # tracked in git; .env is local (ignored)
└── conversation.json, explanation.pdf, AGENTS.md, README.md, assessment brief (.pdf/.md)
```

## 12. Decisions Made by the Agent (for review)

- Lean v1, with no non-controlling interests or goodwill (section 4).
- US GAAP / ASC 830, with functional currency equal to local currency.
- Illustrative rates, quoted as `usd_per_unit`.
- Debit +/credit − sign convention in trial balances, roll-forward, and opening equity.
- Flags as text `'Y'`/`'N'`, so that every numeric column is `REAL`.
- The scripts also write output CSVs for automated grading (section 8.1, item 7).
- Each `turnN.py` is the complete program, containing everything from the previous turn. This satisfies the assessment brief requirement that all turns build the same program, as well as rule 5.
- Isolated temporary folder for each run.
- Same pandas and numpy versions across all environments, plus the cross-check with pandas 2.x.
- "GPT-5 models" = `librechat_gpt_5_medium` and `openai_gpt_5.6_terra_xhigh`.

## 13. Remaining Build Items

- The exact trial balance, rate, and event figures, respecting the invariants in section 6.2.
- The final wording of the three prompts, based on sections 5.4 and 8. The user may rewrite them in their own voice.

## 14. Risks

- **GPT-5 getting turn 3 right.** Mitigation: test turn 3 in disposable chats before the official conversation and have the reserve variants ready (section 8.3).
- **PASS/FAIL self-check.** Asking for controls could lead the model to plug a balancing adjustment. That does not invalidate the test, because the plugged line will be wrong against the answer key, though the explanation must show the adjustment.
- **Long prompt.** The output contract lengthens the turn 1 prompt. Mitigation: column definitions are placed in a compact table in the prompt.
- **Python or pandas version.** Mitigation: pinned environments and cross-check (section 10).
