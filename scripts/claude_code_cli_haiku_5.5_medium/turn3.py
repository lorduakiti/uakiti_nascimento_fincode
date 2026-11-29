"""FY2025 group close, steps 1, 2 and 3 (turn3.py).

Step 1 - translation (ASC 830-30, current-rate method): each entity's balance sheets and
2025 income statement in USD.
Step 2 - consolidation (ASC 810, 100% owned): eliminations of the intercompany loan,
interest, sales of goods, dividends and the investment in subsidiaries; consolidated
income statement, balance sheet and equity roll-forward.
Step 3 - three-statement completion: consolidated cash-flow statement (ASC 230 indirect
method, with the effect of exchange-rate changes on cash, ASC 830-230) and a PP&E
roll-forward in USD for every entity and the group.

Reads the original CSV files in the data/ folder next to this script and writes all
tables to output/turn3/, then prints every table and the validation checks.

Output sign convention: assets, liabilities and equity are positive numbers; revenue and
gains are positive, expenses and losses negative; a debit (loss) CTA is negative.
Cash inflows are positive and outflows negative.
"""

from pathlib import Path
from types import MappingProxyType

import numpy as np
import pandas as pd

TOLERANCE = 0.01  # USD; differences up to one cent count as rounding
ZERO = 1e-9
DATA_FOLDER = "data"
OUTPUT_FOLDER = ("output", "turn3")
CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")
GROUP = "GROUP"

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

# ---- chart of accounts and balance-sheet lines
CASH_LINE = "Cash and cash equivalents"
TRADE_REC = "Trade receivables"
INVENTORY = "Inventories"
PPE_NET = "Property plant and equipment - net"
INVESTMENT_LINE = "Investment in subsidiaries"
IC_RECEIVABLE = "Intercompany loan receivable"
TRADE_PAYABLE = "Trade payables"
TAX_PAYABLE = "Income taxes payable"
LTD_LINE = "Long-term debt"
IC_PAYABLE = "Intercompany loan payable"
SHARE_CAPITAL_LINE = "Share capital"
RETAINED_LINE = "Retained earnings"
CTA_LINE = "Cumulative translation adjustment"
AOCI_LABEL = "Accumulated other comprehensive income"
ASSET_LINES = (CASH_LINE, TRADE_REC, INVENTORY, PPE_NET, INVESTMENT_LINE, IC_RECEIVABLE)
LIABILITY_LINES = (TRADE_PAYABLE, TAX_PAYABLE, LTD_LINE, IC_PAYABLE)
BALANCE_SHEET_ORDER = (
    *ASSET_LINES,
    "Total assets",
    *LIABILITY_LINES,
    "Total liabilities",
    SHARE_CAPITAL_LINE,
    RETAINED_LINE,
    CTA_LINE,
    "Total equity",
    "Total liabilities and equity",
)
LINE_OF_ACCOUNT = MappingProxyType({
    "1000": CASH_LINE,
    "1100": TRADE_REC,
    "1200": INVENTORY,
    "1500": PPE_NET,
    "1510": PPE_NET,
    "1600": INVESTMENT_LINE,
    "1700": IC_RECEIVABLE,
    "2000": TRADE_PAYABLE,
    "2100": TAX_PAYABLE,
    "2500": LTD_LINE,
    "2700": IC_PAYABLE,
})
SHARE_CAPITAL_ACCOUNT = "3000"
RETAINED_EARNINGS_ACCOUNT = "3100"
DIVIDENDS_ACCOUNT = "3150"
GROSS_PPE_ACCOUNT = "1500"
DEPRECIATION_ACCOUNT = "6100"
FX_ACCOUNT = "7200"
REVENUE_IC_ACCOUNT = "4100"
COGS_ACCOUNT = "5000"
INTEREST_INCOME_ACCOUNT = "7000"
INTEREST_EXPENSE_IC_ACCOUNT = "7110"
INTERCOMPANY_DIVIDEND_ACCOUNT = "7300"
DIVIDENDS_LABEL = "Dividends declared"
LOAN_INSTRUMENT = "LOAN"
INTEREST_TYPE = "INTEREST"
SALE_TYPE = "SALE_OF_GOODS"
DIVIDEND_EVENT = "DIVIDEND"
CONTRIBUTION_EVENT = "CAPITAL_CONTRIBUTION"

# ---- PP&E roll-forward codes in the input file
GROSS_COMPONENT = "GROSS"
ACCUMULATED_COMPONENT = "ACCUMULATED_DEPRECIATION"
MOVEMENT_OPENING = "OPENING"
MOVEMENT_ADDITIONS = "ADDITIONS"
MOVEMENT_DISPOSALS = "DISPOSALS"
MOVEMENT_DEPRECIATION = "DEPRECIATION"
MOVEMENT_CLOSING = "CLOSING"

# ---- step 2 presentation
ELIM_LOAN = "1 Intercompany loan"
ELIM_INTEREST = "2 Intercompany interest"
ELIM_SALES = "3 Intercompany sales of goods"
ELIM_DIVIDENDS = "4 Intercompany dividends"
ELIM_INVESTMENT = "5 Investment in subsidiaries"
ELIM_COLUMNS = ("period_end", "elimination", "entity_id", "key", "label", "adj", "dr")
CONSOLIDATED_IS = (
    ("Revenue", ("4000", REVENUE_IC_ACCOUNT)),
    ("Cost of goods sold", (COGS_ACCOUNT,)),
    ("Selling general and administrative expenses", ("6000",)),
    ("Depreciation expense", (DEPRECIATION_ACCOUNT,)),
    ("Interest expense", ("7100", INTEREST_EXPENSE_IC_ACCOUNT)),
    ("Foreign exchange transaction gain (loss)", (FX_ACCOUNT,)),
    ("Income tax expense", ("8000",)),
)
CONSOLIDATED_IS_ORDER = (*[label for label, _ in CONSOLIDATED_IS], "Net income")
ELIMINATED_IS_ACCOUNTS = (REVENUE_IC_ACCOUNT, INTEREST_INCOME_ACCOUNT,
                          INTEREST_EXPENSE_IC_ACCOUNT, INTERCOMPANY_DIVIDEND_ACCOUNT)
CONSOLIDATED_ASSET_LINES = (CASH_LINE, TRADE_REC, INVENTORY, PPE_NET)
CONSOLIDATED_LIABILITY_LINES = (TRADE_PAYABLE, TAX_PAYABLE, LTD_LINE)
ELIMINATED_BS_LINES = (IC_RECEIVABLE, IC_PAYABLE, INVESTMENT_LINE)
CONSOLIDATED_BS_ORDER = (
    *CONSOLIDATED_ASSET_LINES,
    "Total assets",
    *CONSOLIDATED_LIABILITY_LINES,
    "Total liabilities",
    SHARE_CAPITAL_LINE,
    RETAINED_LINE,
    AOCI_LABEL,
    "Total equity",
    "Total liabilities and equity",
)
ROLL_COMPONENTS = (SHARE_CAPITAL_LINE, RETAINED_LINE, AOCI_LABEL, "Total equity")
ROLL_LINES = ("Opening balance", "Net income", "Dividends declared",
              "Other comprehensive income", "Closing balance")

# ---- step 3 presentation
CASH_SECTIONS = ("Operating", "Investing", "Financing", "Reconciliation")
PPE_COMPONENTS = ("Gross cost", "Accumulated depreciation", "Net book value")
PPE_LINES = ("Opening balance", "Additions", "Depreciation",
             "Foreign exchange translation difference", "Closing balance")
NET_INCOME_LINE = "Net income"
FX_LOSS_CASH_LINE = "Foreign exchange loss (non-cash)"
CASH_BEGIN_LINE = "Cash and cash equivalents at beginning of year"
CASH_END_LINE = "Cash and cash equivalents at end of year"
FX_EFFECT_LINE = "Effect of exchange rate changes on cash and cash equivalents"


# ======================================================================
# Reading inputs and basic lookups (step 1)
# ======================================================================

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
    (credit balances, revenue and equity positive; expenses and debit equity negative).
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


def ppe_amount(ppe, entity, component, movement):
    """One PP&E roll-forward amount in local currency for one entity, component and movement."""
    mask = ((ppe["entity_id"] == entity) & (ppe["component"] == component)
            & (ppe["movement"] == movement))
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
        SHARE_CAPITAL_LINE: share_capital,
        RETAINED_LINE: retained,
        CTA_LINE: cta,
        "Total equity": total_equity,
        "Total liabilities and equity": total_liabilities + total_equity,
    }
    return {item: float(values[item]) for item in BALANCE_SHEET_ORDER}


def parent_map(entities):
    """Map each parent entity to the list of its subsidiaries."""
    mapping = {}
    for row in entities.itertuples(index=False):
        if row.parent_entity_id:
            mapping.setdefault(row.parent_entity_id, []).append(row.entity_id)
    return mapping


# ======================================================================
# Step 1: translation of each entity
# ======================================================================

def translate_entity(entity, currency, ctx):
    """Translate one entity: both balance sheets, the 2025 income statement and the check figures."""
    tbp, rates = ctx["tbp"], ctx["rates"]
    open_date, close_date = ctx["open_date"], ctx["close_date"]
    rate_open = rate_of(rates, currency, "CLOSING", open_date)
    rate_close = rate_of(rates, currency, "CLOSING", close_date)
    rate_avg = rate_of(rates, currency, "AVERAGE", close_date)

    lc_open = lc_line_balances(tbp, entity, open_date)
    lc_close = lc_line_balances(tbp, entity, close_date)
    na_open_lc = net_assets(lc_open)
    na_close_lc = net_assets(lc_close)
    share_open = opening_amount(ctx["opening"], entity, "SHARE_CAPITAL")
    retained_open = opening_amount(ctx["opening"], entity, "RETAINED_EARNINGS")
    cta_file_open = opening_amount(ctx["opening"], entity, "CTA")
    cta_open = na_open_lc * rate_open - share_open - retained_open

    is_lc = {account: sum_presented(tbp, entity, close_date, account)
             for account, _ in ctx["income_accounts"]}
    ni_lc = sum(is_lc.values())
    is_usd = {account: amount * rate_avg for account, amount in is_lc.items()}
    ni_usd = sum(is_usd.values())
    div_lc_tb = -sum_presented(tbp, entity, close_date, DIVIDENDS_ACCOUNT)
    div_lc_ev, div_usd = event_flows(ctx["events_usd"], entity, DIVIDEND_EVENT)
    contrib_lc_ev, contrib_usd = event_flows(ctx["events_usd"], entity, CONTRIBUTION_EVENT)
    contrib_lc_tb = (sum_presented(tbp, entity, close_date, SHARE_CAPITAL_ACCOUNT)
                     - sum_presented(tbp, entity, open_date, SHARE_CAPITAL_ACCOUNT))
    re_lc_open = sum_presented(tbp, entity, open_date, RETAINED_EARNINGS_ACCOUNT)
    re_lc_close = sum_presented(tbp, entity, close_date, RETAINED_EARNINGS_ACCOUNT)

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
    """Step-1 validation rows for one entity: TB integrity, balance sheets, CTA, equity roll-forwards."""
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
        receivable = results[row.creditor_entity_id]["bs"][row.as_of][IC_RECEIVABLE]
        payable = results[row.debtor_entity_id]["bs"][row.as_of][IC_PAYABLE]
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
    seller_accounts = {SALE_TYPE: REVENUE_IC_ACCOUNT, INTEREST_TYPE: INTEREST_INCOME_ACCOUNT}
    buyer_accounts = {INTEREST_TYPE: INTEREST_EXPENSE_IC_ACCOUNT}
    rows = []
    for (seller, tx_type), total in tx.groupby(["seller_entity_id", "transaction_type"])["usd"].sum().items():
        account = seller_accounts.get(tx_type)
        if account is not None:
            rows.append(check_row(f"IC {tx_type} recorded by seller = IC file (average rate)", seller,
                                  total, results[seller]["is_usd"][account]))
    for (buyer, tx_type), total in tx.groupby(["buyer_entity_id", "transaction_type"])["usd"].sum().items():
        account = buyer_accounts.get(tx_type)
        if account is not None:
            rows.append(check_row(f"IC {tx_type} recorded by buyer = -IC file (average rate)", buyer,
                                  -total, results[buyer]["is_usd"][account]))
    return rows


def ic_equity_checks(ctx, results):
    """Intercompany dividends and contributions vs the receiving and paying entities' books."""
    events = ctx["events_usd"]
    rows = []
    dividends = events.loc[(events["event_type"] == DIVIDEND_EVENT) & (events["counterparty_entity_id"] != "")]
    for receiver, total in dividends.groupby("counterparty_entity_id")["usd"].sum().items():
        rows.append(check_row("Dividend income (7300) = intercompany dividends paid (spot)", receiver,
                              total, results[receiver]["is_usd"][INTERCOMPANY_DIVIDEND_ACCOUNT]))
    contributions = events.loc[(events["event_type"] == CONTRIBUTION_EVENT)
                               & (events["counterparty_entity_id"] != "")]
    for payer, total in contributions.groupby("counterparty_entity_id")["usd"].sum().items():
        bs = results[payer]["bs"]
        increase = bs[ctx["close_date"]][INVESTMENT_LINE] - bs[ctx["open_date"]][INVESTMENT_LINE]
        rows.append(check_row("Increase in investment in subsidiaries = contributions paid (spot)",
                              payer, total, increase))
    return rows


def investment_checks(ctx, results):
    """Parent's investment in subsidiaries (USD) vs the subsidiaries' share capital (USD)."""
    rows = []
    for parent, subs in parent_map(ctx["entities"]).items():
        for date in (ctx["open_date"], ctx["close_date"]):
            expected = sum(results[sub]["bs"][date][SHARE_CAPITAL_LINE] for sub in subs)
            actual = results[parent]["bs"][date][INVESTMENT_LINE]
            rows.append(check_row(f"Investment in subsidiaries = subsidiaries' share capital at {date}",
                                  parent, expected, actual))
    return rows


def ppe_roll_checks(ctx, results):
    """Step-1 PP&E checks: roll-forward (local currency) vs the trial balances and the depreciation expense."""
    open_date, close_date = ctx["open_date"], ctx["close_date"]
    rows = []
    for entity in ctx["entities"]["entity_id"]:
        res = results[entity]
        gross_change = (sum_presented(ctx["tbp"], entity, close_date, GROSS_PPE_ACCOUNT)
                        - sum_presented(ctx["tbp"], entity, open_date, GROSS_PPE_ACCOUNT))
        rows.append(check_row("PP&E roll-forward opening net = TB at opening", entity,
                              roll_total(ctx["ppe"], entity, MOVEMENT_OPENING), res["lc_open"][PPE_NET]))
        rows.append(check_row("PP&E roll-forward closing net = TB at closing", entity,
                              roll_total(ctx["ppe"], entity, MOVEMENT_CLOSING), res["lc_close"][PPE_NET]))
        rows.append(check_row("Depreciation expense (6100) = roll-forward depreciation", entity,
                              roll_total(ctx["ppe"], entity, MOVEMENT_DEPRECIATION),
                              res["is_lc"][DEPRECIATION_ACCOUNT]))
        rows.append(check_row("Additions in roll-forward = increase in gross PP&E in TB", entity,
                              roll_total(ctx["ppe"], entity, MOVEMENT_ADDITIONS), gross_change))
    return rows


def build_context(inputs):
    """Collect the read-only data, rates, currencies and derived dates used by every calculation."""
    tb = inputs["tb"]
    open_date, close_date = period_ends(tb)
    rates = build_rate_table(inputs["fx"])
    entities = inputs["entities"]
    return {
        "entities": entities,
        "currency": dict(zip(entities["entity_id"], entities["functional_currency"])),
        "account_names": dict(zip(inputs["accounts"]["account_id"], inputs["accounts"]["account_name"])),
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
    """Translate every entity and run the step-1 entity and group validation checks."""
    currency = ctx["currency"]
    results = {entity: translate_entity(entity, currency[entity], ctx) for entity in currency}
    check_rows = [row for entity in currency
                  for row in entity_checks(entity, currency[entity], ctx, results[entity])]
    check_rows += ic_loan_checks(ctx, results)
    check_rows += ic_transaction_checks(ctx, results)
    check_rows += ic_equity_checks(ctx, results)
    check_rows += investment_checks(ctx, results)
    check_rows += ppe_roll_checks(ctx, results)
    return results, check_rows


def balance_sheet_table(results, entity_ids, dates):
    """Long table: entity, period end, line item, USD amount (step 1)."""
    rows = [(entity, date, item, results[entity]["bs"][date][item])
            for entity in entity_ids for date in dates for item in BALANCE_SHEET_ORDER]
    return pd.DataFrame(rows, columns=["entity_id", "period_end", "line_item", "amount_usd"])


def income_table(results, entity_ids, accounts):
    """Long table: entity, income-statement account name, USD amount, plus net income (step 1)."""
    rows = []
    for entity in entity_ids:
        rows += [(entity, name, results[entity]["is_usd"][account]) for account, name in accounts]
        rows.append((entity, "Net income", results[entity]["ni_usd"]))
    return pd.DataFrame(rows, columns=["entity_id", "line_item", "amount_usd"])


# ======================================================================
# Step 2: eliminations, consolidation and equity roll-forward
# ======================================================================

def make_elim_row(period, elimination, entity, key, label, adj, asset):
    """One side of an elimination entry: adjustment in presented sign and its debit effect."""
    return {"period_end": period, "elimination": elimination, "entity_id": entity,
            "key": key, "label": label, "adj": float(adj),
            "dr": float(adj if asset else -adj)}


def elim_total(elims, period, key):
    """Total of all elimination adjustments to one line (balance-sheet line or account id) at one date."""
    mask = (elims["period_end"] == period) & (elims["key"] == key)
    return float(elims.loc[mask, "adj"].sum())


def loan_elims(ctx, results):
    """Elimination 1: US01 intercompany loan receivable against BR01 intercompany loan payable."""
    rows = []
    for row in ctx["ic_balances"].itertuples(index=False):
        if row.instrument != LOAN_INSTRUMENT:
            continue
        receivable = results[row.creditor_entity_id]["bs"][row.as_of][IC_RECEIVABLE]
        payable = results[row.debtor_entity_id]["bs"][row.as_of][IC_PAYABLE]
        rows.append(make_elim_row(row.as_of, ELIM_LOAN, row.creditor_entity_id,
                                  IC_RECEIVABLE, IC_RECEIVABLE, -receivable, True))
        rows.append(make_elim_row(row.as_of, ELIM_LOAN, row.debtor_entity_id,
                                  IC_PAYABLE, IC_PAYABLE, -payable, False))
    return rows


def interest_elims(ctx, results):
    """Elimination 2: intercompany interest income against intercompany interest expense."""
    close, names, rows = ctx["close_date"], ctx["account_names"], []
    for entity in ctx["currency"]:
        for account in (INTEREST_INCOME_ACCOUNT, INTEREST_EXPENSE_IC_ACCOUNT):
            amount = results[entity]["is_usd"][account]
            if abs(amount) > ZERO:
                rows.append(make_elim_row(close, ELIM_INTEREST, entity, account,
                                          names[account], -amount, False))
    return rows


def sales_elims(ctx, results):
    """Elimination 3: intercompany revenue against the buyers' cost of goods sold (no unrealized profit)."""
    close, names, rates, rows = ctx["close_date"], ctx["account_names"], ctx["rates"], []
    for entity in ctx["currency"]:
        amount = results[entity]["is_usd"][REVENUE_IC_ACCOUNT]
        if abs(amount) > ZERO:
            rows.append(make_elim_row(close, ELIM_SALES, entity, REVENUE_IC_ACCOUNT,
                                      names[REVENUE_IC_ACCOUNT], -amount, False))
    sales = ctx["ic_transactions"].loc[ctx["ic_transactions"]["transaction_type"] == SALE_TYPE]
    for row in sales.itertuples(index=False):
        buyer_currency = ctx["currency"][row.buyer_entity_id]
        usd = row.amount * rate_of(rates, buyer_currency, "AVERAGE", close)
        rows.append(make_elim_row(close, ELIM_SALES, row.buyer_entity_id, COGS_ACCOUNT,
                                  names[COGS_ACCOUNT], usd, False))
    return rows


def dividend_elims(ctx, results):
    """Elimination 4: US01 dividend income against the dividends declared by UK01 and JP01."""
    close, names, rows = ctx["close_date"], ctx["account_names"], []
    for entity in ctx["currency"]:
        amount = results[entity]["is_usd"][INTERCOMPANY_DIVIDEND_ACCOUNT]
        if abs(amount) > ZERO:
            rows.append(make_elim_row(close, ELIM_DIVIDENDS, entity, INTERCOMPANY_DIVIDEND_ACCOUNT,
                                      names[INTERCOMPANY_DIVIDEND_ACCOUNT], -amount, False))
    events = ctx["events_usd"]
    paid_to_group = events.loc[(events["event_type"] == DIVIDEND_EVENT)
                               & (events["counterparty_entity_id"] != "")]
    for row in paid_to_group.itertuples(index=False):
        rows.append(make_elim_row(close, ELIM_DIVIDENDS, row.entity_id, DIVIDENDS_ACCOUNT,
                                  DIVIDENDS_LABEL, row.usd, False))
    return rows


def investment_elims(ctx, results):
    """Elimination 5: investment in subsidiaries against subsidiaries' historical share capital, both dates."""
    rows = []
    for parent, subs in parent_map(ctx["entities"]).items():
        for date in (ctx["open_date"], ctx["close_date"]):
            investment = results[parent]["bs"][date][INVESTMENT_LINE]
            rows.append(make_elim_row(date, ELIM_INVESTMENT, parent, INVESTMENT_LINE,
                                      INVESTMENT_LINE, -investment, True))
            for sub in subs:
                capital = results[sub]["bs"][date][SHARE_CAPITAL_LINE]
                rows.append(make_elim_row(date, ELIM_INVESTMENT, sub, SHARE_CAPITAL_LINE,
                                          SHARE_CAPITAL_LINE, -capital, False))
    return rows


def build_eliminations(ctx, results):
    """All elimination entries as one table, one row per side."""
    rows = (loan_elims(ctx, results) + interest_elims(ctx, results)
            + sales_elims(ctx, results) + dividend_elims(ctx, results)
            + investment_elims(ctx, results))
    return pd.DataFrame(rows, columns=ELIM_COLUMNS)


def consolidated_raw(results, elims, entity_ids, date):
    """Sum of entity balance-sheet lines plus eliminations, for every line (including eliminated ones)."""
    lines = ASSET_LINES + LIABILITY_LINES + (SHARE_CAPITAL_LINE, RETAINED_LINE, CTA_LINE)
    return {line: sum(results[e]["bs"][date][line] for e in entity_ids)
            + elim_total(elims, date, line) for line in lines}


def consolidated_statement(raw):
    """Consolidated balance sheet in the required line order."""
    total_assets = sum(raw[line] for line in CONSOLIDATED_ASSET_LINES)
    total_liabilities = sum(raw[line] for line in CONSOLIDATED_LIABILITY_LINES)
    share, retained, aoci = raw[SHARE_CAPITAL_LINE], raw[RETAINED_LINE], raw[CTA_LINE]
    total_equity = share + retained + aoci
    values = {
        **{line: raw[line] for line in CONSOLIDATED_ASSET_LINES},
        "Total assets": total_assets,
        **{line: raw[line] for line in CONSOLIDATED_LIABILITY_LINES},
        "Total liabilities": total_liabilities,
        SHARE_CAPITAL_LINE: share,
        RETAINED_LINE: retained,
        AOCI_LABEL: aoci,
        "Total equity": total_equity,
        "Total liabilities and equity": total_liabilities + total_equity,
    }
    return {item: float(values[item]) for item in CONSOLIDATED_BS_ORDER}


def consolidated_income(results, elims, entity_ids, close_date):
    """Consolidated income statement for 2025 in the required line order, with net income."""
    values = {}
    for label, accounts in CONSOLIDATED_IS:
        values[label] = (sum(results[e]["is_usd"][acct] for e in entity_ids for acct in accounts)
                         + sum(elim_total(elims, close_date, acct) for acct in accounts))
    values[NET_INCOME_LINE] = sum(values[label] for label, _ in CONSOLIDATED_IS)
    return {label: float(values[label]) for label in CONSOLIDATED_IS_ORDER}


def dividends_consolidated(ctx, elims, close_date):
    """Consolidated dividends declared: all entity dividends (USD) less those eliminated (negative)."""
    events = ctx["events_usd"]
    all_paid = float(events.loc[events["event_type"] == DIVIDEND_EVENT, "usd"].sum())
    return -all_paid + elim_total(elims, close_date, DIVIDENDS_ACCOUNT)


def external_dividends(ctx):
    """Dividends paid to external shareholders (no counterparty), positive USD amount."""
    events = ctx["events_usd"]
    mask = (events["event_type"] == DIVIDEND_EVENT) & (events["counterparty_entity_id"] == "")
    return float(events.loc[mask, "usd"].sum())


def intragroup_dividends(ctx):
    """Dividends paid between group entities (positive USD amount)."""
    events = ctx["events_usd"]
    mask = (events["event_type"] == DIVIDEND_EVENT) & (events["counterparty_entity_id"] != "")
    return float(events.loc[mask, "usd"].sum())


def equity_rollforward(stmt_open, net_income, dividends, oci):
    """Equity roll-forward by component, with a total; balances and increases positive, dividends negative."""
    opening = {SHARE_CAPITAL_LINE: stmt_open[SHARE_CAPITAL_LINE],
               RETAINED_LINE: stmt_open[RETAINED_LINE],
               AOCI_LABEL: stmt_open[AOCI_LABEL]}
    movements = {
        SHARE_CAPITAL_LINE: (0.0, 0.0, 0.0),
        RETAINED_LINE: (net_income, dividends, 0.0),
        AOCI_LABEL: (0.0, 0.0, oci),
    }
    per_component = {}
    for component in (SHARE_CAPITAL_LINE, RETAINED_LINE, AOCI_LABEL):
        ni, div, other = movements[component]
        start = opening[component]
        per_component[component] = {
            "Opening balance": start, "Net income": ni, "Dividends declared": div,
            "Other comprehensive income": other,
            "Closing balance": start + ni + div + other,
        }
    per_component["Total equity"] = {
        line: sum(per_component[c][line] for c in (SHARE_CAPITAL_LINE, RETAINED_LINE, AOCI_LABEL))
        for line in ROLL_LINES
    }
    rows = [(component, line, float(per_component[component][line]))
            for component in ROLL_COMPONENTS for line in ROLL_LINES]
    return pd.DataFrame(rows, columns=["component", "line_item", "amount_usd"])


def consolidate(ctx, results):
    """Eliminations, consolidated statements and equity roll-forward for the group."""
    entity_ids = list(ctx["currency"])
    open_date, close_date = ctx["open_date"], ctx["close_date"]
    elims = build_eliminations(ctx, results)
    raw = {date: consolidated_raw(results, elims, entity_ids, date) for date in (open_date, close_date)}
    stmt = {date: consolidated_statement(raw[date]) for date in (open_date, close_date)}
    is_values = consolidated_income(results, elims, entity_ids, close_date)
    dividends = dividends_consolidated(ctx, elims, close_date)
    oci = sum(results[e]["bs"][close_date][CTA_LINE] - results[e]["bs"][open_date][CTA_LINE]
              for e in entity_ids)
    roll = equity_rollforward(stmt[open_date], is_values[NET_INCOME_LINE], dividends, oci)
    return {"entity_ids": entity_ids, "elims": elims, "raw": raw, "stmt": stmt,
            "is": is_values, "dividends": dividends, "roll": roll}


def roll_closing(roll, component):
    """Closing balance of one component in the equity roll-forward."""
    mask = (roll["component"] == component) & (roll["line_item"] == "Closing balance")
    return float(roll.loc[mask, "amount_usd"].iloc[0])


def sales_currency_mismatch(ctx):
    """Number of intercompany sales not invoiced in the buyer's functional currency."""
    sales = ctx["ic_transactions"].loc[ctx["ic_transactions"]["transaction_type"] == SALE_TYPE]
    return sum(1 for row in sales.itertuples(index=False)
               if row.denomination_currency != ctx["currency"][row.buyer_entity_id])


def ic_usd_total(ctx, tx_type):
    """Intercompany transactions of one type translated at the average rate of their denomination currency."""
    tx = ctx["ic_transactions"].loc[ctx["ic_transactions"]["transaction_type"] == tx_type]
    return sum(row.amount * rate_of(ctx["rates"], row.denomination_currency, "AVERAGE", ctx["close_date"])
               for row in tx.itertuples(index=False))


def consolidation_checks(ctx, results, cons):
    """Step-2 validation rows: eliminations, consolidated statements, roll-forward and eliminated amounts."""
    open_date, close_date = ctx["open_date"], ctx["close_date"]
    elims, raw, stmt, roll = cons["elims"], cons["raw"], cons["stmt"], cons["roll"]
    entity_ids, names = cons["entity_ids"], ctx["account_names"]
    rows = []
    for (name, period), total in elims.groupby(["elimination", "period_end"])["dr"].sum().items():
        rows.append(check_row(f"Elimination entry '{name}' nets to zero at {period}", GROUP, 0.0, total))
    for date in (open_date, close_date):
        rows.append(check_row(f"Consolidated balance sheet balances at {date}", GROUP,
                              stmt[date]["Total assets"], stmt[date]["Total liabilities and equity"]))
        for line in ELIMINATED_BS_LINES:
            rows.append(check_row(f"{line} is zero after elimination at {date}", GROUP,
                                  0.0, raw[date][line]))
    for account in ELIMINATED_IS_ACCOUNTS:
        value = (sum(results[e]["is_usd"][account] for e in entity_ids)
                 + elim_total(elims, close_date, account))
        rows.append(check_row(f"{names[account]} is zero after elimination", GROUP, 0.0, value))
    rows.append(check_row("Consolidated net income = entity net income - intragroup dividends", GROUP,
                          sum(results[e]["ni_usd"] for e in entity_ids) - intragroup_dividends(ctx),
                          cons["is"][NET_INCOME_LINE]))
    rows.append(check_row("Interest elimination = IC interest in IC transactions file", GROUP,
                          ic_usd_total(ctx, INTEREST_TYPE), -elim_total(elims, close_date, INTEREST_INCOME_ACCOUNT)))
    rows.append(check_row("Sales elimination = IC sales in IC transactions file", GROUP,
                          ic_usd_total(ctx, SALE_TYPE), -elim_total(elims, close_date, REVENUE_IC_ACCOUNT)))
    rows.append(check_row("Dividend elimination = intercompany dividend income (7300)", GROUP,
                          sum(results[e]["is_usd"][INTERCOMPANY_DIVIDEND_ACCOUNT] for e in entity_ids),
                          elim_total(elims, close_date, DIVIDENDS_ACCOUNT)))
    rows.append(check_row("IC sales invoiced in buyer's functional currency (mismatched rows)", GROUP,
                          0.0, sales_currency_mismatch(ctx)))
    for component in ROLL_COMPONENTS:
        rows.append(check_row(f"Equity roll-forward closing {component} = consolidated balance sheet at {close_date}",
                              GROUP, stmt[close_date][component], roll_closing(roll, component)))
    rows.append(check_row("Consolidated dividends = dividends paid to external shareholders", GROUP,
                          -external_dividends(ctx), cons["dividends"]))
    return rows


# ======================================================================
# Step 3: entity cash flows, consolidated cash-flow statement, PP&E roll-forward
# ======================================================================

def delta(current, previous, line):
    """Change of one balance-sheet line between two dates (local currency or USD)."""
    return current[line] - previous[line]


def entity_cash_flows(entity, ctx, results):
    """Entity cash flows in local currency and USD.

    Operating and investing flows are translated at the 2025 average rate; dividends and
    contributions at their event-date spot rate; the translation effect on cash is the
    difference between the closing cash in USD and the opening cash plus translated flows.
    """
    res, rates, ppe = results[entity], ctx["rates"], ctx["ppe"]
    ccy = ctx["currency"][entity]
    open_d, close_d = ctx["open_date"], ctx["close_date"]
    c_open = rate_of(rates, ccy, "CLOSING", open_d)
    c_close = rate_of(rates, ccy, "CLOSING", close_d)
    avg = rate_of(rates, ccy, "AVERAGE", close_d)
    lo, lc = res["lc_open"], res["lc_close"]

    ni_lc = res["figures"]["ni_lc"]
    dep_lc = -res["is_lc"][DEPRECIATION_ACCOUNT]
    fx_lc = -res["is_lc"][FX_ACCOUNT]
    d_rec = delta(lc, lo, TRADE_REC)
    d_inv = delta(lc, lo, INVENTORY)
    d_ap = delta(lc, lo, TRADE_PAYABLE)
    d_tax = delta(lc, lo, TAX_PAYABLE)
    d_ltd = delta(lc, lo, LTD_LINE)
    d_ic_pay = delta(lc, lo, IC_PAYABLE)
    d_invest = delta(lc, lo, INVESTMENT_LINE)
    adds_lc = ppe_amount(ppe, entity, GROSS_COMPONENT, MOVEMENT_ADDITIONS)
    contrib_lc = res["figures"]["contrib_lc_tb"]
    div_lc = res["figures"]["div_lc_tb"]
    _, contrib_usd = event_flows(ctx["events_usd"], entity, CONTRIBUTION_EVENT)
    _, div_usd = event_flows(ctx["events_usd"], entity, DIVIDEND_EVENT)
    cash_open, cash_close = lo[CASH_LINE], lc[CASH_LINE]

    op_lc = ni_lc + dep_lc + fx_lc - d_rec - d_inv + d_ap + d_tax
    inv_lc = -adds_lc - d_invest
    fin_lc = d_ltd + contrib_lc - div_lc
    op_usd, inv_usd = op_lc * avg, inv_lc * avg
    fin_usd = d_ltd * avg + contrib_usd - div_usd
    fx_usd = (cash_open * (c_close - c_open)
              + (op_lc + inv_lc + d_ltd) * (c_close - avg)
              + (contrib_lc * c_close - contrib_usd)
              - (div_lc * c_close - div_usd))
    return {
        "cash_open_lc": cash_open, "cash_close_lc": cash_close,
        "dcash_lc": cash_close - cash_open,
        "op_lc": op_lc, "inv_lc": inv_lc, "fin_lc": fin_lc,
        "op_usd": op_usd, "inv_usd": inv_usd, "fin_usd": fin_usd, "fx_usd": fx_usd,
        "cash_open_usd": cash_open * c_open, "cash_close_usd": cash_close * c_close,
        "c_open": c_open, "c_close": c_close, "avg": avg,
        "dep_usd": dep_lc * avg,
        "fx_addback_usd": fx_lc * avg,
        "fx_addback_lc": fx_lc,
        "d_ic_pay_lc": d_ic_pay,
        "rec_cash_usd": -d_rec * avg,
        "inv_cash_usd": -d_inv * avg,
        "ap_cash_usd": d_ap * avg,
        "tax_cash_usd": d_tax * avg,
        "capex_usd": -adds_lc * avg,
        "adds_lc": adds_lc,
        "borrow_usd": max(d_ltd, 0.0) * avg,
        "repay_usd": min(d_ltd, 0.0) * avg,
        "contrib_usd": contrib_usd,
        "div_usd": div_usd,
    }


def sum_flow(flows, key):
    """Sum one cash-flow component over all entities."""
    return float(sum(flows[entity][key] for entity in flows))


def cash_flow_statement(ctx, cons, flows):
    """Consolidated cash-flow statement rows (section, line item, USD) and its totals."""
    open_d, close_d = ctx["open_date"], ctx["close_date"]
    ni = cons["is"][NET_INCOME_LINE]
    operating = [
        ("Operating", NET_INCOME_LINE, ni),
        ("Operating", "Depreciation expense", sum_flow(flows, "dep_usd")),
        ("Operating", FX_LOSS_CASH_LINE, sum_flow(flows, "fx_addback_usd")),
        ("Operating", "Change in trade receivables", sum_flow(flows, "rec_cash_usd")),
        ("Operating", "Change in inventories", sum_flow(flows, "inv_cash_usd")),
        ("Operating", "Change in trade payables", sum_flow(flows, "ap_cash_usd")),
        ("Operating", "Change in income taxes payable", sum_flow(flows, "tax_cash_usd")),
    ]
    op_total = sum(amount for _, _, amount in operating)
    investing = [("Investing", "Capital expenditures", sum_flow(flows, "capex_usd"))]
    inv_total = sum(amount for _, _, amount in investing)
    financing = [
        ("Financing", "Dividends paid to shareholders", -external_dividends(ctx)),
        ("Financing", "Proceeds from borrowings", sum_flow(flows, "borrow_usd")),
        ("Financing", "Repayments of borrowings", sum_flow(flows, "repay_usd")),
    ]
    fin_total = sum(amount for _, _, amount in financing)
    fx_total = sum_flow(flows, "fx_usd")
    net_change = op_total + inv_total + fin_total + fx_total
    cash_begin = cons["stmt"][open_d][CASH_LINE]
    cash_end = cash_begin + net_change
    rows = (operating
            + [("Operating", "Net cash from operating activities", op_total)]
            + investing
            + [("Investing", "Net cash used in investing activities", inv_total)]
            + financing
            + [("Financing", "Net cash from financing activities", fin_total),
               ("Reconciliation", FX_EFFECT_LINE, fx_total),
               ("Reconciliation", "Net change in cash and cash equivalents", net_change),
               ("Reconciliation", CASH_BEGIN_LINE, cash_begin),
               ("Reconciliation", CASH_END_LINE, cash_end)])
    totals = {"op": op_total, "inv": inv_total, "fin": fin_total, "fx": fx_total,
              "net": net_change, "begin": cash_begin, "end": cash_end}
    frame = pd.DataFrame(rows, columns=["section", "line_item", "amount_usd"])
    return frame, totals


def ppe_components(ctx, entity, res):
    """PP&E roll-forward of one entity in USD: gross cost and accumulated depreciation, with the FX line."""
    rates, ppe = ctx["rates"], ctx["ppe"]
    ccy = ctx["currency"][entity]
    c_open = rate_of(rates, ccy, "CLOSING", ctx["open_date"])
    c_close = rate_of(rates, ccy, "CLOSING", ctx["close_date"])
    avg = rate_of(rates, ccy, "AVERAGE", ctx["close_date"])

    g_open = ppe_amount(ppe, entity, GROSS_COMPONENT, MOVEMENT_OPENING)
    g_adds = ppe_amount(ppe, entity, GROSS_COMPONENT, MOVEMENT_ADDITIONS)
    g_close = ppe_amount(ppe, entity, GROSS_COMPONENT, MOVEMENT_CLOSING)
    a_open = ppe_amount(ppe, entity, ACCUMULATED_COMPONENT, MOVEMENT_OPENING)
    a_dep = ppe_amount(ppe, entity, ACCUMULATED_COMPONENT, MOVEMENT_DEPRECIATION)
    a_close = ppe_amount(ppe, entity, ACCUMULATED_COMPONENT, MOVEMENT_CLOSING)

    gross = {
        "Opening balance": g_open * c_open,
        "Additions": g_adds * avg,
        "Depreciation": 0.0,
        "Foreign exchange translation difference":
            g_open * (c_close - c_open) + g_adds * (c_close - avg),
    }
    gross["Closing balance"] = sum(gross[line] for line in PPE_LINES[:4])
    accumulated = {
        "Opening balance": a_open * c_open,
        "Additions": 0.0,
        "Depreciation": a_dep * avg,
        "Foreign exchange translation difference":
            a_open * (c_close - c_open) + a_dep * (c_close - avg),
    }
    accumulated["Closing balance"] = sum(accumulated[line] for line in PPE_LINES[:4])
    net = {line: gross[line] + accumulated[line] for line in PPE_LINES}
    closing_check = {"gross": g_close * c_close, "accumulated": a_close * c_close}
    return {"Gross cost": gross, "Accumulated depreciation": accumulated,
            "Net book value": net, "closing_check": closing_check,
            "disposals_lc": ppe_amount(ppe, entity, GROSS_COMPONENT, MOVEMENT_DISPOSALS)
            + ppe_amount(ppe, entity, ACCUMULATED_COMPONENT, MOVEMENT_DISPOSALS)}


def add_components(parts):
    """Sum several PP&E component dicts line by line (used for the group)."""
    return {component: {line: sum(part[component][line] for part in parts) for line in PPE_LINES}
            for component in PPE_COMPONENTS}


def ppe_rollforward(ctx, entity_ids):
    """PP&E roll-forward in USD for every entity and for the group."""
    per_entity = {entity: ppe_components(ctx, entity, None) for entity in entity_ids}
    per_entity[GROUP] = add_components([per_entity[e] for e in entity_ids])
    return per_entity


def ppe_output(per_entity, entity_ids):
    """Long table: entity_id, component, line_item, amount_usd."""
    rows = [(entity, component, line, per_entity[entity][component][line])
            for entity in entity_ids + [GROUP]
            for component in PPE_COMPONENTS for line in PPE_LINES]
    return pd.DataFrame(rows, columns=["entity_id", "component", "line_item", "amount_usd"])


def cash_and_ppe_checks(ctx, results, cons, flows, cash_totals, ppe_roll):
    """Step-3 validation rows: cash-flow tie-out and PP&E roll-forward tie-out."""
    open_d, close_d = ctx["open_date"], ctx["close_date"]
    stmt, names = cons["stmt"], ctx["account_names"]
    rows = []
    net_bs = stmt[close_d][CASH_LINE] - stmt[open_d][CASH_LINE]
    rows.append(check_row("Operating + investing + financing + FX effect = net change in BS cash", GROUP,
                          net_bs, cash_totals["op"] + cash_totals["inv"] + cash_totals["fin"] + cash_totals["fx"]))
    rows.append(check_row("Cash at beginning + net change = consolidated balance-sheet cash", GROUP,
                          stmt[close_d][CASH_LINE], cash_totals["begin"] + cash_totals["net"]))
    rows.append(check_row("Operating cash flow = entity operating cash flows - intragroup dividends", GROUP,
                          sum_flow(flows, "op_usd") - intragroup_dividends(ctx), cash_totals["op"]))
    rows.append(check_row("Depreciation add-back = consolidated depreciation expense", GROUP,
                          -cons["is"]["Depreciation expense"], sum_flow(flows, "dep_usd")))
    rows.append(check_row("Dividends paid to shareholders = consolidated dividends declared", GROUP,
                          cons["dividends"], -external_dividends(ctx)))
    group_additions = ppe_roll[GROUP]["Gross cost"]["Additions"]
    rows.append(check_row("Capital expenditures = PP&E additions (USD)", GROUP,
                          -group_additions, sum_flow(flows, "capex_usd")))
    for entity in ctx["entities"]["entity_id"]:
        f = flows[entity]
        rows.append(check_row("Entity cash flows (LC) reconcile to change in cash", entity,
                              f["dcash_lc"], f["op_lc"] + f["inv_lc"] + f["fin_lc"]))
        rows.append(check_row("Entity translated cash = opening cash + translated flows + FX effect", entity,
                              f["cash_close_usd"],
                              f["cash_open_usd"] + f["op_usd"] + f["inv_usd"] + f["fin_usd"] + f["fx_usd"]))
        rows.append(check_row(f"FX loss on IC loan = change in IC loan payable (LC)", entity,
                              f["d_ic_pay_lc"], f["fx_addback_lc"]))
    for entity in ctx["entities"]["entity_id"]:
        res, pp = results[entity], ppe_roll[entity]
        rows.append(check_row("PP&E roll-forward gross closing = TB closing gross (USD)", entity,
                              pp["closing_check"]["gross"], pp["Gross cost"]["Closing balance"]))
        rows.append(check_row("PP&E roll-forward accumulated depreciation closing = TB (USD)", entity,
                              pp["closing_check"]["accumulated"], pp["Accumulated depreciation"]["Closing balance"]))
        rows.append(check_row("PP&E net book value opening = balance sheet 2024-12-31", entity,
                              res["bs"][ctx["open_date"]][PPE_NET], pp["Net book value"]["Opening balance"]))
        rows.append(check_row("PP&E net book value closing = balance sheet 2025-12-31", entity,
                              res["bs"][ctx["close_date"]][PPE_NET], pp["Net book value"]["Closing balance"]))
        rows.append(check_row("PP&E depreciation (USD) = depreciation expense (IS)", entity,
                              res["is_usd"][DEPRECIATION_ACCOUNT],
                              pp["Accumulated depreciation"]["Depreciation"]))
        rows.append(check_row("PP&E disposals = 0 (none in 2025; not modelled)", entity,
                              0.0, pp["disposals_lc"]))
    group = ppe_roll[GROUP]["Net book value"]
    rows.append(check_row("Group PP&E net book value opening = consolidated balance sheet 2024-12-31", GROUP,
                          stmt[open_d][PPE_NET], group["Opening balance"]))
    rows.append(check_row("Group PP&E net book value closing = consolidated balance sheet 2025-12-31", GROUP,
                          stmt[close_d][PPE_NET], group["Closing balance"]))
    rows.append(check_row(f"{names[DEPRECIATION_ACCOUNT]} (group) = PP&E roll-forward depreciation", GROUP,
                          cons["is"]["Depreciation expense"],
                          ppe_roll[GROUP]["Accumulated depreciation"]["Depreciation"]))
    return rows


# ======================================================================
# Output tables
# ======================================================================

def tidy(frame, columns, digits):
    """Round the listed columns and turn negative zero into zero for clean output."""
    return frame.assign(**{column: frame[column].round(digits) + 0.0 for column in columns})


def checks_table(rows):
    """Validation rows as a table with the required columns."""
    return pd.DataFrame(rows, columns=CHECK_COLUMNS)


def eliminations_output(elims):
    """eliminations.csv: period_end, elimination, line_item, amount_usd (one row per side)."""
    return pd.DataFrame({
        "period_end": elims["period_end"],
        "elimination": elims["elimination"],
        "line_item": elims["entity_id"] + ": " + elims["label"],
        "amount_usd": elims["adj"],
    }).loc[lambda frame: frame["amount_usd"].abs() > ZERO].reset_index(drop=True)


def consolidated_bs_output(stmt, dates):
    """consolidated_balance_sheet.csv: period_end, line_item, amount_usd."""
    rows = [(date, item, stmt[date][item]) for date in dates for item in CONSOLIDATED_BS_ORDER]
    return pd.DataFrame(rows, columns=["period_end", "line_item", "amount_usd"])


def consolidated_is_output(is_values):
    """consolidated_income_statement.csv: line_item, amount_usd."""
    return pd.DataFrame(list(is_values.items()), columns=["line_item", "amount_usd"])


def save_table(out_dir, name, frame, amount_columns, digits):
    """Save one table as CSV with plain numbers."""
    tidy(frame, amount_columns, digits).to_csv(
        out_dir / name, index=False, float_format=f"%.{digits}f")


def save_outputs(out_dir, tables):
    """Save every table of steps 1, 2 and 3 with the required file names."""
    out_dir.mkdir(parents=True, exist_ok=True)
    save_table(out_dir, "entity_balance_sheet_usd.csv", tables["bs"], ["amount_usd"], 2)
    save_table(out_dir, "entity_income_statement_usd.csv", tables["inc"], ["amount_usd"], 2)
    save_table(out_dir, "eliminations.csv", tables["elim"], ["amount_usd"], 2)
    save_table(out_dir, "consolidated_income_statement.csv", tables["cis"], ["amount_usd"], 2)
    save_table(out_dir, "consolidated_balance_sheet.csv", tables["cbs"], ["amount_usd"], 2)
    save_table(out_dir, "equity_rollforward.csv", tables["roll"], ["amount_usd"], 2)
    save_table(out_dir, "consolidated_cash_flow.csv", tables["cf"], ["amount_usd"], 2)
    save_table(out_dir, "ppe_rollforward_usd.csv", tables["ppe"], ["amount_usd"], 2)
    save_table(out_dir, "checks.csv", tables["checks"], ["expected", "actual", "difference"], 4)


# ======================================================================
# Terminal output
# ======================================================================

def print_title(title):
    """Print a titled banner."""
    bar = "=" * 110
    print(f"\n{bar}\n{title}\n{bar}")


def print_frame(frame, digits=2):
    """Print a table without the index; amounts rounded, with thousands separators and no negative zero."""
    numeric = list(frame.select_dtypes("number").columns)
    shown = frame.assign(**{column: frame[column].round(digits) + 0.0 for column in numeric})
    print(shown.to_string(index=False, float_format=lambda value: f"{value:,.{digits}f}"))


def print_step1(bs_long, inc_long, entities):
    """Print each entity's translated balance sheets and the 2025 income statement table."""
    names = dict(zip(entities["entity_id"], entities["entity_name"]))
    for entity in entities["entity_id"]:
        table = (bs_long.loc[bs_long["entity_id"] == entity]
                 .pivot(index="line_item", columns="period_end", values="amount_usd")
                 .reindex(list(BALANCE_SHEET_ORDER))
                 .rename_axis(columns=None)
                 .reset_index())
        print_title(f"STEP 1 - BALANCE SHEET IN USD - {entity} ({names[entity]})")
        print_frame(table)
    line_order = list(dict.fromkeys(inc_long["line_item"]))
    table = (inc_long.pivot(index="line_item", columns="entity_id", values="amount_usd")
             .reindex(line_order).rename_axis(columns=None).reset_index())
    print_title("STEP 1 - INCOME STATEMENT 2025 IN USD (average rate; revenue +, expenses -)")
    print_frame(table)


def print_step2(elim_out, cis_out, cbs_out, roll_out):
    """Print eliminations, consolidated statements and the equity roll-forward."""
    print_title("STEP 2 - ELIMINATION ENTRIES (adjustment to each line, presented sign)")
    print_frame(elim_out)
    print_title("STEP 2 - CONSOLIDATED INCOME STATEMENT 2025 IN USD")
    print_frame(cis_out)
    table = (cbs_out.pivot(index="line_item", columns="period_end", values="amount_usd")
             .reindex(list(CONSOLIDATED_BS_ORDER)).rename_axis(columns=None).reset_index())
    print_title("STEP 2 - CONSOLIDATED BALANCE SHEET IN USD")
    print_frame(table)
    print_title("STEP 2 - EQUITY ROLL-FORWARD 2025 IN USD (balances and increases +, dividends -)")
    print_frame(roll_out)


def print_step3(cf_out, ppe_out):
    """Print the consolidated cash-flow statement and the PP&E roll-forward for each entity and the group."""
    print_title("STEP 3 - CONSOLIDATED CASH-FLOW STATEMENT 2025 IN USD (indirect method)")
    print_frame(cf_out)
    print_title("STEP 3 - PP&E ROLL-FORWARD IN USD (gross cost, accumulated depreciation, net book value)")
    print_frame(ppe_out)


def print_checks(checks):
    """Print the validation table and a summary line."""
    print_title("VALIDATION CHECKS (check, expected, actual, difference, PASS/FAIL)")
    print_frame(checks.rename(columns={"status": "PASS/FAIL"}))
    passed = int((checks["status"] == "PASS").sum())
    print(f"\n{passed} PASS, {len(checks) - passed} FAIL, out of {len(checks)} checks")


def main():
    """Run steps 1 to 3 end to end: read inputs, translate, consolidate, build statements, write outputs, print."""
    base = Path(__file__).resolve().parent
    inputs = read_inputs(base.joinpath(DATA_FOLDER))
    ctx = build_context(inputs)
    results, step1_rows = translate_group(ctx)

    entity_ids = list(ctx["currency"])
    dates = (ctx["open_date"], ctx["close_date"])
    bs_long = balance_sheet_table(results, entity_ids, dates)
    inc_long = income_table(results, entity_ids, ctx["income_accounts"])

    cons = consolidate(ctx, results)
    step2_rows = consolidation_checks(ctx, results, cons)

    flows = {entity: entity_cash_flows(entity, ctx, results) for entity in entity_ids}
    cf_out, cash_totals = cash_flow_statement(ctx, cons, flows)
    ppe_roll = ppe_rollforward(ctx, entity_ids)
    ppe_out = ppe_output(ppe_roll, entity_ids)
    step3_rows = cash_and_ppe_checks(ctx, results, cons, flows, cash_totals, ppe_roll)

    checks = checks_table(step1_rows + step2_rows + step3_rows)
    elim_out = eliminations_output(cons["elims"])
    cis_out = consolidated_is_output(cons["is"])
    cbs_out = consolidated_bs_output(cons["stmt"], dates)
    tables = {"bs": bs_long, "inc": inc_long, "elim": elim_out, "cis": cis_out,
              "cbs": cbs_out, "roll": cons["roll"], "cf": cf_out, "ppe": ppe_out,
              "checks": checks}
    out_dir = base.joinpath(*OUTPUT_FOLDER)
    save_outputs(out_dir, tables)

    print_step1(bs_long, inc_long, ctx["entities"])
    print_step2(elim_out, cis_out, cbs_out, cons["roll"])
    print_step3(cf_out, ppe_out)
    print_checks(checks)
    print(f"\nFiles written to {out_dir}")


if __name__ == "__main__":
    main()
