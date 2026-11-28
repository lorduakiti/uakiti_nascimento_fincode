The translation works. Next step: consolidate the group in USD.

Extend the program so that it consolidates the six translated entities under US GAAP (ASC 810). All subsidiaries are 100% owned. Eliminate exactly these intercompany items:

1. Intercompany loan: US01's intercompany loan receivable against BR01's intercompany loan payable, at both balance-sheet dates.
2. Intercompany interest: US01's intercompany interest income against BR01's intercompany interest expense.
3. Intercompany sales of goods: US01's intercompany revenue against the cost of goods sold of the buying entities. All of that inventory was resold, so there is no unrealized profit.
4. Intercompany dividends: US01's intercompany dividend income against the dividends declared by UK01 and JP01 to US01.
5. Investment in subsidiaries: US01's investment in subsidiaries against the subsidiaries' share capital in historical USD, at both balance-sheet dates.

Anything that is not an intercompany balance or transaction listed above stays in the consolidated statements. In the consolidated balance sheet, the CTA is presented as accumulated other comprehensive income.

**New output files of this step** (same number format and sign presentation as step 1; keep producing the three files of step 1)

1. `eliminations.csv`, columns `period_end, elimination, line_item, amount_usd`: one row per side of each elimination entry.
2. `consolidated_income_statement.csv`, columns `line_item, amount_usd`. Line items, in this order: Revenue; Cost of goods sold; Selling general and administrative expenses; Depreciation expense; Interest expense; Foreign exchange transaction gain (loss); Income tax expense; Net income. Revenue and gains positive, expenses and losses negative.
3. `consolidated_balance_sheet.csv`, columns `period_end, line_item, amount_usd`, for 2024-12-31 and 2025-12-31. Line items, in this order: Cash and cash equivalents; Trade receivables; Inventories; Property plant and equipment - net; Total assets; Trade payables; Income taxes payable; Long-term debt; Total liabilities; Share capital; Retained earnings; Accumulated other comprehensive income; Total equity; Total liabilities and equity.
4. `equity_rollforward.csv`, columns `component, line_item, amount_usd`. Components: Share capital; Retained earnings; Accumulated other comprehensive income; Total equity. Line items for each component, in this order: Opening balance; Net income; Dividends declared; Other comprehensive income; Closing balance. Balances and increases are positive; dividends are negative.
5. `checks.csv` (same columns as step 1) now also includes at least: every elimination entry nets to zero; the consolidated balance sheet balances at both dates; each closing balance in the equity roll-forward equals the consolidated balance sheet.

**Coding requirements for this step**

1. Return one complete, standalone Python file named `turn2.py`. I will save it in the project root (next to the `data/` folder) and run it with `python turn2.py`.
2. `turn2.py` must contain the whole program, including everything `turn1.py` does. Do not import earlier scripts.
3. Read inputs only from the original CSV files in `data/` listed in this conversation. Never read files written by this script or by earlier scripts, and do not hard-code any input value (balances, rates, event amounts) in the code.
4. Write the code as small functions in a functional style: no classes, no global mutable state, a short docstring on every function, and a `main()` called under `if __name__ == "__main__":`.
5. Use only the Python standard library, pandas and numpy. The code must run on Python 3.13 or later. Do not use `DataFrame.to_markdown()` (it needs the optional `tabulate` package).
6. Print every result to the terminal as clearly titled tables, followed by the table of validation checks (check, expected, actual, difference, PASS/FAIL).
7. Save every output table of steps 1 and 2 to `output/turn2/<file name>` (create the folder if it does not exist), using the file names and columns listed in this conversation.
