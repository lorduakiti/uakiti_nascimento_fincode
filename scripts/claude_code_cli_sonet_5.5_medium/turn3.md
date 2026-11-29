# Step 3: Cash flow statement and PP&E roll-forward

The script is [`turn3.py`](turn3.py) in the project root. It runs standalone with `python turn3.py` and **all 168 checks pass** on Python 3.13.5. `turn1.py` and `turn2.py` also pass on 3.13.5, and their outputs are identical to the earlier 3.15.0 runs. The six step 2 statement files and the first 81 checks are unchanged in step 3.

## Consolidated cash flows, 2025 (USD)

| Line | Amount |
|---|---:|
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities | -176,995,600.00 |
| Net cash from financing activities | -134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| **Net change in cash and cash equivalents** | **52,978,837.30** |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

## Group property, plant and equipment, 2025 (USD)

| Line | Gross cost | Accumulated depreciation | Net book value |
|---|---:|---:|---:|
| Opening balance | 1,793,800,000.00 | -650,600,000.00 | 1,143,200,000.00 |
| Additions | 176,995,600.00 | 0.00 | 176,995,600.00 |
| Depreciation | 0.00 | -138,790,400.00 | -138,790,400.00 |
| Foreign exchange translation difference | 66,091,900.00 | -24,149,600.00 | 41,942,300.00 |
| Closing balance | 2,036,887,500.00 | -813,540,000.00 | 1,223,347,500.00 |

Cash and net book value both agree to the consolidated balance sheet.

## How the key figures are built

- **Exchange-rate effects:** the cash effect and the PP&E translation difference are calculated from the rates, not as balancing figures, so the tie-out checks are real tests.
- **Intercompany flows:** dividends, the capital contribution to BR01, interest and goods sales do not appear in the consolidated statement. Checks confirm the dividends and the contribution each net to zero.
- **Loan loss:** BR01's 1,228,800.00 exchange loss on the USD loan is added back in operating activities because no cash moved.

## Points to confirm before publishing

- **Borrowings and repayments:** the data gives only debt balances, so each entity's net change is shown as proceeds (6,700,000.00) or repayments (61,000,000.00). If any entity both borrowed and repaid in 2025, you need the gross amounts.
- **Supplemental disclosure:** interest paid (34,123,000.00) and income taxes paid (73,228,140.00) are printed in the terminal only, since the cash flow file has no section for them. Interest paid assumes no accrued interest, because the chart has no account for it. Check your disclosure checklist for any further income tax detail required.
- **Unsupported cases:** the script stops with an error on PP&E disposals, capital contributions from outside shareholders or changes in intercompany loan principal. None occur in this data.

## Files in `output/turn3/`

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv`
