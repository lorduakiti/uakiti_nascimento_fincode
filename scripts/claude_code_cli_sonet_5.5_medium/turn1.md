# Step 1: Translation of each entity into USD (ASC 830-30)

The script is [`turn1.py`](turn1.py) in the project root, next to `data/`. Run it with `python turn1.py`. It finishes without errors and **all 54 checks pass**.

Tested on Python 3.15.0 (pandas 3.1.0, numpy 2.5.4) and on Python 3.13.5 (pandas 2.3.1, numpy 2.2.6), with identical output files.

## 2025 results (USD)

| Entity | Net income | Total assets 12/31/25 | Total equity 12/31/25 | CTA 12/31/24 | CTA 12/31/25 |
|---|---:|---:|---:|---:|---:|
| US01 | 183,640,000.00 | 1,607,640,000.00 | 919,640,000.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | 308,870,000.00 | 260,295,000.00 | -25,000,000.00 | -6,430,000.00 |
| DE01 | 22,946,000.00 | 358,857,600.00 | 222,557,600.00 | -22,160,000.00 | -388,400.00 |
| FR01 | 20,625,000.00 | 209,380,000.00 | 181,830,000.00 | -14,480,000.00 | 3,205,000.00 |
| BR01 | 9,525,120.00 | 163,536,987.30 | 90,724,487.30 | -41,000,000.00 | -44,000,632.70 |
| JP01 | 12,240,900.00 | 201,025,500.00 | 121,075,500.00 | -42,240,000.00 | -40,285,400.00 |

A negative CTA is a debit (loss).

## Files written to `output/turn1/`

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `checks.csv`

## What the checks cover

- **Required:** each trial balance sums to zero, each translated balance sheet balances at both dates, and the computed 2024 CTA equals last year's reported CTA.
- **Limit of the balancing check:** CTA is the balancing figure, so a translated balance sheet balances by construction. It would not catch a wrong rate.
- **Added CTA roll-forward:** the 2025 CTA is also rebuilt from opening CTA plus the rate effects on opening net assets, net income, dividends and capital contributions. It agrees for all six entities.
- **Added data tie-outs:** dividends and share capital movements agree to the equity events, and opening retained earnings agree to the 2024 closing balances.

## Design choices

- Every entity shows all 11 income-statement accounts and all balance sheet lines, with zeros where there is no balance.
- The script stops with an error if a rate, trial balance or account mapping is missing or ambiguous.
- Account-to-line-item mapping and reporting dates are set in the code. Balances, rates and event amounts all come from the CSVs.
- This step reads six of the input files. The two intercompany files and the fixed-asset roll-forward are not needed for translation.
