```text
Write turn1.py (standalone; standard library + pandas + numpy; Python 3.13+; small documented
functions, no classes, no global mutable state, main() guard). Reading only the original CSVs
in data/, translate the trial balances of US01, UK01, DE01, FR01, BR01 and JP01 into USD under
the ASC 830-30 current-rate method:
- assets and liabilities at the closing rate of each balance-sheet date;
- income-statement accounts at the 2025 average rate;
- share capital at historical USD plus 2025 contributions at spot; dividends at spot;
- closing retained earnings = opening USD + net income - dividends; CTA = balancing amount.
Print titled tables and save to output/turn1/: entity_balance_sheet_usd.csv (17 lines per
entity at 2024-12-31 and post-closing 2025-12-31), entity_income_statement_usd.csv (every IS
account plus Net income) and checks.csv (trial balances sum to zero, balance sheets balance,
2024 CTA equals reported CTA). No hard-coded input values; plain numbers with 2 decimals.
```

Assumptions: equity events are denominated in each entity's functional currency; amounts stay at full precision and are rounded to cents only on output; the terminal shows each entity's balance sheet with both dates side by side.

I'll build the script, run it against your files and verify the checks before sending it.

`turn1.py` is ready: it runs cleanly against your nine files, all 60 checks pass, and the figures match what I derived by hand from the inputs. I ran it on Python 3.13 (pandas 2.2.3 and 3.0.5) and Python 3.14 (pandas 3.1.1) with identical output files.

| Entity | Net income 2025 (USD) | CTA 2024-12-31 | CTA 2025-12-31 |
|---|---:|---:|---:|
| US01 | 183,640,000.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | -25,000,000.00 | -6,430,000.00 |
| DE01 | 22,946,000.00 | -22,160,000.00 | -388,400.00 |
| FR01 | 20,625,000.00 | -14,480,000.00 | 3,205,000.00 |
| BR01 | 9,525,120.00 | -41,000,000.00 | -44,000,632.70 |
| JP01 | 12,240,900.00 | -42,240,000.00 | -40,285,400.00 |

The 2024-12-31 CTA computed by the script equals the reported CTA for every entity.

Things you might not expect:

- **Balance-sheet check:** because CTA is the balancing amount, "balance sheet balances" passes by construction. The check that would catch a translation error is an added one: closing CTA against an independent roll-forward (opening CTA plus rate effects on opening net assets, net income, contributions and dividends).
- **Other added checks:** trial-balance currency equals functional currency, account 3100 is unchanged from last year's closing balance, and dividends and the share-capital increase agree with the equity events.
- **Files read:** only six of the nine inputs are used in this step. The two intercompany files and the PP&E roll-forward are not read yet.
- **Rounding:** amounts stay at full precision and are rounded to cents only when printed or saved. BR01 cash at 2025-12-31 is the only amount with sub-cent digits.
- **Terminal format:** the terminal tables use thousands separators for readability; the CSVs are plain numbers with two decimals.
- **Bad inputs:** a missing or duplicated FX rate, or an unknown account or entity, stops the run with an error instead of producing a partial result.