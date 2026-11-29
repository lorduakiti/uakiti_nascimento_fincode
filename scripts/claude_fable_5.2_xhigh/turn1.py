"""Meridian Table Foods - FY2025 year-end close and consolidation.

Step 1 (turn1.py): translate every entity's trial balances into USD under the
ASC 830-30 current-rate method.

Translation rules
    Assets and liabilities     closing rate of the balance-sheet date
    Income-statement accounts  average rate of the year
    Share capital              historical USD reported last year, plus the year's capital
                               contributions at the spot rate of the contribution date
    Dividends                  spot rate of the declaration date
    Retained earnings          opening USD + net income USD - dividends USD
    CTA                        the amount that makes translated equity equal translated net assets

Sign conventions
    Input files and translated account rows: debits positive, credits negative.
    Equity components and output statements: presentation signs (assets, liabilities, equity,
    revenues and gains positive; expenses, losses and a debit CTA negative).

Amounts are kept at full precision and rounded to cents only when they are printed or saved.

Usage: save this file next to the data/ folder and run `python turn1.py`. Inputs are read only
from the original CSV files in data/; results are printed and saved to output/turn1/.
"""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------------------
# Constants (structure only - no balances, rates or event amounts)
# --------------------------------------------------------------------------------------

DATA_FOLDER = "data"
OUTPUT_FOLDER = ("output", "turn1")

INPUT_FILES = (
    ("entities", "data_entities.csv"),
    ("accounts", "data_chart_of_accounts.csv"),
    ("trial_balances", "data_trial_balances.csv"),
    ("fx_rates", "data_fx_rates.csv"),
    ("opening_equity", "data_opening_translated_equity.csv"),
    ("equity_events", "data_equity_events.csv"),
)
OUTPUT_FILES = (
    ("balance_sheet", "entity_balance_sheet_usd.csv"),
    ("income_statement", "entity_income_statement_usd.csv"),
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

ACCOUNT_SHARE_CAPITAL = 3000
ACCOUNT_RETAINED_EARNINGS = 3100
ACCOUNT_DIVIDENDS_DECLARED = 3150

SHARE_CAPITAL = "Share capital"
RETAINED_EARNINGS = "Retained earnings"
CTA = "Cumulative translation adjustment"
TOTAL_ASSETS = "Total assets"
TOTAL_LIABILITIES = "Total liabilities"
TOTAL_EQUITY = "Total equity"
TOTAL_LIABILITIES_AND_EQUITY = "Total liabilities and equity"
NET_INCOME = "Net income"

# Balance-sheet line items in presentation order, with the accounts that feed each line.
ASSET_LINES = (
    ("Cash and cash equivalents", (1000,)),
    ("Trade receivables", (1100,)),
    ("Inventories", (1200,)),
    ("Property plant and equipment - net", (1500, 1510)),
    ("Investment in subsidiaries", (1600,)),
    ("Intercompany loan receivable", (1700,)),
)
LIABILITY_LINES = (
    ("Trade payables", (2000,)),
    ("Income taxes payable", (2100,)),
    ("Long-term debt", (2500,)),
    ("Intercompany loan payable", (2700,)),
)
EQUITY_LINES = (SHARE_CAPITAL, RETAINED_EARNINGS, CTA)
OPENING_EQUITY_COMPONENTS = (
    ("SHARE_CAPITAL", SHARE_CAPITAL),
    ("RETAINED_EARNINGS", RETAINED_EARNINGS),
    ("CTA", CTA),
)

CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")
CHECK_TOLERANCE = 0.005  # half a cent: two amounts agree when they are equal to the cent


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


def closing_rate_effect(rows, fx_rates, closing_date, entity_ids):
    """Return, per entity, the USD value of rows at the closing rate of closing_date minus their translated value."""
    at_closing = translate_at_closing_rate(rows, fx_rates, closing_date)
    return sum_by_entity(at_closing, "amount_usd", entity_ids) - sum_by_entity(rows, "amount_usd", entity_ids)


def cta_rollforward(fx_rates, work):
    """Recompute the closing CTA from its movements, independently of the balance sheet.

    Closing CTA = opening CTA reported last year
                + opening net assets x (closing rate - opening rate)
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
        work["reported_opening"][CTA]
        + closing_rate_effect(opening_net_assets, fx_rates, closing_date, entity_ids)
        - closing_rate_effect(work["income_usd"], fx_rates, closing_date, entity_ids)  # profit is a credit (negative)
        + closing_rate_effect(contributions, fx_rates, closing_date, entity_ids)
        - closing_rate_effect(dividends, fx_rates, closing_date, entity_ids)
    )


def check_closing_cta(fx_rates, work):
    """Check that the closing CTA (balancing amount) equals the independent CTA roll-forward."""
    closing_date = work["dates"][1]
    actual = work["equity"].xs(closing_date, level="period_end")[CTA]
    expected = cta_rollforward(fx_rates, work)
    return [check_rows(f"CTA at {closing_date} = independent roll-forward (USD)", expected, actual)]


def build_checks(inputs, work):
    """Assemble every validation check of this step into one table, rounded to cents."""
    groups = (
        check_trial_balances_sum_to_zero(work),
        check_trial_balance_currency(work),
        check_opening_retained_earnings(work),
        check_dividends_tie_to_events(work),
        check_share_capital_ties_to_events(work),
        check_balance_sheets_balance(work),
        check_opening_cta(work),
        check_closing_cta(inputs["fx_rates"], work),
    )
    checks = pd.concat([frame for group in groups for frame in group], ignore_index=True)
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


def build_outputs(inputs, work):
    """Build the three output tables of this step: balance sheets, income statements and checks."""
    entity_ids, dates = list(work["entity_ids"]), list(work["dates"])
    income_wide = work["income_statement_wide"]
    return {
        "balance_sheet": to_long(
            work["balance_sheet_wide"], ("entity_id", "period_end"), (entity_ids, dates), balance_sheet_line_items()
        ),
        "income_statement": to_long(income_wide, ("entity_id",), (entity_ids,), income_wide.columns),
        "checks": build_checks(inputs, work),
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


def entity_balance_sheet(balance_sheet, entity_id):
    """Return one entity's balance sheet with the line items as rows and the balance-sheet dates as columns."""
    rows = balance_sheet[balance_sheet["entity_id"] == entity_id]
    by_date = rows.pivot(index="line_item", columns="period_end", values="amount_usd")
    return by_date.reindex(list(balance_sheet_line_items())).rename_axis(columns=None).reset_index()


def entity_income_statement(income_statement, entity_id):
    """Return one entity's income statement as columns line_item, amount_usd."""
    rows = income_statement[income_statement["entity_id"] == entity_id]
    return rows[["line_item", "amount_usd"]].reset_index(drop=True)


def print_statements(entities, outputs, closing_date):
    """Print the translated balance sheet and income statement of every entity."""
    for entity in entities.itertuples(index=False):
        label = f"{entity.entity_id} {entity.entity_name} (functional currency {entity.functional_currency})"
        print_table(
            f"Balance sheet in USD - {label}",
            entity_balance_sheet(outputs["balance_sheet"], entity.entity_id),
        )
        print_table(
            f"Income statement in USD, year ended {closing_date} - {label}",
            entity_income_statement(outputs["income_statement"], entity.entity_id),
        )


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
    """Run step 1 end to end: load the inputs, translate, print the results and save the output files."""
    root = Path(__file__).resolve().parent
    inputs = load_inputs(root / DATA_FOLDER)
    work = run_translation(inputs)
    outputs = build_outputs(inputs, work)
    print_statements(inputs["entities"], outputs, work["dates"][1])
    print_checks(outputs["checks"])
    for path in save_outputs(outputs, root.joinpath(*OUTPUT_FOLDER)):
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
