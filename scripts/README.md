# Meridian Table Foods - FY close in Excel formulas: 
turn 3, cash flow statement and PP&E roll-forward (ASC 230, ASC 830-230)  
> Built by scripts/build_excel_workbooks.py from the turn prompts in benchmark/prompts/.  


## What it does
Turn 1 translates each entity's trial balances into USD (ASC 830-30, current-rate method): balance sheets at both balance-sheet dates and the FY income statement, with the CTA as the balancing figure.  

Turn 2 consolidates the six entities (ASC 810) with the five eliminations of the prompt: consolidated income statement, balance sheets and equity roll-forward.  

Turn 3 adds the consolidated cash flow statement (indirect method, ASC 230 and ASC 830-230, with the FX effect on cash as its own line) and the PP&E roll-forward in USD by entity and for the group.  


## How to refresh
1. Keep the data folder next to the scripts folder (../data/), or type another folder in config!B7, ending in a backslash.  
2. Data > Refresh All. Power Query reloads the nine data_*.csv files; every other number is a worksheet formula and recalculates by itself.  
3. Look at the checks sheet: each check is PASS when |difference| <= the tolerance in config.  


## Where things are
**config:** data folder, balance-sheet dates (from the trial balances), tolerance, account map.  
**data_*:** one Power Query table per CSV. The columns after the CSV columns (light-green header) are worksheet formulas added to the table: spot and average rates, USD amounts of events and intercompany transactions.  
**1_ to 6_:** rates, local trial balances, income statement, equity, balance sheets, CTA bridge.  
**7_ to 10_:** eliminations, consolidation worksheets of the income statement and the balance sheet, equity roll-forward.  
**11_ to 13_:** cash flows by entity with the FX effect on cash, consolidated cash flow statement, PP&E roll-forward.  
**checks:** every control with expected, actual, difference and PASS/FAIL.  
**result:** the statements of this turn in report layout.  


## Conventions
**Inputs:** trial balances, opening equity and the PP&E sub-ledger are debit positive and credit negative; events and intercompany files hold positive amounts.  
**Statements:** assets, liabilities and equity positive; a debit (loss) CTA negative; revenue and gains positive, expenses and losses negative; cash inflows positive.  
**Rates are USD per one unit of currency:** amount in local currency x rate = USD.  
