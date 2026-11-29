Below is the complete `turn1.py`. I could not execute it in this conversation, so it has not been run. I checked the logic by hand: all six 2025 trial balances I summed (UK01, DE01, BR01, JP01 and the 2024 UK01 CTA) tie out. UK01's 2025 CTA from the translation (−6.43m) also agrees with an independent roll-forward.


**Design notes**
- **Dates** are derived from the trial balance (earliest = opening, latest = closing), not hard-coded.
- **Retained earnings and CTA:** the 2025 retained earnings equal the opening USD balance plus translated net income less dividends. Dividends are translated at the spot rate of the event date. CTA is the balancing amount, shown as a debit (loss) when negative.
- **Mapping tables:** the account-to-line mapping (e.g. PP&E net = 1500 + 1510) is structural configuration, not input data.
- **Checks beyond your minimum:**
  - 2025 CTA against an independent roll-forward.
  - Zero CTA for USD-functional entities.
  - Event files against trial-balance accounts 3150 and 3000.
  - PP&E sub-ledger against the trial balance.
  - Intercompany loan balances against both translated balance sheets.
  - Trial-balance currency against functional currency.
- **Balance check:** because CTA is a plug, "balance sheet balances" is true by construction. The real tests are the 2024 CTA tie-out and the roll-forward.
- **Output precision:** CSVs are written with 6 decimals, with negative zeros removed.
