# Step 3: cash flow statement and PP&E roll-forward (`turn3.py`)

I've written `turn3.py` in the project root. It contains the whole program, steps 1 and 2 included, and runs with `python turn3.py`. All 117 checks pass, and the nine output files are in `output/turn3/`. The outputs from steps 1 and 2 are byte-for-byte identical to those from `turn2.py`.

**Consolidated cash flow 2025 (USD)**

| | |
|---|---|
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities (capital expenditures) | −176,995,600.00 |
| Net cash from financing activities | −134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Net change in cash and cash equivalents | 52,978,837.30 |
| Cash: 332,720,000.00 at beginning of year → 385,698,837.30 at end of year | equals balance-sheet cash |

- **Operating section:** it starts from net income of 244,822,020.00. It adds back depreciation of 138,790,400.00 and BR01's unrealized FX loss of 1,228,800.00, then adds the four working-capital changes.
- **Financing section:**
  - debt proceeds of 6,700,000.00 (JP01);
  - debt repayments of −61,000,000.00 (US01 and DE01);
  - US01's dividend of −80,000,000.00 to outside shareholders.

**Group PP&E roll-forward (USD)**
- Net book value goes from 1,143,200,000.00 to 1,223,347,500.00: additions +176,995,600.00, depreciation −138,790,400.00, FX translation difference +41,942,300.00.
- The FX difference splits into +66,091,900.00 on gross cost and −24,149,600.00 on accumulated depreciation.
- The closing net book value equals PP&E - net on the balance sheet for all six entities and for GROUP, at both dates.

**How the cash flow is built (ASC 830-230)**
- **Entity level first:** each entity's cash flows are built in its own currency. Each line is translated at the rate in effect when the cash moved: the average rate, or the spot rate for dividends and BR01's capital contribution.
- **Intercompany flows removed:** US01's 10,200,000.00 investment against BR01's capital received, the 38,280,000.00 of dividends within the group, and the loan. A check confirms they cancel exactly.
- **FX effect on cash:** it is recalculated per entity, as opening cash × the rate change plus each flow × (closing rate − the rate it was translated at). It is not the leftover after the other lines, so "ending cash = balance-sheet cash" is a real tie-out.

**Checks added in this step**
- **The ones you asked for:** the three cash checks and the 7 closing net-book-value checks.
- **Ones I added:**
  - each entity's local-currency cash flows explain its change in cash;
  - BR01's 7,500,000 BRL in account 7200 equals the remeasurement of the USD loan, which supports adding it back as non-cash;
  - intercompany cash flows net to zero;
  - dividends paid equal dividends declared in the equity roll-forward;
  - opening net book value equals the opening balance sheet.

**Limits you should know about**
- **Debt proceeds and repayments are net, not gross.** They are each entity's net change in long-term debt. The data has no separate borrowing and repayment amounts, so a refinancing within one entity would show net. If you have gross figures, they would replace these.
- **New stops:** the program halts with a message on any of these:
  - PP&E disposals;
  - a change in intercompany loan principal;
  - a capital contribution from outside the group;
  - a parent or dividend recipient whose currency isn't USD.

  None of these occurs in the FY2025 data, and supporting them would need input data this program doesn't read.
