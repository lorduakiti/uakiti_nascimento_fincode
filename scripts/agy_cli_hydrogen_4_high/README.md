# FY2025 Accounting Close and Consolidation — Meridian Table Foods

This project implements, in functional and standalone Python (using only the standard library, `pandas`, and `numpy`), the complete fiscal year 2025 (**FY2025**) close and consolidation process for the **Meridian Table Foods** group under **US GAAP** in **USD**, covering the parent `US01` (United States) and five wholly owned subsidiaries (`UK01`, `DE01`, `FR01`, `BR01`, and `JP01`).

---

## LLM Model and Configuration Used

- **LLM Model**: Google Gemini 4 Hydrogen (model selection configured in the `High` profile)
- **Effort Configuration (*Effort Level*)**: `0.50`

---

## What Was Done

The pipeline was built incrementally across three standalone deliverables (`turn1.py`, `turn2.py`, and `turn3.py`), reading exclusively the original files in `data/`:

### 1. Stage 1 — Translation of Trial Balances to USD (`turn1.py` / `turn1.md`)
- **Standard applied**: **ASC 830-30** (current-rate method, functional currency equal to each entity's local currency).
- **Translation rules**:
  - Assets and liabilities translated at the closing rate of `2024-12-31` and `2025-12-31` (with accumulated depreciation account `1510` deducted in `Property plant and equipment - net`).
  - 2025 income statement accounts translated at the 2025 annual average rate.
  - Share capital (`Share capital`) maintained at the `2024-12-31` historical USD balance plus 2025 capital contributions translated at the *spot* rate on the event date (`BR01`: BRL 60.000.000 × 0,17 = USD 10.200.000,00).
  - Retained earnings (`Retained earnings`) on `2025-12-31` calculated as opening balance in USD + net income in USD − dividends translated at the *spot* rate on the declaration date (`UK01`: USD 27.400.000,00; `JP01`: USD 10.880.000,00; `US01`: USD 80.000.000,00).
  - Cumulative translation adjustment (`Cumulative translation adjustment` — CTA) calculated to equate translated equity to translated net assets.
- **Validation**: All **42 checks** for this stage passed (`PASS`), confirming zero sum of all trial balances, balance sheet balancing on both dates, exact match of the `2024-12-31` opening CTA, reconciliation of 2025 CTA movement, and reconciliation of the PP&E subledger (`data_ppe_rollforward_lc.csv`) with the local trial balances.

### 2. Stage 2 — Group Consolidation in USD (`turn2.py` / `turn2.md`)
- **Standard applied**: **ASC 810** (full consolidation of the six 100%-owned entities, with CTA presented as `Accumulated other comprehensive income`).
- **Intercompany eliminations (`eliminations.csv`, under Debit `+` / Credit `-` convention)**:
  1. **Intercompany loan**: `US01` receivable vs. `BR01` payable (`USD 50.000.000,00` on `2024-12-31` and `2025-12-31`).
  2. **Intercompany interest**: `US01` interest income vs. `BR01` interest expense (`USD 4.000.000,00` in 2025).
  3. **Intercompany merchandise sales**: `US01` intercompany revenue vs. `DE01` and `FR01` COGS (`EUR 100.000.000 × 1,10 = USD 110.000.000,00`, with no unrealized profit in inventory).
  4. **Intercompany dividends**: `US01` dividend income vs. dividends declared by `UK01` and `JP01` (`USD 38.280.000,00`).
  5. **Investment in subsidiaries**: Investment in `US01` vs. historical USD share capital of the subsidiaries (`USD 496.000.000,00` on `2024-12-31` and `USD 506.200.000,00` on `2025-12-31`).
- **Key consolidated results (FY2025)**:
  - **Consolidated net income**: `USD 244.822.020,00` (`Revenue`: `USD 2.894.144.000,00`).
  - **Total assets = Consolidated liabilities + equity**: `USD 2.089.470.000,00` (`2024-12-31`) and `USD 2.293.110.087,3046875` (`2025-12-31`).
  - **Consolidated shareholders' equity**: `USD 1.068.120.000,00` (`2024-12-31`) and `USD 1.289.922.587,3046875` (`2025-12-31`), fully reconciled in the equity roll-forward (`equity_rollforward.csv`).
- **Validation**: All **63 checks** for stages 1 and 2 passed (`PASS`), saved in `output/turn2/`.

### 3. Stage 3 — Complete Three-Statement Model (`turn3.py` / `turn3.md`)
- **Consolidated Statement of Cash Flows (`consolidated_cash_flow.csv`)**:
  - Prepared using the **indirect method** under **ASC 230** and **ASC 830-230**.
  - **Operating activities**: `USD 353.499.060,00` (starting from consolidated net income of `USD 244.822.020,00`, adjusted for depreciation of `USD 138.790.400,00`, `BR01`'s non-cash foreign exchange loss on the USD loan of `USD 1.228.800,00`, and working capital changes at the 2025 average rate).
  - **Investing activities**: `USD -176.995.600,00` (`Capital expenditures` at 2025 average rates; `US01`'s intercompany capital contribution to `BR01` is eliminated in consolidation).
  - **Financing activities**: `USD -134.300.000,00` (gross presentation of debt proceeds of `USD 6.700.000,00`, repayments of `USD -61.000.000,00`, and dividends paid to external shareholders of `USD -80.000.000,00`).
  - **Foreign exchange effect on cash and cash equivalents**: `USD 10.775.377,3046875`, reconciling beginning cash of `USD 332.720.000,00` to ending cash of `USD 385.698.837,3046875` (net change of `USD 52.978.837,3046875`).
- **PP&E Roll-Forward in USD (`ppe_rollforward_usd.csv`)**:
  - Detailed by entity (`US01`, `UK01`, `DE01`, `FR01`, `BR01`, `JP01`) and consolidated (`GROUP`), separating `Gross cost`, `Accumulated depreciation`, and `Net book value`, with opening balance, additions, depreciation, foreign exchange translation difference (`Foreign exchange translation difference`), and closing balance.
  - Consolidated ending balance (`GROUP`): gross cost `USD 2.036.887.500,00`, accumulated depreciation `USD -813.540.000,00`, and net book value `USD 1.223.347.500,00`, reconciling with the consolidated balance sheet.
- **Validation**: All **105 checks** for stages 1, 2, and 3 passed (`PASS`), saved in `output/turn3/`.

---

## Project File Structure

- `data/` — Original input CSV datasets (`data_entities.csv`, `data_chart_of_accounts.csv`, `data_trial_balances.csv`, `data_fx_rates.csv`, `data_opening_translated_equity.csv`, `data_equity_events.csv`, `data_intercompany_balances.csv`, `data_intercompany_transactions.csv`, `data_ppe_rollforward_lc.csv`).
- `turn1.py`, `turn2.py`, `turn3.py` — Standalone Python scripts for each stage.
- `turn1.md`, `turn2.md`, `turn3.md` — Final responses formatted in Markdown with methodology, tables, validations, and code for each stage.
- `output/turn2/` — CSV files generated by stage 2 (`entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv`, `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv`, `equity_rollforward.csv`, `checks.csv`).
- `output/turn3/` — CSV files generated by stage 3 (the same as stage 2 plus `consolidated_cash_flow.csv`, `ppe_rollforward_usd.csv`, and `checks.csv` updated with 105 checks).

---

## How to Run

Requires **Python 3.13+** with `pandas` and `numpy` installed (verified in an environment with Python 3.15.0, pandas 3.1.0, and numpy 2.5.4):

```bash
python turn1.py
python turn2.py
python turn3.py
```

Each script prints all formatted tables and the validation summary to the terminal and writes the corresponding CSV files to `output/turn1/`, `output/turn2/`, and `output/turn3/`.
