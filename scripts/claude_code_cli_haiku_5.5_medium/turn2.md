# Step 2: Consolidation under ASC 810 (100% owned)

## Scope

The six translated entities are consolidated as a 100% owned group:

- No goodwill and no non-controlling interest.
- Subsidiaries' retained earnings and CTA stay in consolidated equity.
- Only subsidiaries' share capital is eliminated against the parent's investment.

## Eliminations

Five items are eliminated:

1. **Intercompany loan**: US01 loan receivable against BR01 loan payable.
2. **Intercompany interest**: interest income against interest expense.
3. **Intercompany sales of goods**: intercompany revenue against the buyer's cost of goods sold, translated at the buyer's average rate. No unrealised profit adjustment is needed because all goods are sold through.
4. **Intercompany dividends**: dividend income (account 7300) against dividends declared by the paying subsidiaries.
5. **Investment in subsidiaries**: the parent's investment against subsidiaries' historical share capital, at both balance-sheet dates.

Each elimination nets to zero, and eliminated lines are zero after elimination.

## Key results (USD)

| Item | Amount |
|---|---|
| Consolidated net income 2025 | 244,822,020.00 |
| Retained earnings 2025 | 977,822,020.00 |
| AOCI (CTA) 2025 | −87,899,432.70 |
| Total equity 2025 | 1,289,922,587.30 |
| Total assets 2025 | 2,293,110,087.30 |
| Cash 2024 | 332,720,000.00 |
| Cash 2025 | 385,698,837.30 |
| PP&E net 2024 | 1,143,200,000.00 |
| PP&E net 2025 | 1,223,347,500.00 |

## Validation

**Result (tested on a scratch copy of the data): 124 of 124 checks passed.** The first run passed with no errors.

Checks cover: elimination entries netting to zero, consolidated balance sheets balancing, eliminated lines being zero after elimination, consolidated net income equal to entity net income less intragroup dividends, and the equity roll-forward closing to the consolidated balance sheet.

## Outputs

Written to `output/turn2/`:

- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv` and `checks.csv` from step 1, updated with the step 2 checks.

`turn2.py` contains everything in `turn1.py`; it does not import it.
