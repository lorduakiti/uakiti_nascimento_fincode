# Accounting Consolidation Project - Meridian Table Foods

## Overview
This project implements a complete Python program for the FY2025 fiscal year close and consolidation of the Meridian Table Foods group, a US food company that reports under US GAAP in USD.

The program was developed in three incremental stages, each generating valid output files and passing rigorous validation tests.

---

## Implemented Stages

### Turn 1 — Entity Translation to USD (ASC 830-30)
**File:** `turn1.py` | **Outputs:** `output/turn1/`

Translates the trial balances of all 6 entities into USD using the **current-rate method**:
- **Assets and liabilities**: closing rate at the balance sheet date
- **Income statement**: 2025 average rate
- **Share capital**: historical USD (from `data_opening_translated_equity.csv`); 2025 contributions at the spot rate
- **Dividends**: spot rate on the declaration date
- **Retained earnings**: opening (historical) + net income (USD) - dividends (USD)
- **CTA (Translation Adjustment)**: "plug" to equate translated equity to translated net assets

**Entities processed:**
| Entity | Country | Functional Currency | Ownership |
|--------|---------|---------------------|-----------|
| US01 | USA | USD | Parent |
| UK01 | United Kingdom | GBP | 100% |
| DE01 | Germany | EUR | 100% |
| FR01 | France | EUR | 100% |
| BR01 | Brazil | BRL | 100% |
| JP01 | Japan | JPY | 100% |

**Validations (all PASS):**
- 12 trial balances sum to zero (in local currency)
- 12 translated balance sheets balance (Assets = Liabilities + Equity)
- 6 CTAs at 2024-12-31 match `data_opening_translated_equity.csv`
- 6 individual income statements tie to reported net income

---

### Turn 2 — Group Consolidation (ASC 810)
**File:** `turn2.py` | **Outputs:** `output/turn2/`

Consolidates the 6 translated entities, eliminating exactly the intercompany items:

1. **Intercompany loan**: US01 (asset) vs BR01 (liability) — $50M at both dates
2. **Intercompany interest**: US01 income vs BR01 expense — $4M in 2025
3. **Intercompany sales**: US01 revenue vs DE01/FR01 COGS — $110M (all inventory resold, no unrealized profit)
4. **Intercompany dividends**: US01 income vs UK01/JP01 dividends declared — $38,28M
5. **Investment in subsidiaries**: US01 asset vs subsidiaries' share capital (historical USD) — $496M (2024) / $506,2M (2025)

**Key 2025 consolidated results:**
- **Net revenue (third parties):** $2,894,144,000
- **Consolidated net income:** $24,822,020
- **2025 total assets:** $2,293,110,087
- **2025 total equity:** $1,289,922,587
- **AOCI (consolidated CTA):** -$324,001,962

**Validations (all PASS):**
- 7 eliminations net to zero (both sides)
- 2 consolidated balance sheets balance
- 4 equity rollforward components tie to the consolidated balance sheet
- All Turn 1 validations maintained

---

### Turn 3 — Three-Statement Model
**File:** `turn3.py` | **Outputs:** `output/turn3/`

Completes the model with:

#### Consolidated Statement of Cash Flows (Indirect Method, ASC 230 & ASC 830-230)
| Section | Amount (USD) |
|---------|--------------|
| **Operating** | |
| Net income | 24,822,020 |
| Depreciation | 138,790,400 |
| Foreign exchange loss | 1,228,800 |
| Change in trade receivables | (40,155,000) |
| Change in inventories | (30,358,750) |
| Change in trade payables | 21,757,500 |
| Change in income taxes payable | 4,980,000 |
| **Net cash from operating activities** | **121,064,970** |
| **Investing** | |
| Capex (PP&E additions) | (176,995,600) |
| **Net cash used in investing activities** | **(176,995,600)** |
| **Financing** | |
| Dividends paid to shareholders | (80,000,000) |
| Repayment of long-term debt | (44,900,000) |
| **Net cash used in financing activities** | **(124,900,000)** |
| **Reconciliation** | |
| Effect of exchange rate changes on cash | **233,809,467** |
| Net change in cash | **52,978,837** |
| Cash at beginning of year | 332,720,000 |
| **Cash at end of year** | **385,698,837** |

#### PP&E Rollforward in USD — By Entity and Group
Components: **Gross cost**, **Accumulated depreciation**, **Net book value**
Lines: Opening balance, Additions, Depreciation, Foreign exchange translation difference, Closing balance

**Group (consolidated):**
| Component | Opening | Additions | Depreciation | FX Diff. | Closing |
|-----------|---------|-----------|--------------|----------|---------|
| Gross cost | 1,793,800,000 | 176,995,600 | — | 66,091,900 | 2,036,887,500 |
| Accum. deprec. | (650,600,000) | — | (138,790,400) | (24,149,600) | (813,540,000) |
| **Net book value** | **1,143,200,000** | **176,995,600** | **(138,790,400)** | **41,942,300** | **1,223,347,500** |

**Validations (all PASS):**
- Cash reconciliation: beginning + change = ending = balance sheet cash
- Cash flow: operating + investing + financing + FX effect = net change
- Cash flow beginning/ending cash = balance sheet cash at both dates
- Rollforward closing net book value = balance sheet "Property plant and equipment - net" (6 entities + GROUP)
- Total: **61 PASS validations**

---

## Generated Output Files

```
output/
├── turn1/
│   ├── entity_balance_sheet_usd.csv
│   ├── entity_income_statement_usd.csv
│   └── checks.csv
├── turn2/
│   ├── entity_balance_sheet_usd.csv
│   ├── entity_income_statement_usd.csv
│   ├── eliminations.csv
│   ├── consolidated_income_statement.csv
│   ├── consolidated_balance_sheet.csv
│   ├── equity_rollforward.csv
│   └── checks.csv
└── turn3/
    ├── entity_balance_sheet_usd.csv
    ├── entity_income_statement_usd.csv
    ├── eliminations.csv
    ├── consolidated_income_statement.csv
    ├── consolidated_balance_sheet.csv
    ├── equity_rollforward.csv
    ├── consolidated_cash_flow.csv
    ├── ppe_rollforward_usd.csv
    └── checks.csv
```

---

## LLM Model Used

| Item | Detail |
|------|--------|
| **Model** | Nemotron 3 Ultra (NVIDIA) |
| **Provider** | OpenRouter |
| **Model ID** | `nvidia/nemotron-3-ultra-550b-a55b:free` |
| **Environment** | OpenCode (coding agent harness) |

---

## Effort Configuration

- **Approach:** Incremental development in 3 turns (stages), each building on the previous one
- **Code style:** Small functions, functional style, no classes, no mutable global state, docstrings on all functions
- **Libraries:** Python standard library, `pandas`, `numpy` only
- **Compatibility:** Python 3.13+
- **Validation:** Automated tests at each stage (checks.csv) covering:
  - Trial balance integrity
  - Balance sheet balancing (entity and consolidated)
  - CTA compliance with opening data
  - Income statements closing to net income
  - Intercompany eliminations netting to zero
  - Equity rollforward tying to the balance sheet
  - Complete cash flow reconciliation
  - PP&E rollforward tying to the balance sheet
- **Execution:** `python turn1.py` → `python turn2.py` → `python turn3.py` (each file standalone)

---

## How to Run

```bash
# Stage 1: Entity translation
python turn1.py

# Stage 2: Consolidation (includes everything from turn1)
python turn2.py

# Stage 3: Complete 3-statement model (includes everything from turn1 and turn2)
python turn3.py
```

The results are printed to the terminal (formatted tables) and saved in `output/turnN/`.

---

## Technical Notes

1. **CTA in consolidation** is computed as a *plug* (not summed from entities), ensuring the consolidated balance sheet always balances
2. **FX effect in cash flows** ($233,8M) reflects the depreciation of USD against GBP, EUR, JPY, and BRL in 2025
3. **BR01 share capital** increased $10,2M in 2025 (contribution of BRL 60M at spot rate 0,17 = $10,2M)
4. **External dividends** only US01's $80M; intercompany dividends (UK01→US01 and JP01→US01) eliminated
5. **No goodwill / no NCI** — US01 formed all subsidiaries, 100% owned
6. **2025 average rate** used for all income statement accounts and PPE movements (additions, depreciation), assuming uniform occurrence throughout the year
