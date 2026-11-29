"""FY2025 group close, step 1: translate each entity into USD (ASC 830-30, current-rate method).

Reads the original CSV files from the data/ folder next to this script, translates the
2024-12-31 and 2025-12-31 balance sheets and the 2025 income statement of every entity,
writes three tables to output/turn1/ and prints every table and the validation checks.

Output sign convention: assets, liabilities and equity are positive numbers; revenue and
gains are positive, expenses and losses negative; a debit (loss) CTA is negative.
"""

from pathlib import Path
from types import MappingProxyType

import numpy as np
import pandas as pd

TOLERANCE = 0.01  # USD; differences up to one cent count as rounding
DATA_FOLDER = "data"
OUTPUT_FOLDER = ("output", "turn1")
CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")

INPUT_FILES = MappingProxyType({
    "entities": "data_entities.csv",
    "accounts": "data_chart_of_accounts.csv",
    "tb": "data_trial_balances.csv",
    "fx": "data_fx_rates.csv",
    "opening": "data_opening_translated_equity.csv",
    "events": "data_equity_events.csv",
    "ic_balances": "data_intercompany_balances.csv",
    "ic_transactions": "data_intercompany_transactions.csv",
    "ppe": "data_ppe_rollforward_lc.csv",
})
NUMERIC_COLUMNS = MappingProxyType({
    "tb": ("amount_lc",),
    "fx": ("usd_per_unit",),
    "opening": ("amount_usd",),
    "events": ("amount",),
    "ic_balances": ("amount",),
    "ic_transactions": ("amount",),
    "ppe": ("amount_lc",),
})

PPE_NET = "Property plant and equipment - net"
ASSET_LINES = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    PPE_NET,
    "Investment in subsidiaries",
    "Intercompany loan receivable",
)
LIABILITY_LINES = (
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Intercompany loan payable",
)
BALANCE_SHEET_ORDER = (
    *ASSET_LINES,
    "Total assets",
    *LIABILITY_LINES,
    "Total liabilities",
    "Share capital",
    "Retained earnings",
    "Cumulative translation adjustment",
    "Total equity",
    "Total liabilities and equity",
)
LINE_OF_ACCOUNT = MappingProxyType({
    "1000": "Cash and cash equivalents",
    "1100": "Trade receivables",
    "1200": "Inventories",
    "1500": PPE_NET,
    "1510": PPE_NET,
    "1600": "Investment in subsidiaries",
    "1700": "Intercompany loan receivable",
    "2000": "Trade payables",
    "2100": "Income taxes payable",
    "2500": "Long-term debt",
    "2700": "Intercompany loan payable",
})

SHARE_CAPITAL_ACCOUNT = "3000"
RETAINED_EARNINGS_ACCOUNT = "3100"
DIVIDENDS_ACCOUNT = "3150"
GROSS_PPE_ACCOUNT = "1500"
INVESTMENT_ACCOUNT = "1600"
DEPRECIATION_ACCOUNT = "6100"
INTERCOMPANY_DIVIDEND_ACCOUNT = "7300"
SELLER_ACCOUNT = MappingProxyType({"SALE_OF_GOODS": "4100", "INTEREST": "7000"})
BUYER_ACCOUNT = MappingProxyType({"INTEREST": "7110"})
LOAN_INSTRUMENT = "LOAN"


def read_table(path, numeric_columns=()):
    """Read a UTF-8 CSV keeping every field as text, then convert the listed columns to float."""
    table = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    return table.assign(**{column: table[column].astype(float) for column in numeric_columns})


def read_inputs(data_dir):
    """Load the nine input files of the data folder."""
    return {
        key: read_table(data_dir / name, NUMERIC_COLUMNS.get(key, ()))
        for key, name in INPUT_FILES.items()
    }


def period_ends(tb):
    """Return the opening and closing balance-sheet dates found in the trial balances."""
    dates = sorted(tb["period_end"].unique())
    return dates[0], dates[-1]


def build_rate_table(fx):
    """Map (currency, rate_type, rate_date) to USD per one unit of currency."""
    return {(row.currency, row.rate_type, row.rate_date): row.usd_per_unit
            for row in fx.itertuples(index=False)}


def rate_of(rates, currency, rate_type, rate_date):
    """Look up one rate and fail loudly if it is missing."""
    key = (currency, rate_type, rate_date)
    if key not in rates:
        raise KeyError(f"No {rate_type} rate for {currency} at {rate_date}")
    return rates[key]


def spot_usd_events(events, rates):
    """Add the USD amount of every equity event at the spot rate of its event date."""
    usd = [row.amount * rate_of(rates, row.currency, "SPOT", row.event_date)
           for row in events.itertuples(index=False)]
    return events.assign(usd=usd)


def with_presentation(tb, accounts):
    """Join the chart of accounts; add the natural-sign amount and the balance-sheet line name.

    Assets keep their debit sign; every other account is shown with its natural sign
    (credit balances, revenue and equity positive; expenses, debit equity negative).
    """
    joined = tb.merge(accounts, on="account_id", how="left", validate="many_to_one")
    sign = np.where(joined["account_type"] == "ASSET", 1.0, -1.0)
    line_items = joined["account_id"].map(lambda account: LINE_OF_ACCOUNT.get(account))
    return joined.assign(presented_lc=joined["amount_lc"] * sign, line_item=line_items)


def sum_presented(tbp, entity, period_end, account_id):
    """Presented (natural-sign) local-currency balance of one account for one entity and date."""
    mask = ((tbp["entity_id"] == entity) & (tbp["period_end"] == period_end)
            & (tbp["account_id"] == account_id))
    return float(tbp.loc[mask, "presented_lc"].sum())


def tb_sum(tb, entity, period_end):
    """Sum of the raw debit-positive trial balance for one entity and date (zero when balanced)."""
    mask = (tb["entity_id"] == entity) & (tb["period_end"] == period_end)
    return float(tb.loc[mask, "amount_lc"].sum())


def lc_line_balances(tbp, entity, period_end):
    """Local-currency balance-sheet lines for one entity and date (assets and liabilities, both positive)."""
    mask = ((tbp["entity_id"] == entity) & (tbp["period_end"] == period_end)
            & tbp["line_item"].notna())
    grouped = tbp.loc[mask].groupby("line_item")["presented_lc"].sum()
    return {line: float(grouped.get(line, 0.0)) for line in ASSET_LINES + LIABILITY_LINES}


def net_assets(balances):
    """Assets minus liabilities for a dict of balance-sheet lines."""
    return (sum(balances[line] for line in ASSET_LINES)
            - sum(balances[line] for line in LIABILITY_LINES))


def income_accounts(accounts):
    """(account_id, account_name) of every income-statement account, in chart order."""
    return tuple((row.account_id, row.account_name)
                 for row in accounts.itertuples(index=False) if row.statement == "IS")


def opening_amount(opening, entity, component):
    """Opening translated equity component in presented sign (credit positive)."""
    mask = (opening["entity_id"] == entity) & (opening["component"] == component)
    return float(-opening.loc[mask, "amount_usd"].sum())


def event_flows(events_usd, entity, event_type):
    """Local-currency and USD totals of one event type for one entity (paid or received)."""
    mask = (events_usd["entity_id"] == entity) & (events_usd["event_type"] == event_type)
    return float(events_usd.loc[mask, "amount"].sum()), float(events_usd.loc[mask, "usd"].sum())


def roll_total(ppe, entity, movement):
    """Sum of the PP&E roll-forward rows of one movement (both components) for one entity."""
    mask = (ppe["entity_id"] == entity) & (ppe["movement"] == movement)
    return float(ppe.loc[mask, "amount_lc"].sum())


def balance_sheet(usd_lines, share_capital, retained, cta):
    """Ordered translated balance sheet with totals; assets, liabilities and equity positive."""
    total_assets = sum(usd_lines[line] for line in ASSET_LINES)
    total_liabilities = sum(usd_lines[line] for line in LIABILITY_LINES)
    total_equity = share_capital + retained + cta
    values = {
        **usd_lines,
        "Total assets": total_assets,
        "Total liabilities": total_liabilities,
        "Share capital": share_capital,
        "Retained earnings": retained,
        "Cumulative translation adjustment": cta,
        "Total equity": total_equity,
        "Total liabilities and equity": total_liabilities + total_equity,
    }
    return {item: float(values[item]) for item in BALANCE_SHEET_ORDER}


def translate_entity(entity, currency, ctx):
    """Translate one entity: both balance sheets, the 2025 income statement and the check figures."""
    tbp, rates = ctx["tbp"], ctx["rates"]
    open_date, close_date = ctx["open_date"], ctx["close_date"]
    rate_open = rate_of(rates, currency, "CLOSING", open_date)
    rate_close = rate_of(rates, currency, "CLOSING", close_date)
    rate_avg = rate_of(rates, currency, "AVERAGE", close_date)

    # 2024-12-31: assets and liabilities at closing rate, equity historical, CTA as balancing amount.
    lc_open = lc_line_balances(tbp, entity, open_date)
    lc_close = lc_line_balances(tbp, entity, close_date)
    na_open_lc = net_assets(lc_open)
    na_close_lc = net_assets(lc_close)
    share_open = opening_amount(ctx["opening"], entity, "SHARE_CAPITAL")
    retained_open = opening_amount(ctx["opening"], entity, "RETAINED_EARNINGS")
    cta_file_open = opening_amount(ctx["opening"], entity, "CTA")
    cta_open = na_open_lc * rate_open - share_open - retained_open

    # 2025 flows: income at average rate; dividends and contributions at event-date spot.
    is_lc = {account: sum_presented(tbp, entity, close_date, account)
             for account, _ in ctx["income_accounts"]}
    ni_lc = sum(is_lc.values())
    is_usd = {account: amount * rate_avg for account, amount in is_lc.items()}
    ni_usd = sum(is_usd.values())
    div_lc_tb = -sum_presented(tbp, entity, close_date, DIVIDENDS_ACCOUNT)
    div_lc_ev, div_usd = event_flows(ctx["events_usd"], entity, "DIVIDEND")
    contrib_lc_ev, contrib_usd = event_flows(ctx["events_usd"], entity, "CAPITAL_CONTRIBUTION")
    contrib_lc_tb = (sum_presented(tbp, entity, close_date, SHARE_CAPITAL_ACCOUNT)
                     - sum_presented(tbp, entity, open_date, SHARE_CAPITAL_ACCOUNT))
    re_lc_open = sum_presented(tbp, entity, open_date, RETAINED_EARNINGS_ACCOUNT)
    re_lc_close = sum_presented(tbp, entity, close_date, RETAINED_EARNINGS_ACCOUNT)

    # 2025-12-31 equity: retained earnings closed; CTA rolled forward from 2024.
    share_close = share_open + contrib_usd
    retained_close = retained_open + ni_usd - div_usd
    cta_close = (cta_open
                 + na_open_lc * (rate_close - rate_open)
                 + ni_lc * rate_close - ni_usd
                 - div_lc_tb * rate_close + div_usd
                 + contrib_lc_tb * rate_close - contrib_usd)

    bs_open = balance_sheet({line: amount * rate_open for line, amount in lc_open.items()},
                            share_open, retained_open, cta_open)
    bs_close = balance_sheet({line: amount * rate_close for line, amount in lc_close.items()},
                             share_close, retained_close, cta_close)
    figures = {
        "na_open_lc": na_open_lc,
        "na_close_lc": na_close_lc,
        "ni_lc": ni_lc,
        "div_lc_tb": div_lc_tb,
        "div_lc_ev": div_lc_ev,
        "contrib_lc_tb": contrib_lc_tb,
        "contrib_lc_ev": contrib_lc_ev,
        "re_lc_open": re_lc_open,
        "re_lc_close": re_lc_close,
        "cta_open": cta_open,
        "cta_file_open": cta_file_open,
    }
    return {
        "bs": {open_date: bs_open, close_date: bs_close},
        "is_lc": is_lc,
        "is_usd": is_usd,
        "ni_usd": ni_usd,
        "lc_open": lc_open,
        "lc_close": lc_close,
        "figures": figures,
    }


def check_row(name, entity, expected, actual):
    """One validation row; PASS when the difference is within one cent."""
    expected, actual = float(expected) + 0.0, float(actual) + 0.0
    difference = actual - expected + 0.0
    status = "PASS" if abs(difference) <= TOLERANCE else "FAIL"
    return {"check": name, "entity_id": entity, "expected": expected,
            "actual": actual, "difference": difference, "status": status}


def entity_checks(entity, currency, ctx, res):
    """Validation rows for one entity: TB integrity, balance sheets, CTA, equity and LC roll-forwards."""
    tb, open_date, close_date = ctx["tb"], ctx["open_date"], ctx["close_date"]
    fig, bs = res["figures"], res["bs"]
    currency_mismatch = int(((tb["entity_id"] == entity) & (tb["currency"] != currency)).sum())
    return [
        check_row(f"TB sums to zero at {open_date}", entity, 0.0, tb_sum(tb, entity, open_date)),
        check_row(f"TB sums to zero at {close_date}", entity, 0.0, tb_sum(tb, entity, close_date)),
        check_row("TB currency equals functional currency (mismatched rows)", entity,
                  0.0, currency_mismatch),
        check_row(f"Translated balance sheet balances at {open_date}", entity,
                  bs[open_date]["Total assets"], bs[open_date]["Total liabilities and equity"]),
        check_row(f"Translated balance sheet balances at {close_date}", entity,
                  bs[close_date]["Total assets"], bs[close_date]["Total liabilities and equity"]),
        check_row(f"CTA at {open_date} vs CTA in opening translated equity file", entity,
                  fig["cta_file_open"], fig["cta_open"]),
        check_row("Retained earnings in TB (3100) unchanged from opening", entity,
                  fig["re_lc_open"], fig["re_lc_close"]),
        check_row("Share capital movement in TB (3000) = equity contributions", entity,
                  fig["contrib_lc_ev"], fig["contrib_lc_tb"]),
        check_row("Dividends declared in TB (3150) = dividend events", entity,
                  fig["div_lc_ev"], fig["div_lc_tb"]),
        check_row("LC net assets: opening + NI + contributions - dividends = closing", entity,
                  fig["na_open_lc"] + fig["ni_lc"] + fig["contrib_lc_ev"] - fig["div_lc_ev"],
                  fig["na_close_lc"]),
    ]


def ic_loan_checks(ctx, results):
    """Intercompany loan balances in the translated balance sheets vs the intercompany balances file."""
    rows = []
    for row in ctx["ic_balances"].itertuples(index=False):
        if row.instrument != LOAN_INSTRUMENT:
            continue
        expected = row.amount * rate_of(ctx["rates"], row.denomination_currency, "CLOSING", row.as_of)
        receivable = results[row.creditor_entity_id]["bs"][row.as_of]["Intercompany loan receivable"]
        payable = results[row.debtor_entity_id]["bs"][row.as_of]["Intercompany loan payable"]
        rows.append(check_row(f"IC loan receivable (creditor) = IC balance file at {row.as_of}",
                              row.creditor_entity_id, expected, receivable))
        rows.append(check_row(f"IC loan payable (debtor) = IC balance file at {row.as_of}",
                              row.debtor_entity_id, expected, payable))
    return rows


def ic_transaction_checks(ctx, results):
    """Intercompany sales and interest in the 2025 income statements vs the intercompany transactions file."""
    tx = ctx["ic_transactions"]
    avg_rates = [row.amount * rate_of(ctx["rates"], row.denomination_currency, "AVERAGE",
                                      ctx["close_date"])
                 for row in tx.itertuples(index=False)]
    tx = tx.assign(usd=avg_rates)
    rows = []
    for (seller, tx_type), total in tx.groupby(["seller_entity_id", "transaction_type"])["usd"].sum().items():
        account = SELLER_ACCOUNT.get(tx_type)
        if account is not None:
            rows.append(check_row(f"IC {tx_type} recorded by seller = IC file (average rate)", seller,
                                  total, results[seller]["is_usd"][account]))
    for (buyer, tx_type), total in tx.groupby(["buyer_entity_id", "transaction_type"])["usd"].sum().items():
        account = BUYER_ACCOUNT.get(tx_type)
        if account is not None:
            rows.append(check_row(f"IC {tx_type} recorded by buyer = -IC file (average rate)", buyer,
                                  -total, results[buyer]["is_usd"][account]))
    return rows


def ic_equity_checks(ctx, results):
    """Intercompany dividends and contributions vs the receiving and paying entities' books."""
    events = ctx["events_usd"]
    rows = []
    dividends = events.loc[(events["event_type"] == "DIVIDEND") & (events["counterparty_entity_id"] != "")]
    for receiver, total in dividends.groupby("counterparty_entity_id")["usd"].sum().items():
        rows.append(check_row("Dividend income (7300) = intercompany dividends paid (spot)", receiver,
                              total, results[receiver]["is_usd"][INTERCOMPANY_DIVIDEND_ACCOUNT]))
    contributions = events.loc[(events["event_type"] == "CAPITAL_CONTRIBUTION")
                               & (events["counterparty_entity_id"] != "")]
    for payer, total in contributions.groupby("counterparty_entity_id")["usd"].sum().items():
        bs = results[payer]["bs"]
        increase = (bs[ctx["close_date"]]["Investment in subsidiaries"]
                    - bs[ctx["open_date"]]["Investment in subsidiaries"])
        rows.append(check_row("Increase in investment in subsidiaries = contributions paid (spot)",
                              payer, total, increase))
    return rows


def investment_checks(ctx, results):
    """Parent's investment in subsidiaries (USD) vs the subsidiaries' share capital (USD)."""
    entities = ctx["entities"]
    parents = sorted(set(entities["parent_entity_id"]) - {""})
    rows = []
    for parent in parents:
        subs = entities.loc[entities["parent_entity_id"] == parent, "entity_id"].tolist()
        for date in (ctx["open_date"], ctx["close_date"]):
            expected = sum(results[sub]["bs"][date]["Share capital"] for sub in subs)
            actual = results[parent]["bs"][date]["Investment in subsidiaries"]
            rows.append(check_row(f"Investment in subsidiaries = subsidiaries' share capital at {date}",
                                  parent, expected, actual))
    return rows


def ppe_checks(ctx, results):
    """PP&E roll-forward (local currency) vs the trial balances and the depreciation expense."""
    open_date, close_date = ctx["open_date"], ctx["close_date"]
    rows = []
    for entity in ctx["entities"]["entity_id"]:
        res = results[entity]
        gross_change = (sum_presented(ctx["tbp"], entity, close_date, GROSS_PPE_ACCOUNT)
                        - sum_presented(ctx["tbp"], entity, open_date, GROSS_PPE_ACCOUNT))
        rows.append(check_row("PP&E roll-forward opening net = TB at opening", entity,
                              roll_total(ctx["ppe"], entity, "OPENING"), res["lc_open"][PPE_NET]))
        rows.append(check_row("PP&E roll-forward closing net = TB at closing", entity,
                              roll_total(ctx["ppe"], entity, "CLOSING"), res["lc_close"][PPE_NET]))
        rows.append(check_row("Depreciation expense (6100) = roll-forward depreciation", entity,
                              roll_total(ctx["ppe"], entity, "DEPRECIATION"),
                              res["is_lc"][DEPRECIATION_ACCOUNT]))
        rows.append(check_row("Additions in roll-forward = increase in gross PP&E in TB", entity,
                              roll_total(ctx["ppe"], entity, "ADDITIONS"), gross_change))
    return rows


def build_context(inputs):
    """Collect the read-only data, rates and derived dates used by every calculation."""
    tb = inputs["tb"]
    open_date, close_date = period_ends(tb)
    rates = build_rate_table(inputs["fx"])
    return {
        "entities": inputs["entities"],
        "tb": tb,
        "tbp": with_presentation(tb, inputs["accounts"]),
        "income_accounts": income_accounts(inputs["accounts"]),
        "opening": inputs["opening"],
        "ppe": inputs["ppe"],
        "ic_balances": inputs["ic_balances"],
        "ic_transactions": inputs["ic_transactions"],
        "rates": rates,
        "events_usd": spot_usd_events(inputs["events"], rates),
        "open_date": open_date,
        "close_date": close_date,
    }


def translate_group(ctx):
    """Translate every entity and run the entity-level and group-level validation checks."""
    currency = dict(zip(ctx["entities"]["entity_id"], ctx["entities"]["functional_currency"]))
    results = {entity: translate_entity(entity, currency[entity], ctx) for entity in currency}
    check_rows = [row for entity in currency
                  for row in entity_checks(entity, currency[entity], ctx, results[entity])]
    check_rows += ic_loan_checks(ctx, results)
    check_rows += ic_transaction_checks(ctx, results)
    check_rows += ic_equity_checks(ctx, results)
    check_rows += investment_checks(ctx, results)
    check_rows += ppe_checks(ctx, results)
    return results, check_rows


def balance_sheet_table(results, entity_ids, dates):
    """Long table: entity, period end, line item, USD amount."""
    rows = [(entity, date, item, results[entity]["bs"][date][item])
            for entity in entity_ids for date in dates for item in BALANCE_SHEET_ORDER]
    return pd.DataFrame(rows, columns=["entity_id", "period_end", "line_item", "amount_usd"])


def income_table(results, entity_ids, accounts):
    """Long table: entity, income-statement account name, USD amount, plus net income."""
    rows = []
    for entity in entity_ids:
        rows += [(entity, name, results[entity]["is_usd"][account]) for account, name in accounts]
        rows.append((entity, "Net income", results[entity]["ni_usd"]))
    return pd.DataFrame(rows, columns=["entity_id", "line_item", "amount_usd"])


def checks_table(rows):
    """Validation rows as a table with the required columns."""
    return pd.DataFrame(rows, columns=CHECK_COLUMNS)


def tidy(frame, columns, digits):
    """Round the listed columns and turn negative zero into zero for clean output."""
    return frame.assign(**{column: frame[column].round(digits) + 0.0 for column in columns})


def write_outputs(out_dir, balance_sheet_long, income_long, checks):
    """Save the three output tables with the required file names."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tidy(balance_sheet_long, ["amount_usd"], 2).to_csv(
        out_dir / "entity_balance_sheet_usd.csv", index=False, float_format="%.2f")
    tidy(income_long, ["amount_usd"], 2).to_csv(
        out_dir / "entity_income_statement_usd.csv", index=False, float_format="%.2f")
    tidy(checks, ["expected", "actual", "difference"], 4).to_csv(
        out_dir / "checks.csv", index=False, float_format="%.4f")


def print_title(title):
    """Print a titled banner."""
    bar = "=" * 110
    print(f"\n{bar}\n{title}\n{bar}")


def print_frame(frame, digits=2):
    """Print a table without the index; amounts rounded, with thousands separators and no negative zero."""
    numeric = list(frame.select_dtypes("number").columns)
    shown = frame.assign(**{column: frame[column].round(digits) + 0.0 for column in numeric})
    print(shown.to_string(index=False, float_format=lambda value: f"{value:,.{digits}f}"))


def print_results(balance_sheet_long, income_long, checks, entities):
    """Print each entity's balance sheets, the income-statement table and the validation checks."""
    names = dict(zip(entities["entity_id"], entities["entity_name"]))
    for entity in entities["entity_id"]:
        table = (balance_sheet_long.loc[balance_sheet_long["entity_id"] == entity]
                 .pivot(index="line_item", columns="period_end", values="amount_usd")
                 .reindex(list(BALANCE_SHEET_ORDER))
                 .rename_axis(columns=None)
                 .reset_index())
        print_title(f"BALANCE SHEET IN USD - {entity} ({names[entity]})")
        print_frame(table)

    line_order = list(dict.fromkeys(income_long["line_item"]))
    income_table_view = (income_long.pivot(index="line_item", columns="entity_id", values="amount_usd")
                         .reindex(line_order)
                         .rename_axis(columns=None)
                         .reset_index())
    print_title("INCOME STATEMENT 2025 IN USD (average rate; revenue +, expenses -)")
    print_frame(income_table_view)

    print_title("VALIDATION CHECKS (check, expected, actual, difference, PASS/FAIL)")
    print_frame(checks.rename(columns={"status": "PASS/FAIL"}))
    passed = int((checks["status"] == "PASS").sum())
    print(f"\n{passed} PASS, {len(checks) - passed} FAIL, out of {len(checks)} checks")


def main():
    """Run step 1 end to end: read inputs, translate, write outputs, print results."""
    base = Path(__file__).resolve().parent
    inputs = read_inputs(base.joinpath(DATA_FOLDER))
    ctx = build_context(inputs)
    results, check_rows = translate_group(ctx)

    entity_ids = inputs["entities"]["entity_id"].tolist()
    dates = (ctx["open_date"], ctx["close_date"])
    income_accounts_list = ctx["income_accounts"]
    balance_sheet_long = balance_sheet_table(results, entity_ids, dates)
    income_long = income_table(results, entity_ids, income_accounts_list)
    checks = checks_table(check_rows)

    write_outputs(base.joinpath(*OUTPUT_FOLDER), balance_sheet_long, income_long, checks)
    print_results(balance_sheet_long, income_long, checks, inputs["entities"])
    print(f"\nFiles written to {base.joinpath(*OUTPUT_FOLDER)}")


if __name__ == "__main__":
    main()
