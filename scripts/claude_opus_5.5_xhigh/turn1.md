Below is `turn1.py`. It applies the ASC 830-30 current-rate method to all six entities, prints the titled tables and the checks, and writes the three CSVs to `output/turn1/`.


**Notes**

- **CTA checks:** the CTA is the balancing figure, so the "BS balances" checks pass by construction. Two checks actually test the translation:
  - the 2024-12-31 CTA compared with last year's reported CTA;
  - the 2025 CTA movement compared with an independent calculation from its drivers. That calculation is opening net assets × (closing − opening rate), plus net income × (closing − average rate), plus each contribution or dividend × (closing − spot rate).
- **Extra checks:** there are 12 checks per entity (72 in total). Besides the three you required, they cover:
  - retained earnings carried forward in account 3100;
  - account 3150 agreeing with the dividend events;
  - the share capital increase agreeing with the contributions;
  - PPE in the trial balance agreeing with the fixed-asset sub-ledger.

  Each check name says whether it compares local-currency or USD amounts.
- **Structural errors:** problems such as an unknown account, a currency that differs from the entity's functional currency, or a missing or duplicate FX rate stop the run with a message. They do not produce a FAIL row.

I couldn't run the script here. I worked the figures below out by hand from your files, so the run should reproduce them (USD):

| Entity | Net income 2025 | CTA 2024-12-31 | CTA 2025-12-31 | Total equity 2025-12-31 |
|---|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 | 919,640,000.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | −6,430,000.00 | 260,295,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | −388,400.00 | 222,557,600.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 3,205,000.00 | 181,830,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −44,000,632.70 | 90,724,487.30 |
| JP01 | 12,240,900.00 | −42,240,000.00 | −40,285,400.00 | 121,075,500.00 |