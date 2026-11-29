"""FY2025 close, step 1: translate each entity's trial balances into USD (ASC 830-30).

Run from any folder with `python turn1.py`; the script reads `data/` and writes
`output/turn1/` next to itself.
"""

from pathlib import Path

import numpy as np
import pandas as pd

OPENING_DATE = "2024-12-31"
CLOSING_DATE = "2025-12-31"
PERIOD_START = "2025-01-01"
BALANCE_DATES = (OPENING_DATE, CLOSING_DATE)
TOLERANCE = 0.01

SHARE_CAPITAL_ACCOUNT = 3000
RETAINED_EARNINGS_ACCOUNT = 3100
DIVIDENDS_ACCOUNT = 3150

# (line item, group accounts) in presentation order.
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


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------

def read_csv(data_dir, file_name):
    """Read one input CSV, treating only empty fields as missing values."""
    return pd.read_csv(
        data_dir / file_name,
        encoding="utf-8-sig",
        keep_default_na=False,
        na_values=[""],
    )


def load_inputs(data_dir):
    """Return a dict with every input table needed for the translation."""
    files = (
        ("entities", "data_entities.csv"),
        ("accounts", "data_chart_of_accounts.csv"),
        ("trial_balances", "data_trial_balances.csv"),
        ("rates", "data_fx_rates.csv"),
        ("opening_equity", "data_opening_translated_equity.csv"),
        ("events", "data_equity_events.csv"),
    )
    return {key: read_csv(data_dir, file_name) for key, file_name in files}


def validate_inputs(inputs):
    """Stop with a clear message if the inputs cannot be translated safely."""
    accounts = inputs["accounts"]
    tb = inputs["trial_balances"]

    unknown = sorted(set(tb["account_id"]) - set(accounts["account_id"]))
    if unknown:
        raise ValueError(f"Trial balance accounts missing from the chart: {unknown}")

    mapped = {a for _, ids in ASSET_LINES + LIABILITY_LINES for a in ids}
    mapped |= {SHARE_CAPITAL_ACCOUNT, RETAINED_EARNINGS_ACCOUNT, DIVIDENDS_ACCOUNT}
    unmapped = sorted(set(accounts.loc[accounts["statement"] == "BS", "account_id"]) - mapped)
    if unmapped:
        raise ValueError(f"Balance-sheet accounts without a line item: {unmapped}")

    duplicates = tb.duplicated(["entity_id", "period_end", "account_id"])
    if duplicates.any():
        raise ValueError(f"Duplicate trial balance rows:\n{tb[duplicates]}")

    if tb["amount_lc"].isna().any():
        raise ValueError("Trial balance contains empty amounts.")

    functional = inputs["entities"].set_index("entity_id")["functional_currency"]
    wrong_currency = tb["currency"] != tb["entity_id"].map(functional)
    if wrong_currency.any():
        raise ValueError(f"Rows not in functional currency:\n{tb[wrong_currency]}")

    expected = {(e, d) for e in functional.index for d in BALANCE_DATES}
    found = set(zip(tb["entity_id"], tb["period_end"]))
    if expected - found:
        raise ValueError(f"Missing trial balances: {sorted(expected - found)}")


# ---------------------------------------------------------------------------
# Lookups
# ---------------------------------------------------------------------------

def lookup_rate(rates, currency, rate_type, rate_date):
    """Return the single USD-per-unit rate for a currency, rate type and date."""
    mask = (
        (rates["currency"] == currency)
        & (rates["rate_type"] == rate_type)
        & (rates["rate_date"] == rate_date)
    )
    if rate_type == "AVERAGE":
        mask &= rates["period_start"] == PERIOD_START
    matches = rates.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        raise ValueError(
            f"Expected one {rate_type} rate for {currency} on {rate_date}, found {len(matches)}."
        )
    return float(matches.iloc[0])


def entity_balances(tb, entity_id, period_end):
    """Return signed local-currency balances of one trial balance, indexed by account."""
    mask = (tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)
    return tb.loc[mask].set_index("account_id")["amount_lc"]


def sum_accounts(balances, account_ids):
    """Sum the balances of the given accounts, counting absent accounts as zero."""
    return float(balances.reindex(list(account_ids), fill_value=0.0).sum())


def opening_equity_amount(opening_equity, entity_id, component):
    """Return last year's translated equity component as a signed amount (debit positive)."""
    mask = (
        (opening_equity["entity_id"] == entity_id)
        & (opening_equity["as_of"] == OPENING_DATE)
        & (opening_equity["component"] == component)
    )
    matches = opening_equity.loc[mask, "amount_usd"]
    if len(matches) != 1:
        raise ValueError(f"Expected one opening {component} for {entity_id}, found {len(matches)}.")
    return float(matches.iloc[0])


def entity_events(events, entity_id, event_type):
    """Return one entity's 2025 equity events of the given type."""
    mask = (
        (events["entity_id"] == entity_id)
        & (events["event_type"] == event_type)
        & events["event_date"].between(PERIOD_START, CLOSING_DATE)
    )
    return events.loc[mask]


def events_at_spot(events, rates, entity_id, event_type):
    """Translate one entity's events of a type into USD at each event date's spot rate."""
    return sum(
        (
            row.amount * lookup_rate(rates, row.currency, "SPOT", row.event_date)
            for row in entity_events(events, entity_id, event_type).itertuples()
        ),
        0.0,
    )


# ---------------------------------------------------------------------------
# Translation
# ---------------------------------------------------------------------------

def translate_income_statement(balances, accounts, average_rate):
    """Translate income-statement accounts at the average rate (income positive)."""
    is_accounts = accounts.loc[accounts["statement"] == "IS"].sort_values("account_id")
    amounts = -balances.reindex(is_accounts["account_id"], fill_value=0.0).to_numpy() * average_rate
    detail = pd.DataFrame(
        {"line_item": is_accounts["account_name"].to_numpy(), "amount_usd": amounts}
    )
    total = pd.DataFrame({"line_item": ["Net income"], "amount_usd": [np.sum(amounts)]})
    return pd.concat([detail, total], ignore_index=True)


def translate_balance_sheet(balances, closing_rate, share_capital, retained_earnings):
    """Build a translated balance sheet; the CTA closes equity to net assets.

    `share_capital` and `retained_earnings` are USD amounts shown as positive credits.
    """
    assets = [(name, sum_accounts(balances, ids) * closing_rate) for name, ids in ASSET_LINES]
    liabilities = [
        (name, -sum_accounts(balances, ids) * closing_rate) for name, ids in LIABILITY_LINES
    ]
    total_assets = sum(amount for _, amount in assets)
    total_liabilities = sum(amount for _, amount in liabilities)
    total_equity = total_assets - total_liabilities
    cta = total_equity - share_capital - retained_earnings
    rows = [
        *assets,
        ("Total assets", total_assets),
        *liabilities,
        ("Total liabilities", total_liabilities),
        ("Share capital", share_capital),
        ("Retained earnings", retained_earnings),
        ("Cumulative translation adjustment", cta),
        ("Total equity", share_capital + retained_earnings + cta),
        ("Total liabilities and equity", total_liabilities + share_capital + retained_earnings + cta),
    ]
    return pd.DataFrame(rows, columns=["line_item", "amount_usd"])


def translate_entity(inputs, entity_id, currency):
    """Return (balance sheet at both dates, 2025 income statement) in USD for one entity."""
    tb, rates = inputs["trial_balances"], inputs["rates"]
    opening_equity, events = inputs["opening_equity"], inputs["events"]
    opening_lc = entity_balances(tb, entity_id, OPENING_DATE)
    closing_lc = entity_balances(tb, entity_id, CLOSING_DATE)

    opening_capital = -opening_equity_amount(opening_equity, entity_id, "SHARE_CAPITAL")
    opening_retained = -opening_equity_amount(opening_equity, entity_id, "RETAINED_EARNINGS")

    income = translate_income_statement(
        closing_lc,
        inputs["accounts"],
        lookup_rate(rates, currency, "AVERAGE", CLOSING_DATE),
    )
    net_income = float(income.loc[income["line_item"] == "Net income", "amount_usd"].iloc[0])
    dividends = events_at_spot(events, rates, entity_id, "DIVIDEND")
    contributions = events_at_spot(events, rates, entity_id, "CAPITAL_CONTRIBUTION")

    sheets = (
        (OPENING_DATE, opening_lc, opening_capital, opening_retained),
        (
            CLOSING_DATE,
            closing_lc,
            opening_capital + contributions,
            opening_retained + net_income - dividends,
        ),
    )
    balance_sheet = pd.concat(
        [
            translate_balance_sheet(
                balances, lookup_rate(rates, currency, "CLOSING", date), capital, retained
            ).assign(period_end=date)
            for date, balances, capital, retained in sheets
        ],
        ignore_index=True,
    )
    return (
        balance_sheet.assign(entity_id=entity_id)[
            ["entity_id", "period_end", "line_item", "amount_usd"]
        ],
        income.assign(entity_id=entity_id)[["entity_id", "line_item", "amount_usd"]],
    )


def translate_group(inputs):
    """Translate every entity, in the order of the entity file."""
    results = [
        translate_entity(inputs, row.entity_id, row.functional_currency)
        for row in inputs["entities"].itertuples()
    ]
    balance_sheets, income_statements = zip(*results)
    return (
        pd.concat(balance_sheets, ignore_index=True),
        pd.concat(income_statements, ignore_index=True),
    )


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def make_check(name, entity_id, expected, actual):
    """Return one check result row with PASS/FAIL status."""
    difference = actual - expected
    status = "PASS" if abs(difference) <= TOLERANCE else "FAIL"
    return {
        "check": name,
        "entity_id": entity_id,
        "expected": expected,
        "actual": actual,
        "difference": difference,
        "status": status,
    }


def usd_line(balance_sheet, entity_id, period_end, line_item):
    """Return one amount from the translated balance sheet."""
    mask = (
        (balance_sheet["entity_id"] == entity_id)
        & (balance_sheet["period_end"] == period_end)
        & (balance_sheet["line_item"] == line_item)
    )
    return float(balance_sheet.loc[mask, "amount_usd"].iloc[0])


def expected_closing_cta(inputs, entity_id, currency):
    """Roll the CTA forward independently of the balance-sheet plug.

    Opening CTA, plus the rate change on opening net assets, plus the difference
    between the closing rate and the rate used for each 2025 net-asset movement.
    """
    tb, rates, events = inputs["trial_balances"], inputs["rates"], inputs["events"]
    opening_rate = lookup_rate(rates, currency, "CLOSING", OPENING_DATE)
    closing_rate = lookup_rate(rates, currency, "CLOSING", CLOSING_DATE)
    average_rate = lookup_rate(rates, currency, "AVERAGE", CLOSING_DATE)

    accounts = inputs["accounts"]
    balance_ids = accounts.loc[
        accounts["account_type"].isin(["ASSET", "LIABILITY"]), "account_id"
    ]
    income_ids = accounts.loc[accounts["statement"] == "IS", "account_id"]
    opening_net_assets = sum_accounts(entity_balances(tb, entity_id, OPENING_DATE), balance_ids)
    net_income = -sum_accounts(entity_balances(tb, entity_id, CLOSING_DATE), income_ids)

    def event_effect(event_type):
        """Return closing-rate value less spot-rate value of one event type."""
        amount = entity_events(events, entity_id, event_type)["amount"].sum()
        return amount * closing_rate - events_at_spot(events, rates, entity_id, event_type)

    return (
        -opening_equity_amount(inputs["opening_equity"], entity_id, "CTA")
        + opening_net_assets * (closing_rate - opening_rate)
        + net_income * (closing_rate - average_rate)
        - event_effect("DIVIDEND")
        + event_effect("CAPITAL_CONTRIBUTION")
    )


def trial_balance_checks(inputs, entity_id):
    """Check that each trial balance sums to zero and agrees with the equity data."""
    tb, events = inputs["trial_balances"], inputs["events"]
    opening = entity_balances(tb, entity_id, OPENING_DATE)
    closing = entity_balances(tb, entity_id, CLOSING_DATE)
    zero_sums = [
        make_check(f"Trial balance sums to zero (LC) {date}", entity_id, 0.0, float(b.sum()))
        for date, b in ((OPENING_DATE, opening), (CLOSING_DATE, closing))
    ]
    dividends = float(entity_events(events, entity_id, "DIVIDEND")["amount"].sum())
    contributions = float(
        entity_events(events, entity_id, "CAPITAL_CONTRIBUTION")["amount"].sum()
    )
    return zero_sums + [
        make_check(
            "Dividends declared account equals dividend events (LC)",
            entity_id,
            dividends,
            sum_accounts(closing, [DIVIDENDS_ACCOUNT]),
        ),
        make_check(
            "Share capital movement equals capital contributions (LC)",
            entity_id,
            contributions,
            sum_accounts(opening, [SHARE_CAPITAL_ACCOUNT])
            - sum_accounts(closing, [SHARE_CAPITAL_ACCOUNT]),
        ),
        make_check(
            "Opening retained earnings 2025 equals 2024 closing (LC)",
            entity_id,
            sum_accounts(opening, [RETAINED_EARNINGS_ACCOUNT]),
            sum_accounts(closing, [RETAINED_EARNINGS_ACCOUNT]),
        ),
    ]


def translation_checks(inputs, balance_sheet, entity_id, currency):
    """Check balancing, the 2024 CTA against last year and the 2025 CTA roll-forward."""
    balancing = [
        make_check(
            f"Balance sheet balances (USD) {date}",
            entity_id,
            usd_line(balance_sheet, entity_id, date, "Total assets"),
            usd_line(balance_sheet, entity_id, date, "Total liabilities and equity"),
        )
        for date in BALANCE_DATES
    ]
    cta_line = "Cumulative translation adjustment"
    return balancing + [
        make_check(
            f"CTA equals reported opening CTA (USD) {OPENING_DATE}",
            entity_id,
            -opening_equity_amount(inputs["opening_equity"], entity_id, "CTA"),
            usd_line(balance_sheet, entity_id, OPENING_DATE, cta_line),
        ),
        make_check(
            f"CTA equals independent roll-forward (USD) {CLOSING_DATE}",
            entity_id,
            expected_closing_cta(inputs, entity_id, currency),
            usd_line(balance_sheet, entity_id, CLOSING_DATE, cta_line),
        ),
    ]


def run_checks(inputs, balance_sheet):
    """Return the table of all validation checks."""
    rows = [
        check
        for row in inputs["entities"].itertuples()
        for check in (
            trial_balance_checks(inputs, row.entity_id)
            + translation_checks(inputs, balance_sheet, row.entity_id, row.functional_currency)
        )
    ]
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def clean_amounts(table):
    """Round amount columns to cents and remove negative zeros."""
    columns = [c for c in ("amount_usd", "expected", "actual", "difference") if c in table]
    return table.assign(**{c: table[c].round(2) + 0.0 for c in columns})


def print_table(title, table, index=False):
    """Print a titled table with readable number formatting."""
    print(f"\n{title}\n{'=' * len(title)}")
    print(table.to_string(index=index, float_format=lambda value: f"{value:,.2f}"))


def pivot_by_entity(table):
    """Show a long table with line items as rows and entities as columns, keeping order."""
    wide = table.pivot(index="line_item", columns="entity_id", values="amount_usd")
    wide = wide.reindex(index=table["line_item"].unique(), columns=table["entity_id"].unique())
    return wide.rename_axis(index=None, columns=None)


def print_results(balance_sheet, income_statement, checks):
    """Print the balance sheets, income statement and validation checks."""
    for date in BALANCE_DATES:
        subset = balance_sheet.loc[balance_sheet["period_end"] == date]
        print_table(f"Translated balance sheet at {date} (USD)", pivot_by_entity(subset), True)
    print_table(
        "Translated income statement 2025 (USD; income positive, expense negative)",
        pivot_by_entity(income_statement),
        True,
    )
    print_table("Validation checks", checks)
    failed = int((checks["status"] == "FAIL").sum())
    print(f"\n{len(checks) - failed} of {len(checks)} checks PASS, {failed} FAIL.")


def save_outputs(output_dir, tables):
    """Write each (file name, table) pair as CSV with two decimals."""
    output_dir.mkdir(parents=True, exist_ok=True)
    for file_name, table in tables:
        table.to_csv(output_dir / file_name, index=False, float_format="%.2f", encoding="utf-8")
    print(f"\nSaved {len(tables)} files to {output_dir}")


def main():
    """Load the data, translate every entity, validate, print and save."""
    root = Path(__file__).resolve().parent
    inputs = load_inputs(root / "data")
    validate_inputs(inputs)
    balance_sheet, income_statement = translate_group(inputs)
    checks = run_checks(inputs, balance_sheet)
    balance_sheet, income_statement, checks = map(
        clean_amounts, (balance_sheet, income_statement, checks)
    )
    print_results(balance_sheet, income_statement, checks)
    save_outputs(
        root / "output" / "turn1",
        (
            ("entity_balance_sheet_usd.csv", balance_sheet),
            ("entity_income_statement_usd.csv", income_statement),
            ("checks.csv", checks),
        ),
    )


if __name__ == "__main__":
    main()
