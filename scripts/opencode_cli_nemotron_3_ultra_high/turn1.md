# Turn 1: Entity Translation to USD (ASC 830-30)

## Objective
Translate each entity's trial balances into USD using the current-rate method for FY2025 year-end close.

## Entities
| Entity | Country | Functional Currency | Ownership |
|--------|---------|---------------------|-----------|
| US01 | United States | USD | Parent |
| UK01 | United Kingdom | GBP | 100% |
| DE01 | Germany | EUR | 100% |
| FR01 | France | EUR | 100% |
| BR01 | Brazil | BRL | 100% |
| JP01 | Japan | JPY | 100% |

## Translation Method (Current-Rate Method)
- **Assets & Liabilities**: Closing rate at balance sheet date
- **Income Statement**: 2025 average rate
- **Share Capital**: Historical USD from `data_opening_translated_equity.csv`; 2025 contributions at spot rate
- **Dividends**: Spot rate on declaration date
- **Retained Earnings**: Opening RE (historical) + Net Income (USD) - Dividends (USD)
- **CTA**: Plug to make translated equity = translated net assets

## FX Rates Used
| Currency | 2024-12-31 Closing | 2025-12-31 Closing | 2025 Average | Spot (Event Dates) |
|----------|-------------------|-------------------|--------------|-------------------|
| GBP | 1.25 | 1.34 | 1.30 | 1.37 (Jun 30) |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17 (Jun 30) |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068 (Sep 30) |

## Output Files
- `entity_balance_sheet_usd.csv` — 204 rows (6 entities × 2 dates × 17 line items)
- `entity_income_statement_usd.csv` — 72 rows (6 entities × 12 IS lines)
- `checks.csv` — 36 validation checks

## Key Results

### 2025 Net Income (USD)
| Entity | Net Income |
|--------|------------|
| US01 | $183,640,000 |
| UK01 | $34,125,000 |
| DE01 | $22,946,000 |
| FR01 | $20,625,000 |
| BR01 | $9,525,120 |
| JP01 | $12,240,900 |

### 2025-12-31 CTA (Translation Adjustment)
| Entity | CTA |
|--------|-----|
| US01 | -$207,280,000 (debit/loss) |
| UK01 | -$7,020,000 |
| DE01 | -$45,503,600 |
| FR01 | -$44,455,000 |
| BR01 | +$4,550,393 |
| JP01 | +$37,563,600 |

### Validation Checks (All PASS)
1. ✅ All 12 trial balances sum to zero (in local currency)
2. ✅ All 12 translated balance sheets balance (Assets = Liabilities + Equity)
3. ✅ 2024-12-31 CTA matches `data_opening_translated_equity.csv` for all 6 entities
4. ✅ All 6 income statements net to reported Net Income

## Notes
- US01 is the USD parent, so no translation needed (rate = 1.0)
- Equity accounts use historical USD rates from prior year's reported equity
- CTA is computed as the plug: CTA = -Assets - Liabilities - Share Capital - Retained Earnings (using TB sign convention)
- Presentation format: Assets, liabilities, equity shown as positive numbers; CTA keeps sign (debit/loss = negative)