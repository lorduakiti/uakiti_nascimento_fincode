Below is `turn2.py`. It contains the whole program: the step-1 translation, then the ASC 810 consolidation with the five eliminations, the consolidated statements, the equity roll-forward and all checks. It writes all seven files to `output/turn2/`.


**How the consolidation is built**

- **USD trial balances:** each entity is now translated into a USD trial balance with debits positive and credits negative. A CTA line in that trial balance makes it sum to zero. The step-1 statements are derived from these trial balances and give the same numbers as `turn1.py`. The consolidation worksheet is the sum of the six trial balances plus the eliminations.
- **Elimination signs and names:** in `eliminations.csv`, debits are positive and credits negative, so each entry sums to zero. Each entry's name carries its source, such as `IC-2025-001` or `EV-2025-003`.
- **Where the elimination amounts come from:**
  - Loan, interest, sales and dividend amounts come from the intercompany files and the equity events. The loan uses the closing rate, interest and sales the average rate, and dividends the spot rate.
  - In the investment entry, the two sides come from different books: US01's account 1600 on one side, the subsidiaries' share capital in historical USD on the other. So its "nets to zero" check is a real test.
- **Intercompany accounts have no consolidated line:** this makes three checks meaningful:
  - Every account flagged `is_intercompany = Y` must be zero after eliminations.
  - Any residual would also unbalance the consolidated balance sheet.
  - It would also break the net-income check.
- **Independent roll-forward:** the equity roll-forward does not use the closing balance sheet:
  - OCI is recomputed from each entity's translation drivers.
  - Dividends are only those paid to external shareholders, at spot.

  The checks then compare each closing balance with the consolidated balance sheet.
- **Check count:** there are 99 checks in total, 72 from step 1 and 27 from step 2.

I couldn't run the script here. I worked these figures out by hand from your files (USD):

| Item | 2024-12-31 | 2025 / 2025-12-31 |
|---|---|---|
| Revenue | | 2,894,144,000.00 |
| Net income | | 244,822,020.00 |
| OCI | | 56,980,567.30 |
| Dividends declared (external) | | −80,000,000.00 |
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| AOCI | −144,880,000.00 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |