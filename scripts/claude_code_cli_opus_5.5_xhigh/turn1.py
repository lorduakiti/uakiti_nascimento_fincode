"""Meridian Table Foods - FY2025 year-end close, step 1: translation into USD.

Translates every entity's local-currency trial balances into USD under
ASC 830-30 (current-rate method) and produces, for each entity:

* the translated balance sheet at the opening date (post-closing trial
  balance) and at the closing date (pre-closing trial balance, presented
  after closing net income and dividends into retained earnings);
* the translated income statement of the year;
* validation checks.

Translation rules
-----------------
* Assets and liabilities: closing rate of the balance-sheet date.
* Income-statement accounts: average rate of the year.
* Share capital: historical USD reported last year, plus capital contributed
  during the year at the spot rate of the contribution date.
* Dividends: spot rate of the declaration date.
* Retained earnings: opening translated retained earnings + net income
  - dividends.
* Cumulative translation adjustment (CTA): the balancing amount that makes
  translated equity equal translated net assets.

Sign conventions
----------------
Inside the program amounts keep the input convention: debits positive,
credits negative. In the outputs, assets, liabilities and equity are positive
(a debit CTA is negative); revenues and gains are positive, expenses and
losses negative.

Usage (from the project root, next to the data/ folder):  python turn1.py
"""

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "turn1"

CHECK_TOLERANCE = 0.005  # absolute tolerance of a check, in currency units

SHARE_CAPITAL = "3000"
RETAINED_EARNINGS = "3100"
DIVIDENDS_DECLARED = "3150"
HISTORICAL_EQUITY_ACCOUNTS = (SHARE_CAPITAL, RETAINED_EARNINGS, DIVIDENDS_DECLARED)
OPENING_EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")
EVENT_TYPES = ("DIVIDEND", "CAPITAL_CONTRIBUTION")

ASSET_LINES = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
    ("Investment in subsidiaries", ("1600",)),
    ("Intercompany loan receivable", ("1700",)),
)
LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
    ("Intercompany loan payable", ("2700",)),
)
SHARE_CAPITAL_LINE = "Share capital"
RETAINED_EARNINGS_LINE = "Retained earnings"
CTA_LINE = "Cumulative translation adjustment"
NET_INCOME_LINE = "Net income"

BALANCE_SHEET_FILE = "entity_balance_sheet_usd.csv"
INCOME_STATEMENT_FILE = "entity_income_statement_usd.csv"
CHECKS_FILE = "checks.csv"


# --------------------------------------------------------------------------
# Input
# --------------------------------------------------------------------------
def read_input(file_name: str, numeric_columns: tuple[str, ...] = ()) -> pd.DataFrame:
    """Read one original CSV from data/: all columns as text, the listed ones as floats."""
    frame = pd.read_csv(DATA_DIR / file_name, dtype=str, encoding="utf-8")
    return frame.assign(
        **{name: pd.to_numeric(frame[name]).astype(float) for name in numeric_columns}
    )


def load_inputs() -> dict[str, pd.DataFrame]:
    """Load the original input files that this step uses."""
    return {
        "entities": read_input("data_entities.csv", ("ownership_pct",)),
        "accounts": read_input("data_chart_of_accounts.csv"),
        "trial_balances": read_input("data_trial_balances.csv", ("amount_lc",)),
        "fx_rates": read_input("data_fx_rates.csv", ("usd_per_unit",)),
        "opening_equity": read_input("data_opening_translated_equity.csv", ("amount_usd",)),
        "equity_events": read_input("data_equity_events.csv", ("amount",)),
    }


# --------------------------------------------------------------------------
# Dates and exchange rates
# --------------------------------------------------------------------------
def stage_date(trial_balances: pd.DataFrame, stage: str) -> str:
    """Return the single period_end date of the trial balances at one tb_stage."""
    dates = sorted(set(trial_balances.loc[trial_balances["tb_stage"] == stage, "period_end"]))
    if len(dates) != 1:
        raise ValueError(f"Expected exactly one {stage} trial-balance date, found {dates}.")
    return dates[0]


def close_dates(trial_balances: pd.DataFrame) -> tuple[str, str]:
    """Return the opening (post-closing) and closing (pre-closing) balance-sheet dates."""
    opening_date = stage_date(trial_balances, "POST_CLOSING")
    closing_date = stage_date(trial_balances, "PRE_CLOSING")
    if opening_date >= closing_date:
        raise ValueError(f"Opening date {opening_date} is not before closing date {closing_date}.")
    return opening_date, closing_date


def next_day(iso_date: str) -> str:
    """Return the ISO date of the day after iso_date."""
    return (dt.date.fromisoformat(iso_date) + dt.timedelta(days=1)).isoformat()


def lookup_rate(
    fx_rates: pd.DataFrame,
    currency: str,
    rate_type: str,
    rate_date: str,
    period_start: str | None = None,
) -> float:
    """Return one USD-per-unit rate; fail unless exactly one rate matches."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == rate_type)
        & (fx_rates["rate_date"] == rate_date)
    )
    if period_start is not None:
        mask &= fx_rates["period_start"] == period_start
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        raise ValueError(
            f"Expected one {rate_type} rate for {currency} at {rate_date}, found {len(matches)}."
        )
    return float(matches.iloc[0])


def closing_rate(fx_rates: pd.DataFrame, currency: str, rate_date: str) -> float:
    """Return the closing rate of a currency at a balance-sheet date."""
    return lookup_rate(fx_rates, currency, "CLOSING", rate_date)


def average_rate(fx_rates: pd.DataFrame, currency: str, opening_date: str, closing_date: str) -> float:
    """Return the average rate of a currency for the year after opening_date."""
    return lookup_rate(fx_rates, currency, "AVERAGE", closing_date, next_day(opening_date))


# --------------------------------------------------------------------------
# Input validation (structural problems stop the run)
# --------------------------------------------------------------------------
def functional_currencies(entities: pd.DataFrame) -> dict[str, str]:
    """Map each entity_id to its functional currency."""
    return dict(zip(entities["entity_id"], entities["functional_currency"]))


def trial_balance_problems(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> list[str]:
    """List structural problems in the trial balances."""
    tb, accounts = inputs["trial_balances"], inputs["accounts"]
    functional = functional_currencies(inputs["entities"])
    problems = []
    unknown_accounts = sorted(set(tb["account_id"]) - set(accounts["account_id"]))
    if unknown_accounts:
        problems.append(f"trial-balance accounts missing from the chart of accounts: {unknown_accounts}")
    unknown_entities = sorted(set(tb["entity_id"]) - set(functional))
    if unknown_entities:
        problems.append(f"trial-balance entities missing from data_entities.csv: {unknown_entities}")
    wrong_currency = tb.loc[tb["currency"] != tb["entity_id"].map(functional)]
    if not wrong_currency.empty:
        problems.append(
            f"trial-balance rows not in the functional currency: {sorted(set(wrong_currency['entity_id']))}"
        )
    if tb.duplicated(["entity_id", "period_end", "account_id"]).any():
        problems.append("duplicate account rows in a trial balance")
    missing = [
        f"{entity_id} {period_end}"
        for entity_id in functional
        for period_end in (opening_date, closing_date)
        if tb.loc[(tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)].empty
    ]
    if missing:
        problems.append(f"missing trial balances: {missing}")
    income_accounts = set(accounts.loc[accounts["statement"] == "IS", "account_id"])
    if tb.loc[(tb["period_end"] == opening_date) & tb["account_id"].isin(income_accounts)].shape[0]:
        problems.append("the post-closing trial balance holds income-statement accounts")
    return problems


def layout_problems(accounts: pd.DataFrame) -> list[str]:
    """List balance-sheet accounts that the presentation layout does not place on a line."""
    mapped = {account for _, ids in ASSET_LINES + LIABILITY_LINES for account in ids}
    mapped |= set(HISTORICAL_EQUITY_ACCOUNTS)
    balance_sheet_accounts = set(accounts.loc[accounts["statement"] == "BS", "account_id"])
    problems = []
    if balance_sheet_accounts - mapped:
        problems.append(f"balance-sheet accounts without a line item: {sorted(balance_sheet_accounts - mapped)}")
    if mapped - balance_sheet_accounts:
        problems.append(f"layout accounts missing from the chart: {sorted(mapped - balance_sheet_accounts)}")
    return problems


def equity_problems(inputs: dict[str, pd.DataFrame], opening_date: str) -> list[str]:
    """List problems in the opening translated equity and the equity events."""
    opening, events = inputs["opening_equity"], inputs["equity_events"]
    functional = functional_currencies(inputs["entities"])
    counts = opening.loc[opening["as_of"] == opening_date].groupby(["entity_id", "component"]).size()
    problems = []
    missing = [
        f"{entity_id} {component}"
        for entity_id in functional
        for component in OPENING_EQUITY_COMPONENTS
        if counts.get((entity_id, component), 0) != 1
    ]
    if missing:
        problems.append(f"opening translated equity needs exactly one row per component: {missing}")
    unknown_types = sorted(set(events["event_type"]) - set(EVENT_TYPES))
    if unknown_types:
        problems.append(f"unsupported equity event types: {unknown_types}")
    wrong_currency = events.loc[events["currency"] != events["entity_id"].map(functional)]
    if not wrong_currency.empty:
        problems.append(
            f"equity events not in the entity's functional currency: {list(wrong_currency['event_id'])}"
        )
    return problems


def validate_inputs(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> None:
    """Stop with a clear message if the inputs cannot be translated reliably."""
    problems = (
        trial_balance_problems(inputs, opening_date, closing_date)
        + layout_problems(inputs["accounts"])
        + equity_problems(inputs, opening_date)
    )
    if problems:
        raise ValueError("Input validation failed:\n- " + "\n- ".join(problems))


# --------------------------------------------------------------------------
# Translation
# --------------------------------------------------------------------------
def translate_equity_events(events: pd.DataFrame, fx_rates: pd.DataFrame) -> pd.DataFrame:
    """Add the spot rate of each event date and the event amount in USD."""
    spot = pd.Series(
        [
            lookup_rate(fx_rates, currency, "SPOT", event_date)
            for currency, event_date in zip(events["currency"], events["event_date"])
        ],
        index=events.index,
        dtype=float,
    )
    return events.assign(spot_rate=spot, amount_usd=events["amount"] * spot)


def entity_events(
    events: pd.DataFrame, entity_id: str, event_type: str, after: str, up_to: str
) -> pd.DataFrame:
    """Return one entity's events of one type dated after `after` and up to `up_to`."""
    mask = (
        (events["entity_id"] == entity_id)
        & (events["event_type"] == event_type)
        & (events["event_date"] > after)
        & (events["event_date"] <= up_to)
    )
    return events.loc[mask]


def opening_component(opening_equity: pd.DataFrame, entity_id: str, component: str, as_of: str) -> float:
    """Return one signed equity component in USD as reported last year."""
    mask = (
        (opening_equity["entity_id"] == entity_id)
        & (opening_equity["component"] == component)
        & (opening_equity["as_of"] == as_of)
    )
    return float(opening_equity.loc[mask, "amount_usd"].sum())


def historical_equity(
    entity_id: str,
    period_end: str,
    opening_date: str,
    opening_equity: pd.DataFrame,
    events_usd: pd.DataFrame,
) -> dict[str, float]:
    """Return the signed USD balances of the equity accounts translated at historical rates.

    Share capital: last year's reported amount plus contributions of the period
    at their spot rates (credits are negative). Retained earnings (account 3100
    holds the opening balance): last year's reported amount. Dividends declared:
    dividends of the period at their declaration-date spot rates.
    """
    contributions = entity_events(events_usd, entity_id, "CAPITAL_CONTRIBUTION", opening_date, period_end)
    dividends = entity_events(events_usd, entity_id, "DIVIDEND", opening_date, period_end)
    return {
        SHARE_CAPITAL: opening_component(opening_equity, entity_id, "SHARE_CAPITAL", opening_date)
        - float(contributions["amount_usd"].sum()),
        RETAINED_EARNINGS: opening_component(opening_equity, entity_id, "RETAINED_EARNINGS", opening_date),
        DIVIDENDS_DECLARED: float(dividends["amount_usd"].sum()),
    }


def translate_entity_period(
    tb_rows: pd.DataFrame,
    accounts: pd.DataFrame,
    closing: float,
    average: float | None,
    historical: dict[str, float],
) -> pd.DataFrame:
    """Translate one entity's trial balance at one date into USD, account by account."""
    rows = tb_rows.merge(
        accounts[["account_id", "account_name", "account_type", "statement"]],
        on="account_id",
        how="left",
        validate="many_to_one",
    )
    basis = np.select(
        [
            rows["account_id"].isin(list(historical)).to_numpy(),
            rows["statement"].eq("IS").to_numpy(),
            rows["account_type"].isin(["ASSET", "LIABILITY"]).to_numpy(),
        ],
        ["HISTORICAL", "AVERAGE", "CLOSING"],
        default="UNSUPPORTED",
    )
    if (basis == "UNSUPPORTED").any():
        raise ValueError(f"No translation rule for accounts {sorted(set(rows.loc[basis == 'UNSUPPORTED', 'account_id']))}.")
    if average is None and (basis == "AVERAGE").any():
        raise ValueError("Income-statement accounts found in a trial balance without an average rate.")
    rate = np.select(
        [basis == "CLOSING", basis == "AVERAGE"],
        [closing, np.nan if average is None else average],
        default=np.nan,
    )
    amount_usd = np.where(
        basis == "HISTORICAL",
        rows["account_id"].map(historical).to_numpy(dtype=float),
        rows["amount_lc"].to_numpy() * rate,
    )
    return rows.assign(basis=basis, usd_per_unit=rate, amount_usd=amount_usd)


def translate_all(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, opening_date: str, closing_date: str
) -> pd.DataFrame:
    """Translate every entity's trial balances at the opening and closing dates."""
    tb, fx_rates, entities = inputs["trial_balances"], inputs["fx_rates"], inputs["entities"]
    parts = [
        translate_entity_period(
            tb.loc[(tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)],
            inputs["accounts"],
            closing_rate(fx_rates, currency, period_end),
            average_rate(fx_rates, currency, opening_date, closing_date) if period_end == closing_date else None,
            historical_equity(entity_id, period_end, opening_date, inputs["opening_equity"], events_usd),
        )
        for entity_id, currency in zip(entities["entity_id"], entities["functional_currency"])
        for period_end in (opening_date, closing_date)
    ]
    return pd.concat(parts, ignore_index=True)


def translation_adjustments(translated: pd.DataFrame) -> dict[tuple[str, str], float]:
    """Return the signed CTA (debit positive) per (entity, date): minus the translated TB total."""
    totals = translated.groupby(["entity_id", "period_end"])["amount_usd"].sum()
    return {key: -float(total) for key, total in totals.items()}


# --------------------------------------------------------------------------
# Statements
# --------------------------------------------------------------------------
def rows_for(frame: pd.DataFrame, entity_id: str, period_end: str) -> pd.DataFrame:
    """Return the rows of one entity at one date."""
    return frame.loc[(frame["entity_id"] == entity_id) & (frame["period_end"] == period_end)]


def signed_by_account(translated_rows: pd.DataFrame) -> pd.Series:
    """Return signed USD amounts summed by account."""
    return translated_rows.groupby("account_id")["amount_usd"].sum()


def sum_accounts(signed: pd.Series, account_ids: tuple[str, ...]) -> float:
    """Sum the signed amounts of the listed accounts (missing accounts count as zero)."""
    return float(signed.reindex(list(account_ids), fill_value=0.0).sum())


def balance_sheet_lines(translated_rows: pd.DataFrame, cta_signed: float) -> list[tuple[str, float]]:
    """Return the post-closing balance-sheet lines of one entity and date, in presentation sign."""
    signed = signed_by_account(translated_rows)
    income_accounts = tuple(translated_rows.loc[translated_rows["statement"] == "IS", "account_id"])
    assets = [(name, sum_accounts(signed, ids)) for name, ids in ASSET_LINES]
    liabilities = [(name, -sum_accounts(signed, ids)) for name, ids in LIABILITY_LINES]
    equity = [
        (SHARE_CAPITAL_LINE, -sum_accounts(signed, (SHARE_CAPITAL,))),
        (RETAINED_EARNINGS_LINE, -sum_accounts(signed, (RETAINED_EARNINGS, DIVIDENDS_DECLARED) + income_accounts)),
        (CTA_LINE, -cta_signed),
    ]
    total_assets = sum(amount for _, amount in assets)
    total_liabilities = sum(amount for _, amount in liabilities)
    total_equity = sum(amount for _, amount in equity)
    return [
        *assets,
        ("Total assets", total_assets),
        *liabilities,
        ("Total liabilities", total_liabilities),
        *equity,
        ("Total equity", total_equity),
        ("Total liabilities and equity", total_liabilities + total_equity),
    ]


def build_balance_sheets(
    translated: pd.DataFrame,
    cta: dict[tuple[str, str], float],
    entity_ids: tuple[str, ...],
    period_ends: tuple[str, ...],
) -> pd.DataFrame:
    """Build the translated balance sheets of all entities at all dates."""
    records = [
        {"entity_id": entity_id, "period_end": period_end, "line_item": line_item, "amount_usd": amount}
        for entity_id in entity_ids
        for period_end in period_ends
        for line_item, amount in balance_sheet_lines(
            rows_for(translated, entity_id, period_end), cta[(entity_id, period_end)]
        )
    ]
    return pd.DataFrame(records, columns=["entity_id", "period_end", "line_item", "amount_usd"])


def income_statement_lines(
    translated_rows: pd.DataFrame, income_accounts: list[tuple[str, str]]
) -> list[tuple[str, float]]:
    """Return one entity's income-statement lines (every IS account) plus net income."""
    signed = signed_by_account(translated_rows)
    lines = [(name, -sum_accounts(signed, (account_id,))) for account_id, name in income_accounts]
    return [*lines, (NET_INCOME_LINE, sum(amount for _, amount in lines))]


def build_income_statements(
    translated: pd.DataFrame, accounts: pd.DataFrame, entity_ids: tuple[str, ...], closing_date: str
) -> pd.DataFrame:
    """Build the translated income statements of all entities for the year."""
    income = accounts.loc[accounts["statement"] == "IS"]
    income_accounts = list(zip(income["account_id"], income["account_name"]))
    records = [
        {"entity_id": entity_id, "line_item": line_item, "amount_usd": amount}
        for entity_id in entity_ids
        for line_item, amount in income_statement_lines(
            rows_for(translated, entity_id, closing_date), income_accounts
        )
    ]
    return pd.DataFrame(records, columns=["entity_id", "line_item", "amount_usd"])


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
def check_row(check: str, entity_id: str, expected: float, actual: float) -> dict:
    """Return one check result; PASS when |actual - expected| is within the tolerance."""
    difference = actual - expected
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": expected,
        "actual": actual,
        "difference": difference,
        "status": "PASS" if abs(difference) <= CHECK_TOLERANCE else "FAIL",
    }


def tb_amount(tb: pd.DataFrame, entity_id: str, period_end: str, account_ids: tuple[str, ...] | None = None) -> float:
    """Return a signed local-currency total of one trial balance (all accounts if none listed)."""
    rows = rows_for(tb, entity_id, period_end)
    if account_ids is not None:
        rows = rows.loc[rows["account_id"].isin(list(account_ids))]
    return float(rows["amount_lc"].sum())


def line_value(statements: pd.DataFrame, entity_id: str, line_item: str, period_end: str | None = None) -> float:
    """Return one line of a translated statement."""
    mask = (statements["entity_id"] == entity_id) & (statements["line_item"] == line_item)
    if period_end is not None:
        mask &= statements["period_end"] == period_end
    return float(statements.loc[mask, "amount_usd"].sum())


def trial_balance_checks(tb: pd.DataFrame, entity_ids: tuple[str, ...], period_ends: tuple[str, ...]) -> list[dict]:
    """Every local-currency trial balance sums to zero."""
    return [
        check_row(f"Trial balance sums to zero (LC) {period_end}", entity_id, 0.0, tb_amount(tb, entity_id, period_end))
        for period_end in period_ends
        for entity_id in entity_ids
    ]


def balance_sheet_checks(
    balance_sheets: pd.DataFrame, entity_ids: tuple[str, ...], period_ends: tuple[str, ...]
) -> list[dict]:
    """Every translated balance sheet balances: total assets = total liabilities and equity."""
    return [
        check_row(
            f"Balance sheet balances (USD) {period_end}",
            entity_id,
            line_value(balance_sheets, entity_id, "Total assets", period_end),
            line_value(balance_sheets, entity_id, "Total liabilities and equity", period_end),
        )
        for period_end in period_ends
        for entity_id in entity_ids
    ]


def opening_cta_checks(
    balance_sheets: pd.DataFrame, opening_equity: pd.DataFrame, entity_ids: tuple[str, ...], opening_date: str
) -> list[dict]:
    """The computed opening CTA equals the CTA reported last year (presentation sign)."""
    return [
        check_row(
            f"CTA {opening_date} = CTA reported last year",
            entity_id,
            -opening_component(opening_equity, entity_id, "CTA", opening_date),
            line_value(balance_sheets, entity_id, CTA_LINE, opening_date),
        )
        for entity_id in entity_ids
    ]


def equity_input_checks(
    tb: pd.DataFrame, events_usd: pd.DataFrame, entity_ids: tuple[str, ...], opening_date: str, closing_date: str
) -> list[dict]:
    """Local-currency equity in the closing TB agrees to the opening TB and the equity events."""
    share_capital = [
        check_row(
            "Share capital (LC) = opening + contributions",
            entity_id,
            -tb_amount(tb, entity_id, opening_date, (SHARE_CAPITAL,))
            + float(entity_events(events_usd, entity_id, "CAPITAL_CONTRIBUTION", opening_date, closing_date)["amount"].sum()),
            -tb_amount(tb, entity_id, closing_date, (SHARE_CAPITAL,)),
        )
        for entity_id in entity_ids
    ]
    dividends = [
        check_row(
            "Dividends declared (LC) = dividend events",
            entity_id,
            float(entity_events(events_usd, entity_id, "DIVIDEND", opening_date, closing_date)["amount"].sum()),
            tb_amount(tb, entity_id, closing_date, (DIVIDENDS_DECLARED,)),
        )
        for entity_id in entity_ids
    ]
    retained_earnings = [
        check_row(
            f"Retained earnings (LC) = {opening_date} balance",
            entity_id,
            -tb_amount(tb, entity_id, opening_date, (RETAINED_EARNINGS,)),
            -tb_amount(tb, entity_id, closing_date, (RETAINED_EARNINGS,)),
        )
        for entity_id in entity_ids
    ]
    return share_capital + dividends + retained_earnings


def retained_earnings_checks(
    balance_sheets: pd.DataFrame,
    income_statements: pd.DataFrame,
    opening_equity: pd.DataFrame,
    events_usd: pd.DataFrame,
    entity_ids: tuple[str, ...],
    opening_date: str,
    closing_date: str,
) -> list[dict]:
    """Closing retained earnings in USD = opening + net income - dividends."""
    return [
        check_row(
            "Retained earnings (USD) = opening + NI - dividends",
            entity_id,
            -opening_component(opening_equity, entity_id, "RETAINED_EARNINGS", opening_date)
            + line_value(income_statements, entity_id, NET_INCOME_LINE)
            - float(entity_events(events_usd, entity_id, "DIVIDEND", opening_date, closing_date)["amount_usd"].sum()),
            line_value(balance_sheets, entity_id, RETAINED_EARNINGS_LINE, closing_date),
        )
        for entity_id in entity_ids
    ]


def analytical_cta_movement(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, entity_id: str, currency: str,
    opening_date: str, closing_date: str,
) -> float:
    """Return the CTA movement of the year (credit positive) rebuilt from local-currency data.

    Movement = opening net assets x (closing - opening rate)
             + net income x (closing - average rate)
             + contributions x (closing - spot rate)
             - dividends x (closing - spot rate).
    """
    tb, accounts, fx_rates = inputs["trial_balances"], inputs["accounts"], inputs["fx_rates"]
    net_asset_accounts = tuple(accounts.loc[accounts["account_type"].isin(["ASSET", "LIABILITY"]), "account_id"])
    income_accounts = tuple(accounts.loc[accounts["statement"] == "IS", "account_id"])
    rate_open = closing_rate(fx_rates, currency, opening_date)
    rate_close = closing_rate(fx_rates, currency, closing_date)
    rate_average = average_rate(fx_rates, currency, opening_date, closing_date)
    contributions = entity_events(events_usd, entity_id, "CAPITAL_CONTRIBUTION", opening_date, closing_date)
    dividends = entity_events(events_usd, entity_id, "DIVIDEND", opening_date, closing_date)
    return (
        tb_amount(tb, entity_id, opening_date, net_asset_accounts) * (rate_close - rate_open)
        - tb_amount(tb, entity_id, closing_date, income_accounts) * (rate_close - rate_average)
        + float((contributions["amount"] * (rate_close - contributions["spot_rate"])).sum())
        - float((dividends["amount"] * (rate_close - dividends["spot_rate"])).sum())
    )


def cta_rollforward_checks(
    inputs: dict[str, pd.DataFrame],
    events_usd: pd.DataFrame,
    balance_sheets: pd.DataFrame,
    opening_date: str,
    closing_date: str,
) -> list[dict]:
    """The balancing closing CTA equals opening CTA + an independently rebuilt movement."""
    entities = inputs["entities"]
    return [
        check_row(
            f"CTA (USD) {closing_date} = analytical roll-forward",
            entity_id,
            -opening_component(inputs["opening_equity"], entity_id, "CTA", opening_date)
            + analytical_cta_movement(inputs, events_usd, entity_id, currency, opening_date, closing_date),
            line_value(balance_sheets, entity_id, CTA_LINE, closing_date),
        )
        for entity_id, currency in zip(entities["entity_id"], entities["functional_currency"])
    ]


def build_checks(
    inputs: dict[str, pd.DataFrame],
    events_usd: pd.DataFrame,
    balance_sheets: pd.DataFrame,
    income_statements: pd.DataFrame,
    opening_date: str,
    closing_date: str,
) -> pd.DataFrame:
    """Run every validation check and return them as one table."""
    entity_ids = tuple(inputs["entities"]["entity_id"])
    period_ends = (opening_date, closing_date)
    tb, opening_equity = inputs["trial_balances"], inputs["opening_equity"]
    rows = (
        trial_balance_checks(tb, entity_ids, period_ends)
        + balance_sheet_checks(balance_sheets, entity_ids, period_ends)
        + opening_cta_checks(balance_sheets, opening_equity, entity_ids, opening_date)
        + equity_input_checks(tb, events_usd, entity_ids, opening_date, closing_date)
        + retained_earnings_checks(
            balance_sheets, income_statements, opening_equity, events_usd, entity_ids, opening_date, closing_date
        )
        + cta_rollforward_checks(inputs, events_usd, balance_sheets, opening_date, closing_date)
    )
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
def tidy_amounts(frame: pd.DataFrame, columns: tuple[str, ...]) -> pd.DataFrame:
    """Round amount columns to cents and turn negative zeros into zeros."""
    return frame.assign(**{name: frame[name].astype(float).round(2) + 0.0 for name in columns})


def format_cell(value: object, numeric: bool) -> str:
    """Format one table cell for the terminal."""
    return f"{value:,.2f}" if numeric else str(value)


def align_row(cells: list[str], widths: list[int], numeric: list[bool]) -> str:
    """Join cells into one line: numbers right-aligned, text left-aligned."""
    return "  ".join(
        cell.rjust(width) if is_numeric else cell.ljust(width)
        for cell, width, is_numeric in zip(cells, widths, numeric)
    ).rstrip()


def render_table(frame: pd.DataFrame) -> str:
    """Render a DataFrame as a fixed-width text table."""
    headers = [str(column) for column in frame.columns]
    numeric = [pd.api.types.is_numeric_dtype(frame[column]) for column in frame.columns]
    body = [
        [format_cell(value, is_numeric) for value, is_numeric in zip(row, numeric)]
        for row in frame.itertuples(index=False)
    ]
    widths = [max([len(header)] + [len(row[i]) for row in body]) for i, header in enumerate(headers)]
    lines = [align_row(headers, widths, numeric), "  ".join("-" * width for width in widths)]
    return "\n".join(lines + [align_row(row, widths, numeric) for row in body])


def print_table(title: str, frame: pd.DataFrame, subtitle: str | None = None) -> None:
    """Print a titled table."""
    print()
    print(title)
    print("=" * len(title))
    if subtitle:
        print(subtitle)
    print(render_table(frame))


def entity_balance_sheet_view(balance_sheets: pd.DataFrame, entity_id: str) -> pd.DataFrame:
    """Return one entity's balance sheet with one column per date, in line-item order."""
    rows = balance_sheets.loc[balance_sheets["entity_id"] == entity_id]
    order = list(pd.unique(rows["line_item"]))
    view = rows.pivot(index="line_item", columns="period_end", values="amount_usd").reindex(order)
    view.columns = [str(column) for column in view.columns]
    return view.reset_index()


def rates_subtitle(fx_rates: pd.DataFrame, currency: str, opening_date: str, closing_date: str) -> str:
    """Describe the closing and average rates applied to one currency."""
    return (
        f"Functional currency {currency}; USD per {currency}: "
        f"closing {opening_date} {closing_rate(fx_rates, currency, opening_date):.10g}, "
        f"closing {closing_date} {closing_rate(fx_rates, currency, closing_date):.10g}, "
        f"average {next_day(opening_date)} to {closing_date} "
        f"{average_rate(fx_rates, currency, opening_date, closing_date):.10g}"
    )


def print_report(
    inputs: dict[str, pd.DataFrame],
    balance_sheets: pd.DataFrame,
    income_statements: pd.DataFrame,
    checks: pd.DataFrame,
    opening_date: str,
    closing_date: str,
) -> None:
    """Print every entity's translated statements, then the validation checks."""
    banner = "MERIDIAN TABLE FOODS - FY2025 CLOSE - STEP 1: TRANSLATION INTO USD (ASC 830-30)"
    print("#" * len(banner))
    print(banner)
    print("#" * len(banner))
    entities = inputs["entities"]
    for entity_id, name, currency in zip(entities["entity_id"], entities["entity_name"], entities["functional_currency"]):
        subtitle = rates_subtitle(inputs["fx_rates"], currency, opening_date, closing_date)
        print_table(
            f"Translated balance sheet (USD) - {entity_id} {name}",
            entity_balance_sheet_view(balance_sheets, entity_id),
            subtitle,
        )
        print_table(
            f"Translated income statement {next_day(opening_date)} to {closing_date} (USD) - {entity_id} {name}",
            income_statements.loc[income_statements["entity_id"] == entity_id, ["line_item", "amount_usd"]],
        )
    print_table("Validation checks", checks)
    failed = int((checks["status"] == "FAIL").sum())
    print()
    print(f"{len(checks) - failed} of {len(checks)} checks passed; {failed} failed.")


def write_outputs(tables: dict[str, pd.DataFrame]) -> None:
    """Save each output table as CSV in output/turn1/."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for file_name, frame in tables.items():
        frame.to_csv(OUTPUT_DIR / file_name, index=False, float_format="%.2f", encoding="utf-8", lineterminator="\n")
        print(f"Saved {OUTPUT_DIR / file_name}")


def main() -> None:
    """Run step 1: load, validate, translate, check, print and save."""
    inputs = load_inputs()
    opening_date, closing_date = close_dates(inputs["trial_balances"])
    validate_inputs(inputs, opening_date, closing_date)
    events_usd = translate_equity_events(inputs["equity_events"], inputs["fx_rates"])
    translated = translate_all(inputs, events_usd, opening_date, closing_date)
    entity_ids = tuple(inputs["entities"]["entity_id"])
    balance_sheets = build_balance_sheets(
        translated, translation_adjustments(translated), entity_ids, (opening_date, closing_date)
    )
    income_statements = build_income_statements(translated, inputs["accounts"], entity_ids, closing_date)
    checks = build_checks(inputs, events_usd, balance_sheets, income_statements, opening_date, closing_date)
    outputs = {
        BALANCE_SHEET_FILE: tidy_amounts(balance_sheets, ("amount_usd",)),
        INCOME_STATEMENT_FILE: tidy_amounts(income_statements, ("amount_usd",)),
        CHECKS_FILE: tidy_amounts(checks, ("expected", "actual", "difference")),
    }
    print_report(
        inputs, outputs[BALANCE_SHEET_FILE], outputs[INCOME_STATEMENT_FILE], outputs[CHECKS_FILE],
        opening_date, closing_date,
    )
    print()
    write_outputs(outputs)


if __name__ == "__main__":
    main()
