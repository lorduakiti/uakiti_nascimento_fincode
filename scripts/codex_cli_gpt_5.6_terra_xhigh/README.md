# FY2025 Close and Consolidation Model

This project implements, in Python, a year-end close and consolidation model for the Meridian Table Foods group. The model uses USD as the presentation currency and produces standalone statements, consolidated statements, cash flows, and property, plant and equipment roll-forwards.

## What Was Built

### Step 1 — Entity Translation (`turn1.py`)

- Translation of each functional entity's trial balances into USD under ASC 830-30;
- Standalone balance sheets as of 31/12/2024 and 31/12/2025;
- 2025 standalone income statements;
- Calculation of retained earnings, dividends, historical share capital, and CTA;
- Validation checks for trial balances, balance sheets, and opening CTA.

Output files are written to `output/turn1/`.

### Step 2 — Consolidation (`turn2.py`)

- Full consolidation of the six entities under ASC 810;
- Elimination of intragroup loan, interest, sales of goods, dividends, and investments;
- Consolidated statements of income and financial position;
- Consolidated equity roll-forward;
- Elimination entries and additional validation checks.

Output files are written to `output/turn2/`.

### Step 3 — Three-Statement Model (`turn3.py`)

- Consolidated statement of cash flows under the indirect method, per ASC 230 and ASC 830-230;
- Separate line for the effect of exchange rate changes on cash and cash equivalents;
- Property, plant and equipment roll-forward in USD by entity and for the group, with gross cost, accumulated depreciation, additions, depreciation, and foreign exchange translation difference;
- Validation checks for cash, balance sheet, and net book value of property, plant and equipment.

Output files are written to `output/turn3/`.

## How to Run

Run the desired step from the project root, which contains the `data/` folder:

```powershell
python turn1.py
python turn2.py
python turn3.py
```

Each program is standalone, reads exclusively the original CSVs from `data/`, and prints the tables and checks to the terminal.

## LLM Model and Effort Setting

- **LLM Model:** Codex, based on GPT-5.6 Terra.
- **Effort setting:** xHigh (Extra).
