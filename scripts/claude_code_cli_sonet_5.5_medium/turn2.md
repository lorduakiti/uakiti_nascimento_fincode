# Step 2: Consolidation in USD (ASC 810)

The script is [`turn2.py`](turn2.py) in the project root. It runs standalone with `python turn2.py` and **all 81 checks pass**. The two step 1 output files are byte-identical to those from `turn1.py`.

Tested on Python 3.15.0 (pandas 3.1.0, numpy 2.5.4) and on Python 3.13.5 (pandas 2.3.1, numpy 2.2.6), with identical output files.

## Consolidated results (USD)

| | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |

For 2025, revenue is 2,894,144,000.00 and net income is **244,822,020.00**. Dividends to external shareholders are 80,000,000.00 and other comprehensive income is a gain of 56,980,567.30.

## Points to review

- **FX loss:** BR01's 1,228,800.00 loss on the USD loan stays in consolidated net income. The loan balances and interest are eliminated, but the loss is not on the elimination list, and because the loan is not of a long-term-investment nature it does not move to other comprehensive income.
- **Elimination signs:** each amount in `eliminations.csv` is the adjustment to the line as presented. For example, a negative amount on revenue or a receivable reduces it, and a positive amount on cost of goods sold reduces the expense.
- **Netting check:** the two sides of each entry come from separate sources, so a mismatch would show as a FAIL. For goods sales, US01's revenue is compared with the intercompany transactions file translated at the average rate. For loan and investment entries, liability and share capital rows count with the opposite sign when netting.
- **Equity roll-forward:** other comprehensive income comes from the independent CTA roll-forward, so agreement with the balance sheet is a real test. The 2025 capital contribution to BR01 is intercompany, so consolidated share capital does not move.
- **Limit:** the roll-forward has no line for new share capital. If outside shareholders ever contributed capital, the closing-balance check would fail until a line is added.

## Files in `output/turn2/`

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `checks.csv`
