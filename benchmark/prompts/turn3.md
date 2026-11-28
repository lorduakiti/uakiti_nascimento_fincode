The consolidation works. Last step: complete the three-statement model.

Extend the program with:

1. The consolidated statement of cash flows for 2025, indirect method starting from consolidated net income, prepared under US GAAP ASC 230 and ASC 830-230, with the separate line "Effect of exchange rate changes on cash and cash equivalents".
2. A property, plant and equipment roll-forward in USD for each entity and for the group, with gross cost and accumulated depreciation shown separately, from the 2024-12-31 balance to the 2025-12-31 balance and with the foreign exchange translation difference as its own line.

Both must tie to the consolidated balance sheet of step 2.

**New output files of this step** (same number format as before; keep producing every file of steps 1 and 2)

1. `consolidated_cash_flow.csv`, columns `section, line_item, amount_usd`; section is one of Operating, Investing, Financing or Reconciliation. Cash inflows are positive and outflows negative. It must contain these line items with exactly these names:
   - Operating: Net income; Net cash from operating activities
   - Investing: Capital expenditures; Net cash used in investing activities
   - Financing: Dividends paid to shareholders; Net cash from financing activities
   - Reconciliation: Effect of exchange rate changes on cash and cash equivalents; Net change in cash and cash equivalents; Cash and cash equivalents at beginning of year; Cash and cash equivalents at end of year

   Add whatever other line items the statement needs (adjustments, working-capital changes, borrowings and repayments) in the right section.
2. `ppe_rollforward_usd.csv`, columns `entity_id, component, line_item, amount_usd`. entity_id is each of the six entities plus `GROUP`. Components: Gross cost; Accumulated depreciation; Net book value. Line items for each component, in this order: Opening balance; Additions; Depreciation; Foreign exchange translation difference; Closing balance. Accumulated depreciation balances and depreciation are negative; Net book value = Gross cost + Accumulated depreciation.
3. `checks.csv` (same columns as before) now also includes at least: cash at beginning of year + net change = cash at end of year = consolidated balance-sheet cash; operating + investing + financing + the exchange-rate effect = net change in cash; each closing net book value equals property, plant and equipment - net on the balance sheet.

**Coding requirements for this step**

1. Return one complete, standalone Python file named `turn3.py`. I will save it in the project root (next to the `data/` folder) and run it with `python turn3.py`.
2. `turn3.py` must contain the whole program, including everything `turn2.py` does. Do not import earlier scripts.
3. Read inputs only from the original CSV files in `data/` listed in this conversation. Never read files written by this script or by earlier scripts, and do not hard-code any input value (balances, rates, event amounts) in the code.
4. Write the code as small functions in a functional style: no classes, no global mutable state, a short docstring on every function, and a `main()` called under `if __name__ == "__main__":`.
5. Use only the Python standard library, pandas and numpy. The code must run on Python 3.13 or later. Do not use `DataFrame.to_markdown()` (it needs the optional `tabulate` package).
6. Print every result to the terminal as clearly titled tables, followed by the table of validation checks (check, expected, actual, difference, PASS/FAIL).
7. Save every output table of steps 1, 2 and 3 to `output/turn3/<file name>` (create the folder if it does not exist), using the file names and columns listed in this conversation.
