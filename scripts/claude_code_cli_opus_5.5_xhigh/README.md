# Meridian Table Foods: FY2025 close and consolidation (US GAAP, in USD)

Python program for the 2025 annual close of the Meridian Table Foods group. The group reports under US GAAP, with USD as its presentation currency, and has six entities: the parent US01 and the wholly owned subsidiaries UK01, DE01, FR01, BR01, and JP01.

The program was built in three incremental stages. Each script is standalone and includes everything done in the previous stages. **`turn3.py` is the complete program.**

## What Was Done

| Stage | Script | Standard | What It Does | Checks |
|---|---|---|---|---|
| 1 | `turn1.py` | ASC 830-30 | Translates each entity's local-currency trial balances into USD using the current-rate method. Generates the balance sheets as of 31/12/2024 and 31/12/2025 (the latter after closing out net income) and the 2025 income statement. | 60 (all passed) |
| 2 | `turn2.py` | ASC 810 | Consolidates the six translated entities and eliminates the intercompany loan, intercompany interest, intercompany sales against the buyers' COGS, intragroup dividends, and investment in subsidiaries against share capital. Generates the consolidated balance sheet and income statement and the statement of changes in equity, with CTA presented as AOCI. | 86 (all passed) |
| 3 | `turn3.py` | ASC 230 and ASC 830-230 | Generates the consolidated statement of cash flows using the indirect method, with the separate line "Effect of exchange rate changes on cash and cash equivalents", and the PP&E roll-forward in USD by entity and for the group. Everything reconciles to the consolidated balance sheet. | 117 (all passed) |

### Translation rules (stage 1)
- **Assets and liabilities:** closing rate as of the balance sheet date.
- **Income statement accounts:** 2025 average rate.
- **Share capital:** prior-year historical USD; 2025 capital contributions at the spot rate on the contribution date.
- **Dividends:** spot rate on the declaration date.
- **Retained earnings:** opening USD balance + net income − dividends.
- **Cumulative translation adjustment (CTA):** balancing plug that equates translated equity to translated net assets.

## How to Run

Place the script at the project root, alongside the `data/` folder, and run:

```bash
python turn3.py
```

- **Requirements:** Python 3.13 or higher, pandas, and numpy. No other packages are required; the program does not use `to_markdown()`.
- **Tested environment:** Python 3.15.0, pandas 3.1.0, and numpy 2.5.4.
- **Terminal output:** titled tables and, lastly, the checks table (PASS/FAIL).
- **Files written:** in `output/turnN/`, where N is the stage number.

## Inputs (`data/`)

The programs read only the original CSVs below. No balances, rates, or event amounts are hardcoded in the code.

| File | Contents |
|---|---|
| `data_entities.csv` | the six entities, functional currency, and ownership percentage |
| `data_chart_of_accounts.csv` | group chart of accounts (25 accounts) |
| `data_trial_balances.csv` | local-currency trial balances as of 31/12/2024 (post-closing) and 31/12/2025 (pre-closing) |
| `data_fx_rates.csv` | closing rates, 2025 average rates, and spot rates |
| `data_opening_translated_equity.csv` | equity in USD reported as of 31/12/2024 |
| `data_equity_events.csv` | 2025 dividends and capital contributions |
| `data_intercompany_balances.csv` | intercompany balances on both dates |
| `data_intercompany_transactions.csv` | 2025 intercompany sales and interest |
| `data_ppe_rollforward_lc.csv` | PP&E subledger in local currency |

## Outputs

| File | Stage | Contents |
|---|---|---|
| `entity_balance_sheet_usd.csv` | 1 | translated balance sheet of each entity on both dates |
| `entity_income_statement_usd.csv` | 1 | translated income statement of each entity |
| `eliminations.csv` | 2 | elimination entries, one line per side (debit positive, credit negative) |
| `consolidated_income_statement.csv` | 2 | consolidated income statement |
| `consolidated_balance_sheet.csv` | 2 | consolidated balance sheet on both dates |
| `equity_rollforward.csv` | 2 | consolidated equity roll-forward |
| `consolidated_cash_flow.csv` | 3 | consolidated statement of cash flows |
| `ppe_rollforward_usd.csv` | 3 | PP&E roll-forward by entity and for the group (`GROUP`) |
| `checks.csv` | 1 to 3 | all checks: expected, actual, difference, and status |

Values are written in USD, without thousands separators and with 2 decimal places. Each `output/turnN/` folder contains all files from its stage and earlier stages.

## Key Consolidated Results (USD)

| Item | Value |
|---|---|
| 2025 net income | 244.822.020,00 |
| Total assets as of 31/12/2024 | 2.089.470.000,00 |
| Total assets as of 31/12/2025 | 2.293.110.087,30 |
| Retained earnings as of 31/12/2025 | 977.822.020,00 |
| AOCI as of 31/12/2025 | −87.899.432,70 |
| Net cash from operating activities | 353.499.060,00 |
| Effect of exchange rate changes on cash | 10.775.377,30 |
| Cash as of 31/12/2025 (matches balance sheet) | 385.698.837,30 |
| Net PP&E as of 31/12/2025 (matches balance sheet) | 1.223.347.500,00 |

## Key Decisions and Conventions

- **Signs:**
  - Internally, debit is positive and credit is negative. The `eliminations.csv` file follows the same convention so that each entry sums to zero.
  - In the financial statements, assets, liabilities, and equity are positive (a debit CTA is negative). Revenues and cash inflows are positive; expenses and cash outflows are negative.
- **CTA:** is treated as a balancing pseudo-account. A check recalculates it analytically from the local-currency data and exchange rates.
- **Eliminations:** whenever possible, each side comes from the entity's own books. Thus, the check that the entry sums to zero genuinely tests agreement between entities.
- **Equity roll-forward:** other comprehensive income (OCI) is recalculated from flows rather than derived as the difference between balance sheets.
- **Cash flow:**
  - Built by entity, in local currency. Each cash flow is translated at the rate on the date it occurred: the annual average rate, or the spot rate for dividends and capital contributions.
  - Intercompany cash flows are eliminated.
  - The foreign exchange effect on cash is recalculated by entity.
  - BR01's foreign exchange loss (account 7200) corresponds to the remeasurement of the USD loan and is reversed as a non-cash item.
- **Long-term debt:** proceeds and repayments are presented as each entity's net change, because the data does not provide gross amounts.
- **Validations that halt the program** with a clear message:
  - missing or duplicate rate;
  - account outside the chart of accounts;
  - currency differing from the functional currency;
  - ownership below 100%;
  - PP&E disposals;
  - change in intercompany loan principal;
  - capital contribution from outside the group.

## Response Files

`turn1.md`, `turn2.md`, and `turn3.md` contain, in English, the final response for each stage: the summary of results, choices made, and checks.

## LLM Model and Effort Setting

| Item | Value |
|---|---|
| Tool | Claude Code (CLI) |
| Model | **Claude Opus 5.5**, ID `claude-opus-5-5`, selected via `"model": "opus"` in `~/.claude/settings.json` |
| Effort | **`xhigh`**, set in `modelSettings.claude-opus-5-5.effortLevel` in `~/.claude/settings.json` and in the environment variable `CLAUDE_EFFORT=xhigh` |
| Fast mode | `"fastMode": true` in `~/.claude/settings.json` |

The code, checks, and this documentation were generated by the model above during the Claude Code session, in November 2026.
