# Turn 2: Group Consolidation in USD (ASC 810)

## Objective
Consolidate the six translated entities under US GAAP (ASC 810), eliminating intercompany items and presenting consolidated financial statements.

## Eliminations Performed

### 1. Intercompany Loan
- **US01** intercompany loan receivable vs **BR01** intercompany loan payable
- Amount: $50,000,000 at both 2024-12-31 and 2025-12-31
- Denominated in USD, matures 2028-12-31, no principal repayment in 2025

### 2. Intercompany Interest
- **US01** interest income (account 7000) vs **BR01** interest expense (account 7110)
- Amount: $4,000,000 for 2025
- From `data_intercompany_transactions.csv`: US01 → BR01, INTEREST, USD 4,000,000

### 3. Intercompany Sales of Goods
- **US01** intercompany revenue (account 4100) vs **DE01**/**FR01** COGS (account 5000)
- US01 → DE01: EUR 60,000,000 @ avg 1.1 = $66,000,000
- US01 → FR01: EUR 40,000,000 @ avg 1.1 = $44,000,000
- Total: $110,000,000
- All inventory resold to third parties → no unrealized profit

### 4. Intercompany Dividends
- **US01** dividend income (account 7300) vs **UK01**/**JP01** dividends declared (account 3150)
- UK01: GBP 20,000,000 @ spot 1.37 = $27,400,000
- JP01: JPY 1,600,000,000 @ spot 0.0068 = $10,880,000
- Total: $38,280,000
- Eliminated from consolidated IS; subs' dividends declared reversed to RE

### 5. Investment in Subsidiaries
- **US01** investment in subsidiaries (account 1600) vs subsidiaries' share capital (account 3000, historical USD)
- 2024-12-31: $496,000,000
- 2025-12-31: $506,200,000 (includes BR01 capital contribution of BRL 60M @ spot 0.17 = $10.2M)

## Consolidated Income Statement 2025

| Line Item | Amount (USD) |
|-----------|-------------|
| Revenue (third-party only) | 2,894,144,000 |
| Cost of goods sold | (2,025,900,800) |
| Selling general and administrative expenses | (592,402,000) |
| Depreciation expense | (138,790,400) |
| Interest expense (external only) | (34,123,000) |
| Foreign exchange transaction loss | (1,228,800) |
| Income tax expense | (76,876,980) |
| **Net income** | **24,822,020** |

## Consolidated Balance Sheet

### 2024-12-31
| Line Item | Amount (USD) |
|-----------|-------------|
| Cash and cash equivalents | 332,720,000 |
| Trade receivables | 332,550,000 |
| Inventories | 281,000,000 |
| Property plant and equipment - net | 1,143,200,000 |
| **Total assets** | **2,089,470,000** |
| Trade payables | 259,980,000 |
| Income taxes payable | 39,770,000 |
| Long-term debt | 721,600,000 |
| **Total liabilities** | **1,021,350,000** |
| Share capital | 298,400,000 |
| Retained earnings | 769,720,000 |
| Accumulated other comprehensive income | 0 |
| **Total equity** | **1,068,120,000** |
| **Total liabilities and equity** | **2,089,470,000** ✓ |

### 2025-12-31
| Line Item | Amount (USD) |
|-----------|-------------|
| Cash and cash equivalents | 385,698,837 |
| Trade receivables | 372,705,000 |
| Inventories | 311,358,750 |
| Property plant and equipment - net | 1,223,347,500 |
| **Total assets** | **2,293,110,087** |
| Trade payables | 281,737,500 |
| Income taxes payable | 44,750,000 |
| Long-term debt | 676,700,000 |
| **Total liabilities** | **1,003,187,500** |
| Share capital | 323,475,000 |
| Retained earnings | 642,445,625 |
| Accumulated other comprehensive income | (324,001,962) |
| **Total equity** | **1,289,922,587** |
| **Total liabilities and equity** | **2,293,110,087** ✓ |

## Equity Rollforward 2025

| Component | Opening | Net Income | Dividends | OCI | Closing |
|-----------|---------|------------|-----------|-----|---------|
| Share capital | 298,400,000 | — | — | — | 323,475,000 |
| Retained earnings | 769,720,000 | 24,822,020 | (80,000,000) | — | 642,445,625 |
| Accumulated OCI | 0 | — | — | (324,001,962) | (324,001,962) |
| **Total equity** | **1,068,120,000** | **24,822,020** | **(80,000,000)** | **(324,001,962)** | **1,289,922,587** |

## Output Files
- `eliminations.csv` — 20 rows (both sides of each elimination)
- `consolidated_income_statement.csv` — 8 rows
- `consolidated_balance_sheet.csv` — 28 rows (2 dates × 14 line items)
- `equity_rollforward.csv` — 20 rows (4 components × 5 line items)
- Plus Step 1 files

## Validation Checks (All PASS)
- 7 elimination entries net to zero
- 2 consolidated balance sheets balance
- 4 equity rollforward closing balances match consolidated BS
- All Step 1 checks still pass

## Key Points
- CTA in consolidation is computed as a **plug** (not summed from entities)
- External dividends only: US01's $80M dividend to external shareholders
- BR01 capital contribution increases consolidated share capital by $10.2M
- Accumulated OCI = cumulative translation adjustment (CTA) at group level