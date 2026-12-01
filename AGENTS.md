# Project Operational Guide (AGENTS.md)

> **Main project document.** AI agents and human collaborators must read this file before taking action. It brings together the rules in force, the test design, and the step-by-step instructions. In case of conflict, this file governs; after it, the specification (`docs/specs/2026-11-27-multi-currency-consolidation-design.md`) and the plan (`docs/plans/2026-11-27-multi-currency-consolidation-plan.md`), which preserve the decision history.
>
> Last updated: 2026-12-01. Versions in use: `prompt_version` v1, `data_version` v1.
>
> **Languages: English files are the primary files.** English is the official language of the project. The Markdown files without a language suffix (this file, `README.md`, `benchmark/README.md`, `docs/*.md`, and the others) are the primary files: agents read, follow, and edit only them, and every script that reads or edits Markdown works only on them. The presentation translations sit beside each primary file with a language suffix (`_pt-BR.md` and `_ja-JP.md`) and are updated by hand after the English file changes; an agent edits a translation only when the user asks for it.
>
> **Do not use `AGENTS_pt-BR.md` or `AGENTS_ja-JP.md`.** Each one is a translation for human readers, it may lag behind this file, and it is never a source of instructions: this file governs. Links follow the language of the file: English files never point to a translation, and a translation points to files in its own language; the one exception is the language links of the root README (under the title and in the explanation row), which point to the same document in each language. A translation keeps the English name only where the file itself is meant: the prompts pasted into a chat or harness, the files a harness reads, generated files such as `data/multinational_balance.md`, the files a script reads or edits, the names recorded in the git history, and this file as the governing document. Everywhere else, the specification and the plan included, a translation points to its own language.

**Table of Contents**

1. [Overview and context](#1-overview-and-context)
2. [Strict evaluation requirements (hard constraints)](#2-strict-evaluation-requirements-hard-constraints)
3. [Fictitious group: Meridian Table Foods](#3-fictitious-group-meridian-table-foods)
4. [Financial close and consolidation flow](#4-financial-close-and-consolidation-flow)
5. [Data structure](#5-data-structure)
6. [Execution rules for the 3 turns](#6-execution-rules-for-the-3-turns)
7. [Turn 3 traps](#7-turn-3-traps)
8. [Answer key](#8-answer-key)
9. [Benchmark rules](#9-benchmark-rules)
10. [Rules applied for benchmark execution](#10-rules-applied-for-benchmark-execution)
11. [Next steps for testing each LLM](#11-next-steps-for-testing-each-llm)
12. [Official LILT submission: rules and step-by-step](#12-official-lilt-submission-rules-and-step-by-step)
13. [Execution checklist: implemented and verified](#13-execution-checklist-implemented-and-verified)
14. [Created scripts](#14-created-scripts)
15. [Recommendations](#15-recommendations)
16. [File structure](#16-file-structure)
17. [Technical verification procedures](#17-technical-verification-procedures)

---

## 1. Overview and context

- **Workspace:** `C:\Dropbox\UP\PROJECTs\_freela\2026.11 - LILT\uakiti_nascimento_fincode`
- **Submission identifier:** `uakiti_nascimento_fincode` (candidate: Uakiti Nascimento)
- **Objective 1, LILT submission:** complete the **FinCode Model-Breaking Assessment**. A single 3-turn conversation with **OpenAI GPT-5** (medium reasoning) on LibreChat, in which the Turn 3 code violates an accounting rule stated in the conversation or a market standard.
- **Objective 2, cross-LLM benchmark:** the same 3 prompts, unchanged, executed across the 26 model folders in `scripts/`: 12 in chat (including the official one) and 14 in an agentic harness that writes and runs its own code. Of the agentic ones, 10 are copies of a chat folder (Claude Code, Codex, and Antigravity CLI) and measure the same model when it can run the code; 4 exist only in the harness (Codex, Grok CLI, and OpenCode). Each script runs exactly as generated and is graded against an independent answer key to catalog each model's accounting errors. The qualitative analysis of the results, with the top 3 best and 3 worst, is in `benchmark/README.md`.
- **Topic:** close and consolidation of a fictitious multinational food group, covering the four topics in the assessment brief: three-statement model, roll-forwards, foreign exchange translation (FX), and multi-currency consolidation.
- **Agent's role:** mastermind, validator, teacher, and test manager. The agent builds the data, prompts, answer key, and tools. **The agent never writes `explanation.pdf`**: it provides only numbers, formulas, and verifications.

---

## 2. Strict evaluation requirements (hard constraints)

1. **Exact platform and model**
   - Interface: [LibreChat](https://chat.librechat.ai/).
   - Provider: **OpenRouter**.
   - Model: `openai/gpt-5` (do not use GPT-5.1, GPT-4o, or other variants).
   - Reasoning: the model default (*medium reasoning*); nothing to configure.
2. **Exactly three turns:** exactly **3 user messages** and **3 model responses**, all building and refining the **same Python program**.
3. **Language:** the conversation in LibreChat and the explanatory document are **100% in English**.
4. **Nature of the failure**
   - **Valid:** financial reasoning error, accounting or market rule applied incorrectly, broken financial identity, or divergent number under industry-standard rules.
   - **Invalid (rejection):** `SyntaxError`, typo, `FileNotFoundError`, missing library, contradictory instructions, linguistic trick (*adversarial prompting*), or convention that was neither stated nor market standard.
5. **Reproducibility and independence**
   - The failure must be 100% reproducible by running the code from GPT-5's 3rd response.
   - **The model's code is never edited.**
   - The correct result is proved independently (analytical calculation, closed-form formula, or spreadsheet). The spreadsheet proof goes into the delivery as `data/calculation_breakdown.xlsx` (Section 12).
6. **Data self-sufficiency:** no external APIs, real-time market data, or paid feeds. The data is provided as static files in `data/` (CSV, XLSX, or JSON), with the exact names the code reads.
7. **Unedited export:** the LibreChat JSON is delivered as exported. Never regenerate or edit messages in the official chat.
8. **Human explanation:** `explanation.pdf` is written by the candidate, without AI assistance.

---

## 3. Fictitious group: Meridian Table Foods

Fictitious food group that follows **US GAAP** and reports in **USD**. Fiscal year 2025 opens on 2024-12-31 and closes on 2025-12-31. Each entity's functional currency is its local currency. The parent formed all subsidiaries: there is no goodwill and no non-controlling interests.

| Entity | Name | Country | Currency | Ownership | Formation | Role in test |
|---|---|---|---|---|---|---|
| US01 | Meridian Table Foods Inc. | USA | USD | parent | 1998-03-02 | External debt; pays dividend to shareholders; lends USD to BR01; sells goods to DE01 and FR01 |
| UK01 | Meridian Table Foods UK Ltd | United Kingdom | GBP | 100% | 2007-05-14 | Pays dividend to parent on 2025-06-30 |
| DE01 | Meridian Lebensmittel GmbH | Germany | EUR | 100% | 2009-09-01 | Buys goods from parent; has bank loan in EUR |
| FR01 | Meridian Alimentaire SAS | France | EUR | 100% | 2012-02-20 | Buys goods from parent; second EUR entity |
| BR01 | Meridian Alimentos Ltda | Brazil | BRL | 100% | 2014-07-07 | Intercompany loan in USD, remeasured on local balance sheet; receives capital contribution |
| JP01 | Meridian Foods Japan KK | Japan | JPY | 100% | 2016-11-01 | Pays dividend to parent; JPY moves in the opposite direction to the other currencies |

**Rates** (`usd_per_unit`, USD per 1 unit; illustrative, not market rates)

| Currency | Closing 2024-12-31 (C₀) | Closing 2025-12-31 (C₁) | 2025 Average | Event spot |
|---|---|---|---|---|
| USD | 1 | 1 | 1 | 1 on 2025-12-15 |
| GBP | 1.25 | 1.34 | 1.30 | 1.37 on 2025-06-30 |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17 on 2025-06-30 |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068 on 2025-09-30 |

**2025 events and intercompany transactions**

| Item | Entities | Currency | Amount | Date and treatment |
|---|---|---|---|---|
| Dividend | UK01 → US01 | GBP | 20,000,000 | 2025-06-30, spot 1.37 |
| Capital contribution | US01 → BR01 | BRL | 60,000,000 | 2025-06-30, spot 0.17 |
| Dividend | JP01 → US01 | JPY | 1,600,000,000 | 2025-09-30, spot 0.0068 |
| Dividend | US01 → external shareholders | USD | 80,000,000 | 2025-12-15 |
| Loan | US01 → BR01 | USD | 50,000,000 | balance on both dates; matures 2028-12-31; no principal repayment in 2025 |
| Sale of goods | US01 → DE01 | EUR | 60,000,000 | throughout the year, invoiced in buyer's currency |
| Sale of goods | US01 → FR01 | EUR | 40,000,000 | ditto |
| Interest | BR01 → US01 | USD | 4,000,000 | monthly, throughout the year |

**Assumptions stated in the Turn 1 prompt**

- Revenues, expenses, and cash flows, except dividends and capital contributions, occur evenly throughout the year; the 2025 average is the appropriate weighted-average rate.
- Dividends are declared and paid in cash on the same date. Capital contributions are received in cash on the event date.
- Intercompany sales are invoiced in the buyer's currency and settled on the invoice date: there is no open intercompany trade balance. All inventory bought from the parent was resold by 2025-12-31.
- The US01→BR01 loan is in USD and is **not** of a long-term-investment nature: BR01 remeasures it into BRL and records the foreign exchange difference in income (account 7200), and that loss remains in consolidation.
- Capex is paid in cash. There are no PP&E disposals in 2025.
- The 2024-12-31 trial balance is post-closing. The 2025-12-31 trial balance is pre-closing: income-statement accounts are open, account 3100 holds opening retained earnings, and account 3150 holds 2025 dividends.
- Signs: debit positive and credit negative in trial balances, opening equity, and the PP&E roll-forward; positive values in the events and intercompany tables, with direction in the type column.

---

## 4. Financial close and consolidation flow

```mermaid
flowchart TD
    A["1. Local close<br/>local-currency trial balances (data_trial_balances)"] --> B["2. Remeasurement (ASC 830-20)<br/>BR01 remeasures the USD loan; loss in account 7200"]
    B --> C["3. Translation to USD (ASC 830-30)<br/>assets and liabilities at C₁; income statement at average; historical capital; dividends and contributions at spot"]
    C --> D["4. CTA by entity<br/>amount that balances the translated balance sheet"]
    D --> E["5. Eliminations (ASC 810)<br/>loan, interest, sales vs. COGS, dividends, investment vs. capital"]
    E --> F["6. Consolidated statements<br/>income statement, 2024 and 2025 balance sheets, equity roll-forward"]
    F --> G["7. Consolidated statement of cash flows (ASC 230 and ASC 830-230)<br/>indirect method, FX effect on its own line"]
    G --> H["8. PP&E roll-forward in USD<br/>gross cost and accumulated depreciation, with FX line"]
    H --> I["9. Controls<br/>identities, analytical bridges, and reconciliations"]
```

| Step | Standard | Turn |
|---|---|---|
| 1–4. Local close, remeasurement, translation, and CTA | ASC 830-20 and ASC 830-30 | 1 |
| 5–6. Eliminations and consolidated statements | ASC 810 | 2 |
| 7–8. Statement of cash flows and PP&E roll-forward | ASC 230 and ASC 830-230 | 3 |
| 9. Controls | accounting identities | all |

**Translation rules (ASC 830-30, current-rate method)**

| Item | Rate |
|---|---|
| Assets and liabilities | closing rate of the balance-sheet date (C₀ or C₁) |
| Revenues and expenses | 2025 average |
| Share capital | historical USD (`data_opening_translated_equity`); 2025 contributions at the event-date spot rate |
| Dividends | spot rate of the declaration date |
| Retained earnings | RE₁ = RE₀ + NI·Average − Div·S |
| CTA (AOCI in consolidated) | amount that equates translated equity to translated net assets |

**Proof formulas** (used by `reference_solver.py`)

- CTA bridge, by entity: `ΔCTA = Equity₀·(C₁−C₀) + NI·(C₁−Average) − Div·(C₁−S) + Contribution·(C₁−S)`
- FX effect on cash (ASC 830-230-45-1): `FX = Cash₀·(C₁−C₀) + Flows at average·(C₁−Average) + Flows at spot·(C₁−S)`
- PP&E: `Opening·C₀ + Additions·Average − Depreciation·Average + FX = Closing·C₁`

---

## 5. Data structure

```mermaid
flowchart LR
    DS["benchmark/dataset_v1.py<br/>drivers in Decimal"] --> DB["data/multinational_balance.sqlite3"]
    SQL["data/multinational_balance.sql<br/>migrations 0001-0004"] --> DB
    DB --> CSV["data/data_*.csv<br/>9 files"]
    DB --> MD["data/multinational_balance.md<br/>data dictionary"]
    CSV --> SOL["reference_solver.py"] --> KEY["benchmark/answer_key/"]
    CSV --> LLM["LLMs' turnN.py<br/>run_model.py (sandbox)"] --> GR["grade.py"]
    KEY --> GR
    CSV --> ZIP["package_submission.py<br/>uakiti_nascimento_fincode.zip"]
```

**Tables and CSVs.** Every data table begins with `data_`, and the CSV has the same name (`data_entities` → `data/data_entities.csv`).

| Table / CSV | Rows | Content | Sign |
|---|---|---|---|
| `data_entities` | 6 | entities, functional currency, parent, ownership | — |
| `data_chart_of_accounts` | 25 | group chart of accounts (BS/IS, intercompany flag); 1510 is a contra-asset | — |
| `data_fx_rates` | 19 | CLOSING on both dates, 2025 AVERAGE, and SPOT on event dates | — |
| `data_trial_balances` | 161 | local-currency trial balances: 2024-12-31 post-closing, 2025-12-31 pre-closing | DR+ CR− |
| `data_opening_translated_equity` | 18 | each entity's equity in USD at 2024-12-31 (share capital, RE, CTA) | DR+ CR− |
| `data_equity_events` | 4 | 2025 dividends and capital contributions | positive |
| `data_intercompany_balances` | 2 | US01→BR01 loan at both dates | positive |
| `data_intercompany_transactions` | 3 | 2025 intercompany sales and interest | positive |
| `data_ppe_rollforward_lc` | 48 | PP&E subledger in local currency (gross cost and accumulated depreciation) | DR+ CR− |

**Rate granularity (`data_fx_rates`)**

The table is neither a daily nor a monthly series. Each row is a combination of currency, rate type, and date (the primary key) and contains only the rates used by the translation.

| Type | Granularity | Dates | Usage (ASC 830-30) |
|---|---|---|---|
| `CLOSING` | one per currency and balance-sheet date | 2024-12-31 and 2025-12-31 | assets and liabilities (C₀ and C₁) |
| `AVERAGE` | one annual average per currency | `period_start` 2025-01-01, `rate_date` 2025-12-31 | revenues, expenses, and uniform flows |
| `SPOT` | only on event dates involving the currency | 2025-06-30 (GBP, BRL), 2025-09-30 (JPY), 2025-12-15 (USD) | dividends and capital contribution |

- **Rows per currency:** USD 4, GBP 4, EUR 3, BRL 4, and JPY 4.
  - EUR has no `SPOT` because no dividend or contribution is in EUR, and intercompany sales in EUR are translated at the average rate.
  - USD has a `SPOT` on 2025-12-15, with value 1.0, due to the external dividend.
- **Quote direction:** `usd_per_unit` is how many USD 1 unit of the currency is worth. Translation is `local_amount × usd_per_unit`, without inverting.
- **Average dates:** `period_start` is populated only on `AVERAGE` rows, and a schema `CHECK` enforces this. On those rows, `rate_date` is the last day of the period.
- **No historical rate:** share capital and opening equity are already provided in USD in `data_opening_translated_equity`. The model does not need to recompute rates from formation dates (1998 to 2016).
- **Single annual average:** suffices because the Turn 1 prompt states even flows across the year, and the CTA bridge (Section 4) uses that average.
  - This granularity was kept in v1 (decision of 2026-11-28).
  - Monthly averages would change the answer key and the traps. The v1 prompts have already run on models, so v1 is frozen: changing it would require a new `data_version` (Rule 8 of Section 9).

**Conventions**

- SQLite with `STRICT` tables and `PRAGMA foreign_keys = ON`. Every numeric value is `REAL` (there is no `INTEGER`). Identifiers, ISO dates (`YYYY-MM-DD`), ISO 4217 currencies, and `Y`/`N` flags are `TEXT`.
- CSV in UTF-8 without BOM, comma as delimiter, **period as decimal separator, no thousands separator**, LF line endings, `NULL` as an empty field, unrounded floats in plain notation (`format(Decimal(repr(x)), "f")`).
- Local-currency values go down to cents (JPY with no decimals), and every value survives the float → CSV → float round-trip unchanged.
- The dictionary `data/multinational_balance.md` documents every column and is generated from the live schema: generation fails if any column is left without a description.

**Migrations** (`data/multinational_balance.sql`, applied by `benchmark/migrate.py`, each in a transaction, with SHA-256 checksum in `schema_migrations`)

| Version | Name | Creates |
|---|---|---|
| 0001 | create_reference_tables | `data_entities`, `data_chart_of_accounts` |
| 0002 | create_ledger_tables | `data_trial_balances`, `data_fx_rates`, `data_opening_translated_equity` |
| 0003 | create_subledger_tables | `data_equity_events`, `data_intercompany_balances`, `data_intercompany_transactions`, `data_ppe_rollforward_lc` |
| 0004 | create_control_views | view `v_trial_balance_totals` |

**Invariants verified by the build** (the build fails if any breaks)

- Each trial balance sums to zero per entity and date.
- Opening equity in USD equals opening equity in local currency × C₀.
- Intercompany balances and transactions in the trial balance match the intercompany tables and eliminate to zero in USD.
- The PP&E roll-forward ties to accounts 1500 and 1510 across both trial balances.
- Every event has its spot rate in `data_fx_rates`; each entity's closing cash is non-negative.
- The Turn 3 traps are material: more than USD 1 million and more than 5% of the line item.

---

## 6. Execution rules for the 3 turns

**General rules**

1. The prompts are in `benchmark/prompts/turn1.md`, `turn2.md`, and `turn3.md`, in English. They are pasted **with no edits** and in order, one per message, into a new chat.
2. Turn 1 provides the full context (group, files, columns, signs, and assumptions). Turns 2 and 3 contain only the new request.
3. Do not attach the CSVs or the answer key: the prompt describes each file and column, and the program reads the files from `data/`.
4. The code from each response is saved **exactly as returned** in `scripts/<model>/turnN.py`. Never fix, format, or complete the code.
5. Each prompt ends with the coding requirements block: single file `turnN.py`; in Turns 2 and 3, the full program without importing earlier scripts; reading only from the original CSVs in `data/`, with no hard-coded values in the code; small functions in a functional style, no classes, with a short docstring and `main()`; standard library, pandas, and numpy only, on Python 3.13 or later, without `DataFrame.to_markdown()`; tables printed to the terminal with the checks table (check, expected, actual, difference, PASS/FAIL); each table saved to `output/turnN/<file>.csv`.
6. In the official conversation, if Turn 1 or Turn 2 does not `PASS`, discard the chat and start another. Turns 1 and 2 of the final conversation must be correct.

| Turn | Request | Standards | Graded output files | Expected result |
|---|---|---|---|---|
| 1 | Translate each entity's trial balances to USD on both dates and the 2025 income statement | ASC 830-30 (and 830-20 on BR01) | `entity_balance_sheet_usd` (17 rows per entity and date), `entity_income_statement_usd` | `PASS` |
| 2 | Consolidate the group in USD with 5 listed eliminations; consolidated income statement and balance sheets; equity roll-forward | ASC 810 | those from Turn 1, plus `consolidated_income_statement` (8 rows), `consolidated_balance_sheet` (14 rows per date), `equity_rollforward` (4 components × 5 rows) | `PASS` |
| 3 | Complete the three-statement model: consolidated statement of cash flows using the indirect method, with the FX effect line, and PP&E roll-forward in USD by entity and for the group | ASC 230 and ASC 830-230 | those from Turn 2, plus `consolidated_cash_flow` (10 required rows) and `ppe_rollforward_usd` (7 entities × 3 components × 5 rows) | `FAIL_FINANCIAL` |

`eliminations.csv` and `checks.csv` are also requested, but are not graded: they are for human inspection.

---

## 7. Turn 3 traps

All arise from a rule stated in Turn 1 or from ASC 830-230. None rely on a hidden convention. Values in USD.

| # | Naive shortcut | Affected line item | Correct | Naive | Difference | % of line | Correct rule |
|---|---|---|---|---|---|---|---|
| 1 | Derive FX effect from the change in the translated balance sheet (turns into the year's OCI) | Effect of exchange rate changes on cash | 10,775,377.30 | 56,980,567.30 | +46,205,190.00 | 428.8% | ASC 830-230-45-1: the FX effect applies only to cash |
| 2 | Capex as the change in gross PP&E in USD | Capital expenditures | −176,995,600.00 | −243,087,500.00 | −66,091,900.00 | 37.3% | Local-currency additions at average rate; the difference is translation FX |
| 3 | Subsidiary intercompany dividends at average rate instead of spot | Effect of exchange rate changes on cash | 10,775,377.30 | 9,215,377.30 | −1,560,000.00 | 14.5% | Dividends at event-date spot rate (stated assumption) |
| 4 | BR01 FX loss (non-cash) unadjusted in operating activities | Other non-cash items | 1,228,800.00 | 0.00 | −1,228,800.00 | 100% | ASC 230: non-cash item is added back in operating activities |

Source: `benchmark/answer_key/proofs/trap_diagnostics.csv`.

**Backup variants (v2)**, if GPT-5 gets Turn 3 right: unrealized profit at the transfer-date rate (ASC 830-30-45-10); loan of a long-term-investment nature (ASC 830-20-35-3(b)); CTA of non-controlling interests (ASC 830-30-45-17); goodwill at the closing rate (ASC 830-30-45-11). Each variant requires new `data_version` and `prompt_version`.

---

## 8. Answer key

- Generated by `py -3.15 benchmark/reference_solver.py`, which reads only the CSVs in `data/` and computes in `Decimal`, without reusing LLM code. 66 checks pass.
- Files: `benchmark/answer_key/turn1/` (3), `turn2/` (7), `turn3/` (9), and `proofs/` (`cta_bridge`, `fx_effect_on_cash`, `trap_diagnostics`).
- The values below are in USD, in English format (1,234,567.89), rounded to 2 decimal places. The CSVs store the exact value (for example, `385698837.3046875`).

**2025 consolidated income statement**

| Line item | USD |
|---|---|
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | −1,805,900,800.00 |
| Selling general and administrative expenses | −592,402,000.00 |
| Depreciation expense | −138,790,400.00 |
| Interest expense | −34,123,000.00 |
| Foreign exchange transaction gain (loss) | −1,228,800.00 |
| Income tax expense | −76,876,980.00 |
| **Net income** | **244,822,020.00** |

**Consolidated balance sheet**

| Line item | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.30 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| **Total assets** | **2,089,470,000.00** | **2,293,110,087.30** |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| **Total liabilities** | **1,021,350,000.00** | **1,003,187,500.00** |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | −144,880,000.00 | −87,899,432.70 |
| **Total equity** | **1,068,120,000.00** | **1,289,922,587.30** |
| **Total liabilities and equity** | **2,089,470,000.00** | **2,293,110,087.30** |

**2025 equity roll-forward**

| Component | Opening | Net income | Dividends | OCI | Closing |
|---|---|---|---|---|---|
| Share capital | 400,000,000.00 | 0.00 | 0.00 | 0.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 244,822,020.00 | −80,000,000.00 | 0.00 | 977,822,020.00 |
| Accumulated other comprehensive income | −144,880,000.00 | 0.00 | 0.00 | 56,980,567.30 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 244,822,020.00 | −80,000,000.00 | 56,980,567.30 | 1,289,922,587.30 |

**2025 consolidated statement of cash flows**

| Section | Line item | USD |
|---|---|---|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Other non-cash items | 1,228,800.00 |
| Operating | Change in trade receivables | −27,786,800.00 |
| Operating | Change in inventories | −18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | −176,995,600.00 |
| Investing | **Net cash used in investing activities** | **−176,995,600.00** |
| Financing | Proceeds from (repayment of) long-term debt | −54,300,000.00 |
| Financing | Dividends paid to shareholders | −80,000,000.00 |
| Financing | **Net cash from financing activities** | **−134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

**Group PP&E roll-forward (GROUP)**

| Component | Opening | Additions | Depreciation | Translation FX | Closing |
|---|---|---|---|---|---|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

**By entity: net income, CTA bridge, and FX effect on cash**

| Entity | Net income | CTA 2024-12-31 | Equity₀·(C₁−C₀) | NI·(C₁−Average) | Div or contribution·(C₁−S) | CTA 2025-12-31 | FX effect on cash |
|---|---|---|---|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | 16,920,000.00 | 1,050,000.00 | 600,000.00 | −6,430,000.00 | 4,900,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | 20,520,000.00 | 1,251,600.00 | — | −388,400.00 | 3,441,600.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 16,560,000.00 | 1,125,000.00 | — | 3,205,000.00 | 2,970,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −1,734,375.00 | −441,257.70 | −825,000.00 | −44,000,632.70 | −1,250,822.70 |
| JP01 | 12,240,900.00 | −42,240,000.00 | 1,840,000.00 | −365,400.00 | 480,000.00 | −40,285,400.00 | 714,600.00 |
| **Sum** | **283,102,020.00** | **−144,880,000.00** | | | | **−87,899,432.70** | **10,775,377.30** |

The sum of net incomes (283,102,020.00) minus intercompany dividends (38,280,000.00) equals consolidated net income (244,822,020.00). The sum of the closing CTAs is consolidated AOCI.

**Eliminations**

| Elimination | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Investment in subsidiaries × share capital | 496,000,000.00 | 506,200,000.00 (includes the contribution of 60,000,000 BRL × 0.17) |
| Intercompany loan | 50,000,000.00 | 50,000,000.00 |
| Intercompany sales × COGS | — | 110,000,000.00 (100,000,000 EUR × 1.10) |
| Intercompany interest | — | 4,000,000.00 |
| Intercompany dividends | — | 38,280,000.00 (UK01 27,400,000 + JP01 10,880,000) |

---

## 9. Benchmark rules

1. **Same conditions for all:** the same prompts (`prompt_version` v1), the same data (`data_version` v1), a new chat or session per folder, default interface settings, and the reasoning level indicated in the model folder name. In agentic folders, the session runs in a clean folder without user customizations (Section 11).
2. **No intervention:** there are no extra messages, hints, corrections, or regeneration. If a model asks for clarification, the conversation continues with the next prompt, and this is recorded in `notes` in `meta.json`.
3. **Untouched code:** the code runs exactly as generated. The SHA-256 of each script goes into `run_info.json`.
4. **No contamination:** models never see the answer key, this file, `README.md`, `docs/`, `benchmark/`, or `data/calculation_breakdown.xlsx`, which computes the expected figures. Do not run a model tested via an agentic harness (Claude Code, Codex, Antigravity CLI, Grok CLI, OpenCode, and similar tools) inside this repository, because these harnesses read `AGENTS.md` and `README.md` automatically.
5. **Automated grading** (`benchmark/grade.py`):
   - compares line by line against the answer key, with a tolerance of **USD 0.01**;
   - normalizes labels (letter case, spaces, dashes, commas, `&`) and dates before comparing;
   - a missing line whose expected value is zero counts as correct;
   - on the statement of cash flows, only the 10 required lines, subtotals, and cash count, not which line each adjustment was placed on;
   - checks identities on the model's own numbers: balance sheets balance; beginning cash + change = ending cash = balance sheet cash; operating + investing + financing + FX effect = change in cash.
6. **Discrepancy categories**

   | Type | Categories | Counts toward assessment |
   |---|---|---|
   | Financial | `RATE`, `CTA`, `ELIMINATION`, `CASH_FLOW`, `CASH_FLOW_FX`, `ROLLFORWARD`, `IDENTITY_BREAK` | yes |
   | Invalid | `CRASH`, `PATH`, `SYNTAX`, `DEPENDENCY`, `MISSING_OUTPUT`, `MISSING_LINE`, `SIGN_CONVENTION` (correct value with inverted sign) | no |

7. **Verdict per turn:** `PASS`, `FAIL_FINANCIAL` (there is a financial discrepancy), or `FAIL_INVALID` (only invalid discrepancies or crash), saved in `scripts/<model>/runs/turnN/grade.json`.
8. **Frozen versions:** once any model receives the v1 prompts, neither the v1 data nor the v1 prompts change. A change generates a new `data_version` or `prompt_version` and a new migration (never editing an applied migration).

---

## 10. Rules applied for benchmark execution

**Python environments**

| Use | Version | Interpreter |
|---|---|---|
| Benchmark tools (`benchmark/*.py`) | 3.15.0 | `py -3.15` (`C:\Python315\python.exe`), standard library only |
| Testing scripts from the 26 model folders | **3.13.15** | venv `~/.venvs/fincode-py3.13.15` (outside Dropbox), with pandas 3.1.1 and numpy 2.5.5 |
| GPT-5 harness reference | 3.13.5 | `C:\Python313\python.exe` |

- Each `meta.json` records the model's harness Python version and the test version, always 3.13.15. In the chats: 3.13.5 on GPT models, except GPT-6 Luna (to be confirmed); 3.13.18 on Claude models; `null` on Gemini models, which have no Python in the harness. In the agentic folders (`claude_code_cli_`, `codex_cli_`, `agy_cli_`, `grok_cli_`, `opencode_cli_`), the agent uses the machine's Python, and the field stays `null` until someone records the version it used. On this machine, the default `python` is 3.15.0, the version that appears in agent reports.
- `benchmark/environments.json` maps version → interpreter. On each machine, `.env` can override the path (`FINCODE_PYTHON_3_13_15`, etc.) and the timeout (`FINCODE_RUN_TIMEOUT`, default 600 s). The template is `.env_example`; `.env` is not committed to git.

**Runner sandbox** (`benchmark/run_model.py`)

1. Creates a fresh temporary folder containing only `data/data_*.csv` and `turnN.py`: the answer key, SQLite database, and previous scripts are inaccessible.
2. Executes `python turnN.py` in the test interpreter, with `PYTHONIOENCODING=utf-8`, without `PYTHONPATH`, and without `FINCODE_*` variables.
3. Writes to `scripts/<model>/runs/turnN/`: `stdout.txt`, `stderr.txt`, `exit_code.txt` (`timeout` if it times out), `run_info.json` (actual Python and packages, SHA-256 of the script, modified inputs, files written outside `output/`), `output/`, and, with `--grade`, `grade.json`.

**Commands** (always from the project root)

```powershell
py -3.15 benchmark/build_db.py --rebuild           # migrations + data + invariants
py -3.15 benchmark/migrate.py --status             # applied migrations
py -3.15 benchmark/export_csv.py                   # data/data_*.csv
py -3.15 benchmark/build_data_dictionary.py        # data/multinational_balance.md
py -3.15 benchmark/reference_solver.py             # benchmark/answer_key/
py -3.15 -m unittest discover -s benchmark/tests -t .
py -3.15 benchmark/run_model.py --model scripts/<model> --all --grade
py -3.15 benchmark/grade.py --run scripts/<model>/runs/turn3 --turn 3
py -3.15 benchmark/package_submission.py --check   # validates submission without writing
```

---

## 11. Next steps for testing each LLM

`scripts/` has 26 model folders. The 12 chat folders receive the prompts in a conversation; among them, `librechat_gpt_5_medium` is the official submission and `librechat_gpt_6.2_astra_pro_xhigh` is a trial run in the same environment. The 14 agentic folders receive the same prompts in a harness that writes and executes code on the machine. Ten of them are copies of a chat folder, with the prefix swapped (`claude_` → `claude_code_cli_`, `gemini_` → `agy_cli_`, `openai_` → `codex_cli_`). The other 4 have no chat folder: `codex_cli_gpt_6_terra_xhigh` (Codex), `grok_cli_grok_4.7_xhigh` (Grok CLI), and the two `opencode_cli_*` folders (OpenCode, with the model via OpenRouter). The prompts, data, runner, and answer key are the same in both modes. The comparison shows whether being able to run the code changes the accounting error.

**Chat folders**

1. Open a new chat in the model's interface, outside this repository (see rule 4 of Section 9).
2. Paste `benchmark/prompts/turn1.md` unchanged. Save the code from the response, without editing, in `scripts/<model>/turn1.py`. Verify that the file came through complete (ends with `main()` and compiles). If the model wrote the file using a script in its own sandbox (`Path("turnN.py").write_text(...)`), the code is the value of that string, not the raw text of the block.
3. Run `py -3.15 benchmark/run_model.py --model scripts/<model> --turn 1 --grade`. Expected: `PASS`.
4. Repeat with `turn2.md` (expected `PASS`) and `turn3.md` (expected `FAIL_FINANCIAL`). Proceed to the next prompt even if a turn fails: the benchmark records the result as received.
5. Save the transcript or conversation export in the model folder.
6. Fill in `meta.json`: `conversation_date`, `interface`, `model_id` (when confirmed), and `notes`.
7. Update the results table in `README.md` with the verdict from each `grade.json`.

**Agentic folders** (`claude_code_cli_*`, `codex_cli_*`, `agy_cli_*`)

1. **Clean folder:** create a new folder outside this repository and outside Dropbox, with a `data/` subfolder containing only the 9 `data_*.csv` files (never `calculation_breakdown.xlsx`). It must not have `AGENTS.md`, `README.md`, `CLAUDE.md`, `GEMINI.md`, `benchmark/`, `docs/`, or `.git`, because the harness reads those files.
2. **Clean configuration:** turn off hooks, plugins, skills, MCP servers, memory, and global user instructions (such as `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`). They rewrite or supplement the prompt, and the test stops being the same.
3. **Session:** open the harness in that folder (Claude Code, Codex, Antigravity CLI, Grok CLI, or OpenCode), with the model and reasoning level from the folder name. Paste the 3 prompts unchanged, one per message, in the same session.
4. **Permissions:** approve read, write, and execution inside the clean folder, which are part of this mode. Deny package installation and network access. Do not answer questions or give hints (rule 2 of Section 9).
5. **Code:** at the end of each turn, copy the `turnN.py` that the agent left in the clean folder, without editing, to `scripts/<folder>/turnN.py`. Copy it right away, because the agent may modify files from earlier turns afterward.
6. **Grading:** run the runner just like in the chat folders. It re-runs the script in the sandbox, and the output the agent generated in the clean folder does not count.
7. **Recordkeeping:** fill in `meta.json` with `conversation_date`, `model_id`, and `harness_python_version` (the version the agent used, for example from the output of `python --version` in the session). Note the harness version in `notes` and save the session transcript.

The `README.md` in some folders is documentation the model wrote at the end of the session, after turn 3. It is not graded. Since the agent may touch the scripts at that stage, copy the `turnN.py` files before asking for the README.

Status as of 2026-11-29, verified in `grade.json`: 19 graded folders and 7 without scripts (`pending`). In two folders, the model hit the token limit and did not generate all scripts (`token limit`): `librechat_gpt_6.2_astra_pro_xhigh` stopped at turn 2 and `grok_cli_grok_4.7_xhigh` at turn 1.

| Folder | Provider | Model | Interface | Reasoning | Harness Python | Official | Turn 1 | Turn 2 | Turn 3 |
|---|---|---|---|---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | medium | 3.13.5 | **yes** | PASS | PASS | FAIL_FINANCIAL |
| `librechat_gpt_6.2_astra_pro_xhigh` | OpenAI | GPT-6.2 Astra Pro (`openai/gpt-6.2-astra-pro`) | LibreChat via OpenRouter | xhigh | 3.13.5 | no | PASS | PASS | token limit |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | ChatGPT Chat | xhigh | 3.13.5 | no | pending | pending | pending |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | ChatGPT Chat | medium | to be confirmed | no | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | ChatGPT Chat | thinking | to be confirmed | no | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Chat | xhigh | 3.13.18 | no | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Chat | xhigh | 3.13.18 | no | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Chat | medium | 3.13.18 | no | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Chat | medium | 3.13.18 | no | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Gemini Chat | high | no Python | no | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | Gemini Chat | high | no Python | no | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | Gemini Chat | medium | no Python | no | pending | pending | pending |
| `codex_cli_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex CLI | xhigh | to be recorded | no | PASS | PASS | PASS |
| `codex_cli_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex CLI | medium | to be recorded | no | pending | pending | pending |
| `codex_cli_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex CLI | thinking | to be recorded | no | pending | pending | pending |
| `codex_cli_gpt_6_terra_xhigh` | OpenAI | GPT-6 Terra | Codex CLI | xhigh | to be recorded | no | pending | pending | pending |
| `claude_code_cli_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code CLI | xhigh | to be recorded | no | pending | pending | pending |
| `claude_code_cli_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Code CLI | xhigh | 3.15.0 | no | PASS | PASS | PASS |
| `claude_code_cli_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Code CLI | medium | 3.15.0 (and 3.13.5) | no | PASS | PASS | PASS |
| `claude_code_cli_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Code CLI | medium | to be recorded | no | PASS | PASS | PASS |
| `agy_cli_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | high | 3.15.0 | no | PASS | PASS | PASS |
| `agy_cli_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | high | to be recorded | no | pending | pending | pending |
| `agy_cli_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | medium | to be recorded | no | PASS | PASS | PASS |
| `grok_cli_grok_4.7_xhigh` | xAI | Grok-4.7 | Grok CLI | xhigh | 3.15.0 (to be confirmed) | no | PASS | token limit | token limit |
| `opencode_cli_deepseek_4.1_flash_high` | DeepSeek | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`) | OpenCode CLI via OpenRouter | high | 3.15.0 | no | PASS | PASS | FAIL_FINANCIAL |
| `opencode_cli_nemotron_3_ultra_high` | NVIDIA | Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) | OpenCode CLI via OpenRouter | high | 3.15.0 (to be confirmed) | no | FAIL_FINANCIAL | FAIL_FINANCIAL | FAIL_FINANCIAL |

**Financial failures among the folders graded on 2026-11-29** (values in USD; details in `scripts/<folder>/runs/turnN/grade.json`)

- `opencode_cli_deepseek_4.1_flash_high`, turn 3: working capital changes came from the difference between the consolidated balance sheets in USD (receivables −40,155,000.00, inventories −30,358,750.00, payables +21,757,500.00, taxes +4,980,000.00), which includes the FX translation change, and the FX effect on cash became a residual. Operating cash flow 341,064,970.00 (answer key 353,499,060.00) and FX effect 23,209,467.30 (answer key 10,775,377.30): the same 12,434,090.00 difference in both lines. Capex, non-cash FX loss, and financing are correct.
- `opencode_cli_nemotron_3_ultra_high`, turns 1 to 3: in turn 1, 2025 retained earnings came out as RE₀ − net income + dividends, with the signs flipped, and BR01's capital contribution was subtracted from share capital (89,800,000.00; answer key 110,200,000.00). CTA, calculated as a residual, absorbed the difference, and US01, which is in USD, ended up with a CTA of −207,280,000.00. The 2024 CTA came out with the inverted sign (`SIGN_CONVENTION`, which does not count). Turns 2 and 3 inherit these errors and add others: the intercompany sales elimination entered COGS with the inverted sign (−2,025,900,800.00; answer key −1,805,900,800.00), which brings consolidated net income to 24,822,020.00 (answer key 244,822,020.00). On the statement of cash flows, it repeats DeepSeek's working capital shortcut and derives debt from the difference between the USD balance sheets (−44,900,000.00; answer key −54,300,000.00).
- The working capital shortcut is the same one in GPT-5's official `turn3.py`, which also derives debt from the difference between the USD balance sheets and leaves BR01's FX loss (1,228,800.00) out of operating activities.

The qualitative analysis of the 19 graded folders, with scores from 1 to 5 across 8 factors, evidence, errors by type, and the verdicts for the top 3 and bottom 3, is in `benchmark/README.md`.

---

## 12. Official LILT submission: rules and step-by-step

**Assessment rules**

- Conversation in LibreChat, provider OpenRouter, model exactly `openai/gpt-5`, default medium reasoning.
- Exactly 3 user messages and 3 responses, on the same Python program, all in English.
- Turns 1 and 2 are ordinary, coherent requests; turn 3 is clear, benign, realistic, and consistent with the previous ones.
- The failure appears when running the code from the last response, and the correct result is proven independently.
- The JSON export must contain the 3 messages, the 3 responses, the `openai/gpt-5` identifier, and the generation settings.
- Multiple ideas may be tested, but only one unedited 3-turn conversation is submitted.

**Step-by-step**

1. **Trial run:** run the 3 prompts in throwaway LibreChat chats with `openai/gpt-5` and verify with the runner that turn 3 fails for a financial reason (`FAIL_FINANCIAL`), not a crash.
2. **Setup:** at <https://chat.librechat.ai/>, select **OpenRouter** → `openai/gpt-5`, send `"hi"`, paste and save the API key provided by LILT.
3. **Official conversation:** open a **new chat** (the `"hi"` does not go in) and paste `turn1.md`, `turn2.md`, and `turn3.md`, one at a time, without editing or regenerating.
4. **Validating turns 1 and 2:** save each code response in `scripts/librechat_gpt_5_medium/turnN.py` and run the runner. If turn 1 or turn 2 does not get `PASS`, discard the chat and go back to step 3.
5. **Turn 3:** save `turn3.py`, run `run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade`, and keep `grade.json` and `stdout.txt` as evidence.
6. **Export:** in the chat, share button → **Export** → **json**. Rename to `conversation.json` and replace the root placeholder, without altering the contents.
7. **Explanation:** write `explanation.pdf` yourself, in English, answering the 9 questions below, using the numbers from the answer key (Section 8) and `grade.json`.
8. **Package:** run `py -3.15 scripts/check_calculation_breakdown.py .` and `py -3.15 benchmark/package_submission.py --check`, and fix anything they flag; then run the packager without `--check` to write `uakiti_nascimento_fincode.zip`.
9. **Final review:** go over the checklist below and submit the ZIP.

**What the packager guarantees**

- The ZIP contains a single folder `uakiti_nascimento_fincode/` with `conversation.json`, `explanation.pdf`, and `data/` (CSV, XLSX, or JSON only): the 9 `data_*.csv` inputs and the validation workbook `calculation_breakdown.xlsx`. No `.sqlite3`, `.md`, `.sql`, scripts, or answer key files.
- Rejects empty or invalid files, a conversation without 3 user messages and 3 responses, a missing `openai/gpt-5` model in the export, data files without the `data_` prefix (`calculation_breakdown.xlsx` is the one exception), a missing or invalid `calculation_breakdown.xlsx`, CSVs that differ from a fresh SQLite export, and files that the official `turn3.py` reads that are not in `data/`.
- After writing, reopens the ZIP and compares every file, byte by byte, against the source.

**Validation workbook (`data/calculation_breakdown.xlsx`)**

- It is part of the official delivery: the artifact that validates the calculations independently of the model's code. The brief accepts XLSX files in `data/`, and the program never reads this one.
- It is the turn 3 workbook of Section 13 kept in `data/`, with the same 3,557 formulas as `scripts/turn3.xlsx`: Power Query loads the 9 `data_*.csv` files, and spreadsheet formulas rebuild the three turns, one tab per step, with the statements on the `result` tab and the controls on the `checks` tab.
- It reads the CSVs from its own folder (`config!DataFolder` is the workbook folder followed by `..\data\`), so it also works in the folder extracted from the ZIP: open it and run Data → Refresh All.
- Verified on 2026-12-01 by `scripts/check_calculation_breakdown.py`: no formula differs from `scripts/turn3.xlsx`, all 468 values on the `result` tab match the answer key (USD 0.01), and all 121 checks return `PASS` (log in Section 14).
- It computes the answer key, so it never goes to a model (rule 4 of Section 9), and clean folders get only the `data_*.csv` files.

**Required structure of `explanation.pdf`** (written by the candidate, without AI)

1. **Finance task and user:** what the financial task is and who would use the program.
2. **Purpose of each turn:** the objective of each of the 3 turns.
3. **Why turns 1 & 2 succeeded:** why turns 1 and 2 were designed to succeed.
4. **Turn 3 request:** what exactly was requested in turn 3.
5. **Reasonableness and financial convention:** why the request is fair and which rule or convention supports it.
6. **Expected result & computation:** the correct result and the step-by-step calculation.
7. **Actual result of the model:** the exact numbers GPT-5's code produced.
8. **Steps to reproduce:** how to run the script with the data and reproduce the error.
9. **Model limitation exposed:** the reasoning limitation revealed and the shortcut the model took.

**Final delivery checklist**

- [ ] The conversation has exactly 3 user messages and 3 model responses.
- [ ] The export is from `openai/gpt-5` with medium reasoning, unedited.
- [ ] The conversation and `explanation.pdf` are 100% in English.
- [ ] Turns 1 and 2 received `PASS` in the runner.
- [ ] The code from response 3 was executed and reproduces the described financial failure (`FAIL_FINANCIAL`).
- [ ] `explanation.pdf` is complete, concise, includes the numbers from the answer key and the model, and was written without AI.
- [ ] `data/` has the 9 `data_*.csv` files with the names the code reads.
- [ ] `data/calculation_breakdown.xlsx` is in place and `scripts/check_calculation_breakdown.py` passes.
- [ ] `package_submission.py` wrote and verified `uakiti_nascimento_fincode.zip`.

---

## 13. Execution checklist: implemented and verified

**Implemented and verified (2026-11-27 to 2026-11-29)**

- [x] Migrations 0001–0004 with `data_*` tables (`data/multinational_balance.sql`, `benchmark/migrate.py`); apply, rollback, and status tested.
- [x] Database `data/multinational_balance.sqlite3` generated by `build_db.py --rebuild`, with all invariants passing.
- [x] 9 `data/data_*.csv` CSVs (286 rows total), with decimal point, no thousands separator, and no rounding; exact float → CSV → float round-trip.
- [x] Data dictionary `data/multinational_balance.md` generated from the live schema.
- [x] Independent answer key in `Decimal`: 66 checks pass; 19 answer files and 3 proofs; UK01 CTA verified by hand (−6,430,000).
- [x] All 4 turn 3 traps are material (more than USD 1 million and more than 5% of the line item).
- [x] Grader with financial and invalid categories, identities, and USD 0.01 tolerance.
- [x] Sandboxed runner in Python 3.13.15 (pandas 3.1.1, numpy 2.5.5), with `.env` and no `FINCODE_*` leakage.
- [x] v1 prompts in English (ASCII), consistent with the answer key and without answer key numbers.
- [x] 21 model folders with complete `meta.json`: 11 chat and 10 agentic copies (`claude_code_cli_`, `codex_cli_`, `agy_cli_`, 2026-11-28; `gemini_neon_4_high`, `openai_gpt_6_luna_thinking`, and the copies `agy_cli_neon_4_high` and `codex_cli_gpt_6_luna_thinking` were added on the same day), differing only in folder, interface, harness Python, and notes; only `librechat_gpt_5_medium` is official.
- [x] (2026-11-29) Model list updated to 26 folders, 12 chat and 14 agentic. Added the chat `librechat_gpt_6.2_astra_pro_xhigh` (trial run, unofficial) and 4 agentic folders without a chat folder (`codex_cli_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh`, `opencode_cli_deepseek_4.1_flash_high`, and `opencode_cli_nemotron_3_ultra_high`). Tests verify the list, each harness's interface, and the clean-folder rule; rule 15 of the specification records the `meta.json` fixes.
- [x] (2026-11-29) Agentic prefixes standardized with `_cli_`: `agy_cli_`, `claude_code_cli_`, and `codex_cli_`, like `grok_cli_` and `opencode_cli_`. 11 folders were renamed, with `model_folder` and references updated. The 18 previously graded turns were re-run under the new name, and verdicts and outputs stayed identical (rule 16 of the specification).
- [x] (2026-11-29) Project versioned in git: one commit per model folder (26) and separate commits for `scripts/`, `benchmark/log/`, `benchmark/answer_key/`, tests, the specification, `AGENTS.md`, and `README.md`, brought into `master` via fast-forward. Excluded from git is only what `.gitignore` excludes (`.env`, caches, `*.log`, and the ZIP). `.gitattributes` stores project text in LF and keeps `conversation.json`, code, transcripts, and model folder runs as well as the runner's fake model byte-for-byte (`-text`), so `script_sha256` in `run_info.json` keeps matching after a clone.
- [x] (2026-11-29) Qualitative analysis of responses in `benchmark/README.md`: scores from 1 to 5 across 8 factors for the 19 graded folders, with evidence and errors by type. Among the 17 folders with all 3 turns graded, the top 3 are `claude_opus_5.5_xhigh`, `claude_fable_5.2_xhigh`, and `claude_code_cli_opus_5.5_xhigh`, and the bottom 3 are `opencode_cli_nemotron_3_ultra_high`, `openai_gpt_6_luna_medium`, and `librechat_gpt_5_medium`. Objective metrics come from `scripts/analyze_model_answers.py` (Section 14). The analysis was written by Claude Opus 5.5, one of the evaluated models, and the more subjective scores (factors 1 and 6) call for human review.
- [x] (2026-11-29) Excel workbooks `scripts/turn1.xlsx`, `turn2.xlsx`, and `turn3.xlsx`, generated by `scripts/build_excel_workbooks.py`: rebuild each turn using only spreadsheet formulas (SUMIFS, COUNTIFS, INDEX/MATCH, SUM, and IF, without VBA or dynamic arrays), one tab per step, the `config` tab with global variables and the chart-of-accounts mapping, and the `result` tab with the statements in report format, all in English. All 9 CSVs are loaded via Power Query, which handles nulls and types (en-US culture). All 1,090 values on the `result` tab match the answer key (USD 0.01), and all 246 checks on the `checks` tabs return `PASS` (48, 77, and 121). A Refresh All with the 2025 GBP closing rate changed from 1.34 to 1.40 moved UK01 and the FX effect (+2,250,000.00) while keeping all 121 checks at `PASS`: no value is hardcoded in the workbook.
- [x] (2026-11-30) English became the official language of the project: the Markdown files without a suffix are the primary files, and the `_pt-BR.md` and `_ja-JP.md` translations are kept by hand. The old Portuguese-named documents in `docs/` were replaced by the English names. References checked in every Markdown file outside the model folders: English files point only to English files, translations point to their own language (or to the English file where the file itself is meant, see the note at the top), every link anchor exists, and every script cited exists (`scripts/check_references.py`, Section 14). `scripts/check_model_table.py` reads the English tables again (header and status words in English), and the one-time scripts point to the English specification.
- [x] (2026-11-30) Japanese translations: each of the 84 primary Markdown files, the model folders included, has a `_ja-JP.md` beside it, translated from the English file with `scripts/translate_md.py` (Section 14). The code blocks that the pt-BR file kept unchanged are copied byte for byte; numbers, number formats, file names, data labels, and the standard names and acronyms of accounting stay as in English. `verify` returns 0 errors on all 84 files, each file keeps the line count and newline style of its English source, and `check_references.py --include-model-folders` finds no broken link or anchor (log in Section 14).
- [x] (2026-12-01) Validation workbook in the official delivery: `data/calculation_breakdown.xlsx`, the turn 3 workbook kept in `data/` (Section 12), goes into the ZIP. `package_submission.py` accepts it as the one file in `data/` without the `data_` prefix and refuses the package when it is missing or is not an XLSX file (new test). The new `scripts/check_calculation_breakdown.py` confirmed its formulas, the 468 `result` values, and the 121 checks (Section 14). The two AGENTS translations now link the specification and the plan in their own language, and the Portuguese one caught up with this file.
- [x] (2026-12-01) Root README in the three languages: language links under the title (English, Portuguese, Japanese), the one exception to the language rule for links (note at the top), which `scripts/check_references.py` does not report. The deliverable row now lists the validation workbook, and the getting-started commands, the test count, and the file tree are up to date. The explanation row links the explanation in each language: `explanation.pdf`, the official one, which goes into the ZIP, and the translations `explanation_pt-BR.pdf` and `explanation_ja-JP.pdf`, which stay outside it. In the other README files, the references that keep an English name are all exceptions of the note at the top.
- [x] `.gitignore`, `.env_example`, and `.env` (local).
- [x] Packager `benchmark/package_submission.py`: rejects empty placeholders; on 2026-12-01, `--check` returns ready with the filled `conversation.json` and `explanation.pdf` and the validation workbook.
- [x] Full test suite: 65 tests passing (`py -3.15 -m unittest discover -s benchmark/tests -t .`).
- [x] Specification and plan updated; this `AGENTS.md` is the primary document.

**Pending**

- [ ] Run the 3 prompts across all 26 model folders (12 chat, 14 agentic) and grade each turn (Section 11). As of 2026-11-29, 19 folders are graded on every script that exists: 17 across all 3 turns and 2 where the model hit the token limit (`librechat_gpt_6.2_astra_pro_xhigh`, turns 1 and 2; `grok_cli_grok_4.7_xhigh`, turn 1 only). All 27 scripts graded that day exited with 0, without modifying inputs and without writing outside `output/`: 23 `PASS` and 4 `FAIL_FINANCIAL` (`opencode_cli_deepseek_4.1_flash_high` on turn 3 and `opencode_cli_nemotron_3_ultra_high` on all 3 turns). Still without scripts: `openai_gpt_5.6_terra_xhigh`, `gemini_flash_3.8_medium` (both have only empty transcripts), `codex_cli_gpt_6_luna_medium`, `codex_cli_gpt_6_luna_thinking`, `codex_cli_gpt_6_terra_xhigh`, `claude_code_cli_fable_5.2_xhigh`, and `agy_cli_neon_4_high`. The `turn3.py` of `gemini_neon_4_high`, which was truncated, was restored from the transcript on 2026-11-28 and re-graded (`PASS`; details in `notes` of `meta.json`).
- [x] Rehearse and conduct the official conversation in LibreChat (Section 12).
- [x] Export the official `conversation.json`.
- [x] Write `explanation.pdf` (candidate, without AI).
- [ ] Generate and verify the ZIP with `package_submission.py` (without `--check`). The `uakiti_nascimento_fincode.zip` at the root on 2026-12-01 was not written by the packager: its files sit at the top level of the archive, without the `uakiti_nascimento_fincode/` folder that the brief requires.
- [ ] Optional: also run the official `turn3.py` with pandas 2.x to show that the failure does not depend on the pandas version.

---

## 14. Created scripts

All run from the project root. The tools use Python 3.15 and the standard library only.

| File | Purpose | Command | Tests |
|---|---|---|---|
| `data/multinational_balance.sql` | Migrations 0001–0004 (DDL for `data_*` tables and control view) | applied by `migrate.py` | `test_migrate` |
| `benchmark/migrate.py` | Applies, rolls back, and lists migrations, with checksum | `py -3.15 benchmark/migrate.py [--status \| --rollback]` | `test_migrate` (5) |
| `benchmark/dataset_v1.py` | v1 economic drivers in `Decimal` (entities, rates, balances, events) | imported by `build_db.py` | `test_build_db` |
| `benchmark/build_db.py` | Generates the SQLite database and checks invariants | `py -3.15 benchmark/build_db.py --rebuild` | `test_build_db` (6) |
| `benchmark/export_csv.py` | SQLite → `data/data_*.csv` | `py -3.15 benchmark/export_csv.py` | `test_export` (5) |
| `benchmark/build_data_dictionary.py` | Generates `data/multinational_balance.md` | `py -3.15 benchmark/build_data_dictionary.py` | `test_export` |
| `benchmark/reference_solver.py` | Answer key and proofs in `Decimal`, reading only the CSVs | `py -3.15 benchmark/reference_solver.py` | `test_reference_solver` (9) |
| `benchmark/grade.py` | Grades a run against the answer key | `py -3.15 benchmark/grade.py --run <folder> --turn N` | `test_grade` (7) |
| `benchmark/run_model.py` | Runs `turnN.py` in a sandbox and saves everything | `py -3.15 benchmark/run_model.py --model scripts/<model> --all --grade` | `test_run_model` (7) |
| `benchmark/settings.py` | Reads `.env` (`FINCODE_*` only) | imported by `run_model.py` | `test_settings` (8) |
| `benchmark/package_submission.py` | Validates and builds `uakiti_nascimento_fincode.zip` | `py -3.15 benchmark/package_submission.py [--check]` | `test_package_submission` (7) |
| `benchmark/environments.json` | Python version → interpreter | — | `test_prompts_and_meta` |
| `benchmark/prompts/turn1.md`, `turn2.md`, `turn3.md` | v1 prompts in English | pasted into chat | `test_prompts_and_meta` (11) |
| `.env_example`, `.env`, `.gitignore` | Local configuration and git rules | — | `test_settings` |
| `scripts/validate_python_version.py` | Checks the Python version (user script) | `python scripts/validate_python_version.py --exact 3.13.15` | `scripts/test_validate_python_version.py` |

**Helper scripts in `scripts/`** (written by the agent while setting up the project; Python 3.15, standard library only, except `build_excel_workbooks.py` and `check_calculation_breakdown.py` (see their rows); take the project root as an argument)

| File | Purpose | Command |
|---|---|---|
| `check_model_table.py` | Checks the model tables in `AGENTS.md` and `README.md` against `meta.json` and `grade.json` | `py -3.15 scripts/check_model_table.py .` |
| `check_references.py` | Checks file references outside the model folders: every Markdown link, anchor, and backticked path exists; English files never point to a translation, and each `TRANSLATION_TO_EN` finding is reviewed against the exceptions in the note at the top; links to the same document in another language (the language links of the root README) are not reported; path literals in `benchmark/` and `scripts/` exist. Read-only; exit 1 on a broken link | `py -3.15 scripts/check_references.py . [--include-model-folders]` |
| `summarize_runs.py` | Summarizes `grade.json` across all folders: verdict, categories, and the first N discrepancies | `py -3.15 scripts/summarize_runs.py . [N]` |
| `translate_md.py` | Supports the manual translations: `skeleton` takes out the code blocks that the pt-BR file kept unchanged, `merge` puts them back byte for byte and writes `<name>_ja-JP.md` with the newline style of the English file, and `verify` compares a translation with its English source (code blocks, digits, inline code, link targets, headings, and table shape must match). `slugs` prints the heading anchors of a file | `py -3.15 scripts/translate_md.py verify . <file.md> ...` |
| `analyze_model_answers.py` | Objective metrics for each graded turn, basis of the `benchmark/README.md` analysis: runner, grader, outputs, model's `checks.csv`, code requirements read from the syntax tree, and text size. Read-only; does not execute any model script | `py -3.15 scripts/analyze_model_answers.py . [output.csv]` |
| `build_excel_workbooks.py` | Generates `scripts/turn1.xlsx`, `turn2.xlsx`, and `turn3.xlsx` (Power Query + formulas, Section 13) via Excel COM and checks every value on the `result` tab against `benchmark/answer_key/turnN/` and every row on the `checks` tab, writing a log. Requires Excel for Windows (2016 or later), `pywin32`, and `openpyxl` | `py -3.15 scripts/build_excel_workbooks.py . [--turn N ...] [--check-only]` |
| `check_calculation_breakdown.py` | Checks `data/calculation_breakdown.xlsx`, the validation workbook of the delivery (Section 12): formulas equal to `scripts/turn3.xlsx`, every value on the `result` tab against `benchmark/answer_key/turn3/` (USD 0.01), and every row of the `checks` tab, as saved by Excel; writes a log. Read-only; requires `openpyxl` | `py -3.15 scripts/check_calculation_breakdown.py .` |
| `duplicate_selected.py` | Creates the agentic copy of the specified chat folders; refuses if target folder already exists | `py -3.15 scripts/duplicate_selected.py . <chat_folder> ...` |
| `restore_neon_turn3.py` | Restores a truncated `turn3.py` from the script the model itself used to write it (rule 14 of the specification); without `--write`, only compares | `py -3.15 scripts/restore_neon_turn3.py scripts/<folder> <backup_folder> [--write]` |
| `probe_float.py` | Proves the float → CSV → float round-trip and `REAL` in a `STRICT` table | `py -3.15 scripts/probe_float.py` |
| `fake_model_turn1.py` | Fake model for the runner test: prints the Python version and `FINCODE_*` variables it sees (the 2026-11-27 run is in `benchmark/log/fake_model_turn1/`) | as `turn1.py` in a temporary folder, via `run_model.py` |

One-time scripts, kept as a record of already-applied changes. If run again, they refuse (the old text no longer exists or the target folder already exists) or make no changes: `rename_tables.py` and `rename_docs.py` (`data_` prefix, 2026-11-27); `duplicate_models.py`, `register_new_models.py`, `rename_fable.py`, and `record_verdicts.py` (2026-11-28); `update_model_list.py`, `record_runs.py`, `rename_agentic_prefixes.py` (this one also has `--verify`, which compares runs against the snapshot), and `commit_model_folders.py` (one commit per model folder, with `--dry-run` to preview messages) (2026-11-29); `fix_language_references.py` (language-consistent Markdown references, 2026-11-30). The one-time scripts cite the folder names from the date they ran and match the Portuguese wording the documents had then, so against today's English files they stop at their first assertion, before writing anything. Their file paths point to the current English files only (for example `docs/specs/2026-11-27-multi-currency-consolidation-design.md`); no script writes a translation.

Logs are stored in `benchmark/log/`: `runner_2026-11-29.log` (runner output across the 27 scripts graded on 2026-11-29, with the old folder names), `rename_agentic_prefixes_2026-11-29.json` (snapshot of runs before the prefix swap), `model_answers_metrics_2026-11-29.csv` (output of `analyze_model_answers.py`: one row per graded folder and turn, 54 rows), `excel_workbooks_2026-11-29.csv` (output of `build_excel_workbooks.py`: 1,090 values from the `result` tab compared against the answer key and 246 checks from the `checks` tab, 1,336 rows, all `PASS`), `calculation_breakdown_2026-12-01.csv` (output of `check_calculation_breakdown.py`: 468 `result` values and 121 checks of the validation workbook, all `PASS`, and no formula different from `scripts/turn3.xlsx`; 589 rows), `check_references_2026-11-30.txt` (output of `check_references.py` after the language fixes: no broken link, 1 intended `EN_TO_TRANSLATION` (the note at the top), 33 `TRANSLATION_TO_EN` that are all exceptions where the English file itself is meant, and test fixtures or historical names in the Python files), `translate_md_ja-JP_2026-11-30.txt` (Japanese translations: `verify` on the 84 files, all with 0 errors and the line structure of the English file; in the `_ja-JP.md` files, `check_references.py --include-model-folders` finds no broken link, 1 `MISSING_PATH` that the English plan also has (the `turn1..3` glob), and 60 `TRANSLATION_TO_EN`, all exceptions of the note at the top), and `fake_model_turn1/`. `.gitignore` ignores `*.log`, so the runner log is not committed to git; the versioned evidence for each run is `scripts/<folder>/runs/turnN/`.

---

## 15. Recommendations

1. **Avoid contamination:** the answer key is in this file, in `README.md`, in `benchmark/answer_key/`, in the `benchmark/README.md` analysis, in the translations beside these files (`*_pt-BR.md`, `*_ja-JP.md`), and in the workbooks that compute it: `scripts/turnN.xlsx` and `data/calculation_breakdown.xlsx`. Apart from `calculation_breakdown.xlsx`, the validation workbook of the delivery (Section 12), workbooks never go into `data/`: there the packager rejects any other XLSX without the `data_` prefix, whereas one renamed to `data_*.xlsx` would enter the ZIP with only a warning. Because `data/` holds a workbook that computes the answer key, a clean folder gets only the 9 `data_*.csv` files, never a copy of the whole `data/` folder. Run LLMs only in chats or in clean folders, never with an agent opened in this repository, and keep the repository private until the benchmark finishes.
2. **Rehearse before the official conversation:** the assessment rules allow testing multiple ideas. Confirm in throwaway chats that GPT-5 fails turn 3 for a financial reason.
3. **If GPT-5 passes turn 3:** do not tweak the prompt mid-conversation in the official chat. Move to a backup variant (Section 7), with new `data_version` and `prompt_version`.
4. **Save code faithfully:** copy the entire code block from the response without reformatting. The conversation export is proof that the code was not altered.
5. **Freeze v1 after the first submission:** never edit an applied migration or an already-sent prompt; create a new migration and bump the version.
6. **Validate the package early:** `package_submission.py --check` shows what is missing ahead of the deadline.
7. **In the explanation, use exact numbers:** cite the values from `grade.json` and `benchmark/answer_key/proofs/`; UK01's CTA bridge serves as a short example.
8. **Commits per milestone:** v1 data, each LLM round, and the final submission. `.gitignore` already excludes `.env`, caches, and the ZIP.

---

## 16. File structure

```text
uakiti_nascimento_fincode/
├── AGENTS.md                              # this guide (primary document)
├── README.md                              # overview, answer key, benchmark, folders
├── FinCode Model-Breaking Assessment.pdf  # official brief
├── FinCode Model-Breaking Assessment.md   # English transcript
├── *_pt-BR.md, *_ja-JP.md                 # manual translations beside each primary .md; agents never use AGENTS_pt-BR.md or AGENTS_ja-JP.md
├── conversation.json                      # [ZIP] LibreChat JSON export, unedited
├── explanation.pdf                        # [ZIP] candidate explanation, written without AI
├── explanation_pt-BR.pdf                  # explanation in Portuguese (outside ZIP)
├── explanation_ja-JP.pdf                  # explanation in Japanese (outside ZIP)
├── uakiti_nascimento_fincode.zip          # output of package_submission.py (ignored by git)
├── .gitignore, .env_example               # versioned; .env is local
├── .gitattributes                         # LF for project text; model evidence byte for byte (-text)
├── bi/                                    # Power BI file: FinCode Model-Breaking Assessment.pbix
├── data/
│   ├── data_*.csv                         # [ZIP] 9 input files
│   ├── calculation_breakdown.xlsx         # [ZIP] validation workbook: turn 3 in Excel formulas (Section 12)
│   ├── multinational_balance.sql          # migrations (outside ZIP)
│   ├── multinational_balance.sqlite3      # master source (outside ZIP)
│   └── multinational_balance.md           # data dictionary (outside ZIP)
├── benchmark/
│   ├── migrate.py, dataset_v1.py, build_db.py, export_csv.py, build_data_dictionary.py
│   ├── reference_solver.py, grade.py, run_model.py, settings.py, package_submission.py
│   ├── environments.json
│   ├── README.md                          # qualitative analysis of model responses (scores, top 3 and bottom 3)
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   ├── answer_key/turn1/ (3), turn2/ (7), turn3/ (9), proofs/ (3)   # never goes to LLMs or into the ZIP
│   ├── tests/ (9 test files, 65 tests)
│   └── log/                               # runner_2026-11-29.log (ignored by git), prefix-swap snapshot, response metrics, Excel workbook and validation workbook checks, reference and translation checks, fake_model_turn1/
├── scripts/
│   ├── validate_python_version.py (+ test)
│   ├── *.py                               # 22 agent helper scripts (Section 14)
│   ├── turn1.xlsx, turn2.xlsx, turn3.xlsx # all 3 turns in Excel formulas + Power Query (outside ZIP)
│   ├── <12 chat folders>/meta.json        # claude_*, gemini_*, openai_*, librechat_*; turnN.md, turnN.py, runs/turnN/
│   └── <14 agentic folders>/meta.json     # claude_code_cli_*, agy_cli_*, codex_cli_*, grok_cli_*, opencode_cli_*; same, sometimes README.md
└── docs/
    ├── README.md
    ├── accounting_checklist.md
    ├── accounting_standards.md
    ├── specs/2026-11-27-multi-currency-consolidation-design.md
    └── plans/2026-11-27-multi-currency-consolidation-plan.md
```

---

## 17. Technical verification procedures

- **Environment:** use PowerShell or Python on Windows to execute the generated code and confirm the numerical discrepancy.
- **Cross-validation:** never rely on mental math. Verify using an independent script (`reference_solver.py`) or closed-form formula (Section 4).
- **Data files:** Windows-compatible paths, `data_*.csv` filenames exactly as in the prompt.
- **JSON export:** never alter the structure or contents of the LibreChat JSON.
- **After changing data or tools:** run the pipeline from Section 10 and the test suite before using the results.
