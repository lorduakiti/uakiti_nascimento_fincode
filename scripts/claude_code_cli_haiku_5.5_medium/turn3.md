# Step 3: Consolidated cash flow and PP&E roll-forward (FY2025)

## Scope

Step 3 adds two statements for 2025 on top of steps 1 and 2:

- A consolidated cash-flow statement using the indirect method (ASC 230), with the exchange-rate effect on cash shown as a separate line (ASC 830-230).
- A PP&E roll-forward in USD for each entity and for the group, with gross cost and accumulated depreciation shown separately and an FX translation line.

## Method and assumptions

- Net income is the starting point of the operating section.
- Depreciation and the FX loss are added back as non-cash items.
- Working-capital changes come from local-currency movements, translated at the 2025 average rate.
- Capital expenditure equals PP&E additions, at the average rate.
- Dividends paid to shareholders are the 80m external dividend only. Intercompany dividends are eliminated and are not cash flows to outside parties.
- The intercompany loan and the parent's investment in subsidiaries are not external cash flows.
- Borrowings and repayments are the movements in long-term debt, at the average rate.
- The FX effect on cash is the residual between closing cash in USD and opening cash plus translated flows.

## Consolidated cash-flow statement, 2025 (USD)

| Section | Line item | Amount |
|---|---|---|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Foreign exchange loss (non-cash) | 1,228,800.00 |
| Operating | Change in trade receivables | −27,786,800.00 |
| Operating | Change in inventories | −18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | −176,995,600.00 |
| Investing | **Net cash used in investing activities** | **−176,995,600.00** |
| Financing | Dividends paid to shareholders | −80,000,000.00 |
| Financing | Proceeds from borrowings | 6,700,000.00 |
| Financing | Repayments of borrowings | −61,000,000.00 |
| Financing | **Net cash from financing activities** | **−134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash at beginning of year | 332,720,000.00 |
| Reconciliation | Cash at end of year | 385,698,837.30 |

Cash at the end of the year agrees with the 2025 consolidated balance sheet.

## PP&E roll-forward, group (USD)

| Component | Opening | Additions | Depreciation | FX translation | Closing |
|---|---|---|---|---|---|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

The roll-forward is also produced for each entity in `ppe_rollforward_usd.csv`.

## Validation

**Result (run in the project root): 187 of 187 checks passed, 0 failed.**

- Cash: operating + investing + financing + FX effect equals the change in consolidated cash; opening cash plus the net change equals the balance-sheet cash.
- Operating cash flow equals entity operating flows less intragroup dividends.
- Depreciation add-back equals consolidated depreciation expense.
- Dividends paid equal consolidated dividends declared to external shareholders.
- Capital expenditure equals PP&E additions.
- For each entity: local-currency flows reconcile to the change in cash, and translated cash equals opening cash plus translated flows plus the FX effect.
- The FX loss equals the change in the BR01 intercompany loan payable.
- PP&E: closing gross cost and accumulated depreciation equal the trial balance; net book value at both dates equals the balance sheet; group values equal the consolidated balance sheet.

Two checks failed in earlier runs and were corrected: a sign error in the group depreciation check, and a misleading FX line label. Neither was a fault in the statements.

## Open point

The exact cash-flow line names required by the step 3 specification could not be re-checked against the specification text. The names above are chosen to fit the required sections. Compare them with the specification before submitting.

## Outputs

Written to `output/turn3/`:

- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv` (updated with the cash and PP&E checks)
- All step 1 and step 2 files.

`turn3.py` contains everything in `turn2.py`.
