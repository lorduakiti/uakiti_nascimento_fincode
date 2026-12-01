# FY2025 Accounting Close and Consolidation — Meridian Table Foods

This repository contains the Python pipeline developed for the **FY2025** annual close and financial statement consolidation of **Meridian Table Foods** in US dollars (**USD**), in accordance with US Generally Accepted Accounting Principles (**US GAAP**).

---

## 1. Overview and Group Structure

**Meridian Table Foods** is a corporate group headquartered in the United States that consolidates six operating entities (100% owned by the parent, with no goodwill and no non-controlling interest):

| `entity_id` | Country | Functional Currency | Ownership |
| :--- | :--- | :--- | :--- |
| **US01** | United States | USD | Parent |
| **UK01** | United Kingdom | GBP | 100% owned by US01 |
| **DE01** | Germany | EUR | 100% owned by US01 |
| **FR01** | France | EUR | 100% owned by US01 |
| **BR01** | Brazil | BRL | 100% owned by US01 |
| **JP01** | Japan | JPY | 100% owned by US01 |

---

## 2. What Was Built (Incremental Evolution)

The project was built incrementally in three standalone, self-contained scripts (`turn1.py`, `turn2.py`, and `turn3.py`), written in a functional style (small pure functions, without classes or mutable global state, using only the Python standard library, `pandas`, and `numpy`).

### Step 1: Trial Balance Translation into USD (`turn1.py` — ASC 830-30)
- Implementation of the **current-rate method** for all entities:
  - **Assets and Liabilities:** translated at the closing rate (*CLOSING*) as of `2024-12-31` and `2025-12-31`.
  - **Income Statement Accounts (2025 Income Statement):** translated at the average rate (*AVERAGE*) for fiscal year 2025.
  - **Share Capital and Equity Events:** opening share capital maintained at historical cost in USD; capital contributions and declared dividends translated at the spot rate (*SPOT*) on the event date.
  - **Retained Earnings and CTA:** post-closing determination as of `2025-12-31` and calculation of the Cumulative Translation Adjustment (CTA) as the difference between translated net assets and historical/rolled-forward equity.
- Automated validation checks for zero-sum local trial balances, balance sheet equilibrium in USD, and exact reconciliation to the `2024-12-31` opening CTA.

### Step 2: Group Consolidation in USD (`turn2.py` — ASC 810)
- Aggregation of the translated statements of the six entities and application of intercompany elimination entries:
  1. **Intercompany loan:** elimination of the loan between `US01` (asset) and `BR01` (liability) at `2024-12-31` and `2025-12-31`.
  2. **Intercompany interest:** elimination of `US01`'s interest income against `BR01`'s interest expense in 2025.
  3. **Intercompany sales of goods:** elimination of `US01`'s intercompany revenue against the cost of goods sold (`COGS`) of `DE01` and `FR01` (with no unrealized profit in ending inventory).
  4. **Intercompany dividends:** elimination of `US01`'s dividend income against the dividends declared by `UK01` and `JP01`.
  5. **Investment in subsidiaries:** elimination of the investment account in `US01` against the historical USD share capital of the five subsidiaries at both balance-sheet dates.
- Generation of the **Consolidated Income Statement**, **Consolidated Balance Sheet** (presenting group CTA as *Accumulated other comprehensive income* — AOCI), and **Equity Roll-Forward** (`equity_rollforward.csv`).

### Step 3: Complete Three-Statement Model (`turn3.py` — ASC 230 and ASC 830-230)
- **Consolidated Statement of Cash Flows (`consolidated_cash_flow.csv`):**
  - Prepared using the **indirect method** starting from consolidated net income (`Net income`).
  - Adjustments for non-cash items (depreciation and unrealized foreign exchange loss on `BR01`'s USD loan) and working-capital changes translated at 2025 average rates.
  - Investing cash flows (`Capital expenditures`), financing cash flows (long-term debt borrowings/repayments and dividends paid to external shareholders), and a dedicated line for the **effect of exchange rate changes on cash and cash equivalents**, reconciling beginning cash to ending cash on the consolidated balance sheet.
- **Property, Plant and Equipment Roll-Forward in USD (`ppe_rollforward_usd.csv`):**
  - Detailed reconciliation by entity and for the consolidated group (`GROUP`), separating **Gross Cost** (*Gross cost*), **Accumulated Depreciation** (*Accumulated depreciation*), and **Net Book Value** (*Net book value*), showing additions, depreciation, and **foreign exchange translation difference** between `2024-12-31` and `2025-12-31`.
- **Comprehensive Validation Suite (`checks.csv`):**
  - 100 automated checks covering local trial balance integrity, standalone and consolidated balance sheet equilibrium, double-entry eliminations, equity roll-forward tie-out, cash flow reconciliation, and net PP&E tie-out to the balance sheet.

---

## 3. File Structure

### Input Data (`data/`)
- `data_entities.csv`: Master list of the 6 entities, functional currencies, and ownership structure.
- `data_chart_of_accounts.csv`: Standard group chart of accounts (25 accounts across Balance Sheet and Income Statement).
- `data_trial_balances.csv`: Local-currency trial balances at `2024-12-31` (post-closing) and `2025-12-31` (pre-closing).
- `data_fx_rates.csv`: Exchange rates (`CLOSING`, `AVERAGE`, and `SPOT`) expressed in USD per unit of local currency.
- `data_opening_translated_equity.csv`: Translated equity in USD as of `2024-12-31`.
- `data_equity_events.csv`: Dividend and capital contribution events occurring in 2025.
- `data_intercompany_balances.csv`: Open intercompany balances at the closing dates.
- `data_intercompany_transactions.csv`: Intercompany sales and interest transactions in 2025.
- `data_ppe_rollforward_lc.csv`: Property, plant and equipment roll-forward sub-ledger in local currency.

### Output Files (`output/turn3/`)
| File | Description |
| :--- | :--- |
| `entity_balance_sheet_usd.csv` | Standalone balance sheets translated into USD (`2024-12-31` and `2025-12-31`). |
| `entity_income_statement_usd.csv` | 2025 standalone income statements translated into USD. |
| `eliminations.csv` | Consolidation elimination entries (debit positive, credit negative). |
| `consolidated_income_statement.csv` | 2025 Consolidated Income Statement in USD. |
| `consolidated_balance_sheet.csv` | Consolidated Balance Sheet in USD (`2024-12-31` and `2025-12-31`). |
| `equity_rollforward.csv` | 2025 Consolidated Equity Roll-Forward. |
| `consolidated_cash_flow.csv` | 2025 Consolidated Statement of Cash Flows (indirect method). |
| `ppe_rollforward_usd.csv` | Property, Plant and Equipment Roll-Forward in USD by entity and consolidated (`GROUP`). |
| `checks.csv` | Complete report of accounting validations and tie-outs (`PASS`/`FAIL`). |

---

## 4. Requirements and Execution

- **Requirements:** Python **3.13** or higher, `pandas`, and `numpy`.
- **Execution** (from the project root, where the `data/` folder is located):

```bash
python turn3.py
```

The script will display all formatted tables in the terminal and save the CSV files with two-decimal precision in `output/turn3/`.

---

## 5. LLM Model and Effort Setting

- **LLM model used:** **Gemini 3 Flash** (Web environment, *Paid* tier)
- **Effort setting (*Effort Level*):** **`1.00`** (maximum configured level, enabling deep analytical reasoning for validating US GAAP accounting rules under ASC 830-30, ASC 810, and ASC 230, reconciling foreign exchange effects, and modular code structuring).
