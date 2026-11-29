# Turn 2: Consolidation under ASC 810

## Answer summary

The six translated entities were consolidated into one group. Consolidated net
income for FY2025 is 244,822,020.00, consolidated total assets
are 2,089,470,000.00 at 2024-12-31 and 2,293,110,087.30 at 2025-12-31,
and consolidated total equity is 1,068,120,000.00 and
1,289,922,587.30. All 95 validation checks pass.

## Eliminations applied

Each entry is recorded in `eliminations.csv` with journal-entry signs (debit
positive, credit negative), so every named entry nets to zero. The table shows
the size of each entry.

| Elimination entry | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Intercompany loan (US01 to BR01) | 50,000,000.00 | 50,000,000.00 |
| Intercompany interest (US01 to BR01) | n/a | 4,000,000.00 |
| Intercompany sales of goods (US01 to DE01) | n/a | 66,000,000.00 |
| Intercompany sales of goods (US01 to FR01) | n/a | 44,000,000.00 |
| Intercompany dividend (UK01 to US01) | n/a | 27,400,000.00 |
| Intercompany dividend (JP01 to US01) | n/a | 10,880,000.00 |
| Investment in subsidiaries (UK01) | 120,000,000.00 | 120,000,000.00 |
| Investment in subsidiaries (DE01) | 120,000,000.00 | 120,000,000.00 |
| Investment in subsidiaries (FR01) | 66,000,000.00 | 66,000,000.00 |
| Investment in subsidiaries (BR01) | 100,000,000.00 | 110,200,000.00 |
| Investment in subsidiaries (JP01) | 90,000,000.00 | 90,000,000.00 |

The investment elimination is recorded subsidiary by subsidiary in the CSV; the
amounts above are the total eliminated against the subsidiaries' historical
share capital at each date.

## Consolidated income statement for FY2025 (USD)

| Line item | USD |
|---|---:|
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | -1,805,900,800.00 |
| Selling general and administrative expenses | -592,402,000.00 |
| Depreciation expense | -138,790,400.00 |
| Interest expense | -34,123,000.00 |
| Foreign exchange transaction gain (loss) | -1,228,800.00 |
| Income tax expense | -76,876,980.00 |
| Net income | 244,822,020.00 |

## Consolidated balance sheet (USD)

| Line item | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.30 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |
| Total liabilities and equity | 2,089,470,000.00 | 2,293,110,087.30 |

## Consolidated equity rollforward for FY2025 (USD)

| Component | Opening balance | Net income | Dividends declared | Other comprehensive income | Closing balance |
|---|---:|---:|---:|---:|---:|
| Share capital | 400,000,000.00 | 0.00 | 0.00 | 0.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 244,822,020.00 | -80,000,000.00 | 0.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | 0.00 | 0.00 | 56,980,567.30 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 244,822,020.00 | -80,000,000.00 | 56,980,567.30 | 1,289,922,587.30 |

Consolidated share capital stays at USD 400,000,000 because the subsidiaries'
share capital is eliminated against US01's investment. The 2025 BR01
contribution is intercompany and therefore does not change consolidated share
capital; its translation effect sits in other comprehensive income.

## Validation

`checks.csv` contains **95 checks, all PASS**. They cover:

- every elimination entry nets to zero;
- the consolidated balance sheet balances at both dates;
- each equity rollforward opening and closing balance agrees to the
  consolidated balance sheet;
- consolidated assets, liabilities and share capital agree to the entity sums
  less eliminations;
- eliminated revenue, interest, dividends and investment agree to the parent
  balances;
- consolidated revenue, cost of goods sold and net income agree to the entity
  totals less eliminations.

## Output files

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `checks.csv`
