# Step 1: Translation of entities to USD (ASC 830-30)

## Scope

Six entities are translated into USD using the current-rate method under ASC 830-30:

- US01, UK01, DE01, FR01, BR01, JP01

Outputs:

- Balance sheets at 2024-12-31 and 2025-12-31
- 2025 income statement at the 2025 average rate

## Method

- **Assets and liabilities** are translated at the closing rate for each balance-sheet date.
- **Income and expenses** are translated at the 2025 average rate.
- **Share capital** is carried at historical rates, with contributions at the spot rate on the contribution date.
- **Dividends** are translated at the spot rate on the declaration date.
- **Cumulative translation adjustment (CTA)** is the balancing item. It is rolled forward from 2024:

```
cta_close = cta_open + na_open_lc*(rate_close - rate_open) + ni_lc*rate_close - ni_usd
            - div_lc_tb*rate_close + div_usd + contrib_lc_tb*rate_close - contrib_usd
```

The roll-forward is computed independently of the balance-sheet check, so the balance check is a real test.

## Validation

- Every entity's trial balance sums to zero at both dates.
- Each translated balance sheet balances at both dates.
- The 2024 CTA for each entity matches the opening translated equity file.
- Retained earnings in the TB are unchanged from the opening balance.
- Share-capital movements equal contributions; TB dividends equal dividend events.
- Local-currency net assets roll forward (opening + net income + contributions − dividends = closing).
- Intercompany loan balances agree with the intercompany balances file. For example, 320m BRL at 0.15625 gives 50m USD.
- Intercompany interest agrees with the transactions file. For example, 24,414,062.5 BRL at 0.16384 gives 4m USD.
- Dividends total 38.28m USD (27.4m + 10.88m).
- PP&E roll-forward agrees with the trial balance.

**Result (tested on a scratch copy of the data): 95 of 95 checks passed.**

## Outputs

Written to `output/turn1/`:

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `checks.csv` (4 decimal places; tolerance 0.01 USD)

## Notes

- Negative zero is removed from printed and saved values.
- The program reads only the `data/` folder and has no hard-coded inputs.
