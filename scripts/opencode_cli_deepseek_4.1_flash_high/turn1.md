# Turn 1: Translation of Entity Trial Balances into USD

## Answer summary

All six entities were translated from their functional currencies into USD for
2024-12-31 and 2025-12-31. Every translated balance sheet balances, every trial
balance sums to zero, and all 47 validation checks pass.

Entity net income for FY2025 (USD): US01 183,640,000.00; UK01
34,125,000.00; DE01 22,946,000.00; FR01 20,625,000.00; BR01
9,525,120.00; JP01 12,240,900.00.

## Method (ASC 830-30)

- Balance-sheet assets and liabilities: closing rate at each date.
- Income-statement accounts: 2025 average rate.
- Share capital: historical USD amount plus any 2025 contribution at the
  contribution-date spot rate.
- Dividends: dividend-date spot rate.
- Retained earnings: opening USD balance plus translated net income less
  translated dividends.
- Cumulative translation adjustment (CTA): the plug that makes translated net
  assets equal share capital plus retained earnings plus CTA.

### Translation rates (USD per one unit of currency)

| Currency | Closing 2024-12-31 | Average 2025 | Closing 2025-12-31 |
|---|---:|---:|---:|
| USD | 1.000000 | 1.000000 | 1.000000 |
| GBP | 1.250000 | 1.300000 | 1.340000 |
| EUR | 1.040000 | 1.100000 | 1.160000 |
| BRL | 0.160000 | 0.163840 | 0.156250 |
| JPY | 0.006400 | 0.006700 | 0.006500 |

The only 2025 capital contribution was BRL 60,000,000 to BR01 on 2025-06-30 at
the 0.17 spot rate, or USD 10,200,000. It raises BR01 share capital from USD
100,000,000 to USD 110,200,000 and US01 investment in subsidiaries from USD
496,000,000 to USD 506,200,000.

## Translated balance sheet at 2024-12-31 (USD)

| Line item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---:|---:|---:|---:|---:|---:|
| Cash and cash equivalents | 180,000,000.00 | 50,000,000.00 | 31,200,000.00 | 18,720,000.00 | 14,400,000.00 | 38,400,000.00 |
| Trade receivables | 150,000,000.00 | 43,750,000.00 | 46,800,000.00 | 31,200,000.00 | 25,600,000.00 | 35,200,000.00 |
| Inventories | 120,000,000.00 | 35,000,000.00 | 52,000,000.00 | 26,000,000.00 | 22,400,000.00 | 25,600,000.00 |
| Property plant and equipment - net | 550,000,000.00 | 150,000,000.00 | 176,800,000.00 | 93,600,000.00 | 83,200,000.00 | 89,600,000.00 |
| Investment in subsidiaries | 496,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Total assets | 1,546,000,000.00 | 278,750,000.00 | 306,800,000.00 | 169,520,000.00 | 145,600,000.00 | 188,800,000.00 |
| Trade payables | 110,000,000.00 | 37,500,000.00 | 41,600,000.00 | 22,880,000.00 | 19,200,000.00 | 28,800,000.00 |
| Income taxes payable | 20,000,000.00 | 6,250,000.00 | 4,160,000.00 | 3,120,000.00 | 2,400,000.00 | 3,840,000.00 |
| Long-term debt | 600,000,000.00 | 0.00 | 83,200,000.00 | 0.00 | 0.00 | 38,400,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| Total liabilities | 730,000,000.00 | 43,750,000.00 | 128,960,000.00 | 26,000,000.00 | 71,600,000.00 | 71,040,000.00 |
| Share capital | 400,000,000.00 | 120,000,000.00 | 120,000,000.00 | 66,000,000.00 | 100,000,000.00 | 90,000,000.00 |
| Retained earnings | 416,000,000.00 | 140,000,000.00 | 80,000,000.00 | 92,000,000.00 | 15,000,000.00 | 70,000,000.00 |
| Cumulative translation adjustment | 0.00 | -25,000,000.00 | -22,160,000.00 | -14,480,000.00 | -41,000,000.00 | -42,240,000.00 |
| Total equity | 816,000,000.00 | 235,000,000.00 | 177,840,000.00 | 143,520,000.00 | 74,000,000.00 | 117,760,000.00 |
| Total liabilities and equity | 1,546,000,000.00 | 278,750,000.00 | 306,800,000.00 | 169,520,000.00 | 145,600,000.00 | 188,800,000.00 |

## Translated balance sheet at 2025-12-31 after closing (USD)

| Line item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---:|---:|---:|---:|---:|---:|
| Cash and cash equivalents | 201,440,000.00 | 50,250,000.00 | 31,737,600.00 | 36,540,000.00 | 25,255,737.30 | 40,475,500.00 |
| Trade receivables | 162,000,000.00 | 50,920,000.00 | 56,840,000.00 | 37,120,000.00 | 28,125,000.00 | 37,700,000.00 |
| Inventories | 128,000,000.00 | 40,200,000.00 | 63,800,000.00 | 27,840,000.00 | 24,218,750.00 | 27,300,000.00 |
| Property plant and equipment - net | 560,000,000.00 | 167,500,000.00 | 206,480,000.00 | 107,880,000.00 | 85,937,500.00 | 95,550,000.00 |
| Investment in subsidiaries | 506,200,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Total assets | 1,607,640,000.00 | 308,870,000.00 | 358,857,600.00 | 209,380,000.00 | 163,536,987.30 | 201,025,500.00 |
| Trade payables | 116,000,000.00 | 41,540,000.00 | 49,880,000.00 | 23,780,000.00 | 20,312,500.00 | 30,225,000.00 |
| Income taxes payable | 22,000,000.00 | 7,035,000.00 | 5,220,000.00 | 3,770,000.00 | 2,500,000.00 | 4,225,000.00 |
| Long-term debt | 550,000,000.00 | 0.00 | 81,200,000.00 | 0.00 | 0.00 | 45,500,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| Total liabilities | 688,000,000.00 | 48,575,000.00 | 136,300,000.00 | 27,550,000.00 | 72,812,500.00 | 79,950,000.00 |
| Share capital | 400,000,000.00 | 120,000,000.00 | 120,000,000.00 | 66,000,000.00 | 110,200,000.00 | 90,000,000.00 |
| Retained earnings | 519,640,000.00 | 146,725,000.00 | 102,946,000.00 | 112,625,000.00 | 24,525,120.00 | 71,360,900.00 |
| Cumulative translation adjustment | 0.00 | -6,430,000.00 | -388,400.00 | 3,205,000.00 | -44,000,632.70 | -40,285,400.00 |
| Total equity | 919,640,000.00 | 260,295,000.00 | 222,557,600.00 | 181,830,000.00 | 90,724,487.30 | 121,075,500.00 |
| Total liabilities and equity | 1,607,640,000.00 | 308,870,000.00 | 358,857,600.00 | 209,380,000.00 | 163,536,987.30 | 201,025,500.00 |

## Translated income statement for FY2025 (USD)

| Line item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---:|---:|---:|---:|---:|---:|
| Revenue - third parties | 1,200,000,000.00 | 416,000,000.00 | 462,000,000.00 | 286,000,000.00 | 262,144,000.00 | 268,000,000.00 |
| Revenue - intercompany | 110,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Cost of goods sold | -780,000,000.00 | -260,000,000.00 | -319,000,000.00 | -192,500,000.00 | -183,500,800.00 | -180,900,000.00 |
| Selling general and administrative expenses | -260,000,000.00 | -91,000,000.00 | -82,500,000.00 | -52,800,000.00 | -49,152,000.00 | -56,950,000.00 |
| Depreciation expense | -60,000,000.00 | -19,500,000.00 | -24,200,000.00 | -13,200,000.00 | -9,830,400.00 | -12,060,000.00 |
| Interest income - intercompany | 4,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Interest expense - external | -30,000,000.00 | 0.00 | -3,520,000.00 | 0.00 | 0.00 | -603,000.00 |
| Interest expense - intercompany | 0.00 | 0.00 | 0.00 | 0.00 | -4,000,000.00 | 0.00 |
| Foreign exchange transaction gain (loss) | 0.00 | 0.00 | 0.00 | 0.00 | -1,228,800.00 | 0.00 |
| Dividend income - intercompany | 38,280,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Income tax expense | -38,640,000.00 | -11,375,000.00 | -9,834,000.00 | -6,875,000.00 | -4,906,880.00 | -5,246,100.00 |
| Net income | 183,640,000.00 | 34,125,000.00 | 22,946,000.00 | 20,625,000.00 | 9,525,120.00 | 12,240,900.00 |

## Validation

`checks.csv` contains **47 checks, all PASS**. They cover:

- every entity trial balance sums to zero at both dates;
- every translated balance sheet balances;
- the 2024 CTA agrees to the opening translated equity input;
- the PPE rollforward closing agrees to the trial balance;
- dividends agree between the trial balance and the equity events;
- intercompany loan receivable equals payable in USD;
- intercompany sales, interest and dividend income agree to the transaction
  and event data.

## Output files

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `checks.csv`

All amounts are in USD as plain numbers with six decimals in the CSV files.
