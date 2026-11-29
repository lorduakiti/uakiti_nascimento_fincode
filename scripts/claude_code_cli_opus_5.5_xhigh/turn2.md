# Step 2: consolidation in USD (`turn2.py`)

I've written `turn2.py` in the project root. It contains the whole program, step 1 included, and runs with `python turn2.py`. All 86 checks pass, and the 7 output files are in `output/turn2/`. The step-1 files it writes are byte-for-byte identical to what `turn1.py` produced.

**Consolidated results (USD)**

| | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| AOCI | −144,880,000.00 | −87,899,432.70 |

- **Net income 2025:** 244,822,020.00. That is the sum of entity net income (283,102,020.00) less the intercompany dividends (38,280,000.00). The interest and sales eliminations remove income and expense equally, so they don't change net income.
- **Equity roll-forward:**
  - retained earnings go from 813,000,000.00 to 977,822,020.00 (net income 244,822,020.00, dividends −80,000,000.00, which is US01's dividend to outside shareholders only);
  - AOCI goes from −144,880,000.00 to −87,899,432.70 (OCI 56,980,567.30).

I recalculated these figures by hand and they match.

**Choices you should know about**
- **Sign in `eliminations.csv`:** debit positive, credit negative. You asked for the same sign presentation as step 1, but a statement-style sign can't work here. Reducing an asset and reducing a liability would both show as negative, so an entry could never net to zero.
- **Two rows per entry:** each entry has a debit row and a credit row. `line_item` is the chart-of-accounts name, for example "Intercompany loan receivable" or "Dividends declared".
- **Where each side's amount comes from:**
  - Where possible, each side comes from the books of the entity concerned, so "nets to zero" is a real test that the two sides agree.
  - The cost-of-goods-sold side of the sales elimination comes from the intercompany transactions file at the average rate, because the buyers' cost of goods sold mixes third-party and intercompany purchases.
  - The dividends-declared side comes from the equity events at spot.
- **OCI in the roll-forward:** it is recalculated from local-currency balances and rates, not taken as the difference between the two balance sheets. So the "roll-forward closing = balance sheet" check is a genuine reconciliation.
- **FX loss on the intercompany loan:** BR01's −1,228,800.00 stays in consolidated income, as you specified.
- **No capital-contribution line in the roll-forward:** BR01's 10,200,000.00 contribution is intragroup and eliminated with the investment, so group share capital doesn't move. If a contribution from outside shareholders ever appears, the share-capital roll-forward check will fail; it needs a line added.

**Checks added in this step**
- **The three you asked for:** each elimination nets to zero, the consolidated balance sheet balances at both dates, and the roll-forward closing balances equal the balance sheet.
- **Ones I added:**
  - every intercompany account in the chart is zero after eliminations, so nothing intercompany drops out of the statements unseen;
  - the loan and interest eliminations agree to the intercompany files.
- **New stops:** the program now also halts with a message if a subsidiary is less than 100% owned, or if an intercompany instrument or transaction type is unknown.
