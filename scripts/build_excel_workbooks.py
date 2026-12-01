"""Build scripts/turn1.xlsx, turn2.xlsx and turn3.xlsx: the three benchmark turns as Excel formulas.

Usage (from the project root): py -3.15 scripts/build_excel_workbooks.py . [--turn N ...] [--check-only]

Each workbook imports the nine data/data_*.csv files with Power Query (column types set with the en-US
culture, empty fields as null) and computes its turn with worksheet formulas only (SUMIFS, COUNTIFS,
INDEX/MATCH, SUM, IF): no VBA, no macros, no dynamic arrays. There is one sheet per accounting step, a
"checks" sheet and a "result" sheet with the turn's statements in report layout. Every number comes
from the CSVs; the workbook holds only the output contract of the prompts (line labels and their
order) and the account map of the config sheet.

Microsoft Excel (desktop, Windows) builds and calculates each workbook through COM. The script then
reopens every saved file with openpyxl and compares each value of the "result" sheet with
benchmark/answer_key/turnN/ (USD 0.01), and reads the status of every row of the "checks" sheet.
The comparison is written to benchmark/log/excel_workbooks_<date>.csv.

Needs Excel 2016 or later (Power Query) and the pywin32 and openpyxl packages. Unlike the other
helper scripts, it is not standard library only.
"""

import argparse
import csv
import datetime as dt
import sys
import warnings
from pathlib import Path

AMOUNT, RATE, DATE, COUNT, TEXT = "#,##0.00;-#,##0.00", "0.000000", "yyyy-mm-dd", "0", "@"
TOLERANCE = 0.01
XL_CALC_MANUAL, XL_CALC_AUTOMATIC, XL_OPENXML = -4135, -4105, 51
CONNECTION = 'OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location={0};Extended Properties=""'


def rgb(red: int, green: int, blue: int) -> int:
    """Excel colour number (BGR) of an RGB colour."""
    return red + 256 * green + 65536 * blue


TAB = {"readme": rgb(89, 89, 89), "config": rgb(191, 191, 191), "data": rgb(166, 166, 166),
       "calc": rgb(68, 114, 196), "checks": rgb(237, 125, 49), "result": rgb(112, 173, 71)}
FILL = {"header": rgb(221, 235, 247), "section": rgb(242, 242, 242), "input": rgb(255, 242, 204),
        "formula_column": rgb(226, 239, 218)}

TABLES = {
    "data_entities": [("entity_id", "text"), ("entity_name", "text"), ("country_code", "text"),
                      ("functional_currency", "text"), ("parent_entity_id", "text"), ("ownership_pct", "number"),
                      ("formation_date", "date")],
    "data_chart_of_accounts": [("account_id", "text"), ("account_name", "text"), ("account_type", "text"),
                               ("statement", "text"), ("is_intercompany", "text")],
    "data_fx_rates": [("currency", "text"), ("rate_type", "text"), ("rate_date", "date"), ("period_start", "date"),
                      ("usd_per_unit", "number")],
    "data_trial_balances": [("entity_id", "text"), ("period_end", "date"), ("tb_stage", "text"),
                            ("account_id", "text"), ("currency", "text"), ("amount_lc", "number")],
    "data_opening_translated_equity": [("entity_id", "text"), ("as_of", "date"), ("component", "text"),
                                       ("amount_usd", "number")],
    "data_equity_events": [("event_id", "text"), ("entity_id", "text"), ("event_type", "text"),
                           ("event_date", "date"), ("counterparty_entity_id", "text"), ("currency", "text"),
                           ("amount", "number")],
    "data_intercompany_balances": [("as_of", "date"), ("creditor_entity_id", "text"), ("debtor_entity_id", "text"),
                                   ("instrument", "text"), ("denomination_currency", "text"), ("amount", "number"),
                                   ("maturity_date", "date")],
    "data_intercompany_transactions": [("transaction_id", "text"), ("period_start", "date"), ("period_end", "date"),
                                       ("seller_entity_id", "text"), ("buyer_entity_id", "text"),
                                       ("transaction_type", "text"), ("denomination_currency", "text"),
                                       ("amount", "number")],
    "data_ppe_rollforward_lc": [("entity_id", "text"), ("period_start", "date"), ("period_end", "date"),
                                ("component", "text"), ("movement", "text"), ("currency", "text"),
                                ("amount_lc", "number")],
}
SPOT_LOOKUP = ('data_fx_rates[currency],[@[currency]],data_fx_rates[rate_type],"SPOT",'
               'data_fx_rates[rate_date],[@[event_date]]')
FORMULA_COLUMNS = {
    "data_equity_events": (1, [("spot_rate", f"=SUMIFS(data_fx_rates[usd_per_unit],{SPOT_LOOKUP})", RATE),
                               ("spot_rate_count", f"=COUNTIFS({SPOT_LOOKUP})", COUNT),
                               ("amount_usd", "=[@[amount]]*[@[spot_rate]]", AMOUNT)]),
    "data_intercompany_transactions": (2, [
        ("average_rate", '=SUMIFS(data_fx_rates[usd_per_unit],data_fx_rates[currency],[@[denomination_currency]],'
                         'data_fx_rates[rate_type],"AVERAGE")', RATE),
        ("amount_usd", "=[@[amount]]*[@[average_rate]]", AMOUNT)]),
}

# account_id, balance_sheet_line, side, translation_rate, consolidated_line (turn-1 and turn-2 prompts)
ACCOUNT_MAP = [
    ("1000", "Cash and cash equivalents", "ASSET", "CLOSING", "Cash and cash equivalents"),
    ("1100", "Trade receivables", "ASSET", "CLOSING", "Trade receivables"),
    ("1200", "Inventories", "ASSET", "CLOSING", "Inventories"),
    ("1500", "Property plant and equipment - net", "ASSET", "CLOSING", "Property plant and equipment - net"),
    ("1510", "Property plant and equipment - net", "ASSET", "CLOSING", "Property plant and equipment - net"),
    ("1600", "Investment in subsidiaries", "ASSET", "CLOSING", "(eliminated)"),
    ("1700", "Intercompany loan receivable", "ASSET", "CLOSING", "(eliminated)"),
    ("2000", "Trade payables", "LIABILITY", "CLOSING", "Trade payables"),
    ("2100", "Income taxes payable", "LIABILITY", "CLOSING", "Income taxes payable"),
    ("2500", "Long-term debt", "LIABILITY", "CLOSING", "Long-term debt"),
    ("2700", "Intercompany loan payable", "LIABILITY", "CLOSING", "(eliminated)"),
    ("3000", "Share capital", "EQUITY", "HISTORICAL", "Share capital"),
    ("3100", "Retained earnings", "EQUITY", "HISTORICAL", "Retained earnings"),
    ("3150", "Retained earnings", "EQUITY", "SPOT", "Retained earnings"),
    ("4000", "Retained earnings", "INCOME", "AVERAGE", "Revenue"),
    ("4100", "Retained earnings", "INCOME", "AVERAGE", "Revenue"),
    ("5000", "Retained earnings", "INCOME", "AVERAGE", "Cost of goods sold"),
    ("6000", "Retained earnings", "INCOME", "AVERAGE", "Selling general and administrative expenses"),
    ("6100", "Retained earnings", "INCOME", "AVERAGE", "Depreciation expense"),
    ("7000", "Retained earnings", "INCOME", "AVERAGE", "(eliminated)"),
    ("7100", "Retained earnings", "INCOME", "AVERAGE", "Interest expense"),
    ("7110", "Retained earnings", "INCOME", "AVERAGE", "Interest expense"),
    ("7200", "Retained earnings", "INCOME", "AVERAGE", "Foreign exchange transaction gain (loss)"),
    ("7300", "Retained earnings", "INCOME", "AVERAGE", "(eliminated)"),
    ("8000", "Retained earnings", "INCOME", "AVERAGE", "Income tax expense"),
]
ASSETS = ["Cash and cash equivalents", "Trade receivables", "Inventories", "Property plant and equipment - net",
          "Investment in subsidiaries", "Intercompany loan receivable"]
LIABILITIES = ["Trade payables", "Income taxes payable", "Long-term debt", "Intercompany loan payable"]
CONS_IS = ["Revenue", "Cost of goods sold", "Selling general and administrative expenses", "Depreciation expense",
           "Interest expense", "Foreign exchange transaction gain (loss)", "Income tax expense"]
CONS_ASSETS, CONS_LIABILITIES = ASSETS[:4], LIABILITIES[:3]
EQUITY_COMPONENTS = ["Share capital", "Retained earnings", "Accumulated other comprehensive income", "Total equity"]
EQUITY_LINES = ["Opening balance", "Net income", "Dividends declared", "Other comprehensive income", "Closing balance"]
PPE_LINES = ["Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference",
             "Closing balance"]
FX_LINE = "Effect of exchange rate changes on cash and cash equivalents"
WORKING_CAPITAL = [("1100", "Change in trade receivables"), ("1200", "Change in inventories"),
                   ("2000", "Change in trade payables"), ("2100", "Change in income taxes payable")]
TURN_TITLES = {1: "translation into USD (ASC 830-30)", 2: "consolidation in USD (ASC 810)",
               3: "cash flow statement and PP&E roll-forward (ASC 230, ASC 830-230)"}


# ---------------------------------------------------------------- sheet specifications (pure Python)

def letter(column: int) -> str:
    """Column letter of a 1-based column number."""
    text = ""
    while column:
        column, rest = divmod(column - 1, 26)
        text = chr(65 + rest) + text
    return text


def sheet(name: str, title: str, note: str, tab: str) -> dict:
    """Empty sheet specification with its title and description rows."""
    spec = {"name": name, "cells": {}, "pre": set(), "fmt": [], "style": [], "width": {}, "tab": tab,
            "freeze": None, "tables": []}
    put(spec, 1, 1, title, style="title")
    put(spec, 2, 1, note, style="note")
    return spec


def put(spec: dict, row: int, col: int, value, fmt: str | None = None, style: str | None = None,
        pre: bool = False) -> None:
    """Place a constant or formula in a cell, with an optional number format and style."""
    if fmt == TEXT and isinstance(value, str) and value.startswith("="):
        fmt = None  # a Text-formatted cell would store the formula as a literal string
    spec["cells"][(row, col)] = value
    if fmt:
        spec["fmt"].append((row, col, col, fmt))
    if style:
        spec["style"].append((row, col, col, style))
    if pre:
        spec["pre"].add((row, col))


def band(spec: dict, row: int, first: int, last: int, style: str) -> None:
    """Style a row band of cells."""
    spec["style"].append((row, first, last, style))


def ref(sheet_name: str, cell: str) -> str:
    """Cross-sheet reference."""
    return f"'{sheet_name}'!{cell}"


def entity_header(spec: dict, ctx: dict, row: int, label: str, extra: list[str] = ()) -> None:
    """Header row: label in B and the entity ids (from 1_rates) in the entity columns."""
    put(spec, row, 2, label)
    for col in ctx["ents"]:
        put(spec, row, col, f"={ref('1_rates', letter(col) + '$5')}")
    for offset, text in enumerate(extra):
        put(spec, row, ctx["total"] + offset, text)
    band(spec, row, 1, ctx["total"] + max(len(extra) - 1, 0), "header")
    band(spec, row, ctx["ents"][0], ctx["total"] + len(extra) - 1 if extra else ctx["ents"][-1], "right")


def per_entity(spec: dict, ctx: dict, row: int, label: str, formula, fmt: str = AMOUNT,
               style: str | None = None, note: str | None = None) -> int:
    """One labelled row with a formula per entity column; formula(c) gets the column letter."""
    put(spec, row, 2, label)
    for col in ctx["ents"]:
        put(spec, row, col, formula(letter(col)), fmt=fmt)
    if style:
        band(spec, row, 2, ctx["ents"][-1], style)
    if note:
        put(spec, row, ctx["note"], note, style="note")
    return row


def section(spec: dict, row: int, text: str, last: int) -> int:
    """Section title row."""
    put(spec, row, 1, text)
    band(spec, row, 1, last, "section")
    return row


def widths(spec: dict, values: dict[str, float]) -> None:
    """Column widths by letter."""
    spec["width"].update(values)


def sheet_readme(ctx: dict) -> dict:
    """README sheet: purpose, refresh steps, sheet guide and conventions."""
    turn = ctx["turn"]
    spec = sheet("README", f"Meridian Table Foods - FY close in Excel formulas: turn {turn}, {TURN_TITLES[turn]}",
                 "Built by scripts/build_excel_workbooks.py from the turn prompts in benchmark/prompts/.", "readme")
    lines = [
        ("What it does", ""),
        ("", "Turn 1 translates each entity's trial balances into USD (ASC 830-30, current-rate method): "
             "balance sheets at both balance-sheet dates and the FY income statement, with the CTA as the "
             "balancing figure."),
    ]
    if turn >= 2:
        lines.append(("", "Turn 2 consolidates the six entities (ASC 810) with the five eliminations of the "
                          "prompt: consolidated income statement, balance sheets and equity roll-forward."))
    if turn >= 3:
        lines.append(("", "Turn 3 adds the consolidated cash flow statement (indirect method, ASC 230 and "
                          "ASC 830-230, with the FX effect on cash as its own line) and the PP&E roll-forward in "
                          "USD by entity and for the group."))
    lines += [
        ("How to refresh", ""),
        ("", "1. Keep the data folder next to the scripts folder (../data/), or type another folder in "
             "config!B7, ending in a backslash."),
        ("", "2. Data > Refresh All. Power Query reloads the nine data_*.csv files; every other number is a "
             "worksheet formula and recalculates by itself."),
        ("", "3. Look at the checks sheet: each check is PASS when |difference| <= the tolerance in config."),
        ("Where things are", ""),
        ("", "config: data folder, balance-sheet dates (from the trial balances), tolerance, account map."),
        ("", "data_*: one Power Query table per CSV. The columns after the CSV columns (light-green header) are "
             "worksheet formulas added to the table: spot and average rates, USD amounts of events and "
             "intercompany transactions."),
        ("", "1_ to 6_: rates, local trial balances, income statement, equity, balance sheets, CTA bridge."),
    ]
    if turn >= 2:
        lines.append(("", "7_ to 10_: eliminations, consolidation worksheets of the income statement and the "
                          "balance sheet, equity roll-forward."))
    if turn >= 3:
        lines.append(("", "11_ to 13_: cash flows by entity with the FX effect on cash, consolidated cash flow "
                          "statement, PP&E roll-forward."))
    lines += [
        ("", "checks: every control with expected, actual, difference and PASS/FAIL."),
        ("", "result: the statements of this turn in report layout."),
        ("Conventions", ""),
        ("", "Inputs: trial balances, opening equity and the PP&E sub-ledger are debit positive and credit "
             "negative; events and intercompany files hold positive amounts."),
        ("", "Statements: assets, liabilities and equity positive; a debit (loss) CTA negative; revenue and "
             "gains positive, expenses and losses negative; cash inflows positive."),
        ("", "Rates are USD per one unit of currency: amount in local currency x rate = USD."),
    ]
    row = 4
    for head, text in lines:
        if head:
            row += 1
            put(spec, row, 1, head, style="section")
        else:
            put(spec, row, 1, text, style="wrap")
        row += 1
    widths(spec, {"A": 130})
    return spec


def sheet_config(ctx: dict) -> dict:
    """config sheet: data folder, dates, tolerance and the account map (an Excel table)."""
    spec = sheet("config", "Configuration and global variables",
                 "Yellow cells may be changed. Every other value is a formula, or a rule of the turn prompts "
                 "(account map).", "config")
    for col, text in enumerate(["Setting", "Value", "Description"], start=1):
        put(spec, 4, col, text, pre=True)
    band(spec, 4, 1, 3, "header")
    settings = [
        ("workbook_folder", '=LEFT(CELL("filename",$A$1),FIND("[",CELL("filename",$A$1))-1)', TEXT, True,
         "Folder of this workbook (known once the file is saved)."),
        ("data_folder_default", '=B5&"..\\data\\"', TEXT, True, "The data folder next to the scripts folder."),
        ("data_folder_override", None, TEXT, True,
         "Optional: full path of another folder with the nine data_*.csv files, ending in a backslash."),
        ("DataFolder", '=IF(B7="",B6,B7)', TEXT, True, "Folder read by every Power Query query (named range)."),
        ("PriorDate", "=MIN(data_trial_balances[period_end])", DATE, False,
         "Opening balance-sheet date: the earliest trial-balance date."),
        ("FYDate", "=MAX(data_trial_balances[period_end])", DATE, False,
         "Closing balance-sheet date: the latest trial-balance date."),
        ("Tolerance", TOLERANCE, AMOUNT, True, "Largest absolute difference (USD) a check accepts as PASS."),
    ]
    for row, (name, value, fmt, pre, text) in enumerate(settings, start=5):
        put(spec, row, 1, name, pre=True)
        put(spec, row, 2, value, fmt=fmt, pre=pre, style="input" if name in ("data_folder_override", "Tolerance") else None)
        put(spec, row, 3, text, pre=True, style="note")
    ctx["names"] = {"DataFolder": "=config!$B$8", "PriorDate": "=config!$B$9", "FYDate": "=config!$B$10",
                    "Tolerance": "=config!$B$11"}
    put(spec, 13, 1, "Account map: presentation line, translation rate and consolidated line of every chart "
                     "account (rules of the turn prompts)", pre=True)
    band(spec, 13, 1, 5, "section")
    header = ["account_id", "balance_sheet_line", "side", "translation_rate"]
    header += ["consolidated_line"] if ctx["turn"] >= 2 else []
    for col, text in enumerate(header, start=1):
        put(spec, 14, col, text, pre=True)
    for row, values in enumerate(ACCOUNT_MAP, start=15):
        for col, value in enumerate(values[:len(header)], start=1):
            put(spec, row, col, value, fmt=TEXT if col == 1 else None, pre=True)
    last = 14 + len(ACCOUNT_MAP)
    spec["tables"].append(("map_accounts", f"A14:{letter(len(header))}{last}"))
    widths(spec, {"A": 24, "B": 44, "C": 90, "D": 18, "E": 44})
    return spec


def sheet_data(name: str) -> dict:
    """Data sheet: title rows; the Power Query table is added at A4 by the builder."""
    return sheet(name, f"{name}.csv (Power Query)",
                 f"Query {name} reads DataFolder & \"{name}.csv\" (UTF-8, comma, header row), turns empty fields "
                 "into null and sets the column types with the en-US culture. Refresh: Data > Refresh All.",
                 "data")


def sheet_rates(ctx: dict) -> dict:
    """1_rates: entity attributes and the closing and average rates of each functional currency."""
    spec = sheet("1_rates", "Exchange rates by entity (USD per one unit of the functional currency)",
                 "SUMIFS on data_fx_rates. C0 and C1: closing rates at PriorDate and FYDate; AVG: the FY average "
                 "rate, used for income, expenses and the flows that occur evenly in the year (ASC 830-30).",
                 "calc")
    put(spec, 4, 2, "Entity #")
    for number, col in enumerate(ctx["ents"], start=1):
        put(spec, 4, col, number, fmt=COUNT)
    band(spec, 4, 1, ctx["ents"][-1], "header")
    per_entity(spec, ctx, 5, "entity_id", lambda c: f"=INDEX(data_entities[entity_id],{c}$4)", fmt=None)
    per_entity(spec, ctx, 6, "entity_name", lambda c: f"=INDEX(data_entities[entity_name],{c}$4)", fmt=None)
    per_entity(spec, ctx, 7, "functional_currency", lambda c: f"=INDEX(data_entities[functional_currency],{c}$4)",
               fmt=None)
    per_entity(spec, ctx, 8, "is_parent (no parent_entity_id)",
               lambda c: f'=IF(INDEX(data_entities[parent_entity_id],{c}$4)="","Y","N")', fmt=None)
    section(spec, 10, "Rates", ctx["ents"][-1])
    lookups = [("Closing rate at PriorDate (C0)", '"CLOSING"', "PriorDate"),
               ("Closing rate at FYDate (C1)", '"CLOSING"', "FYDate"),
               ("Average rate of the FY (AVG)", '"AVERAGE"', "FYDate")]
    for offset, (label, kind, date) in enumerate(lookups):
        criteria = f"data_fx_rates[currency],{{c}}$7,data_fx_rates[rate_type],{kind},data_fx_rates[rate_date],{date}"
        per_entity(spec, ctx, 11 + offset, label,
                   lambda c, k=criteria: f"=SUMIFS(data_fx_rates[usd_per_unit],{k.format(c=c)})", fmt=RATE)
        per_entity(spec, ctx, 16 + offset, f"Rows found: {label} (must be 1)",
                   lambda c, k=criteria: f"=COUNTIFS({k.format(c=c)})", fmt=COUNT)
    section(spec, 15, "Rate lookups found exactly once", ctx["ents"][-1])
    ctx["rows"]["rates"] = {"id": 5, "ccy": 7, "parent": 8, "c0": 11, "c1": 12, "avg": 13, "found": (16, 17, 18)}
    widths(spec, {"A": 4, "B": 52, **{letter(c): 18 for c in ctx["ents"]}})
    spec["freeze"] = "C5"
    return spec


def sheet_tb(ctx: dict) -> dict:
    """2_tb_lc: trial balances in local currency, account x entity, one block per balance-sheet date."""
    spec = sheet("2_tb_lc", "Trial balances in local currency (debit +, credit -)",
                 "SUMIFS on data_trial_balances by entity, date and account. Accounts in chart order; the "
                 "balance_sheet_line comes from the account map (config).", "calc")
    desc = ctx["total"] + 1
    entity_header(spec, ctx, 4, "account_name")
    put(spec, 4, 1, "account_id")
    for offset, text in enumerate(["statement", "is_order", "balance_sheet_line", "in_account_map"]):
        put(spec, 4, desc + offset, text)
    band(spec, 4, desc, desc + 3, "header")
    blocks, row = {}, 6
    for key, date_name in (("prior", "PriorDate"), ("fy", "FYDate")):
        date_row = row
        put(spec, row, 1, "Trial balance at")
        put(spec, row, 2, f"={date_name}", fmt=DATE)
        band(spec, row, 1, desc + 3, "section")
        first = row + 1
        for k in range(1, ctx["n_acc"] + 1):
            r = row + k
            put(spec, r, 1, f"=INDEX(data_chart_of_accounts[account_id],{k})")
            put(spec, r, 2, f"=INDEX(data_chart_of_accounts[account_name],{k})")
            for col in ctx["ents"]:
                c = letter(col)
                put(spec, r, col, f"=SUMIFS(data_trial_balances[amount_lc],data_trial_balances[entity_id],{c}$4,"
                                  f"data_trial_balances[period_end],$B${date_row},"
                                  f"data_trial_balances[account_id],$A{r})", fmt=AMOUNT)
            put(spec, r, desc, f"=INDEX(data_chart_of_accounts[statement],{k})")
            if key == "fy":
                put(spec, r, desc + 1, f'=IF({letter(desc)}{r}="IS",COUNTIF({letter(desc)}${first}:{letter(desc)}{r},"IS"),"")')
            put(spec, r, desc + 2, f'=IFERROR(INDEX(map_accounts[balance_sheet_line],MATCH($A{r},map_accounts[account_id],0)),"")')
            put(spec, r, desc + 3, f"=IF(ISNUMBER(MATCH($A{r},map_accounts[account_id],0)),1,0)", fmt=COUNT)
        last = row + ctx["n_acc"]
        total = per_entity(spec, ctx, last + 1, "Total (must be 0)",
                           lambda c, f=first, l=last: f"=SUM({c}{f}:{c}{l})", style="total")
        count = per_entity(spec, ctx, last + 2, "Rows in data_trial_balances for this entity and date",
                           lambda c, d=date_row: f"=COUNTIFS(data_trial_balances[entity_id],{c}$4,"
                                                 f"data_trial_balances[period_end],$B${d})", fmt=COUNT)
        blocks[key] = {"date": date_row, "first": first, "last": last, "total": total, "count": count}
        row = last + 4
    put(spec, row, 2, "Chart accounts found in the account map")
    put(spec, row, desc + 3, f"=SUM({letter(desc + 3)}{blocks['fy']['first']}:{letter(desc + 3)}{blocks['fy']['last']})",
        fmt=COUNT)
    ctx["rows"]["tb"] = {**blocks, "mapped": row, "desc": desc}
    widths(spec, {"A": 11, "B": 44, **{letter(c): 18 for c in ctx["ents"]}, letter(desc): 10,
                  letter(desc + 1): 9, letter(desc + 2): 34, letter(desc + 3): 14})
    spec["freeze"] = "C5"
    return spec


def tb_range(ctx: dict, key: str, column: str, absolute_col: bool = False) -> str:
    """Address of one column of a trial-balance block in 2_tb_lc."""
    block = ctx["rows"]["tb"][key]
    col = f"${column}" if absolute_col else column
    return ref("2_tb_lc", f"{col}${block['first']}:{col}${block['last']}")


def tb_account(ctx: dict, key: str, c: str, account: str) -> str:
    """Local-currency balance of one account for the entity column c at a balance-sheet date."""
    return f'SUMIFS({tb_range(ctx, key, c)},{tb_range(ctx, key, "A", True)},"{account}")'


def sheet_income(ctx: dict) -> dict:
    """3_is_usd: income statement in local currency (presentation sign) and at the average rate."""
    spec = sheet("3_is_usd", "Income statement translated at the average rate (ASC 830-30)",
                 "Income-statement accounts of the FY trial balance, in chart order. Presentation sign: revenue "
                 "and gains positive, expenses and losses negative (= minus the debit-positive balance).", "calc")
    entity_header(spec, ctx, 4, "line_item")
    put(spec, 4, 1, "account_id")
    rates, tb = ctx["rows"]["rates"], ctx["rows"]["tb"]["fy"]
    order = ref("2_tb_lc", f"${letter(ctx['rows']['tb']['desc'] + 1)}${tb['first']}:${letter(ctx['rows']['tb']['desc'] + 1)}${tb['last']}")
    section(spec, 6, "Local currency, presentation sign", ctx["note"])
    lc_first = 7
    for k in range(1, ctx["n_is"] + 1):
        r = 6 + k
        put(spec, r, 1, f"=INDEX({tb_range(ctx, 'fy', 'A', True)},MATCH({k},{order},0))")
        put(spec, r, 2, f"=INDEX({tb_range(ctx, 'fy', 'B', True)},MATCH({k},{order},0))")
        for col in ctx["ents"]:
            c = letter(col)
            put(spec, r, col, f"=-SUMIFS({tb_range(ctx, 'fy', c)},{tb_range(ctx, 'fy', 'A', True)},$A{r})", fmt=AMOUNT)
    lc_last = 6 + ctx["n_is"]
    ni_lc = per_entity(spec, ctx, lc_last + 1, "Net income (local currency)",
                       lambda c: f"=SUM({c}{lc_first}:{c}{lc_last})", style="total")
    avg = per_entity(spec, ctx, lc_last + 3, "Average rate (AVG)",
                     lambda c: f"={ref('1_rates', c + '$' + str(rates['avg']))}", fmt=RATE)
    section(spec, lc_last + 5, "USD at the average rate", ctx["note"])
    usd_first = lc_last + 6
    for k in range(ctx["n_is"]):
        r, src = usd_first + k, lc_first + k
        put(spec, r, 1, f"=A{src}")
        put(spec, r, 2, f"=B{src}")
        for col in ctx["ents"]:
            c = letter(col)
            put(spec, r, col, f"={c}{src}*{c}${avg}", fmt=AMOUNT)
    usd_last = usd_first + ctx["n_is"] - 1
    ni_usd = per_entity(spec, ctx, usd_last + 1, "Net income", lambda c: f"=SUM({c}{usd_first}:{c}{usd_last})",
                        style="total", note="Sum of the translated lines = net income (local) x AVG.")
    ctx["rows"]["is"] = {"lc_first": lc_first, "lc_last": lc_last, "ni_lc": ni_lc, "avg": avg,
                         "usd_first": usd_first, "usd_last": usd_last, "ni_usd": ni_usd}
    widths(spec, {"A": 11, "B": 44, **{letter(c): 18 for c in ctx["ents"]}, letter(ctx["note"]): 60})
    spec["freeze"] = "C5"
    return spec


def sheet_equity(ctx: dict) -> dict:
    """4_equity_usd: historical share capital, retained earnings, dividends and capital contributions."""
    spec = sheet("4_equity_usd", "Equity in USD: historical capital, retained earnings, dividends, contributions",
                 "Opening equity in USD as reported last year (credit shown positive). Dividends and capital "
                 "contributions at the spot rate of their event date (amount_usd column of data_equity_events).",
                 "calc")
    entity_header(spec, ctx, 4, "line_item")
    rows = {}
    section(spec, 6, "Opening equity in USD (data_opening_translated_equity)", ctx["note"])
    for offset, (key, label, component) in enumerate([
            ("sc0", "Opening share capital (historical USD)", "SHARE_CAPITAL"),
            ("re0", "Opening retained earnings (USD)", "RETAINED_EARNINGS"),
            ("cta0", "Opening cumulative translation adjustment (USD, debit = negative)", "CTA")]):
        rows[key] = per_entity(spec, ctx, 7 + offset, label,
                               lambda c, k=component: f'=-SUMIFS(data_opening_translated_equity[amount_usd],'
                                                      f'data_opening_translated_equity[entity_id],{c}$4,'
                                                      f'data_opening_translated_equity[component],"{k}")')
    section(spec, 11, "FY movements", ctx["note"])
    rows["ni"] = per_entity(spec, ctx, 12, "Net income (USD at the average rate)",
                            lambda c: f"={ref('3_is_usd', c + str(ctx['rows']['is']['ni_usd']))}")
    events = [("div_lc", "Dividends declared (local currency)", "amount", "entity_id", "DIVIDEND"),
              ("div_usd", "Dividends declared (USD at the declaration-date spot rate)", "amount_usd", "entity_id",
               "DIVIDEND"),
              ("con_lc", "Capital contributions received (local currency)", "amount", "entity_id",
               "CAPITAL_CONTRIBUTION"),
              ("con_usd", "Capital contributions received (USD at the contribution-date spot rate)", "amount_usd",
               "entity_id", "CAPITAL_CONTRIBUTION")]
    if ctx["turn"] >= 3:
        events.append(("paid_usd", "Capital contributed to subsidiaries (USD at the contribution-date spot rate)",
                       "amount_usd", "counterparty_entity_id", "CAPITAL_CONTRIBUTION"))
    row = 13
    for key, label, column, who, kind in events:
        rows[key] = per_entity(spec, ctx, row, label,
                               lambda c, col=column, w=who, k=kind: f'=SUMIFS(data_equity_events[{col}],'
                                                                    f'data_equity_events[{w}],{c}$4,'
                                                                    f'data_equity_events[event_type],"{k}")')
        row += 1
    section(spec, row + 1, "Closing equity in USD (the CTA is set in 5_bs_usd)", ctx["note"])
    rows["sc1"] = per_entity(spec, ctx, row + 2, "Closing share capital",
                             lambda c: f"={c}{rows['sc0']}+{c}{rows['con_usd']}",
                             note="Opening share capital + capital contributions received (USD at spot).")
    rows["re1"] = per_entity(spec, ctx, row + 3, "Closing retained earnings",
                             lambda c: f"={c}{rows['re0']}+{c}{rows['ni']}-{c}{rows['div_usd']}",
                             note="Opening retained earnings + net income - dividends (USD at spot).")
    ctx["rows"]["eq"] = rows
    widths(spec, {"A": 4, "B": 66, **{letter(c): 18 for c in ctx["ents"]}, letter(ctx["note"]): 64})
    spec["freeze"] = "C5"
    return spec


def sheet_balance(ctx: dict) -> dict:
    """5_bs_usd: balance sheets in local currency and translated at the closing rate, CTA as plug."""
    spec = sheet("5_bs_usd", "Balance sheets translated into USD (ASC 830-30, current-rate method)",
                 "Assets and liabilities at the closing rate of the balance-sheet date; share capital at historical "
                 "USD; retained earnings rolled forward in USD; the CTA is the amount that makes equity equal net "
                 "assets.", "calc")
    entity_header(spec, ctx, 4, "line_item")
    rates, eq, tb = ctx["rows"]["rates"], ctx["rows"]["eq"], ctx["rows"]["tb"]
    out, row = {}, 6
    for key, date_name, rate_key in (("prior", "PriorDate", "c0"), ("fy", "FYDate", "c1")):
        put(spec, row, 1, "Balance sheet at")
        put(spec, row, 2, f"={date_name}", fmt=DATE)
        band(spec, row, 1, ctx["note"], "section")
        rate_row = per_entity(spec, ctx, row + 1, f"Closing rate ({rate_key.upper()})",
                              lambda c, k=rate_key: f"={ref('1_rates', c + '$' + str(rates[k]))}", fmt=RATE)
        put(spec, row + 2, 2, "Local currency, presentation sign (assets, liabilities and equity positive)",
            style="italic")
        lc, r = {}, row + 3
        bs_col = f"${letter(tb['desc'] + 2)}"
        for line in ASSETS + LIABILITIES:
            sign = "" if line in ASSETS else "-"
            lc[line] = per_entity(spec, ctx, r, line,
                                  lambda c, s=sign, k=key: f"={s}SUMIFS({tb_range(ctx, k, c)},"
                                                           f"{ref('2_tb_lc', bs_col + '$' + str(tb[k]['first']) + ':' + bs_col + '$' + str(tb[k]['last']))},$B{{row}})")
            for col in ctx["ents"]:
                spec["cells"][(r, col)] = spec["cells"][(r, col)].replace("{row}", str(r))
            r += 1
        put(spec, r, 2, "USD (local currency x closing rate)", style="italic")
        r += 1
        usd = {}
        for line in ASSETS:
            usd[line] = per_entity(spec, ctx, r, line, lambda c, src=lc[line], rr=rate_row: f"={c}{src}*{c}${rr}")
            r += 1
        usd["Total assets"] = per_entity(spec, ctx, r, "Total assets",
                                         lambda c, a=usd[ASSETS[0]], b=r - 1: f"=SUM({c}{a}:{c}{b})", style="total")
        r += 1
        for line in LIABILITIES:
            usd[line] = per_entity(spec, ctx, r, line, lambda c, src=lc[line], rr=rate_row: f"={c}{src}*{c}${rr}")
            r += 1
        usd["Total liabilities"] = per_entity(spec, ctx, r, "Total liabilities",
                                              lambda c, a=usd[LIABILITIES[0]], b=r - 1: f"=SUM({c}{a}:{c}{b})",
                                              style="total")
        r += 1
        sc_key, re_key = ("sc0", "re0") if key == "prior" else ("sc1", "re1")
        usd["Share capital"] = per_entity(spec, ctx, r, "Share capital",
                                          lambda c, k=sc_key: f"={ref('4_equity_usd', c + str(eq[k]))}")
        usd["Retained earnings"] = per_entity(spec, ctx, r + 1, "Retained earnings",
                                              lambda c, k=re_key: f"={ref('4_equity_usd', c + str(eq[k]))}")
        usd["Cumulative translation adjustment"] = per_entity(
            spec, ctx, r + 2, "Cumulative translation adjustment",
            lambda c, u=usd: f"={c}{u['Total assets']}-{c}{u['Total liabilities']}-{c}{u['Share capital']}"
                             f"-{c}{u['Retained earnings']}",
            note="Balancing figure: total assets - total liabilities - share capital - retained earnings.")
        usd["Total equity"] = per_entity(spec, ctx, r + 3, "Total equity",
                                         lambda c, a=r, b=r + 2: f"=SUM({c}{a}:{c}{b})", style="total")
        usd["Total liabilities and equity"] = per_entity(
            spec, ctx, r + 4, "Total liabilities and equity",
            lambda c, u=usd: f"={c}{u['Total liabilities']}+{c}{u['Total equity']}", style="total")
        out[key] = usd
        row = r + 6
    ctx["rows"]["bs"] = out
    widths(spec, {"A": 16, "B": 44, **{letter(c): 18 for c in ctx["ents"]}, letter(ctx["note"]): 80})
    spec["freeze"] = "C5"
    return spec


def sheet_cta(ctx: dict) -> dict:
    """6_cta_bridge: analytical roll-forward of the CTA against the balancing figure."""
    spec = sheet("6_cta_bridge", "CTA roll-forward: analytical bridge vs balancing figure",
                 "CTA(FY) = CTA(prior) + net assets(prior, local) x (C1 - C0) + net income(local) x (C1 - AVG) "
                 "- dividends x (C1 - spot) + contributions x (C1 - spot).", "calc")
    entity_header(spec, ctx, 4, "line_item")
    rates, eq, isr = ctx["rows"]["rates"], ctx["rows"]["eq"], ctx["rows"]["is"]
    rt = lambda c, k: ref("1_rates", f"{c}${rates[k]}")  # noqa: E731
    e = lambda c, k: ref("4_equity_usd", f"{c}{eq[k]}")  # noqa: E731
    rows = {"open": per_entity(spec, ctx, 6, "Opening CTA", lambda c: f"={e(c, 'cta0')}")}
    rows["na0"] = per_entity(spec, ctx, 7, "Net assets at opening (local currency)",
                             lambda c: f"=-({tb_account(ctx, 'prior', c, '3000')}+{tb_account(ctx, 'prior', c, '3100')})",
                             note="Minus the share capital (3000) and retained earnings (3100) balances at PriorDate.")
    rows["na_fx"] = per_entity(spec, ctx, 8, "Net assets at opening x (C1 - C0)",
                               lambda c: f"={c}{rows['na0']}*({rt(c, 'c1')}-{rt(c, 'c0')})")
    rows["ni"] = per_entity(spec, ctx, 9, "Net income (local currency)",
                            lambda c: f"={ref('3_is_usd', c + str(isr['ni_lc']))}")
    rows["ni_fx"] = per_entity(spec, ctx, 10, "Net income x (C1 - average)",
                               lambda c: f"={c}{rows['ni']}*({rt(c, 'c1')}-{rt(c, 'avg')})")
    rows["div_fx"] = per_entity(spec, ctx, 11, "Dividend x (C1 - spot)",
                                lambda c: f"=-({rt(c, 'c1')}*{e(c, 'div_lc')}-{e(c, 'div_usd')})",
                                note="-(dividends in local currency x C1 - dividends in USD at spot).")
    rows["con_fx"] = per_entity(spec, ctx, 12, "Capital contribution x (C1 - spot)",
                                lambda c: f"={rt(c, 'c1')}*{e(c, 'con_lc')}-{e(c, 'con_usd')}",
                                note="Contributions in local currency x C1 - contributions in USD at spot.")
    rows["bridge"] = per_entity(spec, ctx, 13, "Closing CTA (analytical bridge)",
                                lambda c: f"={c}{rows['open']}+{c}{rows['na_fx']}+{c}{rows['ni_fx']}"
                                          f"+{c}{rows['div_fx']}+{c}{rows['con_fx']}", style="total")
    rows["plug"] = per_entity(spec, ctx, 14, "Closing CTA (balancing figure)",
                              lambda c: f"={ref('5_bs_usd', c + str(ctx['rows']['bs']['fy']['Cumulative translation adjustment']))}")
    rows["diff"] = per_entity(spec, ctx, 15, "Difference (must be 0)", lambda c: f"={c}{rows['bridge']}-{c}{rows['plug']}",
                              style="italic")
    ctx["rows"]["cta"] = rows
    widths(spec, {"A": 4, "B": 44, **{letter(c): 18 for c in ctx["ents"]}, letter(ctx["note"]): 80})
    spec["freeze"] = "C5"
    return spec


def sheet_elims(ctx: dict) -> dict:
    """7_elims: elimination amounts and the elimination entries (debit +, credit -)."""
    spec = sheet("7_elims", "Intercompany eliminations (ASC 810)",
                 "Amounts from the translated entities and from the intercompany and event files, then the five "
                 "eliminations of the turn-2 prompt as journal entries (debit +, credit -).", "calc")
    bs, rates = ctx["rows"]["bs"], ctx["rows"]["rates"]
    ent = f"{letter(ctx['ents'][0])}{{r}}:{letter(ctx['ents'][-1])}{{r}}"
    parent = ref("1_rates", f"${letter(ctx['ents'][0])}${rates['parent']}:${letter(ctx['ents'][-1])}${rates['parent']}")
    put(spec, 4, 2, "Amount (USD)")
    put(spec, 4, 3, "=PriorDate", fmt=DATE)
    put(spec, 4, 4, "=FYDate", fmt=DATE)
    band(spec, 4, 1, 5, "header")
    amounts = {}
    rows = [("inv", "Investment in subsidiaries (sum of the entities)", "both",
             lambda k: f"=SUM({ref('5_bs_usd', ent.format(r=bs[k]['Investment in subsidiaries']))})"),
            ("sub_sc", "Share capital of the subsidiaries (historical USD, entities with is_parent = N)", "both",
             lambda k: f'=SUMIFS({ref("5_bs_usd", ent.format(r=bs[k]["Share capital"]))},{parent},"N")'),
            ("loan_r", "Intercompany loan receivable (sum of the entities)", "both",
             lambda k: f"=SUM({ref('5_bs_usd', ent.format(r=bs[k]['Intercompany loan receivable']))})"),
            ("loan_p", "Intercompany loan payable (sum of the entities)", "both",
             lambda k: f"=SUM({ref('5_bs_usd', ent.format(r=bs[k]['Intercompany loan payable']))})"),
            ("sales", "Intercompany sales of goods (data_intercompany_transactions, USD at the average rate)", "fy",
             lambda k: '=SUMIFS(data_intercompany_transactions[amount_usd],'
                       'data_intercompany_transactions[transaction_type],"SALE_OF_GOODS")'),
            ("interest", "Intercompany interest (data_intercompany_transactions, USD at the average rate)", "fy",
             lambda k: '=SUMIFS(data_intercompany_transactions[amount_usd],'
                       'data_intercompany_transactions[transaction_type],"INTEREST")'),
            ("ic_div", "Intercompany dividends (data_equity_events with a counterparty, USD at spot)", "fy",
             lambda k: '=SUMIFS(data_equity_events[amount_usd],data_equity_events[event_type],"DIVIDEND",'
                       'data_equity_events[counterparty_entity_id],"<>")'),
            ("ext_div", "Dividends to external shareholders (no counterparty, USD at spot)", "fy",
             lambda k: '=SUMIFS(data_equity_events[amount_usd],data_equity_events[event_type],"DIVIDEND",'
                       'data_equity_events[counterparty_entity_id],"")')]
    for offset, (key, label, dates, formula) in enumerate(rows):
        r = 5 + offset
        put(spec, r, 2, label)
        if dates == "both":
            put(spec, r, 3, formula("prior"), fmt=AMOUNT)
        put(spec, r, 4, formula("fy"), fmt=AMOUNT)
        amounts[key] = r
    head = 5 + len(rows) + 1
    section(spec, head, "Elimination entries (debit +, credit -)", 5)
    for col, text in enumerate(["period_end", "elimination", "line_item", "amount_usd"], start=1):
        put(spec, head + 1, col, text)
    band(spec, head + 1, 1, 4, "header")
    band(spec, head + 1, 4, 4, "right")
    a = lambda key, col: f"={'-' if col.startswith('-') else ''}{col.lstrip('-')}{amounts[key]}"  # noqa: E731
    entries = []
    for key, date_name, col in (("prior", "PriorDate", "C"), ("fy", "FYDate", "D")):
        entries += [(key, date_name, "Investment in subsidiaries vs share capital", "Share capital", a("sub_sc", col)),
                    (key, date_name, "Investment in subsidiaries vs share capital", "Investment in subsidiaries",
                     a("inv", "-" + col)),
                    (key, date_name, "Intercompany loan", "Intercompany loan payable", a("loan_p", col)),
                    (key, date_name, "Intercompany loan", "Intercompany loan receivable", a("loan_r", "-" + col))]
    entries += [("fy", "FYDate", "Intercompany sales of goods", "Revenue - intercompany", a("sales", "D")),
                ("fy", "FYDate", "Intercompany sales of goods", "Cost of goods sold", a("sales", "-D")),
                ("fy", "FYDate", "Intercompany interest", "Interest income - intercompany", a("interest", "D")),
                ("fy", "FYDate", "Intercompany interest", "Interest expense - intercompany", a("interest", "-D")),
                ("fy", "FYDate", "Intercompany dividends", "Dividend income - intercompany", a("ic_div", "D")),
                ("fy", "FYDate", "Intercompany dividends", "Dividends declared", a("ic_div", "-D"))]
    first = head + 2
    for offset, (key, date_name, elimination, line, formula) in enumerate(entries):
        r = first + offset
        put(spec, r, 1, f"={date_name}", fmt=DATE)
        put(spec, r, 2, elimination)
        put(spec, r, 3, line)
        put(spec, r, 4, formula, fmt=AMOUNT)
    last = first + len(entries) - 1
    ctx["rows"]["elims"] = {"amounts": amounts, "first": first, "last": last, "entries": entries}
    widths(spec, {"A": 12, "B": 84, "C": 32, "D": 18, "E": 4})
    return spec


def elim_sum(ctx: dict, line_cell: str, date_cell: str) -> str:
    """SUMIFS of the elimination entries for one line item and date."""
    e = ctx["rows"]["elims"]
    rng = lambda col: ref("7_elims", f"${col}${e['first']}:${col}${e['last']}")  # noqa: E731
    return f"SUMIFS({rng('D')},{rng('C')},{line_cell},{rng('A')},{date_cell})"


def sheet_cons_is(ctx: dict) -> dict:
    """8_cons_is: consolidation worksheet of the income statement, then the consolidated lines."""
    spec = sheet("8_cons_is", "Consolidation worksheet: income statement of the FY (USD)",
                 "Entities at the average rate, total, eliminations (presentation sign = minus the debit-positive "
                 "entry), consolidated; then the consolidated lines of the turn-2 prompt via the account map.",
                 "calc")
    tot, elim, cons, line_col = ctx["total"], ctx["total"] + 1, ctx["total"] + 2, ctx["total"] + 3
    entity_header(spec, ctx, 4, "line_item", ["Total", "Eliminations", "Consolidated", "consolidated_line"])
    put(spec, 4, 1, "account_id")
    isr = ctx["rows"]["is"]
    first = 6
    for k in range(ctx["n_is"]):
        r, src = first + k, isr["usd_first"] + k
        put(spec, r, 1, f"={ref('3_is_usd', '$A' + str(src))}")
        put(spec, r, 2, f"={ref('3_is_usd', '$B' + str(src))}")
        for col in ctx["ents"]:
            put(spec, r, col, f"={ref('3_is_usd', letter(col) + str(src))}", fmt=AMOUNT)
        put(spec, r, tot, f"=SUM({letter(ctx['ents'][0])}{r}:{letter(ctx['ents'][-1])}{r})", fmt=AMOUNT)
        put(spec, r, elim, f"=-{elim_sum(ctx, '$B' + str(r), 'FYDate')}", fmt=AMOUNT)
        put(spec, r, cons, f"={letter(tot)}{r}+{letter(elim)}{r}", fmt=AMOUNT)
        put(spec, r, line_col, f"=INDEX(map_accounts[consolidated_line],MATCH($A{r},map_accounts[account_id],0))")
    last = first + ctx["n_is"] - 1
    ni = last + 1
    put(spec, ni, 2, "Net income")
    for col in ctx["ents"] + [tot, elim, cons]:
        put(spec, ni, col, f"=SUM({letter(col)}{first}:{letter(col)}{last})", fmt=AMOUNT)
    band(spec, ni, 2, cons, "total")
    section(spec, ni + 2, "Consolidated income statement (turn-2 line items)", line_col)
    lines, r = {}, ni + 3
    K, L = letter(cons), letter(line_col)
    for line in CONS_IS:
        put(spec, r, 2, line)
        put(spec, r, cons, f"=SUMIFS(${K}${first}:${K}${last},${L}${first}:${L}${last},$B{r})", fmt=AMOUNT)
        lines[line] = r
        r += 1
    put(spec, r, 2, "Net income")
    put(spec, r, cons, f"=SUM({K}{lines[CONS_IS[0]]}:{K}{r - 1})", fmt=AMOUNT)
    band(spec, r, 2, cons, "total")
    lines["Net income"] = r
    put(spec, r + 2, 2, "Accounts mapped to (eliminated) left after the eliminations (must be 0)", style="italic")
    put(spec, r + 2, cons, f'=SUMIFS(${K}${first}:${K}${last},${L}${first}:${L}${last},"(eliminated)")', fmt=AMOUNT)
    ctx["rows"]["cons_is"] = {"first": first, "last": last, "ni_row": ni, "lines": lines, "left": r + 2,
                              "tot": tot, "cons": cons}
    widths(spec, {"A": 11, "B": 60, **{letter(c): 18 for c in ctx["ents"] + [tot, elim, cons]}, L: 40})
    spec["freeze"] = "C5"
    return spec


def sheet_cons_bs(ctx: dict) -> dict:
    """9_cons_bs: consolidation worksheet of the balance sheets and the consolidated balance sheets."""
    spec = sheet("9_cons_bs", "Consolidation worksheet: balance sheets (USD)",
                 "Entities, total, eliminations (assets: + the entry; liabilities and equity: - the entry), "
                 "consolidated; the CTA is presented as accumulated other comprehensive income.", "calc")
    tot, elim, cons = ctx["total"], ctx["total"] + 1, ctx["total"] + 2
    entity_header(spec, ctx, 4, "line_item", ["Total", "Eliminations", "Consolidated"])
    bs = ctx["rows"]["bs"]
    first_c, last_c = letter(ctx["ents"][0]), letter(ctx["ents"][-1])
    T, J, K = letter(tot), letter(elim), letter(cons)
    out, row = {}, 6
    order = ASSETS + ["Total assets"] + LIABILITIES + ["Total liabilities", "Share capital", "Retained earnings",
                                                       "Cumulative translation adjustment", "Total equity",
                                                       "Total liabilities and equity"]
    for key, date_name in (("prior", "PriorDate"), ("fy", "FYDate")):
        put(spec, row, 1, "Balance sheet at")
        put(spec, row, 2, f"={date_name}", fmt=DATE)
        band(spec, row, 1, cons, "section")
        date_cell = f"$B${row}"
        lines, r = {}, row + 1
        for line in order:
            lines[line] = r
            r += 1
        for line in order:
            r = lines[line]
            put(spec, r, 2, line)
            for col in ctx["ents"]:
                put(spec, r, col, f"={ref('5_bs_usd', letter(col) + str(bs[key][line]))}", fmt=AMOUNT)
            put(spec, r, tot, f"=SUM({first_c}{r}:{last_c}{r})", fmt=AMOUNT)
            if line == "Total assets":
                put(spec, r, elim, f"=SUM({J}{lines[ASSETS[0]]}:{J}{lines[ASSETS[-1]]})", fmt=AMOUNT)
                put(spec, r, cons, f"=SUM({K}{lines[ASSETS[0]]}:{K}{lines[ASSETS[-1]]})", fmt=AMOUNT)
            elif line == "Total liabilities":
                put(spec, r, elim, f"=SUM({J}{lines[LIABILITIES[0]]}:{J}{lines[LIABILITIES[-1]]})", fmt=AMOUNT)
                put(spec, r, cons, f"=SUM({K}{lines[LIABILITIES[0]]}:{K}{lines[LIABILITIES[-1]]})", fmt=AMOUNT)
            elif line == "Total equity":
                for col in (elim, cons):
                    c = letter(col)
                    put(spec, r, col, f"=SUM({c}{lines['Share capital']}:{c}{lines['Cumulative translation adjustment']})",
                        fmt=AMOUNT)
            elif line == "Total liabilities and equity":
                for col in (elim, cons):
                    c = letter(col)
                    put(spec, r, col, f"={c}{lines['Total liabilities']}+{c}{lines['Total equity']}", fmt=AMOUNT)
            else:
                sign = "" if line in ASSETS else "-"
                put(spec, r, elim, f"={sign}{elim_sum(ctx, '$B' + str(r), date_cell)}", fmt=AMOUNT)
                put(spec, r, cons, f"={T}{r}+{J}{r}", fmt=AMOUNT)
            if line.startswith("Total"):
                band(spec, r, 2, cons, "total")
        r = lines["Total liabilities and equity"] + 2
        put(spec, r, 2, "Consolidated balance sheet (turn-2 line items)", style="italic")
        r += 1
        cons_rows = {}
        source = {"Accumulated other comprehensive income": "Cumulative translation adjustment"}
        for line in CONS_ASSETS + ["Total assets"] + CONS_LIABILITIES + ["Total liabilities", "Share capital",
                                                                          "Retained earnings",
                                                                          "Accumulated other comprehensive income",
                                                                          "Total equity", "Total liabilities and equity"]:
            put(spec, r, 2, line)
            if line == "Total assets":
                formula = f"=SUM({K}{cons_rows[CONS_ASSETS[0]]}:{K}{r - 1})"
            elif line == "Total liabilities":
                formula = f"=SUM({K}{cons_rows[CONS_LIABILITIES[0]]}:{K}{r - 1})"
            elif line == "Total equity":
                formula = f"=SUM({K}{cons_rows['Share capital']}:{K}{r - 1})"
            elif line == "Total liabilities and equity":
                formula = f"={K}{cons_rows['Total liabilities']}+{K}{cons_rows['Total equity']}"
            else:
                formula = f"={K}{lines[source.get(line, line)]}"
            put(spec, r, cons, formula, fmt=AMOUNT)
            if line.startswith("Total"):
                band(spec, r, 2, cons, "total")
            cons_rows[line] = r
            r += 1
        put(spec, r + 1, 2, "Eliminated lines left after consolidation (must be 0)", style="italic")
        put(spec, r + 1, cons, f"={K}{lines['Investment in subsidiaries']}+{K}{lines['Intercompany loan receivable']}"
                               f"+{K}{lines['Intercompany loan payable']}", fmt=AMOUNT)
        out[key] = {"lines": lines, "cons": cons_rows, "left": r + 1, "date": row}
        row = r + 4
    ctx["rows"]["cons_bs"] = out
    widths(spec, {"A": 16, "B": 52, **{letter(c): 18 for c in ctx["ents"] + [tot, elim, cons]}})
    spec["freeze"] = "C5"
    return spec


def sheet_equity_rf(ctx: dict) -> dict:
    """10_equity_rf: consolidated equity roll-forward (statement of changes in equity)."""
    spec = sheet("10_equity_rf", "Consolidated statement of changes in equity (equity roll-forward, USD)",
                 "Opening and closing balances from the consolidated balance sheets; net income from 8_cons_is; "
                 "dividends to external shareholders at spot; OCI = change in accumulated other comprehensive income.",
                 "calc")
    put(spec, 4, 2, "line_item")
    for col, text in enumerate(EQUITY_COMPONENTS, start=3):
        put(spec, 4, col, text)
    band(spec, 4, 1, 6, "header")
    band(spec, 4, 3, 6, "right")
    cbs, cis, el = ctx["rows"]["cons_bs"], ctx["rows"]["cons_is"], ctx["rows"]["elims"]
    K = letter(ctx["rows"]["cons_is"]["cons"])
    bal = lambda key, line: ref("9_cons_bs", f"{K}{cbs[key]['cons'][line]}")  # noqa: E731
    cells = {
        "Opening balance": [f"={bal('prior', c)}" for c in EQUITY_COMPONENTS[:3]],
        "Net income": ["=0", f"={ref('8_cons_is', K + str(cis['lines']['Net income']))}", "=0"],
        "Dividends declared": ["=0", f"=-{ref('7_elims', 'D' + str(el['amounts']['ext_div']))}", "=0"],
        "Other comprehensive income": ["=0", "=0", f"={bal('fy', EQUITY_COMPONENTS[2])}-{bal('prior', EQUITY_COMPONENTS[2])}"],
        "Closing balance": [f"={bal('fy', c)}" for c in EQUITY_COMPONENTS[:3]],
    }
    rows = {}
    for offset, line in enumerate(EQUITY_LINES):
        r = 5 + offset
        put(spec, r, 2, line)
        for col, formula in enumerate(cells[line], start=3):
            put(spec, r, col, formula, fmt=AMOUNT)
        put(spec, r, 6, f"=SUM(C{r}:E{r})", fmt=AMOUNT)
        rows[line] = r
    band(spec, rows["Closing balance"], 2, 6, "total")
    r = rows["Closing balance"] + 2
    put(spec, r, 2, "Opening + movements - closing (must be 0)", style="italic")
    for col in range(3, 7):
        c = letter(col)
        put(spec, r, col, f"=SUM({c}5:{c}8)-{c}9", fmt=AMOUNT)
    ctx["rows"]["eq_rf"] = {"lines": rows, "tie": r}
    widths(spec, {"A": 4, "B": 44, "C": 20, "D": 20, "E": 24, "F": 20})
    return spec


def sheet_cf_entity(ctx: dict) -> dict:
    """11_cf_entity: indirect cash flows by entity in local currency and USD, and the FX effect on cash."""
    spec = sheet("11_cf_entity", "Cash flows by entity: local currency, USD and the FX effect on cash (ASC 830-230)",
                 "Flows that occur evenly in the year at AVG; dividends and contributions at the spot rate of their "
                 "date; the FX effect on cash is closing cash at C1 - opening cash at C0 - translated flows, proved "
                 "by the analytical formula of ASC 830-230-45-1.", "calc")
    entity_header(spec, ctx, 4, "line_item")
    rates, eq, isr = ctx["rows"]["rates"], ctx["rows"]["eq"], ctx["rows"]["is"]
    rt = lambda c, k: ref("1_rates", f"{c}${rates[k]}")  # noqa: E731
    e = lambda c, k: ref("4_equity_usd", f"{c}{eq[k]}")  # noqa: E731
    ppe = lambda c, comp, move: (f'SUMIFS(data_ppe_rollforward_lc[amount_lc],data_ppe_rollforward_lc[entity_id],{c}$4,'  # noqa: E731
                                 f'data_ppe_rollforward_lc[component],"{comp}",data_ppe_rollforward_lc[movement],"{move}")')
    rows = {}
    section(spec, 6, "Balance changes in local currency (FY - prior, debit +)", ctx["note"])
    r = 7
    for account in ("1000", "1100", "1200", "1700", "2000", "2100", "2500", "2700"):
        put(spec, r, 1, account, fmt=TEXT)
        put(spec, r, 2, f'="Change in account "&$A{r}&" "&INDEX(data_chart_of_accounts[account_name],'
                        f'MATCH($A{r},data_chart_of_accounts[account_id],0))')
        for col in ctx["ents"]:
            c = letter(col)
            put(spec, r, col, f"={tb_account(ctx, 'fy', c, account)}-{tb_account(ctx, 'prior', c, account)}", fmt=AMOUNT)
        rows["d" + account] = r
        r += 1
    rows["cash0"] = per_entity(spec, ctx, r, "Cash at PriorDate (local currency)",
                               lambda c: f"={tb_account(ctx, 'prior', c, '1000')}")
    rows["cash1"] = per_entity(spec, ctx, r + 1, "Cash at FYDate (local currency)",
                               lambda c: f"={tb_account(ctx, 'fy', c, '1000')}")
    r += 3
    section(spec, r, "Cash flows in local currency", ctx["note"])
    r += 1
    lc = {}
    lc["Net income"] = per_entity(spec, ctx, r, "Net income", lambda c: f"={ref('3_is_usd', c + str(isr['ni_lc']))}")
    lc["Depreciation expense"] = per_entity(spec, ctx, r + 1, "Depreciation expense",
                                            lambda c: f"=-{ppe(c, 'ACCUMULATED_DEPRECIATION', 'DEPRECIATION')}",
                                            note="Minus the DEPRECIATION movement of the PP&E sub-ledger (non-cash).")
    lc["Other non-cash items"] = per_entity(spec, ctx, r + 2, "Other non-cash items",
                                            lambda c: f"=-{c}{rows['d2700']}-{c}{rows['d1700']}",
                                            note="Remeasurement of the USD intercompany loan (account 7200, non-cash): "
                                                 "change in the loan balances, whose principal did not move.")
    r += 3
    for account, label in WORKING_CAPITAL:
        lc[label] = per_entity(spec, ctx, r, label, lambda c, a=account: f"=-{c}{rows['d' + a]}")
        r += 1
    lc["Capital expenditures"] = per_entity(spec, ctx, r, "Capital expenditures",
                                            lambda c: f"=-{ppe(c, 'GROSS', 'ADDITIONS')}",
                                            note="Minus the ADDITIONS of the sub-ledger (paid in cash when incurred).")
    lc["Proceeds from (repayment of) long-term debt"] = per_entity(
        spec, ctx, r + 1, "Proceeds from (repayment of) long-term debt", lambda c: f"=-{c}{rows['d2500']}")
    avg_first, avg_last = lc["Net income"], r + 1
    rows["lc_avg"] = per_entity(spec, ctx, r + 2, "Flows that occur evenly in the year (local currency)",
                                lambda c: f"=SUM({c}{avg_first}:{c}{avg_last})", style="total")
    rows["lc_div"] = per_entity(spec, ctx, r + 3, "Dividends paid (local currency)", lambda c: f"=-{e(c, 'div_lc')}")
    rows["lc_con"] = per_entity(spec, ctx, r + 4, "Capital contributions received (local currency)",
                                lambda c: f"={e(c, 'con_lc')}")
    rows["lc_paid"] = per_entity(spec, ctx, r + 5, "Capital contributed to subsidiaries (USD at spot / AVG)",
                                 lambda c: f"=-{e(c, 'paid_usd')}/{rt(c, 'avg')}",
                                 note="The USD paid by the parent, expressed in its functional currency at AVG.")
    rows["lc_explained"] = per_entity(spec, ctx, r + 6, "Change in cash explained (local currency)",
                                      lambda c: f"={c}{rows['lc_avg']}+{c}{rows['lc_div']}+{c}{rows['lc_con']}"
                                                f"+{c}{rows['lc_paid']}", style="total")
    rows["lc_actual"] = per_entity(spec, ctx, r + 7, "Change in cash in the trial balances (local currency)",
                                   lambda c: f"={c}{rows['d1000']}")
    rows["lc_diff"] = per_entity(spec, ctx, r + 8, "Difference (must be 0)",
                                 lambda c: f"={c}{rows['lc_explained']}-{c}{rows['lc_actual']}", style="italic")
    r += 10
    section(spec, r, "Cash flows in USD", ctx["note"])
    r += 1
    usd = {"Net income": per_entity(spec, ctx, r, "Net income",
                                    lambda c: f"={ref('3_is_usd', c + str(isr['ni_usd']))}",
                                    note="Net income in USD (every income-statement line at AVG).")}
    r += 1
    for label in list(lc)[1:]:
        usd[label] = per_entity(spec, ctx, r, label, lambda c, src=lc[label]: f"={c}{src}*{rt(c, 'avg')}")
        r += 1
    rows["usd_div"] = per_entity(spec, ctx, r, "Dividends paid (USD at spot)", lambda c: f"=-{e(c, 'div_usd')}")
    rows["usd_con"] = per_entity(spec, ctx, r + 1, "Capital contributions received (USD at spot)",
                                 lambda c: f"={e(c, 'con_usd')}")
    rows["usd_paid"] = per_entity(spec, ctx, r + 2, "Capital contributed to subsidiaries (USD at spot)",
                                  lambda c: f"=-{e(c, 'paid_usd')}")
    rows["usd_flows"] = per_entity(spec, ctx, r + 3, "Translated cash flows (USD)",
                                   lambda c, a=usd["Net income"], b=r + 2: f"=SUM({c}{a}:{c}{b})", style="total")
    rows["usd_cash0"] = per_entity(spec, ctx, r + 4, "Cash at PriorDate x C0",
                                   lambda c: f"={c}{rows['cash0']}*{rt(c, 'c0')}")
    rows["usd_cash1"] = per_entity(spec, ctx, r + 5, "Cash at FYDate x C1", lambda c: f"={c}{rows['cash1']}*{rt(c, 'c1')}")
    rows["fx"] = per_entity(spec, ctx, r + 6, FX_LINE,
                            lambda c: f"={c}{rows['usd_cash1']}-{c}{rows['usd_cash0']}-{c}{rows['usd_flows']}",
                            style="total", note="Closing cash in USD - opening cash in USD - translated cash flows.")
    r += 8
    section(spec, r, "Analytical FX effect on cash (ASC 830-230-45-1)", ctx["note"])
    rows["an_open"] = per_entity(spec, ctx, r + 1, "Opening cash x (C1 - C0)",
                                 lambda c: f"={c}{rows['cash0']}*({rt(c, 'c1')}-{rt(c, 'c0')})")
    rows["an_avg"] = per_entity(spec, ctx, r + 2, "Average-rate flows x (C1 - average)",
                                lambda c: f"=({c}{rows['lc_avg']}+{c}{rows['lc_paid']})*({rt(c, 'c1')}-{rt(c, 'avg')})")
    rows["an_spot"] = per_entity(spec, ctx, r + 3, "Spot-rate flows x (C1 - spot)",
                                 lambda c: f"=({c}{rows['lc_div']}+{c}{rows['lc_con']})*{rt(c, 'c1')}"
                                           f"-({c}{rows['usd_div']}+{c}{rows['usd_con']})",
                                 note="Spot-date flows in local currency x C1 - the same flows in USD at spot.")
    rows["an_total"] = per_entity(spec, ctx, r + 4, "FX effect (analytical)",
                                  lambda c: f"=SUM({c}{r + 1}:{c}{r + 3})", style="total")
    rows["an_diff"] = per_entity(spec, ctx, r + 5, "Difference to the FX effect above (must be 0)",
                                 lambda c: f"={c}{rows['an_total']}-{c}{rows['fx']}", style="italic")
    ctx["rows"]["cf"] = {**rows, "lc": lc, "usd": usd}
    widths(spec, {"A": 8, "B": 60, **{letter(c): 18 for c in ctx["ents"]}, letter(ctx["note"]): 90})
    spec["freeze"] = "C5"
    return spec


def sheet_cons_cf(ctx: dict) -> dict:
    """12_cons_cf: consolidated statement of cash flows."""
    spec = sheet("12_cons_cf", "Consolidated statement of cash flows of the FY (indirect method, ASC 230, ASC 830-230)",
                 "Net income from 8_cons_is; every other operating, investing and debt line is the sum of the entity "
                 "lines in USD (intercompany sales, interest, dividends and contributions net to zero in the group); "
                 "dividends to external shareholders at spot; the FX effect is the sum of the entity effects.", "calc")
    for col, text in enumerate(["section", "line_item", "amount_usd", "how it is computed"], start=1):
        put(spec, 4, col, text)
    band(spec, 4, 1, 4, "header")
    band(spec, 4, 3, 3, "right")
    cf, cis, cbs, el = ctx["rows"]["cf"], ctx["rows"]["cons_is"], ctx["rows"]["cons_bs"], ctx["rows"]["elims"]
    K = letter(cis["cons"])
    span = lambda r: ref("11_cf_entity", f"{letter(ctx['ents'][0])}{r}:{letter(ctx['ents'][-1])}{r}")  # noqa: E731
    rows, r = {}, 5

    def line(sec: str, label: str, formula: str, how: str, total: bool = False) -> None:
        """Write one statement line."""
        nonlocal r
        put(spec, r, 1, sec)
        put(spec, r, 2, label)
        put(spec, r, 3, formula, fmt=AMOUNT)
        put(spec, r, 4, how, style="note")
        if total:
            band(spec, r, 1, 3, "total")
        rows[label] = r
        r += 1

    line("Operating", "Net income", f"={ref('8_cons_is', K + str(cis['lines']['Net income']))}",
         "Consolidated net income (8_cons_is).")
    for label in ("Depreciation expense", "Other non-cash items") + tuple(lbl for _, lbl in WORKING_CAPITAL):
        line("Operating", label, f"=SUM({span(cf['usd'][label])})", "Sum of the entities (11_cf_entity, USD at AVG).")
    line("Operating", "Net cash from operating activities", f"=SUM(C{rows['Net income']}:C{r - 1})",
         "Sum of the operating lines.", total=True)
    line("Investing", "Capital expenditures", f"=SUM({span(cf['usd']['Capital expenditures'])})",
         "Sub-ledger additions of each entity at AVG.")
    line("Investing", "Net cash used in investing activities", f"=C{rows['Capital expenditures']}",
         "Sum of the investing lines.", total=True)
    line("Financing", "Proceeds from (repayment of) long-term debt",
         f"=SUM({span(cf['usd']['Proceeds from (repayment of) long-term debt'])})",
         "Change in each entity's long-term debt in local currency, at AVG.")
    line("Financing", "Dividends paid to shareholders", f"=-{ref('7_elims', 'D' + str(el['amounts']['ext_div']))}",
         "Dividends to external shareholders at spot (7_elims).")
    line("Financing", "Net cash from financing activities",
         f"=C{rows['Proceeds from (repayment of) long-term debt']}+C{rows['Dividends paid to shareholders']}",
         "Sum of the financing lines.", total=True)
    line("Reconciliation", FX_LINE, f"=SUM({span(cf['fx'])})", "Sum of the entity FX effects on cash (11_cf_entity).")
    line("Reconciliation", "Net change in cash and cash equivalents",
         f"=C{rows['Net cash from operating activities']}+C{rows['Net cash used in investing activities']}"
         f"+C{rows['Net cash from financing activities']}+C{rows[FX_LINE]}",
         "Operating + investing + financing + FX effect.", total=True)
    line("Reconciliation", "Cash and cash equivalents at beginning of year",
         f"={ref('9_cons_bs', K + str(cbs['prior']['cons']['Cash and cash equivalents']))}",
         "Consolidated balance sheet at PriorDate.")
    line("Reconciliation", "Cash and cash equivalents at end of year",
         f"={ref('9_cons_bs', K + str(cbs['fy']['cons']['Cash and cash equivalents']))}",
         "Consolidated balance sheet at FYDate.")
    r += 1
    put(spec, r, 2, "Beginning + net change - end of year (must be 0)", style="italic")
    put(spec, r, 3, f"=C{rows['Cash and cash equivalents at beginning of year']}"
                    f"+C{rows['Net change in cash and cash equivalents']}-C{rows['Cash and cash equivalents at end of year']}",
        fmt=AMOUNT)
    rows["tie"] = r
    put(spec, r + 1, 2, "Entity translated flows - consolidated flows before the FX effect (must be 0)", style="italic")
    put(spec, r + 1, 3, f"=SUM({span(cf['usd_flows'])})-(C{rows['Net cash from operating activities']}"
                        f"+C{rows['Net cash used in investing activities']}+C{rows['Net cash from financing activities']})",
        fmt=AMOUNT)
    rows["entity_tie"] = r + 1
    ctx["rows"]["cons_cf"] = rows
    widths(spec, {"A": 16, "B": 62, "C": 20, "D": 80})
    return spec


def sheet_ppe(ctx: dict) -> dict:
    """13_ppe_rf: PP&E roll-forward in local currency and USD by entity and for the group."""
    spec = sheet("13_ppe_rf", "PP&E roll-forward in USD by entity and for the group",
                 "Opening balance at C0, additions and depreciation at AVG, closing balance at C1; the foreign "
                 "exchange translation difference is closing - opening - additions - depreciation. GROUP = sum of "
                 "the entities. Net book value = gross cost + accumulated depreciation.", "calc")
    grp = ctx["total"]
    entity_header(spec, ctx, 4, "line_item", ["GROUP"])
    rates = ctx["rows"]["rates"]
    rt = lambda c, k: ref("1_rates", f"{c}${rates[k]}")  # noqa: E731
    first_c, last_c = letter(ctx["ents"][0]), letter(ctx["ents"][-1])
    out, row = {}, 6
    moves = ["OPENING", "ADDITIONS", "DEPRECIATION", "DISPOSALS", "CLOSING"]
    for label, code in (("Gross cost", "GROSS"), ("Accumulated depreciation", "ACCUMULATED_DEPRECIATION")):
        section(spec, row, f"{label}: sub-ledger in local currency (component {code})", grp)
        lcr = {}
        for offset, move in enumerate(moves):
            lcr[move] = per_entity(spec, ctx, row + 1 + offset, f"{move} (local currency)",
                                   lambda c, m=move, k=code: f'=SUMIFS(data_ppe_rollforward_lc[amount_lc],'
                                                             f'data_ppe_rollforward_lc[entity_id],{c}$4,'
                                                             f'data_ppe_rollforward_lc[component],"{k}",'
                                                             f'data_ppe_rollforward_lc[movement],"{m}")')
        roll = per_entity(spec, ctx, row + 6, "Opening + additions + depreciation + disposals - closing (must be 0)",
                          lambda c, l=lcr: f"={c}{l['OPENING']}+{c}{l['ADDITIONS']}+{c}{l['DEPRECIATION']}"
                                           f"+{c}{l['DISPOSALS']}-{c}{l['CLOSING']}", style="italic")
        row += 8
        section(spec, row, f"{label} in USD", grp)
        usd = {}
        specs = [("Opening balance", lambda c, l=lcr: f"={c}{l['OPENING']}*{rt(c, 'c0')}"),
                 ("Additions", lambda c, l=lcr: f"={c}{l['ADDITIONS']}*{rt(c, 'avg')}"),
                 ("Depreciation", lambda c, l=lcr: f"={c}{l['DEPRECIATION']}*{rt(c, 'avg')}"),
                 ("Foreign exchange translation difference",
                  lambda c, rr=row: f"={c}{rr + 5}-{c}{rr + 1}-{c}{rr + 2}-{c}{rr + 3}"),
                 ("Closing balance", lambda c, l=lcr: f"={c}{l['CLOSING']}*{rt(c, 'c1')}")]
        for offset, (line, formula) in enumerate(specs):
            r = row + 1 + offset
            per_entity(spec, ctx, r, line, formula)
            put(spec, r, grp, f"=SUM({first_c}{r}:{last_c}{r})", fmt=AMOUNT)
            usd[line] = r
        out[label] = {"lc": lcr, "roll": roll, "usd": usd}
        row += 7
    section(spec, row, "Net book value in USD (gross cost + accumulated depreciation)", grp)
    nbv = {}
    for offset, line in enumerate(PPE_LINES):
        r = row + 1 + offset
        put(spec, r, 2, line)
        for col in ctx["ents"] + [grp]:
            c = letter(col)
            put(spec, r, col, f"={c}{out['Gross cost']['usd'][line]}+{c}{out['Accumulated depreciation']['usd'][line]}",
                fmt=AMOUNT)
        nbv[line] = r
    out["Net book value"] = {"usd": nbv}
    ctx["rows"]["ppe"] = out
    widths(spec, {"A": 4, "B": 66, **{letter(c): 18 for c in ctx["ents"] + [grp]}})
    spec["freeze"] = "C5"
    return spec


def sheet_checks(ctx: dict) -> dict:
    """checks sheet: every control with expected, actual, difference and status."""
    spec = sheet("checks", "Validation checks",
                 "PASS when |actual - expected| <= Tolerance (config). Expected and actual are formulas that point to "
                 "the calculation sheets.", "checks")
    put(spec, 3, 3, "checks PASS out of", style="bold")
    for col, text in enumerate(["#", "turn", "check", "entity_id", "expected", "actual", "difference", "status"], start=1):
        put(spec, 5, col, text)
    band(spec, 5, 1, 8, "header")
    band(spec, 5, 5, 7, "right")
    rows = []
    turn = ctx["turn"]
    R = ctx["rows"]
    ents = [(letter(col), f"={ref('1_rates', letter(col) + '$5')}") for col in ctx["ents"]]
    ent_span = f"{letter(ctx['ents'][0])}{{r}}:{letter(ctx['ents'][-1])}{{r}}"

    def add(t: int, name: str, entity: str, expected: str, actual: str) -> None:
        """Queue one check row."""
        rows.append((t, name, entity, expected, actual))

    add(1, "Entities in data_entities equal the entity columns of the workbook", "GROUP",
        "=ROWS(data_entities[entity_id])", f"=COUNTA({ref('1_rates', ent_span.format(r=5))})")
    add(1, "Accounts in data_chart_of_accounts equal the account rows of 2_tb_lc", "GROUP",
        "=ROWS(data_chart_of_accounts[account_id])",
        f"=ROWS({tb_range(ctx, 'fy', 'A', True)})")
    add(1, "Every chart account is in the account map (config)", "GROUP", "=ROWS(data_chart_of_accounts[account_id])",
        f"={ref('2_tb_lc', letter(R['tb']['desc'] + 3) + str(R['tb']['mapped']))}")
    add(1, "Income-statement accounts equal the rows of 3_is_usd", "GROUP",
        '=COUNTIF(data_chart_of_accounts[statement],"IS")',
        f"=ROWS({ref('3_is_usd', '$A$' + str(R['is']['lc_first']) + ':$A$' + str(R['is']['lc_last']))})")
    add(1, "Every trial-balance row is read (rows in data = rows by entity and date)", "GROUP",
        "=ROWS(data_trial_balances[entity_id])",
        f"=SUM({ref('2_tb_lc', ent_span.format(r=R['tb']['prior']['count']))})"
        f"+SUM({ref('2_tb_lc', ent_span.format(r=R['tb']['fy']['count']))})")
    add(1, "Every event has exactly one spot rate", "GROUP", "=ROWS(data_equity_events[event_id])",
        "=COUNTIF(data_equity_events[spot_rate_count],1)")
    for c, ent in ents:
        found = "+".join(ref("1_rates", f"{c}{r}") for r in R["rates"]["found"])
        add(1, "Closing rates at both dates and the average rate found exactly once", ent, "=3", f"={found}")
    for key, date_name in (("prior", "PriorDate"), ("fy", "FYDate")):
        for c, ent in ents:
            add(1, f"Trial balance sums to zero at {date_name}", ent, "=0",
                f"={ref('2_tb_lc', c + str(R['tb'][key]['total']))}")
    for key, date_name in (("prior", "PriorDate"), ("fy", "FYDate")):
        for c, ent in ents:
            add(1, f"Translated balance sheet balances at {date_name}", ent,
                f"={ref('5_bs_usd', c + str(R['bs'][key]['Total assets']))}",
                f"={ref('5_bs_usd', c + str(R['bs'][key]['Total liabilities and equity']))}")
    for c, ent in ents:
        add(1, "Opening CTA from the balance sheet equals data_opening_translated_equity", ent,
            f"={ref('4_equity_usd', c + str(R['eq']['cta0']))}",
            f"={ref('5_bs_usd', c + str(R['bs']['prior']['Cumulative translation adjustment']))}")
    for c, ent in ents:
        add(1, "CTA bridge equals the balancing CTA", ent, f"={ref('6_cta_bridge', c + str(R['cta']['plug']))}",
            f"={ref('6_cta_bridge', c + str(R['cta']['bridge']))}")
    if turn >= 2:
        el, cis, cbs, erf = R["elims"], R["cons_is"], R["cons_bs"], R["eq_rf"]
        T, K = letter(cis["tot"]), letter(cis["cons"])
        account_total = lambda account: (f"=SUMIFS({ref('8_cons_is', f'${T}${cis['first']}:${T}${cis['last']}')},"  # noqa: E731
                                         f"{ref('8_cons_is', f'$A${cis['first']}:$A${cis['last']}')},\"{account}\")")
        amount = lambda key, col="D": f"={ref('7_elims', col + str(el['amounts'][key]))}"  # noqa: E731
        add(2, "Intercompany revenue equals intercompany sales", "GROUP", amount("sales"), account_total("4100"))
        add(2, "Intercompany interest income equals intercompany interest", "GROUP", amount("interest"),
            account_total("7000"))
        add(2, "Intercompany interest expense equals intercompany interest", "GROUP", amount("interest"),
            "=-" + account_total("7110")[1:])
        add(2, "Dividend income equals intercompany dividends at spot", "GROUP", amount("ic_div"), account_total("7300"))
        add(2, "No intercompany income left after eliminations", "GROUP", "=0",
            f"={ref('8_cons_is', K + str(cis['left']))}")
        add(2, "Consolidated net income equals the sum of entity net income less intercompany dividends", "GROUP",
            f"={ref('8_cons_is', T + str(cis['ni_row']))}-{ref('7_elims', 'D' + str(el['amounts']['ic_div']))}",
            f"={ref('8_cons_is', K + str(cis['lines']['Net income']))}")
        for key, date_name, col in (("prior", "PriorDate", "C"), ("fy", "FYDate", "D")):
            add(2, f"Investment equals the subsidiaries' historical share capital at {date_name}", "GROUP",
                amount("sub_sc", col), amount("inv", col))
            add(2, f"Intercompany loan receivable equals payable at {date_name}", "GROUP",
                amount("loan_r", col), amount("loan_p", col))
        entries = el["entries"]
        for i in range(0, len(entries), 2):
            key, date_name, elimination = entries[i][0], entries[i][1], entries[i][2]
            r1, r2 = el["first"] + i, el["first"] + i + 1
            add(2, f"Elimination entry nets to zero: {elimination} at {date_name}", "GROUP", "=0",
                f"={ref('7_elims', 'D' + str(r1))}+{ref('7_elims', 'D' + str(r2))}")
        for key, date_name in (("prior", "PriorDate"), ("fy", "FYDate")):
            add(2, f"Consolidated balance sheet balances at {date_name}", "GROUP",
                f"={ref('9_cons_bs', K + str(cbs[key]['cons']['Total assets']))}",
                f"={ref('9_cons_bs', K + str(cbs[key]['cons']['Total liabilities and equity']))}")
            add(2, f"Eliminated balance-sheet lines are zero after consolidation at {date_name}", "GROUP", "=0",
                f"={ref('9_cons_bs', K + str(cbs[key]['left']))}")
        for col, component in enumerate(EQUITY_COMPONENTS, start=3):
            c = letter(col)
            add(2, f"Equity roll-forward ties: {component}", "GROUP",
                f"={ref('10_equity_rf', c + str(erf['lines']['Closing balance']))}",
                f"=SUM({ref('10_equity_rf', c + str(erf['lines']['Opening balance']) + ':' + c + str(erf['lines']['Other comprehensive income']))})")
        for col, component in enumerate(EQUITY_COMPONENTS, start=3):
            c = letter(col)
            add(2, f"Equity roll-forward closing equals the consolidated balance sheet: {component}", "GROUP",
                f"={ref('9_cons_bs', K + str(cbs['fy']['cons'][component]))}",
                f"={ref('10_equity_rf', c + str(erf['lines']['Closing balance']))}")
    if turn >= 3:
        cf, ccf, ppe = R["cf"], R["cons_cf"], R["ppe"]
        K = letter(R["cons_is"]["cons"])
        for c, ent in ents:
            add(3, "Local cash flow explains the change in cash", ent,
                f"={ref('11_cf_entity', c + str(cf['lc_actual']))}", f"={ref('11_cf_entity', c + str(cf['lc_explained']))}")
        for c, ent in ents:
            add(3, "FX effect on cash equals the analytical formula (ASC 830-230-45-1)", ent,
                f"={ref('11_cf_entity', c + str(cf['an_total']))}", f"={ref('11_cf_entity', c + str(cf['fx']))}")
        add(3, "Intercompany loan principal unchanged in the FY (premise of the non-cash adjustment)", "GROUP",
            "=SUMIFS(data_intercompany_balances[amount],data_intercompany_balances[as_of],PriorDate)",
            "=SUMIFS(data_intercompany_balances[amount],data_intercompany_balances[as_of],FYDate)")
        add(3, "No PP&E disposals in the FY (premise of the roll-forward)", "GROUP", "=0",
            '=SUMIFS(data_ppe_rollforward_lc[amount_lc],data_ppe_rollforward_lc[movement],"DISPOSALS")')
        cfr = lambda label: ref("12_cons_cf", "C" + str(ccf[label]))  # noqa: E731
        add(3, "Cash at beginning of year + net change = cash at end of year", "GROUP",
            f"={cfr('Cash and cash equivalents at end of year')}",
            f"={cfr('Cash and cash equivalents at beginning of year')}+{cfr('Net change in cash and cash equivalents')}")
        add(3, "Cash at end of year equals the consolidated balance-sheet cash", "GROUP",
            f"={ref('9_cons_bs', K + str(R['cons_bs']['fy']['cons']['Cash and cash equivalents']))}",
            f"={cfr('Cash and cash equivalents at end of year')}")
        add(3, "Operating + investing + financing + exchange-rate effect = net change in cash", "GROUP",
            f"={cfr('Net change in cash and cash equivalents')}",
            f"={cfr('Net cash from operating activities')}+{cfr('Net cash used in investing activities')}"
            f"+{cfr('Net cash from financing activities')}+{cfr(FX_LINE)}")
        add(3, "Consolidated flows equal the entity flows (intercompany flows net to zero)", "GROUP",
            f"=SUM({ref('11_cf_entity', ent_span.format(r=cf['usd_flows']))})",
            f"={cfr('Net cash from operating activities')}+{cfr('Net cash used in investing activities')}"
            f"+{cfr('Net cash from financing activities')}")
        nbv = ppe["Net book value"]["usd"]
        for key, date_name, line in (("prior", "PriorDate", "Opening balance"), ("fy", "FYDate", "Closing balance")):
            for c, ent in ents:
                add(3, f"PP&E net book value ties to the balance sheet at {date_name}", ent,
                    f"={ref('5_bs_usd', c + str(R['bs'][key]['Property plant and equipment - net']))}",
                    f"={ref('13_ppe_rf', c + str(nbv[line]))}")
            add(3, f"PP&E net book value ties to the consolidated balance sheet at {date_name}", "GROUP",
                f"={ref('9_cons_bs', K + str(R['cons_bs'][key]['cons']['Property plant and equipment - net']))}",
                f"={ref('13_ppe_rf', letter(ctx['total']) + str(nbv[line]))}")
        for label in ("Gross cost", "Accumulated depreciation"):
            for c, ent in ents:
                add(3, f"PP&E sub-ledger rolls forward in local currency: {label}", ent, "=0",
                    f"={ref('13_ppe_rf', c + str(ppe[label]['roll']))}")
    first = 6
    for i, (t, name, entity, expected, actual) in enumerate(rows):
        r = first + i
        put(spec, r, 1, i + 1, fmt=COUNT)
        put(spec, r, 2, t, fmt=COUNT)
        put(spec, r, 3, name)
        put(spec, r, 4, entity)
        put(spec, r, 5, expected, fmt=AMOUNT)
        put(spec, r, 6, actual, fmt=AMOUNT)
        put(spec, r, 7, f"=F{r}-E{r}", fmt=AMOUNT)
        put(spec, r, 8, f'=IF(ABS(G{r})<=Tolerance,"PASS","FAIL")')
    last = first + len(rows) - 1
    put(spec, 3, 2, f'=COUNTIF(H{first}:H{last},"PASS")', fmt=COUNT, style="bold")
    put(spec, 3, 4, f"=COUNTA(C{first}:C{last})", fmt=COUNT, style="bold")
    ctx["rows"]["checks"] = {"first": first, "last": last, "passed": "$B$3", "total": "$D$3"}
    widths(spec, {"A": 6, "B": 6, "C": 92, "D": 10, "E": 20, "F": 20, "G": 16, "H": 8})
    spec["freeze"] = "A6"
    return spec


def sheet_result(ctx: dict) -> tuple[dict, list]:
    """result sheet: the statements of the turn in report layout; returns the spec and the answer-key map."""
    turn = ctx["turn"]
    spec = sheet("result", f"Meridian Table Foods - results in USD, turn {turn}: {TURN_TITLES[turn]}",
                 "Statements in report layout. Every value points to a calculation sheet; see the checks sheet.",
                 "result")
    R, mapping = ctx["rows"], []
    ck = R["checks"]
    put(spec, 3, 1, "Checks passed")
    put(spec, 3, 2, f"={ref('checks', ck['passed'])}", fmt=COUNT, style="bold")
    put(spec, 3, 3, f'="of "&{ref("checks", ck["total"])}')
    n = len(ctx["ents"])
    value_cols = list(range(2, 2 + n))
    dates = {"prior": ctx["prior"], "fy": ctx["fy"]}
    row = 5

    def title(text: str, date_name: str | None = None) -> None:
        """Block title, with an optional date cell."""
        nonlocal row
        put(spec, row, 1, text, style="block")
        if date_name:
            put(spec, row, 2, f"={date_name}", fmt=DATE, style="block")
        row += 1

    def header(labels: list[str], formulas: bool = False) -> None:
        """Header row of a block."""
        nonlocal row
        put(spec, row, 1, "Line item")
        for col, text in enumerate(labels, start=2):
            put(spec, row, col, text, fmt=DATE if formulas and text.endswith("Date") else None)
        band(spec, row, 1, 1 + len(labels), "header")
        band(spec, row, 2, 1 + len(labels), "right")
        row += 1

    ent_ids = [f"={ref('1_rates', letter(c) + '$5')}" for c in ctx["ents"]]
    for key, date_name in (("prior", "PriorDate"), ("fy", "FYDate")):
        title("Entity balance sheets in USD at", date_name)
        header(ent_ids)
        for line, src in R["bs"][key].items():
            put(spec, row, 1, line)
            for col, c in zip(value_cols, ctx["ents"]):
                put(spec, row, col, f"={ref('5_bs_usd', letter(c) + str(src))}", fmt=AMOUNT)
                mapping.append(("entity_balance_sheet_usd", (ctx["entity_ids"][col - 2], dates[key], line), row, col))
            if line.startswith("Total"):
                band(spec, row, 1, 1 + n, "total")
            row += 1
        row += 1
    title("Entity income statements in USD for the FY ending", "FYDate")
    header(ent_ids)
    isr = R["is"]
    for k in range(ctx["n_is"] + 1):
        src = isr["usd_first"] + k if k < ctx["n_is"] else isr["ni_usd"]
        label = f"={ref('3_is_usd', '$B' + str(src))}" if k < ctx["n_is"] else "Net income"
        put(spec, row, 1, label)
        for col, c in zip(value_cols, ctx["ents"]):
            put(spec, row, col, f"={ref('3_is_usd', letter(c) + str(src))}", fmt=AMOUNT)
            mapping.append(("entity_income_statement_usd",
                            (ctx["entity_ids"][col - 2], ctx["is_names"][k] if k < ctx["n_is"] else "Net income"),
                            row, col))
        if k == ctx["n_is"]:
            band(spec, row, 1, 1 + n, "total")
        row += 1
    if turn >= 2:
        row += 1
        el = R["elims"]
        title("Eliminations (debit +, credit -)")
        put(spec, row, 1, "Elimination")
        for col, text in enumerate(["Line item", "Period end", "Amount"], start=2):
            put(spec, row, col, text)
        band(spec, row, 1, 4, "header")
        band(spec, row, 3, 4, "right")
        row += 1
        for i, (key, date_name, elimination, line, _) in enumerate(el["entries"]):
            src = el["first"] + i
            put(spec, row, 1, elimination)
            put(spec, row, 2, line)
            put(spec, row, 3, f"={ref('7_elims', 'A' + str(src))}", fmt=DATE)
            put(spec, row, 4, f"={ref('7_elims', 'D' + str(src))}", fmt=AMOUNT)
            mapping.append(("eliminations", (dates[key], elimination, line), row, 4))
            row += 1
        row += 1
        cis, cbs = R["cons_is"], R["cons_bs"]
        K = letter(cis["cons"])
        title("Consolidated income statement for the FY ending", "FYDate")
        header(["Amount"])
        for line, src in cis["lines"].items():
            put(spec, row, 1, line)
            put(spec, row, 2, f"={ref('8_cons_is', K + str(src))}", fmt=AMOUNT)
            mapping.append(("consolidated_income_statement", (line,), row, 2))
            if line == "Net income":
                band(spec, row, 1, 2, "total")
            row += 1
        row += 1
        title("Consolidated balance sheet")
        header(["=PriorDate", "=FYDate"], formulas=True)
        for line in cbs["fy"]["cons"]:
            put(spec, row, 1, line)
            for col, key in ((2, "prior"), (3, "fy")):
                put(spec, row, col, f"={ref('9_cons_bs', K + str(cbs[key]['cons'][line]))}", fmt=AMOUNT)
                mapping.append(("consolidated_balance_sheet", (dates[key], line), row, col))
            if line.startswith("Total"):
                band(spec, row, 1, 3, "total")
            row += 1
        row += 1
        erf = R["eq_rf"]
        title("Consolidated statement of changes in equity for the FY ending", "FYDate")
        header(EQUITY_COMPONENTS)
        for line, src in erf["lines"].items():
            put(spec, row, 1, line)
            for col, component in enumerate(EQUITY_COMPONENTS, start=2):
                put(spec, row, col, f"={ref('10_equity_rf', letter(col + 1) + str(src))}", fmt=AMOUNT)
                mapping.append(("equity_rollforward", (component, line), row, col))
            if line == "Closing balance":
                band(spec, row, 1, 5, "total")
            row += 1
    if turn >= 3:
        row += 1
        ccf = R["cons_cf"]
        title("Consolidated statement of cash flows for the FY ending", "FYDate")
        put(spec, row, 1, "Line item")
        put(spec, row, 2, "Section")
        put(spec, row, 3, "Amount")
        band(spec, row, 1, 3, "header")
        band(spec, row, 3, 3, "right")
        row += 1
        for label, src in ccf.items():
            if label in ("tie", "entity_tie"):
                continue
            put(spec, row, 1, label)
            put(spec, row, 2, f"={ref('12_cons_cf', 'A' + str(src))}")
            put(spec, row, 3, f"={ref('12_cons_cf', 'C' + str(src))}", fmt=AMOUNT)
            mapping.append(("consolidated_cash_flow", (label,), row, 3))
            if label.startswith(("Net cash", "Net change")):
                band(spec, row, 1, 3, "total")
            row += 1
        ppe = R["ppe"]
        for component in ("Gross cost", "Accumulated depreciation", "Net book value"):
            row += 1
            title(f"PP&E roll-forward in USD: {component}")
            header(ent_ids + ["GROUP"])
            for line in PPE_LINES:
                src = ppe[component]["usd"][line]
                put(spec, row, 1, line)
                for col, c in zip(value_cols + [2 + n], ctx["ents"] + [ctx["total"]]):
                    put(spec, row, col, f"={ref('13_ppe_rf', letter(c) + str(src))}", fmt=AMOUNT)
                    entity = ctx["entity_ids"][col - 2] if col - 2 < n else "GROUP"
                    mapping.append(("ppe_rollforward_usd", (entity, component, line), row, col))
                if line == "Closing balance":
                    band(spec, row, 1, 2 + n, "total")
                row += 1
    widths(spec, {"A": 58, **{letter(c): 20 for c in range(2, 3 + n)}})
    return spec, mapping


def layout(root: Path) -> dict:
    """Sizes and keys read from the CSVs (structure only; the workbook reads the values itself)."""
    data = root / "data"
    rows = lambda name: list(csv.DictReader((data / f"{name}.csv").open(encoding="utf-8", newline="")))  # noqa: E731
    for name, columns in TABLES.items():
        with (data / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
            header = next(csv.reader(handle))
        if header != [c for c, _ in columns]:
            raise SystemExit(f"{name}.csv columns {header} differ from the expected {[c for c, _ in columns]}")
    chart = rows("data_chart_of_accounts")
    if [r["account_id"] for r in chart] != [a[0] for a in ACCOUNT_MAP]:
        raise SystemExit("data_chart_of_accounts.csv accounts differ from ACCOUNT_MAP")
    dates = sorted({r["period_end"] for r in rows("data_trial_balances")})
    entities = [r["entity_id"] for r in rows("data_entities")]
    return {"n_ent": len(entities), "entity_ids": entities, "n_acc": len(chart),
            "is_names": [r["account_name"] for r in chart if r["statement"] == "IS"],
            "n_is": sum(r["statement"] == "IS" for r in chart), "prior": dates[0], "fy": dates[-1]}


def specs_for(turn: int, base: dict) -> tuple[list[dict], list]:
    """Every sheet specification of one turn, in tab order, and the result-to-answer-key map."""
    ents = list(range(3, 3 + base["n_ent"]))
    ctx = {**base, "turn": turn, "ents": ents, "total": ents[-1] + 1, "note": ents[-1] + 2, "rows": {}}
    specs = [sheet_readme(ctx), sheet_config(ctx)] + [sheet_data(name) for name in TABLES]
    builders = [sheet_rates, sheet_tb, sheet_income, sheet_equity, sheet_balance, sheet_cta]
    builders += [sheet_elims, sheet_cons_is, sheet_cons_bs, sheet_equity_rf] if turn >= 2 else []
    builders += [sheet_cf_entity, sheet_cons_cf, sheet_ppe] if turn >= 3 else []
    specs += [build(ctx) for build in builders]
    specs.append(sheet_checks(ctx))
    result, mapping = sheet_result(ctx)
    specs.append(result)
    return specs, mapping, ctx


# ---------------------------------------------------------------- Excel (COM)

def m_query(name: str) -> str:
    """Power Query M: read one CSV from DataFolder, empty fields as null, typed with the en-US culture."""
    types = ", ".join(f'{{"{column}", type {kind}}}' for column, kind in TABLES[name])
    return ("let\n"
            '    Folder = Excel.CurrentWorkbook(){[Name="DataFolder"]}[Content]{0}[Column1],\n'
            f'    Source = Csv.Document(File.Contents(Folder & "{name}.csv"), '
            '[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
            "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n"
            '    EmptyAsNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),\n'
            f'    Typed = Table.TransformColumnTypes(EmptyAsNull, {{{types}}}, "en-US")\n'
            "in\n    Typed")


def write_cells(ws, spec: dict, phase: str) -> None:
    """Write the constants and formulas of one phase ('pre' before the tables exist, 'main' after)."""
    for (row, col), value in sorted(spec["cells"].items()):
        if ((row, col) in spec["pre"]) != (phase == "pre") or value is None:
            continue
        cell = ws.Cells(row, col)
        try:
            if isinstance(value, str) and value.startswith("="):
                cell.Formula = value
            else:
                cell.Value = value
                if isinstance(value, str) and value.isdigit():
                    cell.Errors(3).Ignore = True  # xlNumberAsText: account ids are text on purpose
        except Exception as exc:
            raise RuntimeError(f"{spec['name']}!{letter(col)}{row}: cannot write {value!r}") from exc


def set_number_format(rng, fmt: str) -> None:
    """Set Range.NumberFormat with the en-US locale (LCID 1033).

    pywin32 calls carry the user's locale, and Excel reads NumberFormat in that locale (a pt-BR Excel
    would store "yyyy" as literal text and swap the separators of "#,##0.00"). Formula is always English.
    """
    import pythoncom

    dispid = rng._oleobj_.GetIDsOfNames("NumberFormat")
    rng._oleobj_.Invoke(dispid, 0x0409, pythoncom.DISPATCH_PROPERTYPUT, False, fmt)


def apply_formats(ws, spec: dict) -> None:
    """Number formats, styles, column widths and the tab colour."""
    for row, first, last, fmt in spec["fmt"]:
        set_number_format(ws.Range(ws.Cells(row, first), ws.Cells(row, last)), fmt)
    for row, first, last, style in spec["style"]:
        rng = ws.Range(ws.Cells(row, first), ws.Cells(row, last))
        if style == "title":
            rng.Font.Bold, rng.Font.Size = True, 14
        elif style in ("note", "italic"):
            rng.Font.Italic = True
            if style == "note":
                rng.Font.Color = rgb(89, 89, 89)
        elif style in ("header", "section"):
            rng.Font.Bold = True
            rng.Interior.Color = FILL[style]
        elif style == "input":
            rng.Interior.Color = FILL["input"]
        elif style == "total":
            rng.Font.Bold = True
            rng.Borders(8).LineStyle = 1  # xlEdgeTop
        elif style == "bold":
            rng.Font.Bold = True
        elif style == "block":
            rng.Font.Bold, rng.Font.Size = True, 12
        elif style == "right":
            rng.HorizontalAlignment, rng.WrapText = -4152, True  # xlRight
        elif style == "wrap":
            rng.WrapText = True
    for col, width in spec["width"].items():
        ws.Columns(col).ColumnWidth = width
    ws.Tab.Color = TAB[spec["tab"]]


def add_query_table(wb, ws, name: str, turn: int) -> None:
    """Create the Power Query query and its table at A4, refresh it and add the formula columns."""
    wb.Queries.Add(name, m_query(name))
    connection = wb.Connections.Add2(f"Query - {name}", f"Connection to the '{name}' query in the workbook.",
                                     CONNECTION.format(name), f"SELECT * FROM [{name}]", 2, False, False)
    table = ws.ListObjects.Add(0, connection, True, 0, ws.Range("A4"))
    query = table.QueryTable
    query.BackgroundQuery, query.RefreshStyle, query.AdjustColumnWidth = False, 1, True
    query.Refresh(False)
    table.Name = name
    min_turn, columns = FORMULA_COLUMNS.get(name, (99, []))
    if turn >= min_turn:
        for column_name, formula, fmt in columns:
            column = table.ListColumns.Add()
            column.Name = column_name
            column.DataBodyRange.Formula = formula
            set_number_format(column.DataBodyRange, fmt)
            column.Range.Cells(1, 1).Interior.Color = FILL["formula_column"]
            column.Range.Cells(1, 1).Font.Color = rgb(0, 0, 0)
            column.Range.EntireColumn.ColumnWidth = 16
    for column in table.ListColumns:
        fmt = dict(TABLES[name]).get(column.Name)
        if fmt == "text" and str(column.DataBodyRange.Cells(1, 1).Value or "").isdigit():
            for cell in column.DataBodyRange.Cells:  # account ids: text on purpose (xlNumberAsText)
                cell.Errors(3).Ignore = True
        if fmt == "date":
            set_number_format(column.DataBodyRange, DATE)
        elif fmt == "number":
            set_number_format(column.DataBodyRange, "#,##0.00########")


def build_workbook(xl, root: Path, turn: int, specs: list[dict], ctx: dict) -> Path:
    """Create, fill, calculate and save one workbook through COM."""
    target = root / "scripts" / f"turn{turn}.xlsx"
    if target.exists():
        target.unlink()
    wb = xl.Workbooks.Add()
    try:
        while wb.Worksheets.Count > 1:
            wb.Worksheets(wb.Worksheets.Count).Delete()
        sheets = {}
        for index, spec in enumerate(specs):
            ws = wb.Worksheets(1) if index == 0 else wb.Worksheets.Add(After=wb.Worksheets(wb.Worksheets.Count))
            ws.Name = spec["name"]
            sheets[spec["name"]] = ws
        for name, refers in ctx["names"].items():
            wb.Names.Add(Name=name, RefersTo=refers)
        for spec in specs:
            apply_formats(sheets[spec["name"]], spec)
            write_cells(sheets[spec["name"]], spec, "pre")
            for table_name, address in spec["tables"]:
                table = sheets[spec["name"]].ListObjects.Add(1, sheets[spec["name"]].Range(address), None, 1)
                table.Name = table_name
        wb.SaveAs(str(target), FileFormat=XL_OPENXML)
        xl.CalculateFull()
        wb.Queries.FastCombine = True
        for name in TABLES:
            add_query_table(wb, sheets[name], name, turn)
        xl.Calculation = XL_CALC_MANUAL
        for spec in specs:
            write_cells(sheets[spec["name"]], spec, "main")
        xl.Calculation = XL_CALC_AUTOMATIC
        xl.CalculateFull()
        for spec in specs:
            if spec["freeze"]:
                sheets[spec["name"]].Activate()
                window = xl.ActiveWindow
                window.FreezePanes = False
                sheets[spec["name"]].Range(spec["freeze"]).Select()
                window.FreezePanes = True
            sheets[spec["name"]].Activate()
            sheets[spec["name"]].Range("A1").Select()
        xl.PrintCommunication = False
        for name in ("result", "checks"):
            setup = sheets[name].PageSetup
            setup.Orientation, setup.Zoom, setup.FitToPagesWide, setup.FitToPagesTall = 2, False, 1, False
            setup.PrintTitleRows = "$1:$2"
        xl.PrintCommunication = True
        sheets["README"].Activate()
        wb.Save()
    finally:
        wb.Close(False)
    return target


def build(root: Path, turns: list[int]) -> None:
    """Build the requested workbooks in one hidden Excel instance."""
    import win32com.client  # needs pywin32 and Microsoft Excel

    base = layout(root)
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible, xl.DisplayAlerts, xl.ScreenUpdating = False, False, False
    try:
        for turn in turns:
            specs, _, ctx = specs_for(turn, base)
            path = build_workbook(xl, root, turn, specs, ctx)
            print(f"built {path.relative_to(root)}")
    finally:
        xl.Quit()


# ---------------------------------------------------------------- check against the answer key (openpyxl)

ANSWER_KEYS = {
    "entity_balance_sheet_usd": ("entity_id", "period_end", "line_item"),
    "entity_income_statement_usd": ("entity_id", "line_item"),
    "eliminations": ("period_end", "elimination", "line_item"),
    "consolidated_income_statement": ("line_item",),
    "consolidated_balance_sheet": ("period_end", "line_item"),
    "equity_rollforward": ("component", "line_item"),
    "consolidated_cash_flow": ("line_item",),
    "ppe_rollforward_usd": ("entity_id", "component", "line_item"),
}
TURN_FILES = {1: ["entity_balance_sheet_usd", "entity_income_statement_usd"]}
TURN_FILES[2] = TURN_FILES[1] + ["eliminations", "consolidated_income_statement", "consolidated_balance_sheet",
                                 "equity_rollforward"]
TURN_FILES[3] = TURN_FILES[2] + ["consolidated_cash_flow", "ppe_rollforward_usd"]


def check(root: Path, turns: list[int]) -> bool:
    """Compare every result value of the saved workbooks with the answer key; read the checks sheet."""
    import openpyxl

    warnings.simplefilter("ignore")
    base, log, ok = layout(root), [], True
    for turn in turns:
        _, mapping, _ = specs_for(turn, base)
        path = root / "scripts" / f"turn{turn}.xlsx"
        wb = openpyxl.load_workbook(path, data_only=True, read_only=False)
        result, checks = wb["result"], wb["checks"]
        cells = {(file, key): (row, col) for file, key, row, col in mapping}
        compared = failed = bad_formats = 0
        date_format = wb["config"]["B9"].number_format.replace("\\", "")
        if date_format != DATE:
            log.append((path.name, "config", "PriorDate", "number format", DATE, date_format, None, "FORMAT"))
            bad_formats += 1
            failed += 1
        for file in TURN_FILES[turn]:
            with (root / "benchmark" / "answer_key" / f"turn{turn}" / f"{file}.csv").open(encoding="utf-8") as handle:
                expected_rows = list(csv.DictReader(handle))
            for row in expected_rows:
                key = tuple(row[k] for k in ANSWER_KEYS[file])
                expected = float(row["amount_usd"])
                if (file, key) not in cells:
                    log.append((path.name, "result", file, " | ".join(key), expected, None, None, "MISSING"))
                    failed += 1
                    continue
                cell = result.cell(*cells[(file, key)])
                actual = cell.value
                difference = None if not isinstance(actual, (int, float)) else actual - expected
                status = "PASS" if difference is not None and abs(difference) <= TOLERANCE else "FAIL"
                if cell.number_format.replace("\\", "") != AMOUNT:
                    status = "FORMAT"  # e.g. a format code read in a non-English locale
                    bad_formats += 1
                failed += status != "PASS"
                compared += 1
                log.append((path.name, "result", file, " | ".join(key), expected, actual, difference, status))
        statuses = [checks.cell(r, 8).value for r in range(6, checks.max_row + 1) if checks.cell(r, 3).value]
        for r in range(6, checks.max_row + 1):
            if checks.cell(r, 3).value:
                log.append((path.name, "checks", f"#{checks.cell(r, 1).value}", f"{checks.cell(r, 3).value} | "
                            f"{checks.cell(r, 4).value}", checks.cell(r, 5).value, checks.cell(r, 6).value,
                            checks.cell(r, 7).value, checks.cell(r, 8).value))
        passed = statuses.count("PASS")
        ok &= failed == 0 and passed == len(statuses)
        print(f"{path.name}: {compared - failed} of {compared} result values match the answer key "
              f"(USD {TOLERANCE}) with the expected number format; {failed} differ, are missing or "
              f"have another format ({bad_formats} formats); checks {passed} of {len(statuses)} PASS")
    out = root / "benchmark" / "log" / f"excel_workbooks_{dt.date.today().isoformat()}.csv"
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["workbook", "sheet", "file_or_check", "key", "expected", "actual", "difference", "status"])
        writer.writerows(log)
    print(f"log: {out.relative_to(root)}")
    return ok


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path, help="project root")
    parser.add_argument("--turn", type=int, action="append", choices=(1, 2, 3), help="turn to build (repeatable)")
    parser.add_argument("--check-only", action="store_true", help="only compare the saved workbooks")
    args = parser.parse_args()
    root, turns = args.root.resolve(), sorted(set(args.turn or [1, 2, 3]))
    if not args.check_only:
        build(root, turns)
    sys.exit(0 if check(root, turns) else 1)


if __name__ == "__main__":
    main()
