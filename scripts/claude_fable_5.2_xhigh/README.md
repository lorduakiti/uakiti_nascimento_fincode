# Meridian Table Foods: FY2025 Close and Consolidation

Python program for the 2025 close of the Meridian Table Foods group, which reports in USD under US GAAP. It was built in three steps. Each step produced a standalone script, and the final one contains the complete program:

1. **Translation into USD** of the financial statements of the six entities (ASC 830-30, current-rate method).
2. **Consolidation** of the group, with intercompany eliminations (ASC 810).
3. **Consolidated statement of cash flows** under the indirect method (ASC 230 and ASC 830-230) and **property, plant and equipment roll-forward** in USD.

## AI Model Used

| Item | Value |
|---|---|
| Model | Claude Fable 5.2 (Anthropic), ID `claude-fable-5-2` |
| Effort setting | Extra |
| Scope | Development and validation of `turn1.py`, `turn2.py`, and `turn3.py` |

## The Group

| Entity | Country | Functional currency | Ownership |
|---|---|---|---|
| US01 | United States | USD | parent |
| UK01 | United Kingdom | GBP | 100% owned by US01 |
| DE01 | Germany | EUR | 100% owned by US01 |
| FR01 | France | EUR | 100% owned by US01 |
| BR01 | Brazil | BRL | 100% owned by US01 |
| JP01 | Japan | JPY | 100% owned by US01 |

US01 formed all subsidiaries, so there is no goodwill and no non-controlling interest.

## Project Structure

```
.
├── data/          9 input CSV files (original, read-only)
├── turn1.py       Step 1: translation
├── turn2.py       Steps 1 and 2: translation and consolidation
├── turn3.py       Steps 1 to 3: full program
└── output/
    ├── turn1/     3 files
    ├── turn2/     7 files
    └── turn3/     9 files
```

Input files in `data/`: `data_entities.csv`, `data_chart_of_accounts.csv`, `data_trial_balances.csv`, `data_fx_rates.csv`, `data_opening_translated_equity.csv`, `data_equity_events.csv`, `data_intercompany_balances.csv`, `data_intercompany_transactions.csv`, and `data_ppe_rollforward_lc.csv`.

## How to Run

Requirements: Python 3.13 or higher, pandas, and numpy.

```bash
pip install pandas numpy
python turn3.py
```

The script reads only the original CSVs in `data/` and prints all statements to the terminal as titled tables, followed by the validation checks table (PASS/FAIL). Results are written to `output/turn3/`, and the folder is created if it does not exist. No balance, rate, or event amount is hardcoded in the code.

## What Each Step Does

### Step 1: Translation into USD (`turn1.py`)

| Item | Translation rate |
|---|---|
| Assets and liabilities | closing rate as of the balance-sheet date |
| Income-statement accounts | 2025 average rate |
| Share capital | prior-year historical USD + 2025 contributions at the spot rate on the contribution date |
| Dividends | spot rate on the declaration date |
| Retained earnings | opening balance in USD + net income − dividends |
| Cumulative translation adjustment (CTA) | amount that makes translated equity equal translated net assets |

Generated files: `entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv`, and `checks.csv`.

### Step 2: Consolidation (`turn2.py`)

It aggregates the six translated entities and posts exactly five eliminations:

1. Intercompany loan: US01's receivable against BR01's payable, at both dates.
2. Intercompany interest: US01's income against BR01's expense.
3. Intercompany sales of goods: US01's revenue against the buyers' cost of goods sold. All inventory was resold, so there is no unrealized profit.
4. Intercompany dividends: US01's dividend income against the dividends declared by UK01 and JP01.
5. Investment in subsidiaries against the subsidiaries' share capital in historical USD, at both dates.

On the consolidated balance sheet, CTA is presented as accumulated other comprehensive income (AOCI).

New files: `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv`, and `equity_rollforward.csv`.

### Step 3: Cash Flows and PP&E (`turn3.py`)

- **Consolidated statement of cash flows, indirect method.** Each entity's cash flows are built in functional currency from trial-balance changes, the property, plant and equipment sub-ledger, and equity events. Each flow is translated at the rate in effect when it occurred: the annual average rate, or the spot rate for dividends and capital contributions. Intercompany flows cancel out and are excluded. "Effect of exchange rate changes on cash and cash equivalents" appears on its own line.
- **Property, plant and equipment roll-forward** by entity and for the group (`GROUP`), with gross cost, accumulated depreciation, and net book value. The foreign exchange translation difference has its own line.

New files: `consolidated_cash_flow.csv` and `ppe_rollforward_usd.csv`.

## Key Consolidated Results (USD)

| Item | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Cash and cash equivalents | 332.720.000,00 | 385.698.837,30 |
| Total assets | 2.089.470.000,00 | 2.293.110.087,30 |
| Total liabilities | 1.021.350.000,00 | 1.003.187.500,00 |
| Share capital | 400.000.000,00 | 400.000.000,00 |
| Retained earnings | 813.000.000,00 | 977.822.020,00 |
| Accumulated other comprehensive income | −144.880.000,00 | −87.899.432,70 |
| Total equity | 1.068.120.000,00 | 1.289.922.587,30 |
| Net property, plant and equipment | 1.143.200.000,00 | 1.223.347.500,00 |

| Fiscal year 2025 | USD |
|---|---:|
| Revenue | 2.894.144.000,00 |
| Net income | 244.822.020,00 |
| Dividends declared to shareholders | −80.000.000,00 |
| Other comprehensive income (translation adjustment for the year) | 56.980.567,30 |
| Net cash from operating activities | 353.499.060,00 |
| Net cash used in investing activities | −176.995.600,00 |
| Net cash from financing activities | −134.300.000,00 |
| Effect of exchange rate changes on cash | 10.775.377,30 |
| Net change in cash | 52.978.837,30 |

The values above follow Brazilian formatting. In the CSVs, numbers are output without thousands separators, with a decimal point and two decimal places.

## Sign Conventions

- **Inputs and elimination entries:** debits positive and credits negative. Thus, both sides of each elimination sum to zero.
- **Financial statements:** assets, liabilities, and equity are positive. Revenues and gains are positive; expenses and losses, negative. A debit CTA is negative.
- **Statement of cash flows:** cash inflows positive and outflows negative.
- **Property, plant and equipment:** accumulated depreciation and depreciation are negative.

## Assumptions and Modeling Decisions

- Values are kept at full precision and rounded to cents only when printing and writing to disk.
- In group-level validation checks, the `entity_id` column contains `GROUP`.
- The cost of goods sold side of the sales elimination uses the amount invoiced in EUR, translated at the average rate. The buyers' ledgers do not separate intercompany purchases.
- The translation adjustment for the year is calculated from rate changes rather than as a balance difference. Therefore, reconciling the equity roll-forward to the balance sheet is an effective test.
- BR01's foreign exchange loss on the USD loan (1.228.800,00) remains in consolidated net income, as it is not among the five eliminations. On the statement of cash flows, it is reversed as a non-cash item, since principal was not settled.
- Long-term debt proceeds and repayments come from the net change in each entity's debt: an increase is a borrowing and a decrease is a repayment.
- Ending cash on the statement of cash flows and the ending balance of property, plant and equipment are calculated from opening balances and movements. Comparing them against the balance sheet is therefore a genuine reconciliation. Since there were no PP&E disposals in 2025, there is no disposals line.

## Validations

Step 3's `checks.csv` has 108 validation checks, all with status PASS. They include:

- trial balances summing to zero and trial-balance currency matching the functional currency;
- entity and consolidated balance sheets balancing at both dates;
- 2024-12-31 CTA equal to the amount reported in the prior year and 2025-12-31 CTA equal to an independent roll-forward;
- each elimination summing to zero and no remaining balance in intercompany accounts;
- ending balances of the equity roll-forward equal to the consolidated balance sheet;
- beginning cash + net change = ending cash = balance-sheet cash; operating + investing + financing + FX effect = net change in cash;
- each entity's cash flows, in local currency, equal to its change in cash, and intercompany flows canceling out;
- opening and ending net book value of property, plant and equipment equal to the entity and consolidated balance sheets; additions equal to capital expenditures on the statement of cash flows and depreciation equal to income-statement depreciation expense.

During development, acceptance tests with manually derived values and mutation tests (inputs intentionally altered to confirm that validations fail) were also run. Those tests are not part of the delivered files.

Results were identical on Python 3.13.18 (pandas 2.2.3 and 3.0.5) and on Python 3.14.6 (pandas 3.1.1).

## Coding Requirements Met

- Each script is a single standalone file; none imports earlier ones.
- Functional style: small functions with docstrings, no classes, and no mutable global state; `main()` under `if __name__ == "__main__":`.
- Uses only the standard library, pandas, and numpy, without `DataFrame.to_markdown()`.
