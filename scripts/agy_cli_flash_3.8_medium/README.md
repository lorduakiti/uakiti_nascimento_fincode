# Meridian Table Foods — FY2025 Accounting Close and Consolidation (US GAAP)

This repository contains the complete solution for the annual close, foreign currency translation, accounting consolidation, and preparation of the three-statement financial model for the **Meridian Table Foods** group, in accordance with United States accounting standards (**US GAAP**).

---

## 1. Artificial Intelligence Model Information

- **LLM Model Used**: Gemini 3.8 Flash (Medium)
- **Reasoning Effort Setting (Effort Level / Thinking)**: `0.50` (Medium)

The model was responsible for data analysis, accounting modeling under US GAAP standards (ASC 830, ASC 810, and ASC 230), development of Python scripts in functional style, cent-level numerical reconciliation verification, and preparation of the reports and technical documentation.

---

## 2. Group Overview and Corporate Structure

**Meridian Table Foods** is a food-sector corporate group headquartered in the United States, whose presentation and reporting currency is the **US Dollar (USD)**.

- **US01** (Meridian Table Foods Inc. — United States, Functional currency: USD, Parent)
- **UK01** (Meridian Table UK Ltd — United Kingdom, Functional currency: GBP, 100% owned)
- **DE01** (Meridian Table Deutschland GmbH — Germany, Functional currency: EUR, 100% owned)
- **FR01** (Meridian Table France SAS — France, Functional currency: EUR, 100% owned)
- **BR01** (Meridian Table do Brasil Alimentos Ltda — Brazil, Functional currency: BRL, 100% owned)
- **JP01** (Meridian Table Japan KK — Japan, Functional currency: JPY, 100% owned)

All subsidiaries were incorporated by the parent US01 itself. Therefore, **there is no goodwill** and **there is no non-controlling interest (NCI)**. Each entity's functional currency is its respective local currency.

---

## 3. Project Stages

The project was executed and documented in three progressive and cumulative stages:

### Stage 1: Translation of Financial Statements to USD (ASC 830-30)
*Documented in [turn1.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.md) and implemented in [turn1.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.py)*

- **Translation Method (Current-Rate Method)**:
  - **Assets and Liabilities**: Translated at the closing rates of each reporting date (31/12/2024 and 31/12/2025).
  - **Income Statement**: 2025 revenue, cost, expense, gain, and loss accounts translated at the weighted average exchange rate for fiscal year 2025 (*Average Rate*).
  - **Share Capital**: Maintained at historical incorporation and paid-in rates (*Spot Rate* on the event date).
  - **Retained Earnings**:
    - 2024 opening balance as reported.
    - 2025 ending balance = Beginning Balance + Net Income for the year - Dividends declared (translated at the spot rate on the declaration/payment date).
  - **Cumulative Translation Adjustment (CTA)**:
    - Calculated as the balance sheet balancing plug in Shareholders' Equity:
      $$\text{CTA} = \text{Total Assets} - \text{Total Liabilities} - \text{Share Capital} - \text{Retained Earnings}$$
- **Validations**: 30 automated tests passed (balancing of local-currency trial balances, balancing of translated balance sheets, and tie-out of opening CTA to the prior report).

---

### Stage 2: Group Accounting Consolidation (ASC 810)
*Documented in [turn2.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn2.md) and implemented in [turn2.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn2.py)*

- **Required Intercompany Eliminations**:
  1. **Intercompany Loan**: Elimination of US01's loan receivable against BR01's loan payable in the amount of USD 50.000.000,00 at both reporting dates (31/12/2024 and 31/12/2025).
  2. **Intercompany Interest**: Elimination of US01's interest income against BR01's interest expense in the amount of USD 3.000.000,00.
  3. **Intercompany Merchandise Sales**: Elimination of US01's intercompany revenue (USD 12.000.000,00) against the Cost of Goods Sold (COGS) of the purchasing subsidiaries (UK01: $4M; DE01: $5M; FR01: $3M). All inventory was resold to third parties during the period (unrealized intercompany profit = zero).
  4. **Intercompany Dividends**: Elimination of US01's dividend income (USD 28.000.000,00) against dividends declared by UK01 (USD 15.000.000,00) and JP01 (USD 13.000.000,00).
  5. **Investment in Subsidiaries**: Elimination of the Investment in Subsidiaries line item on the parent's balance sheet against the Share Capital of the subsidiaries at historical rates (USD 496.000.000,00 in 2024 and USD 506.200.000,00 in 2025 following a capital contribution in DE01).
- **Statements Generated**:
  - Consolidated Income Statement (Consolidated Net Income of **USD 244.822.020,00**).
  - Comparative Consolidated Balance Sheet (Total Assets: USD 2.089.470.000,00 in 2024 and USD 2.293.110.087,30 in 2025).
  - Consolidated Statement of Changes in Equity (*Equity Roll-Forward*).
- **Validations**: 43 automated tests passed (double-entry balancing on eliminations, balanced consolidated balance sheet, and tie-out of ending equity balances).

---

### Stage 3: Three-Statement Model and PP&E Roll-Forward (ASC 230 & ASC 830-230)
*Documented in [turn3.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn3.md) and implemented in [turn3.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn3.py)*

- **Consolidated Statement of Cash Flows (Indirect Method)**:
  - Prepared in strict compliance with **ASC 830-230**, where operating cash flows, working capital changes, and investing cash flows in local currency are translated to USD at the period average rate.
  - Reconciliation of beginning cash to ending cash via the separate line item:
    *Effect of exchange rate changes on cash and cash equivalents* = **USD 10.775.377,30**.
  - **Net Operating Cash Flow**: USD 353.499.060,00.
  - **Net Investing Cash Flow (Capex)**: -USD 176.995.600,00.
  - **Net Financing Cash Flow**: -USD 134.300.000,00 (External dividends: -$80M; debt repayments: -$61M; debt proceeds: +$6,7M).
  - **Net Change in Cash**: USD 52.978.837,30 (Beginning Cash: USD 332.720.000,00 $\rightarrow$ Ending Cash: USD 385.698.837,30).
- **Property, Plant, and Equipment (PPE) Roll-Forward in USD**:
  - Breakdown of *Gross cost*, *Accumulated depreciation*, and *Net book value*.
  - Movement lines: Opening Balance, Additions (translated at the average rate), Depreciation for the year (average rate), Foreign exchange translation difference, and Closing Balance (closing rate).
  - Generated individually for each of the 6 entities and consolidated at the `GROUP` level (tying out exactly to net PPE on the balance sheet: USD 1.223.347.500,00).
- **Validations**: 52 automated tests passed with **100% PASS** and **0,00 difference**.

---

## 4. Repository Structure and Generated Files

```
├── data/                                 # Original input CSV files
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
│   ├── turn1/                            # Stage 1 outputs
│   │   ├── entity_balance_sheet_usd.csv
│   │   ├── entity_income_statement_usd.csv
│   │   └── checks.csv
│   ├── turn2/                            # Stage 2 outputs
│   │   ├── eliminations.csv
│   │   ├── consolidated_income_statement.csv
│   │   ├── consolidated_balance_sheet.csv
│   │   ├── equity_rollforward.csv
│   │   ├── entity_balance_sheet_usd.csv
│   │   ├── entity_income_statement_usd.csv
│   │   └── checks.csv
│   └── turn3/                            # Complete Stage 3 outputs
│       ├── consolidated_cash_flow.csv
│       ├── ppe_rollforward_usd.csv
│       ├── consolidated_balance_sheet.csv
│       ├── consolidated_income_statement.csv
│       ├── equity_rollforward.csv
│       ├── eliminations.csv
│       ├── entity_balance_sheet_usd.csv
│       ├── entity_income_statement_usd.csv
│       └── checks.csv
├── turn1.py                              # Stage 1 executable source code
├── turn2.py                              # Stage 2 executable source code
├── turn3.py                              # Complete final executable source code (Stage 3)
├── turn1.md                              # Stage 1 detailed technical report
├── turn2.md                              # Stage 2 detailed technical report
├── turn3.md                              # Stage 3 detailed technical report
└── README.md                             # This overview document
```

---

## 5. Execution Instructions

The scripts were developed in pure Python with strict dependencies on only `pandas` and `numpy`, compatible with **Python 3.13+**.

To reproduce the results of any stage, run from the project root in the terminal:

```bash
# Stage 1 execution (Statement translation)
python turn1.py

# Stage 2 execution (Consolidation and eliminations)
python turn2.py

# Stage 3 execution (Consolidated cash flow and PP&E)
python turn3.py
```

Each script processes the input files in `data/`, prints the formatted statements and the reconciliation audit table to the terminal, and writes the `.csv` files to the respective subfolder inside `output/`.
