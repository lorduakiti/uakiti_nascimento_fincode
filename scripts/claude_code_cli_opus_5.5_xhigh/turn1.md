# Step 1: translation of the entity trial balances into USD (`turn1.py`)

I've written `turn1.py` in the project root and run it with `python turn1.py`. All 60 checks pass, and the three output files are in `output/turn1/`.

**Results (USD)**

| Entity | Net income 2025 | CTA at 2024-12-31 | CTA at 2025-12-31 |
|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | −6,430,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | −388,400.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 3,205,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −44,000,632.70 |
| JP01 | 12,240,900.00 | −42,240,000.00 | −40,285,400.00 |

The 2024-12-31 CTA I compute matches last year's reported CTA for every entity. I also recalculated the closing CTA by hand for UK01, DE01, BR01 and US01, and the program's figures match.

**How the translation works**
- **Rates:** each account gets its rate by type. Assets and liabilities (including the contra account 1510) use the closing rate, income-statement accounts use the average rate, and accounts 3000, 3100 and 3150 use historical rates as you specified.
- **CTA:** it is minus the sum of the translated trial balance. That is the same as the amount that makes translated equity equal translated net assets.
- **2025-12-31 balance sheet:** it is shown after closing. Retained earnings are account 3100 plus 3150 plus all income-statement accounts.
- **Dates:** the opening and closing dates come from the trial-balance stages (post-closing and pre-closing), and the start of the average-rate period is derived from them. No dates, balances or rates are hard-coded.

**Checks in `checks.csv`**
- **The three you asked for:**
  - every trial balance sums to zero;
  - every balance sheet balances at both dates;
  - the computed opening CTA equals the reported CTA.
- **Ones I added:**
  - local-currency share capital = opening balance + contributions;
  - account 3150 agrees to the dividend events;
  - account 3100 in the pre-closing trial balance equals the 2024 closing balance;
  - USD retained earnings = opening + net income − dividends;
  - the closing CTA agrees to a separate recalculation from local-currency data: opening net assets × the closing-rate change, plus net income × (closing − average), plus contributions and dividends × (closing − spot).

The balance-sheet check passes automatically, because the CTA is calculated as the balancing figure. The CTA recalculation is the check that would catch a wrong rate on equity, dividends or contributions.

**Behaviour to know about**
- **The program stops with an explicit message instead of producing figures** if any of these happen:
  - a rate is missing or appears twice;
  - a trial-balance account is not in the chart of accounts;
  - a trial balance or equity event is not in the entity's functional currency;
  - a balance-sheet account has no line item;
  - the post-closing trial balance contains income-statement accounts.
- **Rounding:** amounts are kept at full precision for calculation and written with exactly 2 decimals. For example, BR01's 2025 cash of 25,255,737.3046875 is written as 25,255,737.30. The terminal tables show thousands separators; the CSV files don't.
- **Zero rows:** the income statement has every income-statement account from the chart for every entity, with 0.00 where an entity has no balance. The balance sheet likewise has all 17 line items. This keeps the layout identical across entities for the consolidation steps.

I ran it on Python 3.15 with pandas 3.1 and numpy 2.5. It only uses features available in Python 3.13.
