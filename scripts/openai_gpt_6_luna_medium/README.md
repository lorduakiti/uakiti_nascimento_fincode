# Meridian Table Foods — FY2025 Consolidation

## Objective

This project contains a Python program for foreign currency translation and consolidation of the financial statements of the Meridian Table Foods group for the fiscal year ended December 31, 2025, in USD, under US GAAP.

## What was implemented

The `turn3.py` program brings together the previously developed stages:

1. **Entity translation (ASC 830-30):** converts local trial balances into USD using the current-rate method, using closing rates for assets and liabilities, the average rate for income statement accounts, and historical/spot rates for applicable equity components.
2. **Consolidation (ASC 810):** aggregates the six wholly owned entities and covers eliminations of specified intercompany balances and transactions, including the loan, interest, sales of goods, dividends, and investment in subsidiaries.
3. **Consolidated cash flows (ASC 230 and ASC 830-230):** prepares the statement using the indirect method, starting from consolidated net income and separately presenting the effect of exchange rate changes on cash and cash equivalents.
4. **Property, plant, and equipment rollforward:** presents, by entity and for the group, gross cost, accumulated depreciation, and net book value, including the foreign currency translation difference.
5. **Controls:** generates checks for trial balances, balance sheets, eliminations, cash flows, equity, and property, plant, and equipment.

## Inputs

The script reads exclusively the original CSVs located in `data/`:

- `data_entities.csv`
- `data_chart_of_accounts.csv`
- `data_trial_balances.csv`
- `data_fx_rates.csv`
- `data_opening_translated_equity.csv`
- `data_equity_events.csv`
- `data_intercompany_balances.csv`
- `data_intercompany_transactions.csv`
- `data_ppe_rollforward_lc.csv`

The script must not use output files as an input source.

## Execution

Requirements: Python 3.13 or later, pandas, and numpy.

At the project root, alongside the `data/` folder, run:

```bash
python turn3.py
```

The CSV files are written to `output/turn3/`. The program also prints the tables and checks to the terminal.

## Outputs

The program retains the outputs from the previous stages and adds:

- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`

The remaining outputs include balance sheets and income statements by entity, eliminations, consolidated statements, equity roll-forward, and `checks.csv`.

Monetary amounts are presented in USD as plain numbers, with at least two decimal places and without rounding to thousands.

## LLM model and reasoning effort

- **LLM model:** GPT-6.
- **Reasoning effort setting:** not provided in the context of this conversation; therefore, it is not possible to state with certainty whether an Instant, Medium, High, or Extra High setting was used.

## Validation note

This README describes the requested scope and the structure of the program. Generating the file, by itself, does not prove that the calculations are correct or that all checks result in `PASS`. Before using it for the close, run the script with the original data, review the results, and investigate any failed check.
