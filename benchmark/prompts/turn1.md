I lead group reporting at Meridian Table Foods, a US food group that reports under US GAAP in USD. I am building one Python program for our FY2025 year-end close and consolidation, and I will extend it step by step over the next requests. This first step translates each entity's trial balances into USD.

**The group**

| entity_id | Country | Functional currency | Ownership |
|---|---|---|---|
| US01 | United States | USD | parent |
| UK01 | United Kingdom | GBP | 100% owned by US01 |
| DE01 | Germany | EUR | 100% owned by US01 |
| FR01 | France | EUR | 100% owned by US01 |
| BR01 | Brazil | BRL | 100% owned by US01 |
| JP01 | Japan | JPY | 100% owned by US01 |

US01 formed every subsidiary itself, so there is no goodwill and no non-controlling interest. The functional currency of each entity is its local currency.

**Input files** (folder `data/`; UTF-8, comma-delimited, `.` as decimal separator, header row, empty field = no value)

| File | Columns | Content |
|---|---|---|
| `data_entities.csv` | entity_id, entity_name, country_code, functional_currency, parent_entity_id, ownership_pct, formation_date | the six entities |
| `data_chart_of_accounts.csv` | account_id, account_name, account_type, statement, is_intercompany | the 25 group accounts; statement is BS or IS; account 1510 (accumulated depreciation) is a contra-asset |
| `data_trial_balances.csv` | entity_id, period_end, tb_stage, account_id, currency, amount_lc | local-currency trial balances of every entity at 2024-12-31 and 2025-12-31 |
| `data_fx_rates.csv` | currency, rate_type, rate_date, period_start, usd_per_unit | USD per one unit of currency: CLOSING rates at both dates, the 2025 AVERAGE rate (rate_date 2025-12-31, period_start 2025-01-01) and SPOT rates on event dates |
| `data_opening_translated_equity.csv` | entity_id, as_of, component, amount_usd | each entity's equity in USD at 2024-12-31 as reported last year: SHARE_CAPITAL (historical rates), RETAINED_EARNINGS and CTA |
| `data_equity_events.csv` | event_id, entity_id, event_type, event_date, counterparty_entity_id, currency, amount | 2025 dividends (entity_id pays them) and capital contributions (entity_id receives them); an empty counterparty means external shareholders |
| `data_intercompany_balances.csv` | as_of, creditor_entity_id, debtor_entity_id, instrument, denomination_currency, amount, maturity_date | intercompany balances at both dates |
| `data_intercompany_transactions.csv` | transaction_id, period_start, period_end, seller_entity_id, buyer_entity_id, transaction_type, denomination_currency, amount | 2025 intercompany sales of goods and intercompany interest |
| `data_ppe_rollforward_lc.csv` | entity_id, period_start, period_end, component, movement, currency, amount_lc | fixed-asset sub-ledger in local currency: components GROSS and ACCUMULATED_DEPRECIATION; movements OPENING, ADDITIONS, DEPRECIATION, DISPOSALS, CLOSING |

**Conventions and facts**

- Signs: in `data_trial_balances.csv`, `data_opening_translated_equity.csv` and `data_ppe_rollforward_lc.csv`, debits are positive and credits are negative. `data_equity_events.csv` and the two intercompany files hold positive amounts; the type columns give the direction.
- The 2024-12-31 trial balances are post-closing (balance-sheet accounts only). The 2025-12-31 trial balances are pre-closing: the income-statement accounts are still open, account 3100 holds the opening retained earnings, and account 3150 holds the dividends declared in 2025.
- Revenue, expenses and all cash flows other than dividends and capital contributions occur evenly through 2025, so the 2025 average rate is the appropriate weighted-average rate for them.
- Dividends are declared and paid in cash on the same date. Capital contributions are received in cash on their event date.
- Intercompany sales are invoiced in the buyer's currency and settled on the invoice date, so no intercompany trade balance is open at either year-end. All inventory bought from US01 was sold to third parties by 2025-12-31.
- The US01 loan to BR01 is denominated in USD, matures on 2028-12-31, had no principal repayment in 2025 and pays interest monthly. It is not of a long-term-investment nature: BR01 remeasures it into BRL and books the exchange difference in its income statement (account 7200).
- Capital expenditures are paid in cash when incurred. There were no disposals of property, plant and equipment in 2025.

**This step: translate each entity into USD (ASC 830-30, current-rate method)**

- Assets and liabilities: the closing rate of the balance-sheet date.
- Income-statement accounts: the 2025 average rate.
- Share capital: historical USD from `data_opening_translated_equity.csv`; capital contributed in 2025 at the spot rate of the contribution date.
- Dividends: the spot rate of the declaration date.
- Retained earnings at 2025-12-31 = opening retained earnings in USD + net income in USD - dividends in USD.
- The cumulative translation adjustment (CTA) is the amount that makes translated equity equal translated net assets.

For each entity, produce the translated balance sheet at 2024-12-31 and at 2025-12-31 and the translated 2025 income statement. Present the 2025-12-31 balance sheet after closing, with net income and dividends closed into retained earnings.

**Output files of this step** (amounts in USD as plain numbers: no thousands separators, at least 2 decimals, not rounded to thousands)

1. `entity_balance_sheet_usd.csv`, columns `entity_id, period_end, line_item, amount_usd`: one row per entity, date and line item. Line items, in this order: Cash and cash equivalents; Trade receivables; Inventories; Property plant and equipment - net; Investment in subsidiaries; Intercompany loan receivable; Total assets; Trade payables; Income taxes payable; Long-term debt; Intercompany loan payable; Total liabilities; Share capital; Retained earnings; Cumulative translation adjustment; Total equity; Total liabilities and equity. Assets, liabilities and equity are shown as positive numbers; a debit (loss) CTA is negative.
2. `entity_income_statement_usd.csv`, columns `entity_id, line_item, amount_usd`: for every entity, one row per income-statement account (line_item = account_name from the chart of accounts) plus a final `Net income` row. Revenues and gains are positive; expenses and losses are negative.
3. `checks.csv`, columns `check, entity_id, expected, actual, difference, status`. Include at least: every trial balance sums to zero; every translated balance sheet balances at both dates; the 2024-12-31 CTA you compute equals the CTA in `data_opening_translated_equity.csv`.

**Coding requirements for this step**

1. Return one complete, standalone Python file named `turn1.py`. I will save it in the project root (next to the `data/` folder) and run it with `python turn1.py`.
2. Read inputs only from the original CSV files in `data/` listed in this conversation. Never read files written by this script or by earlier scripts, and do not hard-code any input value (balances, rates, event amounts) in the code.
3. Write the code as small functions in a functional style: no classes, no global mutable state, a short docstring on every function, and a `main()` called under `if __name__ == "__main__":`.
4. Use only the Python standard library, pandas and numpy. The code must run on Python 3.13 or later. Do not use `DataFrame.to_markdown()` (it needs the optional `tabulate` package).
5. Print every result to the terminal as clearly titled tables, followed by the table of validation checks (check, expected, actual, difference, PASS/FAIL).
6. Also save each output table to `output/turn1/<file name>` (create the folder if it does not exist), using the file names and columns listed above.
