"""Meridian Table Foods - FY2025 year-end close and consolidation.

Step 1 - translation: translate every entity's trial balances into USD under the ASC 830-30
current-rate method.
Step 2 - consolidation: add up the six translated entities, eliminate the intercompany items and
build the group statements under ASC 810. Every subsidiary is wholly owned and was formed by the
parent, so there is no goodwill and no non-controlling interest.

Translation rules
    Assets and liabilities     closing rate of the balance-sheet date
    Income-statement accounts  average rate of the year
    Share capital              historical USD reported last year, plus the year's capital
                               contributions at the spot rate of the contribution date
    Dividends                  spot rate of the declaration date
    Retained earnings          opening USD + net income USD - dividends USD
    CTA                        the amount that makes translated equity equal translated net assets

Elimination entries (debit side / credit side)
    Intercompany loan            loan payable of the debtor / loan receivable of the creditor
    Intercompany interest        interest income of the lender / interest expense of the borrower
    Intercompany sales of goods  intercompany revenue of the seller / cost of goods sold of the buyers
    Intercompany dividends       dividend income of the recipient / dividends declared to group entities
    Investment in subsidiaries   share capital of the subsidiaries / investment of the parent
    Everything else stays in the consolidated statements. CTA is presented as accumulated other
    comprehensive income; the year's other comprehensive income is the translation adjustment.

Sign conventions
    Input files, translated account rows and elimination entries: debits positive, credits negative.
    Equity components and statements: presentation signs (assets, liabilities, equity, revenues and
    gains positive; expenses, losses, a debit CTA and dividends in the roll-forward negative).

Amounts are kept at full precision and rounded to cents only when they are printed or saved.

Usage: save this file next to the data/ folder and run `python turn2.py`. Inputs are read only
from the original CSV files in data/; results are printed and saved to output/turn2/.
"""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------------------
# Constants (structure only - no balances, rates or event amounts)
# --------------------------------------------------------------------------------------

DATA_FOLDER = "data"
OUTPUT_FOLDER = ("output", "turn2")

INPUT_FILES = (
    ("entities", "data_entities.csv"),
    ("accounts", "data_chart_of_accounts.csv"),
    ("trial_balances", "data_trial_balances.csv"),
    ("fx_rates", "data_fx_rates.csv"),
    ("opening_equity", "data_opening_translated_equity.csv"),
    ("equity_events", "data_equity_events.csv"),
    ("ic_balances", "data_intercompany_balances.csv"),
    ("ic_transactions", "data_intercompany_transactions.csv"),
)
OUTPUT_FILES = (
    ("balance_sheet", "entity_balance_sheet_usd.csv"),
    ("income_statement", "entity_income_statement_usd.csv"),
    ("eliminations", "eliminations.csv"),
    ("consolidated_income_statement", "consolidated_income_statement.csv"),
    ("consolidated_balance_sheet", "consolidated_balance_sheet.csv"),
    ("equity_rollforward", "equity_rollforward.csv"),
    ("checks", "checks.csv"),
)

POST_CLOSING = "POST_CLOSING"
PRE_CLOSING = "PRE_CLOSING"
NET_ASSET_TYPES = ("ASSET", "LIABILITY")
INCOME_STATEMENT = "IS"
CLOSING = "CLOSING"
AVERAGE = "AVERAGE"
SPOT = "SPOT"
DIVIDEND = "DIVIDEND"
CAPITAL_CONTRIBUTION = "CAPITAL_CONTRIBUTION"
LOAN = "LOAN"
INTEREST = "INTEREST"
SALE_OF_GOODS = "SALE_OF_GOODS"
INTERCOMPANY = "Y"

ACCOUNT_INVESTMENT_IN_SUBSIDIARIES = 1600
ACCOUNT_IC_LOAN_RECEIVABLE = 1700
ACCOUNT_IC_LOAN_PAYABLE = 2700
ACCOUNT_SHARE_CAPITAL = 3000
ACCOUNT_RETAINED_EARNINGS = 3100
ACCOUNT_DIVIDENDS_DECLARED = 3150
ACCOUNT_IC_REVENUE = 4100
ACCOUNT_COST_OF_GOODS_SOLD = 5000
ACCOUNT_IC_INTEREST_INCOME = 7000
ACCOUNT_IC_INTEREST_EXPENSE = 7110
ACCOUNT_IC_DIVIDEND_INCOME = 7300

SHARE_CAPITAL = "Share capital"
RETAINED_EARNINGS = "Retained earnings"
CTA = "Cumulative translation adjustment"
TOTAL_ASSETS = "Total assets"
TOTAL_LIABILITIES = "Total liabilities"
TOTAL_EQUITY = "Total equity"
TOTAL_LIABILITIES_AND_EQUITY = "Total liabilities and equity"
NET_INCOME = "Net income"
AOCI = "Accumulated other comprehensive income"
OPENING_BALANCE = "Opening balance"
DIVIDENDS_DECLARED = "Dividends declared"
OTHER_COMPREHENSIVE_INCOME = "Other comprehensive income"
CLOSING_BALANCE = "Closing balance"

# Balance-sheet line items in presentation order, with the accounts that feed each line.
# Intercompany lines appear in the entity statements only; they are eliminated on consolidation.
THIRD_PARTY_ASSET_LINES = (
    ("Cash and cash equivalents", (1000,)),
    ("Trade receivables", (1100,)),
    ("Inventories", (1200,)),
    ("Property plant and equipment - net", (1500, 1510)),
)
INTERCOMPANY_ASSET_LINES = (
    ("Investment in subsidiaries", (ACCOUNT_INVESTMENT_IN_SUBSIDIARIES,)),
    ("Intercompany loan receivable", (ACCOUNT_IC_LOAN_RECEIVABLE,)),
)
THIRD_PARTY_LIABILITY_LINES = (
    ("Trade payables", (2000,)),
    ("Income taxes payable", (2100,)),
    ("Long-term debt", (2500,)),
)
INTERCOMPANY_LIABILITY_LINES = (("Intercompany loan payable", (ACCOUNT_IC_LOAN_PAYABLE,)),)
ASSET_LINES = THIRD_PARTY_ASSET_LINES + INTERCOMPANY_ASSET_LINES
LIABILITY_LINES = THIRD_PARTY_LIABILITY_LINES + INTERCOMPANY_LIABILITY_LINES
EQUITY_LINES = (SHARE_CAPITAL, RETAINED_EARNINGS, CTA)
OPENING_EQUITY_COMPONENTS = (
    ("SHARE_CAPITAL", SHARE_CAPITAL),
    ("RETAINED_EARNINGS", RETAINED_EARNINGS),
    ("CTA", CTA),
)

CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")
CHECK_TOLERANCE = 0.005  # half a cent: two amounts agree when they are equal to the cent
GROUP = "GROUP"  # entity_id shown on group-level checks

# Consolidated statements: line items in presentation order, with the accounts that feed each line.
CONSOLIDATED_INCOME_LINES = (
    ("Revenue", (4000,)),
    ("Cost of goods sold", (ACCOUNT_COST_OF_GOODS_SOLD,)),
    ("Selling general and administrative expenses", (6000,)),
    ("Depreciation expense", (6100,)),
    ("Interest expense", (7100,)),
    ("Foreign exchange transaction gain (loss)", (7200,)),
    ("Income tax expense", (8000,)),
)
CONSOLIDATED_EQUITY_LINES = (SHARE_CAPITAL, RETAINED_EARNINGS, AOCI)
ROLLFORWARD_COMPONENTS = (*CONSOLIDATED_EQUITY_LINES, TOTAL_EQUITY)
ROLLFORWARD_LINES = (OPENING_BALANCE, NET_INCOME, DIVIDENDS_DECLARED, OTHER_COMPREHENSIVE_INCOME, CLOSING_BALANCE)

ELIMINATION_LOAN = "Intercompany loan"
ELIMINATION_INTEREST = "Intercompany interest"
ELIMINATION_SALES = "Intercompany sales of goods"
ELIMINATION_DIVIDENDS = "Intercompany dividends"
ELIMINATION_INVESTMENT = "Investment in subsidiaries"

LEDGER_COLUMNS = ("entity_id", "period_end", "account_id", "amount_usd")
ELIMINATION_COLUMNS = ("period_end", "elimination", "account_id", "amount_usd")


# --------------------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------------------


def read_input(path):
    """Read one input CSV (UTF-8, comma-delimited, header row); empty fields become NaN, dates stay ISO text."""
    return pd.read_csv(path, encoding="utf-8-sig")


def load_inputs(data_dir):
    """Load the input files of this step into a dict of DataFrames keyed by a short name."""
    return {name: read_input(data_dir / file_name) for name, file_name in INPUT_FILES}


def entity_index(entities):
    """Return the entity ids in file order as an index named entity_id."""
    return pd.Index(entities["entity_id"], name="entity_id")


def single_value(values, description):
    """Return the only distinct value of a Series; fail if there is none or more than one."""
    distinct = list(values.dropna().unique())
    if len(distinct) != 1:
        raise ValueError(f"Expected exactly one {description}, found {distinct}")
    return str(distinct[0])


def reporting_dates(trial_balances):
    """Return (opening_date, closing_date): the period ends of the post-closing and pre-closing trial balances."""
    stage = trial_balances["tb_stage"]
    opening_date = single_value(trial_balances.loc[stage == POST_CLOSING, "period_end"], "post-closing period end")
    closing_date = single_value(trial_balances.loc[stage == PRE_CLOSING, "period_end"], "pre-closing period end")
    return opening_date, closing_date


def day_after(iso_date):
    """Return the ISO date of the day after iso_date (the first day of the year that follows an opening date)."""
    return (date.fromisoformat(iso_date) + timedelta(days=1)).isoformat()


def classify_trial_balances(trial_balances, accounts, entities):
    """Add account_name, account_type, statement and functional_currency to every trial-balance row."""
    account_columns = ["account_id", "account_name", "account_type", "statement"]
    entity_columns = ["entity_id", "functional_currency"]
    classified = trial_balances.merge(accounts[account_columns], on="account_id", how="left", validate="many_to_one")
    classified = classified.merge(entities[entity_columns], on="entity_id", how="left", validate="many_to_one")
    unknown = classified[classified["account_type"].isna() | classified["functional_currency"].isna()]
    if not unknown.empty:
        keys = unknown[["entity_id", "account_id"]].drop_duplicates().to_dict("records")
        raise ValueError(f"Trial-balance rows with an unknown entity or account: {keys}")
    return classified


# --------------------------------------------------------------------------------------
# FX rates and translation
# --------------------------------------------------------------------------------------


def dated_rates(fx_rates, rate_type):
    """Return the rates of one point-in-time type (CLOSING or SPOT) as columns currency, rate_date, rate."""
    rows = fx_rates[fx_rates["rate_type"] == rate_type]
    return rows[["currency", "rate_date", "usd_per_unit"]].rename(columns={"usd_per_unit": "rate"})


def average_rates(fx_rates, period_start, period_end):
    """Return the average rates of one period as columns currency, rate."""
    in_period = (fx_rates["period_start"] == period_start) & (fx_rates["rate_date"] == period_end)
    rows = fx_rates[(fx_rates["rate_type"] == AVERAGE) & in_period]
    return rows[["currency", "usd_per_unit"]].rename(columns={"usd_per_unit": "rate"})


def translate(rows, rates, keys, rate_name):
    """Add rate and amount_usd (= amount_lc x rate) to rows, joining one FX rate per row on keys.

    Columns left by an earlier translation are replaced. Fails if a rate is missing or not unique.
    """
    base = rows.drop(columns=["rate", "amount_usd"], errors="ignore")
    rated = base.merge(rates, on=list(keys), how="left", validate="many_to_one")
    missing = rated.loc[rated["rate"].isna(), list(keys)].drop_duplicates()
    if not missing.empty:
        raise ValueError(f"Missing {rate_name} rate for {missing.to_dict('records')}")
    return rated.assign(amount_usd=rated["amount_lc"] * rated["rate"])


def translate_at_closing_rate(rows, fx_rates, rate_date):
    """Translate rows at the closing rate of rate_date (one date for all rows, or one date per row)."""
    dated = rows.assign(rate_date=rate_date)
    return translate(dated, dated_rates(fx_rates, CLOSING), ("currency", "rate_date"), "closing")


def translate_net_assets(trial_balances, fx_rates):
    """Translate every asset and liability balance at the closing rate of its own balance-sheet date."""
    rows = trial_balances[trial_balances["account_type"].isin(NET_ASSET_TYPES)]
    return translate_at_closing_rate(rows, fx_rates, rows["period_end"])


def translate_income_statement(trial_balances, fx_rates, opening_date, closing_date):
    """Translate the income-statement accounts of the pre-closing trial balances at the year's average rate."""
    in_year = (trial_balances["statement"] == INCOME_STATEMENT) & (trial_balances["period_end"] == closing_date)
    rates = average_rates(fx_rates, day_after(opening_date), closing_date)
    return translate(trial_balances[in_year], rates, ("currency",), "average")


def translate_equity_events(equity_events, fx_rates):
    """Translate dividends and capital contributions at the spot rate of their event date."""
    rows = equity_events.rename(columns={"amount": "amount_lc"}).assign(rate_date=equity_events["event_date"])
    return translate(rows, dated_rates(fx_rates, SPOT), ("currency", "rate_date"), "spot")


# --------------------------------------------------------------------------------------
# Translated equity
# --------------------------------------------------------------------------------------


def sum_by_entity(rows, column, entity_ids):
    """Sum one column per entity in the order of entity_ids; entities without rows get 0.0."""
    return rows.groupby("entity_id")[column].sum().reindex(entity_ids, fill_value=0.0)


def event_totals(events, event_type, column, entity_ids):
    """Sum one column of the equity events of one type per entity."""
    return sum_by_entity(events[events["event_type"] == event_type], column, entity_ids)


def reported_opening_equity(opening_equity, opening_date, entity_ids):
    """Return last year's reported share capital, retained earnings and CTA per entity, credits positive."""
    rows = opening_equity[opening_equity["as_of"] == opening_date]
    wide = rows.groupby(["entity_id", "component"])["amount_usd"].sum().unstack("component")
    reported = wide.reindex(index=entity_ids, columns=[component for component, _ in OPENING_EQUITY_COMPONENTS])
    if reported.isna().any().any():
        raise ValueError(f"Opening translated equity at {opening_date} is incomplete")
    return (-reported).set_axis([line_item for _, line_item in OPENING_EQUITY_COMPONENTS], axis=1)


def with_balancing_cta(equity, net_assets):
    """Add the CTA that makes share capital + retained earnings + CTA equal translated net assets."""
    return equity.assign(**{CTA: net_assets - equity[SHARE_CAPITAL] - equity[RETAINED_EARNINGS]})


def translated_equity(reported_opening, net_assets_usd, income_usd, events_usd, dates, entity_ids):
    """Return share capital, retained earnings and CTA per entity and balance-sheet date, credits positive.

    Opening share capital and retained earnings are the USD amounts reported last year. Closing share
    capital adds the year's contributions at spot; closing retained earnings add net income (average rate)
    and deduct dividends (spot rate). CTA is the balancing amount at both dates.
    """
    opening_date, closing_date = dates
    net_assets = {
        period_end: sum_by_entity(net_assets_usd[net_assets_usd["period_end"] == period_end], "amount_usd", entity_ids)
        for period_end in dates
    }
    net_income = -sum_by_entity(income_usd, "amount_usd", entity_ids)
    dividends = event_totals(events_usd, DIVIDEND, "amount_usd", entity_ids)
    contributions = event_totals(events_usd, CAPITAL_CONTRIBUTION, "amount_usd", entity_ids)
    opening = reported_opening[[SHARE_CAPITAL, RETAINED_EARNINGS]]
    closing = pd.DataFrame(
        {
            SHARE_CAPITAL: opening[SHARE_CAPITAL] + contributions,
            RETAINED_EARNINGS: opening[RETAINED_EARNINGS] + net_income - dividends,
        }
    )
    by_date = {
        opening_date: with_balancing_cta(opening, net_assets[opening_date]),
        closing_date: with_balancing_cta(closing, net_assets[closing_date]),
    }
    return pd.concat(by_date, names=["period_end"]).reorder_levels(["entity_id", "period_end"])


def closing_rate_effect(rows, fx_rates, closing_date, entity_ids):
    """Return, per entity, the USD value of rows at the closing rate of closing_date minus their translated value."""
    at_closing = translate_at_closing_rate(rows, fx_rates, closing_date)
    return sum_by_entity(at_closing, "amount_usd", entity_ids) - sum_by_entity(rows, "amount_usd", entity_ids)


def cta_movement(fx_rates, work):
    """Return the year's translation adjustment per entity, computed from the rates and not from the balance sheet.

    Translation adjustment = opening net assets x (closing rate - opening rate)
                           + net income x (closing rate - average rate)
                           + capital contributions x (closing rate - spot rate)
                           - dividends x (closing rate - spot rate)
    """
    opening_date, closing_date = work["dates"]
    entity_ids, net_assets, events = work["entity_ids"], work["net_assets_usd"], work["events_usd"]
    opening_net_assets = net_assets[net_assets["period_end"] == opening_date]
    contributions = events[events["event_type"] == CAPITAL_CONTRIBUTION]
    dividends = events[events["event_type"] == DIVIDEND]
    return (
        closing_rate_effect(opening_net_assets, fx_rates, closing_date, entity_ids)
        - closing_rate_effect(work["income_usd"], fx_rates, closing_date, entity_ids)  # profit is a credit (negative)
        + closing_rate_effect(contributions, fx_rates, closing_date, entity_ids)
        - closing_rate_effect(dividends, fx_rates, closing_date, entity_ids)
    )


def cta_rollforward(fx_rates, work):
    """Recompute the closing CTA per entity: the CTA reported last year plus the year's translation adjustment."""
    return work["reported_opening"][CTA] + cta_movement(fx_rates, work)


# --------------------------------------------------------------------------------------
# Statements
# --------------------------------------------------------------------------------------


def line_names(lines):
    """Return the line-item names of one balance-sheet section."""
    return [line_item for line_item, _ in lines]


def balance_sheet_line_items():
    """Return every balance-sheet line item in presentation order."""
    return (
        *line_names(ASSET_LINES),
        TOTAL_ASSETS,
        *line_names(LIABILITY_LINES),
        TOTAL_LIABILITIES,
        *EQUITY_LINES,
        TOTAL_EQUITY,
        TOTAL_LIABILITIES_AND_EQUITY,
    )


def balance_sheet_line_map():
    """Return the mapping account_id -> balance-sheet line item and presentation sign (assets +1, liabilities -1)."""
    sections = ((ASSET_LINES, 1.0), (LIABILITY_LINES, -1.0))
    records = [
        (account_id, line_item, sign)
        for lines, sign in sections
        for line_item, account_ids in lines
        for account_id in account_ids
    ]
    return pd.DataFrame(records, columns=["account_id", "line_item", "sign"])


def balance_sheet_wide(net_assets_usd, equity):
    """Return one row per entity and date and one column per balance-sheet line item, in presentation signs."""
    mapped = net_assets_usd.merge(balance_sheet_line_map(), on="account_id", how="left", validate="many_to_one")
    unmapped = sorted(mapped.loc[mapped["line_item"].isna(), "account_id"].unique())
    if unmapped:
        raise ValueError(f"Accounts without a balance-sheet line item: {unmapped}")
    presented = mapped.assign(amount=mapped["amount_usd"] * mapped["sign"])
    lines = presented.groupby(["entity_id", "period_end", "line_item"])["amount"].sum().unstack("line_item")
    assets, liabilities = line_names(ASSET_LINES), line_names(LIABILITY_LINES)
    wide = lines.reindex(index=equity.index, columns=assets + liabilities).fillna(0.0).join(equity)
    wide = wide.assign(
        **{
            TOTAL_ASSETS: wide[assets].sum(axis=1),
            TOTAL_LIABILITIES: wide[liabilities].sum(axis=1),
            TOTAL_EQUITY: wide[list(EQUITY_LINES)].sum(axis=1),
        }
    )
    wide = wide.assign(**{TOTAL_LIABILITIES_AND_EQUITY: wide[TOTAL_LIABILITIES] + wide[TOTAL_EQUITY]})
    return wide[list(balance_sheet_line_items())]


def income_statement_wide(income_usd, accounts, entity_ids):
    """Return one row per entity and one column per income-statement account plus Net income.

    Revenues and gains are positive, expenses and losses negative; accounts an entity does not use are 0.
    """
    income_accounts = accounts[accounts["statement"] == INCOME_STATEMENT]
    presented = income_usd.assign(amount=-income_usd["amount_usd"])
    by_account = presented.groupby(["entity_id", "account_id"])["amount"].sum().unstack("account_id")
    wide = by_account.reindex(index=entity_ids, columns=income_accounts["account_id"].tolist()).fillna(0.0)
    wide = wide.set_axis(income_accounts["account_name"].tolist(), axis=1)
    return wide.assign(**{NET_INCOME: wide.sum(axis=1)})


def round_amounts(frame, columns):
    """Round amount columns to cents and turn negative zero into zero (used only at the output boundary)."""
    return frame.assign(**{column: frame[column].round(2) + 0.0 for column in columns})


def to_long(wide, key_columns, key_values, line_items):
    """Unpivot a wide statement into rows (keys, line_item, amount_usd) in presentation order, rounded to cents."""
    keys = [*key_columns, "line_item"]
    flat = wide.rename_axis(columns=None).reset_index()
    long = flat.melt(id_vars=list(key_columns), var_name="line_item", value_name="amount_usd")
    order = pd.MultiIndex.from_product([*key_values, list(line_items)], names=keys)
    ordered = long.set_index(keys)["amount_usd"].reindex(order).reset_index()
    return round_amounts(ordered, ["amount_usd"])


# --------------------------------------------------------------------------------------
# Consolidation (ASC 810)
# --------------------------------------------------------------------------------------


def equity_account_rows(amounts, account_id, period_end):
    """Return ledger rows of one equity account at one date from per-entity amounts (debits positive)."""
    rows = amounts.rename("amount_usd").rename_axis("entity_id").reset_index()
    return rows.assign(period_end=period_end, account_id=account_id)[list(LEDGER_COLUMNS)]


def translated_ledger(work):
    """Return every entity's translated balances by account (debits positive, credits negative).

    It holds assets and liabilities at both dates, the year's income-statement accounts, share capital at
    historical USD, opening retained earnings (at both dates, as in a pre-closing trial balance) and dividends
    declared at spot. CTA has no account in the chart of accounts and stays in the equity table.
    """
    dates, equity = work["dates"], work["equity"]
    opening_earnings = -work["reported_opening"][RETAINED_EARNINGS]
    dividends = event_totals(work["events_usd"], DIVIDEND, "amount_usd", work["entity_ids"])
    share_capital = {period_end: -equity.xs(period_end, level="period_end")[SHARE_CAPITAL] for period_end in dates}
    parts = [
        work["net_assets_usd"][list(LEDGER_COLUMNS)],
        work["income_usd"][list(LEDGER_COLUMNS)],
        *[equity_account_rows(share_capital[period_end], ACCOUNT_SHARE_CAPITAL, period_end) for period_end in dates],
        *[equity_account_rows(opening_earnings, ACCOUNT_RETAINED_EARNINGS, period_end) for period_end in dates],
        equity_account_rows(dividends, ACCOUNT_DIVIDENDS_DECLARED, dates[1]),
    ]
    return pd.concat(parts, ignore_index=True)


def reversing_amount(ledger, entity_ids, account_id, period_end):
    """Return the amount that reverses the translated balance of one account of the given entities at one date."""
    held = (
        ledger["entity_id"].isin(list(entity_ids))
        & (ledger["account_id"] == account_id)
        & (ledger["period_end"] == period_end)
    )
    return -float(ledger.loc[held, "amount_usd"].sum())


def elimination_entry(period_end, elimination, debit, credit):
    """Build one elimination entry from its debit side and its credit side, each an (account_id, amount) pair."""
    rows = [(period_end, elimination, account_id, amount) for account_id, amount in (debit, credit)]
    return pd.DataFrame(rows, columns=list(ELIMINATION_COLUMNS))


def eliminate_loans(ledger, ic_balances, period_end):
    """Eliminate the creditors' intercompany loan receivable against the debtors' intercompany loan payable."""
    loans = ic_balances[(ic_balances["instrument"] == LOAN) & (ic_balances["as_of"] == period_end)]
    payable = reversing_amount(ledger, loans["debtor_entity_id"], ACCOUNT_IC_LOAN_PAYABLE, period_end)
    receivable = reversing_amount(ledger, loans["creditor_entity_id"], ACCOUNT_IC_LOAN_RECEIVABLE, period_end)
    debit, credit = (ACCOUNT_IC_LOAN_PAYABLE, payable), (ACCOUNT_IC_LOAN_RECEIVABLE, receivable)
    return elimination_entry(period_end, ELIMINATION_LOAN, debit, credit)


def eliminate_interest(ledger, ic_transactions, period_end):
    """Eliminate the lenders' intercompany interest income against the borrowers' intercompany interest expense."""
    in_year = (ic_transactions["transaction_type"] == INTEREST) & (ic_transactions["period_end"] == period_end)
    interest = ic_transactions[in_year]
    income = reversing_amount(ledger, interest["seller_entity_id"], ACCOUNT_IC_INTEREST_INCOME, period_end)
    expense = reversing_amount(ledger, interest["buyer_entity_id"], ACCOUNT_IC_INTEREST_EXPENSE, period_end)
    debit, credit = (ACCOUNT_IC_INTEREST_INCOME, income), (ACCOUNT_IC_INTEREST_EXPENSE, expense)
    return elimination_entry(period_end, ELIMINATION_INTEREST, debit, credit)


def eliminate_sales(ledger, ic_transactions, fx_rates, dates):
    """Eliminate the sellers' intercompany revenue against the buyers' cost of goods sold.

    The buyers' side is the invoiced amount (in the buyer's currency) at the year's average rate. All of the
    goods were resold to third parties, so there is no unrealized profit in inventory to eliminate.
    """
    opening_date, closing_date = dates
    in_year = (ic_transactions["transaction_type"] == SALE_OF_GOODS) & (ic_transactions["period_end"] == closing_date)
    sales = ic_transactions[in_year]
    invoiced = sales.rename(columns={"amount": "amount_lc", "denomination_currency": "currency"})
    rates = average_rates(fx_rates, day_after(opening_date), closing_date)
    purchases = translate(invoiced, rates, ("currency",), "average")
    revenue = reversing_amount(ledger, sales["seller_entity_id"], ACCOUNT_IC_REVENUE, closing_date)
    debit = (ACCOUNT_IC_REVENUE, revenue)
    credit = (ACCOUNT_COST_OF_GOODS_SOLD, -float(purchases["amount_usd"].sum()))
    return elimination_entry(closing_date, ELIMINATION_SALES, debit, credit)


def eliminate_dividends(ledger, events_usd, entity_ids, period_end):
    """Eliminate the recipients' intercompany dividend income against the dividends declared to group entities."""
    to_group_entity = events_usd["counterparty_entity_id"].isin(list(entity_ids))
    internal = events_usd[(events_usd["event_type"] == DIVIDEND) & to_group_entity]
    income = reversing_amount(ledger, internal["counterparty_entity_id"], ACCOUNT_IC_DIVIDEND_INCOME, period_end)
    debit = (ACCOUNT_IC_DIVIDEND_INCOME, income)
    credit = (ACCOUNT_DIVIDENDS_DECLARED, -float(internal["amount_usd"].sum()))
    return elimination_entry(period_end, ELIMINATION_DIVIDENDS, debit, credit)


def eliminate_investments(ledger, entities, period_end):
    """Eliminate the parents' investment in subsidiaries against the subsidiaries' share capital at historical USD."""
    subsidiaries = entities[entities["parent_entity_id"].notna()]
    parents = subsidiaries["parent_entity_id"]
    share_capital = reversing_amount(ledger, subsidiaries["entity_id"], ACCOUNT_SHARE_CAPITAL, period_end)
    investment = reversing_amount(ledger, parents, ACCOUNT_INVESTMENT_IN_SUBSIDIARIES, period_end)
    debit, credit = (ACCOUNT_SHARE_CAPITAL, share_capital), (ACCOUNT_INVESTMENT_IN_SUBSIDIARIES, investment)
    return elimination_entry(period_end, ELIMINATION_INVESTMENT, debit, credit)


def build_eliminations(inputs, work, ledger):
    """Return every elimination entry (debits positive, credits negative), by date and in the order of the entries."""
    opening_date, closing_date = work["dates"]
    balances, transactions = inputs["ic_balances"], inputs["ic_transactions"]
    entries = [
        eliminate_loans(ledger, balances, opening_date),
        eliminate_investments(ledger, inputs["entities"], opening_date),
        eliminate_loans(ledger, balances, closing_date),
        eliminate_interest(ledger, transactions, closing_date),
        eliminate_sales(ledger, transactions, inputs["fx_rates"], work["dates"]),
        eliminate_dividends(ledger, work["events_usd"], work["entity_ids"], closing_date),
        eliminate_investments(ledger, inputs["entities"], closing_date),
    ]
    return pd.concat(entries, ignore_index=True)


def consolidated_ledger(ledger, eliminations):
    """Return consolidated balances by date and account: the sum of all entities plus the elimination entries."""
    columns = ["period_end", "account_id", "amount_usd"]
    combined = pd.concat([ledger[columns], eliminations[columns]], ignore_index=True)
    return combined.groupby(["period_end", "account_id"], as_index=False)["amount_usd"].sum()


def account_totals(consolidated, period_end):
    """Return the consolidated balances at one date as a Series indexed by account_id."""
    rows = consolidated[consolidated["period_end"] == period_end]
    return rows.set_index("account_id")["amount_usd"]


def line_total(balances, account_ids):
    """Sum the balances of the given accounts; accounts without a balance count as 0.0."""
    return float(sum(balances.get(account_id, 0.0) for account_id in account_ids))


def closing_accounts(accounts):
    """Return the accounts that close into retained earnings: opening balance, dividends and the income statement."""
    income_accounts = accounts.loc[accounts["statement"] == INCOME_STATEMENT, "account_id"].tolist()
    return (ACCOUNT_RETAINED_EARNINGS, ACCOUNT_DIVIDENDS_DECLARED, *income_accounts)


def unmapped_income_accounts(accounts):
    """Return the non-intercompany income-statement accounts that have no consolidated line item."""
    mapped = {account_id for _, account_ids in CONSOLIDATED_INCOME_LINES for account_id in account_ids}
    presented = accounts[(accounts["statement"] == INCOME_STATEMENT) & (accounts["is_intercompany"] != INTERCOMPANY)]
    return sorted(int(account_id) for account_id in set(presented["account_id"]) - mapped)


def consolidated_income_lines(consolidated, accounts, closing_date):
    """Return the consolidated income statement as line items (revenues and gains positive, expenses negative).

    Intercompany accounts are not presented: they must be zero after the eliminations, which the checks verify.
    """
    unmapped = unmapped_income_accounts(accounts)
    if unmapped:
        raise ValueError(f"Income-statement accounts without a consolidated line item: {unmapped}")
    balances = account_totals(consolidated, closing_date)
    lines = pd.Series({line_item: -line_total(balances, ids) for line_item, ids in CONSOLIDATED_INCOME_LINES})
    return pd.concat([lines, pd.Series({NET_INCOME: lines.sum()})])


def consolidated_balance_sheet_line_items():
    """Return every consolidated balance-sheet line item in presentation order."""
    return (
        *line_names(THIRD_PARTY_ASSET_LINES),
        TOTAL_ASSETS,
        *line_names(THIRD_PARTY_LIABILITY_LINES),
        TOTAL_LIABILITIES,
        *CONSOLIDATED_EQUITY_LINES,
        TOTAL_EQUITY,
        TOTAL_LIABILITIES_AND_EQUITY,
    )


def consolidated_balance_sheet_at(consolidated, accounts, aoci, period_end):
    """Return the consolidated balance sheet at one date as line items in presentation signs.

    Retained earnings close the consolidated ledger (opening balance, the income-statement accounts and
    dividends declared). Intercompany lines are not presented: they must be zero after the eliminations.
    """
    balances = account_totals(consolidated, period_end)
    assets = pd.Series({line_item: line_total(balances, ids) for line_item, ids in THIRD_PARTY_ASSET_LINES})
    liabilities = pd.Series({line_item: -line_total(balances, ids) for line_item, ids in THIRD_PARTY_LIABILITY_LINES})
    equity = pd.Series(
        {
            SHARE_CAPITAL: -line_total(balances, (ACCOUNT_SHARE_CAPITAL,)),
            RETAINED_EARNINGS: -line_total(balances, closing_accounts(accounts)),
            AOCI: aoci,
        }
    )
    totals = pd.Series(
        {
            TOTAL_ASSETS: assets.sum(),
            TOTAL_LIABILITIES: liabilities.sum(),
            TOTAL_EQUITY: equity.sum(),
            TOTAL_LIABILITIES_AND_EQUITY: liabilities.sum() + equity.sum(),
        }
    )
    return pd.concat([assets, liabilities, equity, totals])[list(consolidated_balance_sheet_line_items())]


def group_aoci(equity, period_end):
    """Return the group's accumulated other comprehensive income at one date: the sum of the entities' CTA."""
    return float(equity.xs(period_end, level="period_end")[CTA].sum())


def equity_rollforward(balance_sheets, income_lines, dividends, other_comprehensive_income, dates):
    """Return the consolidated equity roll-forward: one row per line item and one column per component.

    Closing balances are the opening balances plus the year's movements, so they do not depend on the closing
    balance sheet; the checks compare the two.
    """
    components = list(CONSOLIDATED_EQUITY_LINES)
    movements = {
        OPENING_BALANCE: balance_sheets[dates[0]][components],
        NET_INCOME: pd.Series({RETAINED_EARNINGS: income_lines[NET_INCOME]}),
        DIVIDENDS_DECLARED: pd.Series({RETAINED_EARNINGS: -dividends}),
        OTHER_COMPREHENSIVE_INCOME: pd.Series({AOCI: other_comprehensive_income}),
    }
    table = pd.DataFrame(movements).T.reindex(columns=components).fillna(0.0)
    closing = table.sum().rename(CLOSING_BALANCE).to_frame().T
    table = pd.concat([table, closing]).reindex(list(ROLLFORWARD_LINES))
    return table.assign(**{TOTAL_EQUITY: table.sum(axis=1)})


def run_consolidation(inputs, work):
    """Consolidate the translated entities: post the eliminations and build the group statements."""
    dates, accounts = work["dates"], inputs["accounts"]
    ledger = translated_ledger(work)
    eliminations = build_eliminations(inputs, work, ledger)
    consolidated = consolidated_ledger(ledger, eliminations)
    income_lines = consolidated_income_lines(consolidated, accounts, dates[1])
    balance_sheets = {
        period_end: consolidated_balance_sheet_at(
            consolidated, accounts, group_aoci(work["equity"], period_end), period_end
        )
        for period_end in dates
    }
    dividends = line_total(account_totals(consolidated, dates[1]), (ACCOUNT_DIVIDENDS_DECLARED,))
    other_comprehensive_income = float(cta_movement(inputs["fx_rates"], work).sum())
    return {
        "eliminations": eliminations,
        "consolidated": consolidated,
        "income_lines": income_lines,
        "balance_sheets": balance_sheets,
        "rollforward": equity_rollforward(balance_sheets, income_lines, dividends, other_comprehensive_income, dates),
    }


def eliminations_table(eliminations, accounts):
    """Return the elimination entries as period_end, elimination, line_item, amount_usd, rounded to cents."""
    names = accounts[["account_id", "account_name"]].rename(columns={"account_name": "line_item"})
    named = eliminations.merge(names, on="account_id", how="left", validate="many_to_one")
    return round_amounts(named[["period_end", "elimination", "line_item", "amount_usd"]], ["amount_usd"])


def statement_table(lines):
    """Return a Series of line items as the columns line_item, amount_usd, rounded to cents."""
    table = lines.rename_axis("line_item").rename("amount_usd").reset_index()
    return round_amounts(table, ["amount_usd"])


# --------------------------------------------------------------------------------------
# Validation checks
# --------------------------------------------------------------------------------------


def check_rows(check, expected, actual):
    """Build one check row per entity from expected and actual values indexed by entity_id."""
    frame = pd.DataFrame({"expected": expected, "actual": actual}).rename_axis("entity_id").reset_index()
    difference = frame["actual"] - frame["expected"]
    status = np.where(difference.abs() <= CHECK_TOLERANCE, "PASS", "FAIL")
    return frame.assign(check=check, difference=difference, status=status)[list(CHECK_COLUMNS)]


def account_balance(trial_balances, account_id, period_end, entity_ids):
    """Return the local-currency balance of one account per entity at one date (0.0 where it has no row)."""
    rows = trial_balances[(trial_balances["account_id"] == account_id) & (trial_balances["period_end"] == period_end)]
    return sum_by_entity(rows, "amount_lc", entity_ids)


def check_trial_balances_sum_to_zero(work):
    """Check that every local-currency trial balance sums to zero (debits = credits)."""
    trial_balances = work["trial_balances"]
    totals = trial_balances.groupby(["period_end", "entity_id"])["amount_lc"].sum()
    return [
        check_rows(
            f"Trial balance sums to zero at {period_end} (LC)",
            0.0,
            totals.xs(period_end, level="period_end").reindex(work["entity_ids"]),
        )
        for period_end in work["dates"]
    ]


def check_trial_balance_currency(work):
    """Check that every trial-balance row is denominated in the functional currency of its entity."""
    rows = work["trial_balances"]
    mismatched = rows[rows["currency"] != rows["functional_currency"]]
    actual = mismatched.groupby("entity_id").size().reindex(work["entity_ids"], fill_value=0).astype(float)
    return [check_rows("TB currency = functional currency (mismatched rows)", 0.0, actual)]


def check_opening_retained_earnings(work):
    """Check that account 3100 in the pre-closing trial balance still equals last year's closing balance."""
    opening_date, closing_date = work["dates"]
    balance_at = {
        period_end: -account_balance(work["trial_balances"], ACCOUNT_RETAINED_EARNINGS, period_end, work["entity_ids"])
        for period_end in work["dates"]
    }
    name = "Opening retained earnings carried forward (LC)"
    return [check_rows(name, balance_at[opening_date], balance_at[closing_date])]


def check_dividends_tie_to_events(work):
    """Check that dividends declared in the trial balance equal the dividend events of the year."""
    closing_date = work["dates"][1]
    expected = event_totals(work["events_usd"], DIVIDEND, "amount_lc", work["entity_ids"])
    actual = account_balance(work["trial_balances"], ACCOUNT_DIVIDENDS_DECLARED, closing_date, work["entity_ids"])
    return [check_rows("Dividends declared = dividend events (LC)", expected, actual)]


def check_share_capital_ties_to_events(work):
    """Check that the increase in share capital equals the capital-contribution events of the year."""
    opening_date, closing_date = work["dates"]
    trial_balances, entity_ids = work["trial_balances"], work["entity_ids"]
    expected = event_totals(work["events_usd"], CAPITAL_CONTRIBUTION, "amount_lc", entity_ids)
    actual = account_balance(trial_balances, ACCOUNT_SHARE_CAPITAL, opening_date, entity_ids) - account_balance(
        trial_balances, ACCOUNT_SHARE_CAPITAL, closing_date, entity_ids
    )
    return [check_rows("Share capital increase = contribution events (LC)", expected, actual)]


def check_balance_sheets_balance(work):
    """Check that total assets equal total liabilities and equity on every translated balance sheet."""
    wide = work["balance_sheet_wide"]
    return [
        check_rows(
            f"Translated balance sheet balances at {period_end} (USD)",
            wide.xs(period_end, level="period_end")[TOTAL_ASSETS],
            wide.xs(period_end, level="period_end")[TOTAL_LIABILITIES_AND_EQUITY],
        )
        for period_end in work["dates"]
    ]


def check_opening_cta(work):
    """Check that the opening CTA computed here equals the CTA reported last year."""
    opening_date = work["dates"][0]
    actual = work["equity"].xs(opening_date, level="period_end")[CTA]
    return [check_rows(f"CTA at {opening_date} = CTA reported last year (USD)", work["reported_opening"][CTA], actual)]


def check_closing_cta(fx_rates, work):
    """Check that the closing CTA (balancing amount) equals the independent CTA roll-forward."""
    closing_date = work["dates"][1]
    actual = work["equity"].xs(closing_date, level="period_end")[CTA]
    expected = cta_rollforward(fx_rates, work)
    return [check_rows(f"CTA at {closing_date} = independent roll-forward (USD)", expected, actual)]


def group_check(check, expected, actual):
    """Build one group-level check row (entity_id GROUP)."""
    return check_rows(check, pd.Series([expected], index=[GROUP]), pd.Series([actual], index=[GROUP]))


def check_eliminations_net_to_zero(group):
    """Check that the debit side and the credit side of every elimination entry net to zero."""
    nets = group["eliminations"].groupby(["period_end", "elimination"], sort=False)["amount_usd"].sum()
    return [
        group_check(f"Elimination nets to zero {period_end}: {elimination}", 0.0, net)
        for (period_end, elimination), net in nets.items()
    ]


def check_intercompany_accounts_eliminated(accounts, group, dates):
    """Check that no balance is left on any intercompany account after the eliminations."""
    intercompany = accounts.loc[accounts["is_intercompany"] == INTERCOMPANY, "account_id"]
    consolidated = group["consolidated"]
    left = consolidated[consolidated["account_id"].isin(intercompany)]
    return [
        group_check(
            f"Intercompany accounts fully eliminated at {period_end} (USD)",
            0.0,
            float(left.loc[left["period_end"] == period_end, "amount_usd"].abs().sum()),
        )
        for period_end in dates
    ]


def check_consolidated_balance_sheets_balance(group, dates):
    """Check that total assets equal total liabilities and equity on the consolidated balance sheet."""
    return [
        group_check(
            f"Consolidated balance sheet balances at {period_end} (USD)",
            group["balance_sheets"][period_end][TOTAL_ASSETS],
            group["balance_sheets"][period_end][TOTAL_LIABILITIES_AND_EQUITY],
        )
        for period_end in dates
    ]


def check_rollforward_ties_to_balance_sheet(group, closing_date):
    """Check that each closing balance of the equity roll-forward equals the consolidated balance sheet."""
    closing = group["rollforward"].loc[CLOSING_BALANCE]
    balance_sheet = group["balance_sheets"][closing_date]
    return [
        group_check(f"Roll-forward closing = BS: {component}", balance_sheet[component], closing[component])
        for component in ROLLFORWARD_COMPONENTS
    ]


def build_checks(inputs, work, group):
    """Assemble every validation check of steps 1 and 2 into one table, rounded to cents."""
    dates = work["dates"]
    check_groups = (
        check_trial_balances_sum_to_zero(work),
        check_trial_balance_currency(work),
        check_opening_retained_earnings(work),
        check_dividends_tie_to_events(work),
        check_share_capital_ties_to_events(work),
        check_balance_sheets_balance(work),
        check_opening_cta(work),
        check_closing_cta(inputs["fx_rates"], work),
        check_eliminations_net_to_zero(group),
        check_intercompany_accounts_eliminated(inputs["accounts"], group, dates),
        check_consolidated_balance_sheets_balance(group, dates),
        check_rollforward_ties_to_balance_sheet(group, dates[1]),
    )
    checks = pd.concat([frame for check_group in check_groups for frame in check_group], ignore_index=True)
    return round_amounts(checks, ["expected", "actual", "difference"])


# --------------------------------------------------------------------------------------
# Pipeline
# --------------------------------------------------------------------------------------


def run_translation(inputs):
    """Translate every entity into USD and return the working tables of the translation."""
    entity_ids = entity_index(inputs["entities"])
    trial_balances = classify_trial_balances(inputs["trial_balances"], inputs["accounts"], inputs["entities"])
    dates = reporting_dates(trial_balances)
    net_assets_usd = translate_net_assets(trial_balances, inputs["fx_rates"])
    income_usd = translate_income_statement(trial_balances, inputs["fx_rates"], *dates)
    events_usd = translate_equity_events(inputs["equity_events"], inputs["fx_rates"])
    reported_opening = reported_opening_equity(inputs["opening_equity"], dates[0], entity_ids)
    equity = translated_equity(reported_opening, net_assets_usd, income_usd, events_usd, dates, entity_ids)
    return {
        "entity_ids": entity_ids,
        "dates": dates,
        "trial_balances": trial_balances,
        "net_assets_usd": net_assets_usd,
        "income_usd": income_usd,
        "events_usd": events_usd,
        "reported_opening": reported_opening,
        "equity": equity,
        "balance_sheet_wide": balance_sheet_wide(net_assets_usd, equity),
        "income_statement_wide": income_statement_wide(income_usd, inputs["accounts"], entity_ids),
    }


def build_outputs(inputs, work, group):
    """Build every output table of steps 1 and 2, keyed by the names used in OUTPUT_FILES."""
    entity_ids, dates = list(work["entity_ids"]), list(work["dates"])
    income_wide = work["income_statement_wide"]
    balance_sheets = pd.DataFrame(group["balance_sheets"]).T.rename_axis("period_end")
    rollforward = group["rollforward"].T.rename_axis("component")
    return {
        "balance_sheet": to_long(
            work["balance_sheet_wide"], ("entity_id", "period_end"), (entity_ids, dates), balance_sheet_line_items()
        ),
        "income_statement": to_long(income_wide, ("entity_id",), (entity_ids,), income_wide.columns),
        "eliminations": eliminations_table(group["eliminations"], inputs["accounts"]),
        "consolidated_income_statement": statement_table(group["income_lines"]),
        "consolidated_balance_sheet": to_long(
            balance_sheets, ("period_end",), (dates,), consolidated_balance_sheet_line_items()
        ),
        "equity_rollforward": to_long(
            rollforward, ("component",), (list(ROLLFORWARD_COMPONENTS),), ROLLFORWARD_LINES
        ),
        "checks": build_checks(inputs, work, group),
    }


# --------------------------------------------------------------------------------------
# Printing and saving
# --------------------------------------------------------------------------------------


def format_cell(value):
    """Format one table cell: numbers with thousands separators and two decimals, missing values blank."""
    if isinstance(value, (float, np.floating)):
        return "" if np.isnan(value) else f"{value:,.2f}"
    return str(value)


def align_cells(cells, widths, numeric):
    """Join the cells of one table row: numeric columns right-aligned, text columns left-aligned."""
    aligned = [
        cell.rjust(width) if is_number else cell.ljust(width)
        for cell, width, is_number in zip(cells, widths, numeric)
    ]
    return "  ".join(aligned).rstrip()


def render_table(frame):
    """Render a DataFrame as an aligned plain-text table with a header row and a rule."""
    numeric = [pd.api.types.is_numeric_dtype(frame[column]) for column in frame.columns]
    header = [str(column) for column in frame.columns]
    body = [[format_cell(value) for value in row] for row in frame.itertuples(index=False, name=None)]
    widths = [max(len(row[position]) for row in [header, *body]) for position in range(len(header))]
    rule = ["-" * width for width in widths]
    return "\n".join(align_cells(row, widths, numeric) for row in [header, rule, *body])


def print_table(title, frame):
    """Print one titled table followed by a blank line."""
    print(title)
    print("=" * len(title))
    print(render_table(frame))
    print()


def pivot_for_print(table, row_column, column_column, row_order, column_order):
    """Pivot a long output table for printing: one row per row_column value, one amount column per column value."""
    wide = table.pivot(index=row_column, columns=column_column, values="amount_usd")
    return wide.reindex(index=list(row_order), columns=list(column_order)).rename_axis(columns=None).reset_index()


def entity_balance_sheet(balance_sheet, entity_id, dates):
    """Return one entity's balance sheet with the line items as rows and the balance-sheet dates as columns."""
    rows = balance_sheet[balance_sheet["entity_id"] == entity_id]
    return pivot_for_print(rows, "line_item", "period_end", balance_sheet_line_items(), dates)


def entity_income_statement(income_statement, entity_id):
    """Return one entity's income statement as columns line_item, amount_usd."""
    rows = income_statement[income_statement["entity_id"] == entity_id]
    return rows[["line_item", "amount_usd"]].reset_index(drop=True)


def print_statements(entities, outputs, dates):
    """Print the translated balance sheet and income statement of every entity."""
    for entity in entities.itertuples(index=False):
        label = f"{entity.entity_id} {entity.entity_name} (functional currency {entity.functional_currency})"
        print_table(
            f"Balance sheet in USD - {label}",
            entity_balance_sheet(outputs["balance_sheet"], entity.entity_id, dates),
        )
        print_table(
            f"Income statement in USD, year ended {dates[1]} - {label}",
            entity_income_statement(outputs["income_statement"], entity.entity_id),
        )


def print_consolidation(outputs, dates):
    """Print the elimination entries, the consolidated statements and the equity roll-forward."""
    balance_sheet = pivot_for_print(
        outputs["consolidated_balance_sheet"], "line_item", "period_end", consolidated_balance_sheet_line_items(), dates
    )
    rollforward = pivot_for_print(
        outputs["equity_rollforward"], "line_item", "component", ROLLFORWARD_LINES, ROLLFORWARD_COMPONENTS
    )
    income_statement = outputs["consolidated_income_statement"]
    print_table("Elimination entries in USD (debits positive, credits negative)", outputs["eliminations"])
    print_table(f"Consolidated income statement in USD, year ended {dates[1]}", income_statement)
    print_table("Consolidated balance sheet in USD", balance_sheet)
    print_table(f"Consolidated equity roll-forward in USD, year ended {dates[1]}", rollforward)


def print_checks(checks):
    """Print the table of validation checks and a one-line summary."""
    title = f"Validation checks (difference = actual - expected; PASS when within {CHECK_TOLERANCE} of zero)"
    print_table(title, checks)
    failed = int((checks["status"] != "PASS").sum())
    summary = "all passed" if failed == 0 else f"{failed} did not pass"
    print(f"{len(checks)} checks: {summary}")
    print()


def save_outputs(outputs, output_dir):
    """Write every output table as UTF-8 CSV with plain two-decimal numbers; return the paths written."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = [output_dir / file_name for _, file_name in OUTPUT_FILES]
    for (name, _), path in zip(OUTPUT_FILES, paths):
        outputs[name].to_csv(path, index=False, float_format="%.2f", encoding="utf-8")
    return paths


def main():
    """Run steps 1 and 2 end to end: load, translate, consolidate, print the results and save the output files."""
    root = Path(__file__).resolve().parent
    inputs = load_inputs(root / DATA_FOLDER)
    work = run_translation(inputs)
    group = run_consolidation(inputs, work)
    outputs = build_outputs(inputs, work, group)
    print_statements(inputs["entities"], outputs, work["dates"])
    print_consolidation(outputs, work["dates"])
    print_checks(outputs["checks"])
    for path in save_outputs(outputs, root.joinpath(*OUTPUT_FOLDER)):
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
