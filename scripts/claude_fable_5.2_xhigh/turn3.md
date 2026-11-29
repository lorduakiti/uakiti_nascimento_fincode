```text
Extend the program into a standalone turn3.py (everything turn2.py does, same coding rules) that
completes the three-statement model for 2025:
- consolidated statement of cash flows, indirect method from consolidated net income (ASC 230 and
  ASC 830-230): build each entity's cash flows in local currency, translate them at the rates of
  the flows, drop intercompany flows, and show "Effect of exchange rate changes on cash and cash
  equivalents" on its own line; sections Operating, Investing, Financing, Reconciliation with the
  required line names plus adjustments, working-capital changes, borrowings and repayments;
- PP&E roll-forward in USD per entity and for GROUP: gross cost, accumulated depreciation and net
  book value, from opening to closing balance with the translation difference as its own line;
- both tie to the step-2 consolidated balance sheet; add the cash and PP&E tie-outs to checks.csv;
- print titled tables and save every file of steps 1 to 3 to output/turn3/.
```

Assumptions: working-capital, capex and debt flows are local-currency movements at the 2025 average rate, dividends at spot; each entity's net change in long-term debt is either a borrowing or a repayment; BR01's exchange loss on the USD loan is non-cash because the principal did not move; PP&E additions and depreciation use the average rate.

I'll derive the expected figures by hand and write the test first, then extend the script and verify it.

`turn3.py` is ready: it runs cleanly, writes all nine files to `output/turn3/`, and all 108 checks pass. The cash flow statement and PP&E roll-forward match what I derived by hand, and the six statement files from steps 1 and 2 are byte-identical to the `turn2.py` output. I ran it on Python 3.13 (pandas 2.2.3 and 3.0.5) and Python 3.14 (pandas 3.1.1) with identical results.

| Consolidated cash flow 2025, USD | Amount |
|---|---:|
| Net income | 244,822,020.00 |
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities | -176,995,600.00 |
| Net cash from financing activities | -134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Net change in cash and cash equivalents | 52,978,837.30 |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

Group PP&E net book value goes from 1,143,200,000.00 to 1,223,347,500.00: additions 176,995,600.00, depreciation -138,790,400.00 and translation difference 41,942,300.00.

The cash flows are not differences of the USD balance sheets. Every foreign entity's cash flows are first assembled in its own functional currency, and translation then happens flow by flow at the rate prevailing when the cash moved, with a weighted average accepted as a stand-in. The exchange-rate effect is opening cash and each flow at the closing rate less its translated amount.

Decisions you may want to change:

- **Lines I added:** Depreciation expense, Unrealized foreign exchange transaction loss (gain), four working-capital changes, Proceeds from long-term debt and Repayments of long-term debt.
- **BR01's exchange loss on the USD loan (1,228,800.00):** it is added back in operating activities as non-cash, because the principal did not move.
- **Borrowings and repayments:** the data only gives each entity's net change in long-term debt, so JP01's increase is the borrowing (6,700,000.00) and the decreases at US01 and DE01 are the repayments (-61,000,000.00).
- **Intercompany cash flows:** the dividends from UK01 and JP01 and the capital paid into BR01 are left out of the consolidated statement because they cancel.
- **Cash at end of year:** it is beginning cash plus the net change, not the balance-sheet figure, so the tie to the balance sheet is a real test. The PP&E closing balances work the same way.
- **No disposals line:** your layout has none and 2025 has none; a disposal would make the PP&E tie-out fail rather than pass silently.

Beyond the three checks you listed, I added tie-outs for each entity's local-currency cash flows against its change in cash, the intercompany cash flows cancelling, the loan principal being unchanged, opening net book value, and PP&E additions and depreciation against the cash flow and income statements.