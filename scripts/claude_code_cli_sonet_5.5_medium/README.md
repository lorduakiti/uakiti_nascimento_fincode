# 2025 Fiscal Year Close and Consolidation – Meridian Table Foods

Python program for the 2025 fiscal year close and consolidation of a food group reporting under US GAAP in US dollars (USD). The group has its parent in the US (US01) and five wholly owned subsidiaries: United Kingdom (UK01), Germany (DE01), France (FR01), Brazil (BR01), and Japan (JP01).

## LLM Model and Configuration

| Item | Value |
|---|---|
| Model | Claude Sonnet 5.5 (`claude-sonnet-5-5`) |
| Effort setting | `medium`, set with the `/effort` command |
| Tool | Claude Code |
| Output style | *Explanatory*, enabled only after the three code stages, when generating documentation |
| Record date | 29/11/2026 |

## What Was Done

The work was developed in three incremental stages. Each script is standalone and includes everything done in the previous stages.

| Stage | Script | Summary | What Was Delivered | Checks |
|---|---|---|---|---|
| 1 | [`turn1.py`](turn1.py) | [`turn1.md`](turn1.md) | Translation of each entity's trial balances into USD using the current-rate method (ASC 830-30), with the cumulative translation adjustment (CTA) | 54 of 54 passed |
| 2 | [`turn2.py`](turn2.py) | [`turn2.md`](turn2.md) | Consolidation (ASC 810) with intercompany eliminations, consolidated income statement and balance sheet, and equity roll-forward | 81 of 81 passed |
| 3 | [`turn3.py`](turn3.py) | [`turn3.md`](turn3.md) | Statement of cash flows using the indirect method (ASC 230 and ASC 830-230) and PP&E roll-forward in USD | 168 of 168 passed |

The summaries `turn1.md`, `turn2.md`, and `turn3.md` (in English) and this README were also created.

## Key 2025 Results (USD)

| Metric | Value |
|---|---:|
| Consolidated revenue | 2.894.144.000,00 |
| Consolidated net income | 244.822.020,00 |
| Total assets as of 31/12/2025 | 2.293.110.087,30 |
| Shareholders' equity as of 31/12/2025 | 1.289.922.587,30 |
| Net cash from operating activities | 353.499.060,00 |
| Cash and cash equivalents as of 31/12/2025 | 385.698.837,30 |

## How to Run

Requirements: Python 3.13 or higher, `pandas`, and `numpy`.

At the project root, alongside the `data/` folder:

```bash
python turn3.py
```

`turn3.py` runs the complete process. The scripts `turn1.py` and `turn2.py` reproduce the earlier stages.

The three scripts were tested on Python 3.13.5 (pandas 2.3.1, numpy 2.2.6) and on Python 3.15.0 (pandas 3.1.0, numpy 2.5.4), with identical output files.

## Project Structure

```text
.
├── data/                 # input CSV files (read-only)
├── output/
│   ├── turn1/            # 3 CSV files
│   ├── turn2/            # 7 CSV files
│   └── turn3/            # 9 CSV files
├── turn1.py  turn1.md
├── turn2.py  turn2.md
├── turn3.py  turn3.md
└── README.md
```

## Stage 3 Output Files (`output/turn3/`)

| File | Contents |
|---|---|
| `entity_balance_sheet_usd.csv` | Balance sheet of each entity in USD |
| `entity_income_statement_usd.csv` | Income statement of each entity in USD |
| `eliminations.csv` | Elimination entries |
| `consolidated_income_statement.csv` | Consolidated income statement |
| `consolidated_balance_sheet.csv` | Consolidated balance sheet |
| `equity_rollforward.csv` | Equity roll-forward |
| `consolidated_cash_flow.csv` | Consolidated cash flows |
| `ppe_rollforward_usd.csv` | PP&E roll-forward |
| `checks.csv` | Check results |

## Code Standards

- Small functions in functional style, with no classes and no mutable global state.
- Standard library, `pandas`, and `numpy` only.
- Data read only from the original CSVs in `data/`. Balances, rates, and event amounts are not hardcoded in the code.
- Account mapping to financial statement lines and reference dates are defined in the code.

## Points of Attention

- **Checks:** passing shows consistency between the calculations and the input data. It does not replace accounting review or audit.
- **Loans:** the data contains only debt balances, so proceeds and repayments represent each entity's net change.
- **Supplemental information:** interest and income taxes paid appear only in the terminal. The interest paid amount assumes there is no accrued interest. Confirm in your disclosure checklist whether further tax breakdown is needed.
- **Unsupported cases:** `turn3.py` halts execution if there are PP&E disposals, capital contributions from external shareholders, or changes in intercompany loan principal.
