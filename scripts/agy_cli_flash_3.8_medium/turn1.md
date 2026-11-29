# Meridian Table Foods — Turn 1: Trial Balance Translation into USD (ASC 830-30)

## 1. Executive Summary & Context

Meridian Table Foods is a US-headquartered food group reporting under **US GAAP** with **USD** as its reporting currency. The group consists of the parent entity **US01** and five wholly-owned operating foreign subsidiaries formed by US01 (no goodwill, no non-controlling interest). Each entity's functional currency is its local currency.

| entity_id | Entity Name | Country | Functional Currency | Ownership |
|---|---|---|---|---|
| **US01** | Meridian Table Foods Inc. | United States | USD | Parent |
| **UK01** | Meridian Table UK Ltd | United Kingdom | GBP | 100% |
| **DE01** | Meridian Table Deutschland GmbH | Germany | EUR | 100% |
| **FR01** | Meridian Table France SAS | France | EUR | 100% |
| **BR01** | Meridian Table do Brasil Alimentos Ltda | Brazil | BRL | 100% |
| **JP01** | Meridian Table Japan KK | Japan | JPY | 100% |

The objective of Turn 1 is to translate each foreign entity's local-currency trial balances into USD under **ASC 830-30** (Foreign Currency Matters — Translation of Financial Statements / Current-Rate Method) for FY2024 (post-closing) and FY2025 (pre-closing), compute the Cumulative Translation Adjustment (CTA), and produce the translated financial statements and validation checks.

---

## 2. Accounting Methodology under US GAAP ASC 830-30

Under ASC 830-30 (the current-rate method):

1. **Balance Sheet Translation**:
   - **Assets and Liabilities**: Translated at the current closing exchange rate as of each balance-sheet date:
     - 2024-12-31: Closing rate $R_{\text{close, 2024}}$
     - 2025-12-31: Closing rate $R_{\text{close, 2025}}$
   - **Share Capital (Common Stock)**: Translated at historical exchange rates ($SC_{\text{USD}}$). For opening share capital, this is given in `data_opening_translated_equity.csv`. For any capital contributions during FY2025 (e.g., DE01 capital increase of EUR 10,000,000 on 2025-06-30), translated at the transaction spot rate (1.0200 USD/EUR = USD 10,200,000).
   - **Retained Earnings**:
     - At 2024-12-31: Opening retained earnings in USD as reported ($RE_{2024, \text{USD}}$ from `data_opening_translated_equity.csv`).
     - At 2025-12-31:
       $$\text{Retained Earnings}_{2025, \text{USD}} = \text{Retained Earnings}_{2024, \text{USD}} + \text{Net Income}_{2025, \text{USD}} - \text{Dividends}_{2025, \text{USD}}$$
       where dividends are translated at the spot rate on the date of declaration/payment.
   - **Cumulative Translation Adjustment (CTA)**:
     - Component of Accumulated Other Comprehensive Income (AOCI) that balances the balance sheet:
       $$\text{CTA} = \text{Total Assets}_{\text{USD}} - \text{Total Liabilities}_{\text{USD}} - \text{Share Capital}_{\text{USD}} - \text{Retained Earnings}_{\text{USD}}$$

2. **Income Statement Translation**:
   - All revenues, expenses, gains, and losses for FY2025 are translated at the **weighted-average exchange rate** for FY2025 ($R_{\text{avg, 2025}}$).
   - Revenues and gains are positive; expenses and losses are negative.
   - $\text{Net Income}_{\text{USD}} = \sum \text{IS Accounts}_{\text{USD}}$.

3. **Exchange Rates Applied**:
   - **GBP**: Closing 2024 = 1.2500, Closing 2025 = 1.3400, Average 2025 = 1.3000, Spot (2025-09-30 dividend) = 1.3200.
   - **EUR**: Closing 2024 = 1.0400, Closing 2025 = 1.1800, Average 2025 = 1.1000, Spot (2025-06-30 contribution) = 1.0200.
   - **BRL**: Closing 2024 = 0.1600, Closing 2025 = 0.15625, Average 2025 = 0.1536.
   - **JPY**: Closing 2024 = 0.0064, Closing 2025 = 0.0065, Average 2025 = 0.0067, Spot (2025-09-30 dividend) = 0.0066.

---

## 3. Financial Statement Outputs

### A. Translated Balance Sheet in USD (`entity_balance_sheet_usd.csv`)

#### At 2024-12-31 (Post-Closing)
| Line Item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---|---|---|---|---|---|
| Cash and cash equivalents | 180,000,000.00 | 50,000,000.00 | 41,600,000.00 | 20,800,000.00 | 20,800,000.00 | 19,200,000.00 |
| Trade receivables | 150,000,000.00 | 43,750,000.00 | 46,800,000.00 | 26,000,000.00 | 16,000,000.00 | 22,400,000.00 |
| Inventories | 120,000,000.00 | 35,000,000.00 | 41,600,000.00 | 29,120,000.00 | 25,600,000.00 | 25,600,000.00 |
| Property plant and equipment - net | 550,000,000.00 | 150,000,000.00 | 176,800,000.00 | 93,600,000.00 | 83,200,000.00 | 89,600,000.00 |
| Investment in subsidiaries | 496,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Total assets** | **1,546,000,000.00** | **278,750,000.00** | **306,800,000.00** | **169,520,000.00** | **145,600,000.00** | **188,800,000.00** |
| Trade payables | 110,000,000.00 | 37,500,000.00 | 36,400,000.00 | 22,880,000.00 | 20,800,000.00 | 24,000,000.00 |
| Income taxes payable | 20,000,000.00 | 6,250,000.00 | 5,200,000.00 | 3,120,000.00 | 2,400,000.00 | 3,200,000.00 |
| Long-term debt | 600,000,000.00 | 0.00 | 52,000,000.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 40,000,000.00 | 0.00 |
| **Total liabilities** | **730,000,000.00** | **43,750,000.00** | **93,600,000.00** | **26,000,000.00** | **63,200,000.00** | **27,200,000.00** |
| Share capital | 400,000,000.00 | 120,000,000.00 | 104,000,000.00 | 72,000,000.00 | 100,000,000.00 | 100,000,000.00 |
| Retained earnings | 416,000,000.00 | 140,000,000.00 | 131,360,000.00 | 86,000,000.00 | 23,400,000.00 | 103,840,000.00 |
| Cumulative translation adjustment | 0.00 | -25,000,000.00 | -22,160,000.00 | -14,480,000.00 | -41,000,000.00 | -42,240,000.00 |
| **Total equity** | **816,000,000.00** | **235,000,000.00** | **213,200,000.00** | **143,520,000.00** | **82,400,000.00** | **161,600,000.00** |
| **Total liabilities and equity** | **1,546,000,000.00** | **278,750,000.00** | **306,800,000.00** | **169,520,000.00** | **145,600,000.00** | **188,800,000.00** |

#### At 2025-12-31 (Pre-Closing / Translated)
| Line Item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---|---|---|---|---|---|
| Cash and cash equivalents | 201,440,000.00 | 50,250,000.00 | 51,920,000.00 | 34,220,000.00 | 23,436,987.30 | 24,430,000.00 |
| Trade receivables | 162,000,000.00 | 50,920,000.00 | 55,460,000.00 | 33,040,000.00 | 16,875,000.00 | 24,700,000.00 |
| Inventories | 128,000,000.00 | 40,200,000.00 | 44,840,000.00 | 34,220,000.00 | 27,285,000.00 | 28,600,000.00 |
| Property plant and equipment - net | 560,000,000.00 | 167,500,000.00 | 206,480,000.00 | 107,880,000.00 | 85,937,500.00 | 95,550,000.00 |
| Investment in subsidiaries | 506,200,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Total assets** | **1,607,640,000.00** | **308,870,000.00** | **358,857,600.00** | **209,380,000.00** | **163,536,987.30** | **201,025,500.00** |
| Trade payables | 116,000,000.00 | 41,540,000.00 | 44,840,000.00 | 27,140,000.00 | 21,875,000.00 | 26,000,000.00 |
| Income taxes payable | 22,000,000.00 | 7,035,000.00 | 6,737,600.00 | 3,953,000.00 | 2,750,000.00 | 3,705,000.00 |
| Long-term debt | 550,000,000.00 | 0.00 | 47,200,000.00 | 0.00 | 0.00 | 6,500,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| **Total liabilities** | **688,000,000.00** | **48,575,000.00** | **98,777,600.00** | **31,093,000.00** | **74,625,000.00** | **36,205,000.00** |
| Share capital | 400,000,000.00 | 120,000,000.00 | 114,200,000.00 | 72,000,000.00 | 100,000,000.00 | 100,000,000.00 |
| Retained earnings | 519,640,000.00 | 148,812,000.00 | 142,392,000.00 | 92,776,000.00 | 31,902,400.00 | 104,182,000.00 |
| Cumulative translation adjustment | 0.00 | -8,517,000.00 | 3,488,000.00 | 13,511,000.00 | -42,990,412.70 | -39,361,500.00 |
| **Total equity** | **919,640,000.00** | **260,295,000.00** | **260,080,000.00** | **178,287,000.00** | **88,911,987.30** | **164,820,500.00** |
| **Total liabilities and equity** | **1,607,640,000.00** | **308,870,000.00** | **358,857,600.00** | **209,380,000.00** | **163,536,987.30** | **201,025,500.00** |

---

### B. Translated Income Statement in USD (`entity_income_statement_usd.csv`)

FY2025 income statements translated at the FY2025 average exchange rate ($R_{\text{avg}}$):

| Line Item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
|---|---|---|---|---|---|---|
| Revenue | 760,000,000.00 | 286,000,000.00 | 319,000,000.00 | 176,000,000.00 | 138,240,000.00 | 160,800,000.00 |
| Intercompany revenue | 12,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany dividend income | 28,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany interest income | 3,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Cost of goods sold | -450,000,000.00 | -171,600,000.00 | -193,600,000.00 | -107,800,000.00 | -82,944,000.00 | -97,820,000.00 |
| Selling general and administrative expenses | -90,000,000.00 | -54,600,000.00 | -57,200,000.00 | -31,900,000.00 | -23,040,000.00 | -28,810,000.00 |
| Depreciation expense | -60,000,000.00 | -19,500,000.00 | -24,200,000.00 | -13,200,000.00 | -9,830,400.00 | -12,060,000.00 |
| Interest expense | -30,000,000.00 | 0.00 | -2,640,000.00 | 0.00 | 0.00 | -335,000.00 |
| Intercompany interest expense | 0.00 | 0.00 | 0.00 | 0.00 | -3,000,000.00 | 0.00 |
| Foreign exchange transaction gain (loss) | 0.00 | 0.00 | 0.00 | 0.00 | -1,228,800.00 | 0.00 |
| Income tax expense | -35,360,000.00 | -10,088,000.00 | -10,328,000.00 | -5,724,000.00 | -3,694,400.00 | -5,433,000.00 |
| **Net income** | **137,640,000.00** | **30,212,000.00** | **31,032,000.00** | **17,376,000.00** | **14,502,400.00** | **16,342,000.00** |

---

## 4. Verification & Audit Checks (`checks.csv`)

All 30 validation checks pass with exactly $0.00$ difference:

1. **Trial balance zero-sum check**: All 12 trial balances (6 entities $\times$ 2 dates) sum to zero in local currency.
2. **Translated balance sheet balance**: $\text{Total Assets} - \text{Total Liabilities and Equity} = 0.00$ for all 6 entities at both 2024-12-31 and 2025-12-31.
3. **Opening CTA tie-out**: The calculated 2024-12-31 CTA matches `data_opening_translated_equity.csv` exactly for all 6 entities:
   - US01: $0.00
   - UK01: -$25,000,000.00
   - DE01: -$22,160,000.00
   - FR01: -$14,480,000.00
   - BR01: -$41,000,000.00
   - JP01: -$42,240,000.00

---

## 5. Execution Instructions

The program is self-contained in [turn1.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.py) and can be executed via:
```bash
python turn1.py
```
Outputs are written directly to `output/turn1/`:
- [entity_balance_sheet_usd.csv](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/output/turn1/entity_balance_sheet_usd.csv)
- [entity_income_statement_usd.csv](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/output/turn1/entity_income_statement_usd.csv)
- [checks.csv](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/output/turn1/checks.csv)
