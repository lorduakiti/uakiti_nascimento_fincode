"""Meridian Table Foods - FY2025 year-end close, steps 1 and 2.

Step 1 - translation into USD (ASC 830-30, current-rate method)
----------------------------------------------------------------
* Assets and liabilities: closing rate of the balance-sheet date.
* Income-statement accounts: average rate of the year.
* Share capital: historical USD reported last year, plus capital contributed
  during the year at the spot rate of the contribution date.
* Dividends: spot rate of the declaration date.
* Retained earnings: opening translated retained earnings + net income
  - dividends.
* Cumulative translation adjustment (CTA): the balancing amount that makes
  translated equity equal translated net assets. It is carried as a
  pseudo-account "CTA" so that every translated trial balance sums to zero.

Step 2 - consolidation in USD (ASC 810, all subsidiaries 100% owned)
--------------------------------------------------------------------
The translated trial balances are added up and these entries eliminated:
E1 intercompany loan (both dates), E2 intercompany interest, E3 intercompany
sales of goods against the buyers' cost of goods sold, E4 intercompany
dividends, E5 investment in subsidiaries against the subsidiaries' share
capital in historical USD (both dates). Each side of an entry is taken from
the books of the entity concerned, so an entry nets to zero only if both
sides agree. The group CTA is presented as accumulated other comprehensive
income (AOCI).

Sign conventions
----------------
Inside the program and in eliminations.csv: debits positive, credits
negative. In the statements: assets, liabilities and equity positive (a
debit CTA / AOCI is negative); revenues and gains positive, expenses and
losses negative; in the equity roll-forward balances and increases positive,
dividends negative.

Usage (from the project root, next to the data/ folder):  python turn2.py
"""

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "turn2"

CHECK_TOLERANCE = 0.005  # absolute tolerance of a check, in currency units
GROUP = "GROUP"  # entity_id used for checks on the consolidated figures

# Chart-of-accounts structure used by the translation and the eliminations.
SHARE_CAPITAL = "3000"
RETAINED_EARNINGS = "3100"
DIVIDENDS_DECLARED = "3150"
CTA_ACCOUNT = "CTA"  # balancing pseudo-account added to each translated trial balance
INVESTMENT_IN_SUBSIDIARIES = "1600"
IC_LOAN_RECEIVABLE = "1700"
IC_LOAN_PAYABLE = "2700"
REVENUE_INTERCOMPANY = "4100"
COST_OF_GOODS_SOLD = "5000"
INTEREST_INCOME_INTERCOMPANY = "7000"
INTEREST_EXPENSE_INTERCOMPANY = "7110"
DIVIDEND_INCOME_INTERCOMPANY = "7300"
HISTORICAL_EQUITY_ACCOUNTS = (SHARE_CAPITAL, RETAINED_EARNINGS, DIVIDENDS_DECLARED)

OPENING_EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")
EVENT_TYPES = ("DIVIDEND", "CAPITAL_CONTRIBUTION")
IC_INSTRUMENTS = ("LOAN",)
IC_TRANSACTION_TYPES = ("SALE_OF_GOODS", "INTEREST")

# Statement line items.
SHARE_CAPITAL_LINE = "Share capital"
RETAINED_EARNINGS_LINE = "Retained earnings"
CTA_LINE = "Cumulative translation adjustment"
AOCI_LINE = "Accumulated other comprehensive income"
TOTAL_EQUITY_LINE = "Total equity"
NET_INCOME_LINE = "Net income"

# Entity balance-sheet layout (step 1): (line item, accounts).
ASSET_LINES = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
    ("Investment in subsidiaries", (INVESTMENT_IN_SUBSIDIARIES,)),
    ("Intercompany loan receivable", (IC_LOAN_RECEIVABLE,)),
)
LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
    ("Intercompany loan payable", (IC_LOAN_PAYABLE,)),
)
ENTITY_EQUITY_LINES = (
    (SHARE_CAPITAL_LINE, (SHARE_CAPITAL,)),
    (RETAINED_EARNINGS_LINE, (RETAINED_EARNINGS,)),
    (CTA_LINE, (CTA_ACCOUNT,)),
)

# Consolidated layouts (step 2).
GROUP_ASSET_LINES = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
)
GROUP_LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
)
GROUP_EQUITY_LINES = (
    (SHARE_CAPITAL_LINE, (SHARE_CAPITAL,)),
    (RETAINED_EARNINGS_LINE, (RETAINED_EARNINGS,)),
    (AOCI_LINE, (CTA_ACCOUNT,)),
)
GROUP_INCOME_LINES = (
    ("Revenue", ("4000", REVENUE_INTERCOMPANY)),
    ("Cost of goods sold", (COST_OF_GOODS_SOLD,)),
    ("Selling general and administrative expenses", ("6000",)),
    ("Depreciation expense", ("6100",)),
    ("Interest expense", ("7100", INTEREST_EXPENSE_INTERCOMPANY)),
    ("Foreign exchange transaction gain (loss)", ("7200",)),
    ("Income tax expense", ("8000",)),
)
EQUITY_COMPONENTS = (SHARE_CAPITAL_LINE, RETAINED_EARNINGS_LINE, AOCI_LINE)
ROLLFORWARD_LINES = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
)

# Elimination entries.
E1_LOAN = "E1 Intercompany loan"
E2_INTEREST = "E2 Intercompany interest"
E3_SALES = "E3 Intercompany sales of goods"
E4_DIVIDENDS = "E4 Intercompany dividends"
E5_INVESTMENT = "E5 Investment in subsidiaries"

# Output files.
ENTITY_BALANCE_SHEET_FILE = "entity_balance_sheet_usd.csv"
ENTITY_INCOME_STATEMENT_FILE = "entity_income_statement_usd.csv"
ELIMINATIONS_FILE = "eliminations.csv"
GROUP_INCOME_STATEMENT_FILE = "consolidated_income_statement.csv"
GROUP_BALANCE_SHEET_FILE = "consolidated_balance_sheet.csv"
EQUITY_ROLLFORWARD_FILE = "equity_rollforward.csv"
CHECKS_FILE = "checks.csv"


# ==========================================================================
# Input
# ==========================================================================
def read_input(file_name: str, numeric_columns: tuple[str, ...] = ()) -> pd.DataFrame:
    """Read one original CSV from data/: all columns as text, the listed ones as floats."""
    frame = pd.read_csv(DATA_DIR / file_name, dtype=str, encoding="utf-8")
    return frame.assign(
        **{name: pd.to_numeric(frame[name]).astype(float) for name in numeric_columns}
    )


def load_inputs() -> dict[str, pd.DataFrame]:
    """Load the original input files that steps 1 and 2 use."""
    return {
        "entities": read_input("data_entities.csv", ("ownership_pct",)),
        "accounts": read_input("data_chart_of_accounts.csv"),
        "trial_balances": read_input("data_trial_balances.csv", ("amount_lc",)),
        "fx_rates": read_input("data_fx_rates.csv", ("usd_per_unit",)),
        "opening_equity": read_input("data_opening_translated_equity.csv", ("amount_usd",)),
        "equity_events": read_input("data_equity_events.csv", ("amount",)),
        "ic_balances": read_input("data_intercompany_balances.csv", ("amount",)),
        "ic_transactions": read_input("data_intercompany_transactions.csv", ("amount",)),
    }


def income_accounts(accounts: pd.DataFrame) -> tuple[str, ...]:
    """Return the income-statement account ids in chart order."""
    return tuple(accounts.loc[accounts["statement"] == "IS", "account_id"])


def account_names(accounts: pd.DataFrame) -> dict[str, str]:
    """Map each account_id to its account name."""
    return dict(zip(accounts["account_id"], accounts["account_name"]))


# ==========================================================================
# Dates and exchange rates
# ==========================================================================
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


# ==========================================================================
# Input validation (structural problems stop the run)
# ==========================================================================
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
    if tb.loc[(tb["period_end"] == opening_date) & tb["account_id"].isin(income_accounts(accounts))].shape[0]:
        problems.append("the post-closing trial balance holds income-statement accounts")
    return problems


def layout_accounts(*layouts: tuple[tuple[str, tuple[str, ...]], ...]) -> set[str]:
    """Return every account placed on a line by the given layouts."""
    return {account for layout in layouts for _, ids in layout for account in ids}


def layout_problems(accounts: pd.DataFrame) -> list[str]:
    """List accounts that the entity or the consolidated layouts cannot place."""
    balance_sheet = set(accounts.loc[accounts["statement"] == "BS", "account_id"])
    income = set(income_accounts(accounts))
    intercompany = set(accounts.loc[accounts["is_intercompany"] == "Y", "account_id"])
    entity_bs = layout_accounts(ASSET_LINES, LIABILITY_LINES) | set(HISTORICAL_EQUITY_ACCOUNTS)
    group_bs = layout_accounts(GROUP_ASSET_LINES, GROUP_LIABILITY_LINES, GROUP_EQUITY_LINES) | {DIVIDENDS_DECLARED}
    group_is = layout_accounts(GROUP_INCOME_LINES)
    problems = []
    if balance_sheet - entity_bs:
        problems.append(f"balance-sheet accounts without an entity line item: {sorted(balance_sheet - entity_bs)}")
    if entity_bs - balance_sheet:
        problems.append(f"layout accounts missing from the chart: {sorted(entity_bs - balance_sheet)}")
    if balance_sheet - group_bs - intercompany:
        problems.append(
            f"non-intercompany accounts without a consolidated line: {sorted(balance_sheet - group_bs - intercompany)}"
        )
    if income - group_is - intercompany:
        problems.append(
            f"non-intercompany income accounts without a consolidated line: {sorted(income - group_is - intercompany)}"
        )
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
    unknown_counterparties = sorted(set(events["counterparty_entity_id"].dropna()) - set(functional))
    if unknown_counterparties:
        problems.append(f"equity-event counterparties outside the group: {unknown_counterparties}")
    return problems


def group_problems(inputs: dict[str, pd.DataFrame]) -> list[str]:
    """List group-structure and intercompany-data problems the consolidation cannot handle."""
    entities, balances, transactions = inputs["entities"], inputs["ic_balances"], inputs["ic_transactions"]
    entity_ids = set(entities["entity_id"])
    subsidiaries = entities.loc[entities["parent_entity_id"].notna()]
    problems = []
    partly_owned = list(subsidiaries.loc[~np.isclose(subsidiaries["ownership_pct"], 1.0), "entity_id"])
    if partly_owned:
        problems.append(f"subsidiaries not 100% owned (non-controlling interest not supported): {partly_owned}")
    if set(subsidiaries["parent_entity_id"]) - entity_ids:
        problems.append(f"unknown parent entities: {sorted(set(subsidiaries['parent_entity_id']) - entity_ids)}")
    if set(balances["instrument"]) - set(IC_INSTRUMENTS):
        problems.append(f"unsupported intercompany instruments: {sorted(set(balances['instrument']) - set(IC_INSTRUMENTS))}")
    if set(transactions["transaction_type"]) - set(IC_TRANSACTION_TYPES):
        problems.append(
            f"unsupported intercompany transaction types: "
            f"{sorted(set(transactions['transaction_type']) - set(IC_TRANSACTION_TYPES))}"
        )
    parties = set(balances["creditor_entity_id"]) | set(balances["debtor_entity_id"])
    parties |= set(transactions["seller_entity_id"]) | set(transactions["buyer_entity_id"])
    if parties - entity_ids:
        problems.append(f"intercompany parties outside the group: {sorted(parties - entity_ids)}")
    return problems


def validate_inputs(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> None:
    """Stop with a clear message if the inputs cannot be translated and consolidated reliably."""
    problems = (
        trial_balance_problems(inputs, opening_date, closing_date)
        + layout_problems(inputs["accounts"])
        + equity_problems(inputs, opening_date)
        + group_problems(inputs)
    )
    if problems:
        raise ValueError("Input validation failed:\n- " + "\n- ".join(problems))


# ==========================================================================
# Step 1 - translation
# ==========================================================================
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


def add_cta_rows(translated: pd.DataFrame) -> pd.DataFrame:
    """Append to each translated trial balance a CTA row (debit positive) that brings it to zero."""
    totals = translated.groupby(["entity_id", "period_end"], as_index=False)["amount_usd"].sum()
    cta = totals.assign(
        account_id=CTA_ACCOUNT,
        account_name=CTA_LINE,
        account_type="EQUITY",
        statement="BS",
        basis="BALANCING",
        amount_usd=-totals["amount_usd"],
    )
    return pd.concat([translated, cta], ignore_index=True)


# ==========================================================================
# Statements (shared by the entities and the group)
# ==========================================================================
def rows_for(frame: pd.DataFrame, entity_id: str, period_end: str) -> pd.DataFrame:
    """Return the rows of one entity at one date."""
    return frame.loc[(frame["entity_id"] == entity_id) & (frame["period_end"] == period_end)]


def signed_by_account(rows: pd.DataFrame) -> pd.Series:
    """Return signed USD amounts summed by account."""
    return rows.groupby("account_id")["amount_usd"].sum()


def closed_balances(rows: pd.DataFrame, closing_accounts: tuple[str, ...]) -> pd.Series:
    """Return signed USD balances by account after closing income and dividends into retained earnings."""
    signed = signed_by_account(rows)
    targets = [RETAINED_EARNINGS if account in closing_accounts else account for account in signed.index]
    return signed.groupby(targets).sum()


def sum_accounts(signed: pd.Series, account_ids: tuple[str, ...]) -> float:
    """Sum the signed amounts of the listed accounts (missing accounts count as zero)."""
    return float(signed.reindex(list(account_ids), fill_value=0.0).sum())


def section_lines(
    signed: pd.Series, sign: int, lines: tuple[tuple[str, tuple[str, ...]], ...], total_label: str
) -> list[tuple[str, float]]:
    """Return the lines of one statement section in presentation sign, followed by its total."""
    values = [(name, sign * sum_accounts(signed, ids)) for name, ids in lines]
    return [*values, (total_label, sum(amount for _, amount in values))]


def balance_sheet_lines(
    signed: pd.Series,
    asset_lines: tuple[tuple[str, tuple[str, ...]], ...],
    liability_lines: tuple[tuple[str, tuple[str, ...]], ...],
    equity_lines: tuple[tuple[str, tuple[str, ...]], ...],
) -> list[tuple[str, float]]:
    """Return balance-sheet lines (assets, liabilities, equity and totals) from closed balances."""
    assets = section_lines(signed, 1, asset_lines, "Total assets")
    liabilities = section_lines(signed, -1, liability_lines, "Total liabilities")
    equity = section_lines(signed, -1, equity_lines, TOTAL_EQUITY_LINE)
    return [*assets, *liabilities, *equity, ("Total liabilities and equity", liabilities[-1][1] + equity[-1][1])]


def income_statement_lines(
    signed: pd.Series, lines: tuple[tuple[str, tuple[str, ...]], ...]
) -> list[tuple[str, float]]:
    """Return income-statement lines in presentation sign followed by net income."""
    values = [(name, -sum_accounts(signed, ids)) for name, ids in lines]
    return [*values, (NET_INCOME_LINE, sum(amount for _, amount in values))]


def build_entity_balance_sheets(
    entity_tb: pd.DataFrame,
    closing_accounts: tuple[str, ...],
    entity_ids: tuple[str, ...],
    period_ends: tuple[str, ...],
) -> pd.DataFrame:
    """Build the translated balance sheets of all entities at all dates."""
    records = [
        {"entity_id": entity_id, "period_end": period_end, "line_item": line_item, "amount_usd": amount}
        for entity_id in entity_ids
        for period_end in period_ends
        for line_item, amount in balance_sheet_lines(
            closed_balances(rows_for(entity_tb, entity_id, period_end), closing_accounts),
            ASSET_LINES,
            LIABILITY_LINES,
            ENTITY_EQUITY_LINES,
        )
    ]
    return pd.DataFrame(records, columns=["entity_id", "period_end", "line_item", "amount_usd"])


def build_entity_income_statements(
    entity_tb: pd.DataFrame, accounts: pd.DataFrame, entity_ids: tuple[str, ...], closing_date: str
) -> pd.DataFrame:
    """Build the translated income statements of all entities (one line per IS account)."""
    income = accounts.loc[accounts["statement"] == "IS"]
    lines = tuple((name, (account_id,)) for account_id, name in zip(income["account_id"], income["account_name"]))
    records = [
        {"entity_id": entity_id, "line_item": line_item, "amount_usd": amount}
        for entity_id in entity_ids
        for line_item, amount in income_statement_lines(
            signed_by_account(rows_for(entity_tb, entity_id, closing_date)), lines
        )
    ]
    return pd.DataFrame(records, columns=["entity_id", "line_item", "amount_usd"])


# ==========================================================================
# Step 2 - eliminations and consolidation
# ==========================================================================
def translate_intercompany_balances(balances: pd.DataFrame, fx_rates: pd.DataFrame) -> pd.DataFrame:
    """Add the USD value of each intercompany balance at the closing rate of its date."""
    rates = pd.Series(
        [closing_rate(fx_rates, currency, as_of) for currency, as_of in zip(balances["denomination_currency"], balances["as_of"])],
        index=balances.index,
        dtype=float,
    )
    return balances.assign(amount_usd=balances["amount"] * rates)


def translate_intercompany_transactions(transactions: pd.DataFrame, fx_rates: pd.DataFrame) -> pd.DataFrame:
    """Add the USD value of each intercompany transaction at the average rate of its period."""
    rates = pd.Series(
        [
            lookup_rate(fx_rates, currency, "AVERAGE", period_end, period_start)
            for currency, period_start, period_end in zip(
                transactions["denomination_currency"], transactions["period_start"], transactions["period_end"]
            )
        ],
        index=transactions.index,
        dtype=float,
    )
    return transactions.assign(amount_usd=transactions["amount"] * rates)


def account_balance(entity_tb: pd.DataFrame, entity_ids: set[str], period_end: str, account_id: str) -> float:
    """Return the signed translated USD balance of one account summed over the listed entities."""
    mask = (
        entity_tb["entity_id"].isin(sorted(entity_ids))
        & (entity_tb["period_end"] == period_end)
        & (entity_tb["account_id"] == account_id)
    )
    return float(entity_tb.loc[mask, "amount_usd"].sum())


def elimination_entry(
    period_end: str, elimination: str, sides: tuple[tuple[str, float], ...], names: dict[str, str]
) -> list[dict]:
    """Return the rows of one elimination entry, one row per side (debit positive, credit negative)."""
    return [
        {
            "period_end": period_end,
            "elimination": elimination,
            "account_id": account_id,
            "line_item": names[account_id],
            "amount_usd": amount,
        }
        for account_id, amount in sides
    ]


def loan_elimination(entity_tb: pd.DataFrame, ic_balances: pd.DataFrame, period_end: str, names: dict[str, str]) -> list[dict]:
    """E1: eliminate the lenders' loans receivable against the borrowers' loans payable at one date."""
    loans = ic_balances.loc[(ic_balances["as_of"] == period_end) & (ic_balances["instrument"] == "LOAN")]
    if loans.empty:
        return []
    return elimination_entry(
        period_end,
        E1_LOAN,
        (
            (IC_LOAN_PAYABLE, -account_balance(entity_tb, set(loans["debtor_entity_id"]), period_end, IC_LOAN_PAYABLE)),
            (IC_LOAN_RECEIVABLE, -account_balance(entity_tb, set(loans["creditor_entity_id"]), period_end, IC_LOAN_RECEIVABLE)),
        ),
        names,
    )


def interest_elimination(
    entity_tb: pd.DataFrame, ic_transactions: pd.DataFrame, closing_date: str, names: dict[str, str]
) -> list[dict]:
    """E2: eliminate the lenders' intercompany interest income against the borrowers' interest expense."""
    interest = ic_transactions.loc[
        (ic_transactions["transaction_type"] == "INTEREST") & (ic_transactions["period_end"] == closing_date)
    ]
    if interest.empty:
        return []
    return elimination_entry(
        closing_date,
        E2_INTEREST,
        (
            (INTEREST_INCOME_INTERCOMPANY,
             -account_balance(entity_tb, set(interest["seller_entity_id"]), closing_date, INTEREST_INCOME_INTERCOMPANY)),
            (INTEREST_EXPENSE_INTERCOMPANY,
             -account_balance(entity_tb, set(interest["buyer_entity_id"]), closing_date, INTEREST_EXPENSE_INTERCOMPANY)),
        ),
        names,
    )


def sales_elimination(
    entity_tb: pd.DataFrame, ic_transactions_usd: pd.DataFrame, closing_date: str, names: dict[str, str]
) -> list[dict]:
    """E3: eliminate the sellers' intercompany revenue against the buyers' cost of goods sold.

    The buyers' side is the intercompany purchases translated at the average
    rate; all goods were resold, so there is no unrealized profit in inventory.
    """
    sales = ic_transactions_usd.loc[
        (ic_transactions_usd["transaction_type"] == "SALE_OF_GOODS") & (ic_transactions_usd["period_end"] == closing_date)
    ]
    if sales.empty:
        return []
    return elimination_entry(
        closing_date,
        E3_SALES,
        (
            (REVENUE_INTERCOMPANY,
             -account_balance(entity_tb, set(sales["seller_entity_id"]), closing_date, REVENUE_INTERCOMPANY)),
            (COST_OF_GOODS_SOLD, -float(sales["amount_usd"].sum())),
        ),
        names,
    )


def dividend_elimination(
    entity_tb: pd.DataFrame,
    events_usd: pd.DataFrame,
    entity_ids: tuple[str, ...],
    opening_date: str,
    closing_date: str,
    names: dict[str, str],
) -> list[dict]:
    """E4: eliminate the recipients' intercompany dividend income against the dividends paid within the group."""
    dividends = events_usd.loc[
        (events_usd["event_type"] == "DIVIDEND")
        & events_usd["counterparty_entity_id"].isin(list(entity_ids))
        & (events_usd["event_date"] > opening_date)
        & (events_usd["event_date"] <= closing_date)
    ]
    if dividends.empty:
        return []
    return elimination_entry(
        closing_date,
        E4_DIVIDENDS,
        (
            (DIVIDEND_INCOME_INTERCOMPANY,
             -account_balance(entity_tb, set(dividends["counterparty_entity_id"]), closing_date, DIVIDEND_INCOME_INTERCOMPANY)),
            (DIVIDENDS_DECLARED, -float(dividends["amount_usd"].sum())),
        ),
        names,
    )


def investment_elimination(
    entity_tb: pd.DataFrame, entities: pd.DataFrame, period_end: str, names: dict[str, str]
) -> list[dict]:
    """E5: eliminate the parents' investment in subsidiaries against the subsidiaries' historical share capital."""
    subsidiaries = entities.loc[entities["parent_entity_id"].notna()]
    if subsidiaries.empty:
        return []
    return elimination_entry(
        period_end,
        E5_INVESTMENT,
        (
            (SHARE_CAPITAL, -account_balance(entity_tb, set(subsidiaries["entity_id"]), period_end, SHARE_CAPITAL)),
            (INVESTMENT_IN_SUBSIDIARIES,
             -account_balance(entity_tb, set(subsidiaries["parent_entity_id"]), period_end, INVESTMENT_IN_SUBSIDIARIES)),
        ),
        names,
    )


def build_eliminations(
    entity_tb: pd.DataFrame,
    inputs: dict[str, pd.DataFrame],
    events_usd: pd.DataFrame,
    ic_transactions_usd: pd.DataFrame,
    opening_date: str,
    closing_date: str,
) -> pd.DataFrame:
    """Build every elimination entry: balance-sheet entries at both dates, income entries for the year."""
    names = account_names(inputs["accounts"])
    entity_ids = tuple(inputs["entities"]["entity_id"])
    balance_entries = [
        row
        for period_end in (opening_date, closing_date)
        for row in loan_elimination(entity_tb, inputs["ic_balances"], period_end, names)
        + investment_elimination(entity_tb, inputs["entities"], period_end, names)
    ]
    income_entries = (
        interest_elimination(entity_tb, ic_transactions_usd, closing_date, names)
        + sales_elimination(entity_tb, ic_transactions_usd, closing_date, names)
        + dividend_elimination(entity_tb, events_usd, entity_ids, opening_date, closing_date, names)
    )
    frame = pd.DataFrame(
        balance_entries + income_entries,
        columns=["period_end", "elimination", "account_id", "line_item", "amount_usd"],
    )
    return frame.sort_values(["period_end", "elimination"], kind="stable", ignore_index=True)


def consolidated_trial_balance(entity_tb: pd.DataFrame, eliminations: pd.DataFrame) -> pd.DataFrame:
    """Add up the translated entity trial balances (with CTA) and the eliminations by date and account."""
    columns = ["period_end", "account_id", "amount_usd"]
    combined = pd.concat([entity_tb[columns], eliminations[columns]], ignore_index=True)
    return combined.groupby(["period_end", "account_id"], as_index=False)["amount_usd"].sum()


def build_group_balance_sheet(
    group_tb: pd.DataFrame, closing_accounts: tuple[str, ...], period_ends: tuple[str, ...]
) -> pd.DataFrame:
    """Build the consolidated balance sheet at each date (CTA presented as AOCI)."""
    records = [
        {"period_end": period_end, "line_item": line_item, "amount_usd": amount}
        for period_end in period_ends
        for line_item, amount in balance_sheet_lines(
            closed_balances(group_tb.loc[group_tb["period_end"] == period_end], closing_accounts),
            GROUP_ASSET_LINES,
            GROUP_LIABILITY_LINES,
            GROUP_EQUITY_LINES,
        )
    ]
    return pd.DataFrame(records, columns=["period_end", "line_item", "amount_usd"])


def build_group_income_statement(group_tb: pd.DataFrame, closing_date: str) -> pd.DataFrame:
    """Build the consolidated income statement of the year."""
    signed = signed_by_account(group_tb.loc[group_tb["period_end"] == closing_date])
    return pd.DataFrame(
        income_statement_lines(signed, GROUP_INCOME_LINES), columns=["line_item", "amount_usd"]
    )


def group_other_comprehensive_income(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, opening_date: str, closing_date: str
) -> float:
    """Return the group translation adjustment of the year, rebuilt entity by entity from local-currency flows."""
    entities = inputs["entities"]
    return sum(
        analytical_cta_movement(inputs, events_usd, entity_id, currency, opening_date, closing_date)
        for entity_id, currency in zip(entities["entity_id"], entities["functional_currency"])
    )


def component_lines(
    opening: float, net_income: float, dividends: float, other_comprehensive_income: float
) -> list[tuple[str, float]]:
    """Return the roll-forward lines of one equity component; closing = opening + movements."""
    closing = opening + net_income + dividends + other_comprehensive_income
    return list(zip(ROLLFORWARD_LINES, (opening, net_income, dividends, other_comprehensive_income, closing)))


def build_equity_rollforward(
    group_bs: pd.DataFrame,
    group_is: pd.DataFrame,
    group_tb: pd.DataFrame,
    other_comprehensive_income: float,
    opening_date: str,
    closing_date: str,
) -> pd.DataFrame:
    """Build the consolidated equity roll-forward from the opening balance sheet and the year's flows."""
    opening = {name: amount_where(group_bs, period_end=opening_date, line_item=name) for name in EQUITY_COMPONENTS}
    net_income = amount_where(group_is, line_item=NET_INCOME_LINE)
    dividends = -sum_accounts(signed_by_account(group_tb.loc[group_tb["period_end"] == closing_date]), (DIVIDENDS_DECLARED,))
    components = [
        (SHARE_CAPITAL_LINE, opening[SHARE_CAPITAL_LINE], 0.0, 0.0, 0.0),
        (RETAINED_EARNINGS_LINE, opening[RETAINED_EARNINGS_LINE], net_income, dividends, 0.0),
        (AOCI_LINE, opening[AOCI_LINE], 0.0, 0.0, other_comprehensive_income),
    ]
    total = (TOTAL_EQUITY_LINE, *(sum(values) for values in zip(*(component[1:] for component in components))))
    records = [
        {"component": name, "line_item": line_item, "amount_usd": amount}
        for name, *values in [*components, total]
        for line_item, amount in component_lines(*values)
    ]
    return pd.DataFrame(records, columns=["component", "line_item", "amount_usd"])


# ==========================================================================
# Checks
# ==========================================================================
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


def amount_where(frame: pd.DataFrame, **criteria: str) -> float:
    """Sum amount_usd over the rows that match every column=value criterion."""
    mask = np.logical_and.reduce([(frame[column] == value).to_numpy() for column, value in criteria.items()])
    return float(frame.loc[mask, "amount_usd"].sum())


def tb_amount(tb: pd.DataFrame, entity_id: str, period_end: str, account_ids: tuple[str, ...] | None = None) -> float:
    """Return a signed local-currency total of one trial balance (all accounts if none listed)."""
    rows = rows_for(tb, entity_id, period_end)
    if account_ids is not None:
        rows = rows.loc[rows["account_id"].isin(list(account_ids))]
    return float(rows["amount_lc"].sum())


def trial_balance_checks(tb: pd.DataFrame, entity_ids: tuple[str, ...], period_ends: tuple[str, ...]) -> list[dict]:
    """Every local-currency trial balance sums to zero."""
    return [
        check_row(f"Trial balance sums to zero (LC) {period_end}", entity_id, 0.0, tb_amount(tb, entity_id, period_end))
        for period_end in period_ends
        for entity_id in entity_ids
    ]


def balance_sheet_checks(
    entity_bs: pd.DataFrame, entity_ids: tuple[str, ...], period_ends: tuple[str, ...]
) -> list[dict]:
    """Every translated balance sheet balances: total assets = total liabilities and equity."""
    return [
        check_row(
            f"Balance sheet balances (USD) {period_end}",
            entity_id,
            amount_where(entity_bs, entity_id=entity_id, period_end=period_end, line_item="Total assets"),
            amount_where(entity_bs, entity_id=entity_id, period_end=period_end, line_item="Total liabilities and equity"),
        )
        for period_end in period_ends
        for entity_id in entity_ids
    ]


def opening_cta_checks(
    entity_bs: pd.DataFrame, opening_equity: pd.DataFrame, entity_ids: tuple[str, ...], opening_date: str
) -> list[dict]:
    """The computed opening CTA equals the CTA reported last year (presentation sign)."""
    return [
        check_row(
            f"CTA {opening_date} = CTA reported last year",
            entity_id,
            -opening_component(opening_equity, entity_id, "CTA", opening_date),
            amount_where(entity_bs, entity_id=entity_id, period_end=opening_date, line_item=CTA_LINE),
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
    entity_bs: pd.DataFrame,
    entity_is: pd.DataFrame,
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
            + amount_where(entity_is, entity_id=entity_id, line_item=NET_INCOME_LINE)
            - float(entity_events(events_usd, entity_id, "DIVIDEND", opening_date, closing_date)["amount_usd"].sum()),
            amount_where(entity_bs, entity_id=entity_id, period_end=closing_date, line_item=RETAINED_EARNINGS_LINE),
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
    rate_open = closing_rate(fx_rates, currency, opening_date)
    rate_close = closing_rate(fx_rates, currency, closing_date)
    rate_average = average_rate(fx_rates, currency, opening_date, closing_date)
    contributions = entity_events(events_usd, entity_id, "CAPITAL_CONTRIBUTION", opening_date, closing_date)
    dividends = entity_events(events_usd, entity_id, "DIVIDEND", opening_date, closing_date)
    return (
        tb_amount(tb, entity_id, opening_date, net_asset_accounts) * (rate_close - rate_open)
        - tb_amount(tb, entity_id, closing_date, income_accounts(accounts)) * (rate_close - rate_average)
        + float((contributions["amount"] * (rate_close - contributions["spot_rate"])).sum())
        - float((dividends["amount"] * (rate_close - dividends["spot_rate"])).sum())
    )


def cta_rollforward_checks(
    inputs: dict[str, pd.DataFrame],
    events_usd: pd.DataFrame,
    entity_bs: pd.DataFrame,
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
            amount_where(entity_bs, entity_id=entity_id, period_end=closing_date, line_item=CTA_LINE),
        )
        for entity_id, currency in zip(entities["entity_id"], entities["functional_currency"])
    ]


def elimination_balance_checks(eliminations: pd.DataFrame) -> list[dict]:
    """Every elimination entry nets to zero (debits = credits)."""
    totals = eliminations.groupby(["period_end", "elimination"])["amount_usd"].sum()
    return [
        check_row(f"{elimination} nets to zero {period_end}", GROUP, 0.0, float(total))
        for (period_end, elimination), total in totals.items()
    ]


def elimination_source_checks(
    eliminations: pd.DataFrame,
    ic_balances_usd: pd.DataFrame,
    ic_transactions_usd: pd.DataFrame,
    period_ends: tuple[str, ...],
    closing_date: str,
) -> list[dict]:
    """The loan and interest eliminations (both sides from the TBs) agree to the intercompany files."""
    loans = [
        check_row(
            f"E1 loan = intercompany balances file {period_end}",
            GROUP,
            float(ic_balances_usd.loc[
                (ic_balances_usd["as_of"] == period_end) & (ic_balances_usd["instrument"] == "LOAN"), "amount_usd"
            ].sum()),
            -amount_where(eliminations, period_end=period_end, elimination=E1_LOAN, account_id=IC_LOAN_RECEIVABLE),
        )
        for period_end in period_ends
    ]
    interest = [
        check_row(
            "E2 interest = intercompany transactions file",
            GROUP,
            float(ic_transactions_usd.loc[
                (ic_transactions_usd["transaction_type"] == "INTEREST") & (ic_transactions_usd["period_end"] == closing_date),
                "amount_usd",
            ].sum()),
            amount_where(eliminations, period_end=closing_date, elimination=E2_INTEREST, account_id=INTEREST_INCOME_INTERCOMPANY),
        )
    ]
    return loans + interest


def intercompany_cleared_checks(
    group_tb: pd.DataFrame, accounts: pd.DataFrame, opening_date: str, closing_date: str
) -> list[dict]:
    """Every intercompany account is zero in the consolidated trial balance after eliminations."""
    intercompany = accounts.loc[accounts["is_intercompany"] == "Y"]
    return [
        check_row(
            f"Intercompany account {account_id} eliminated {period_end}",
            GROUP,
            0.0,
            amount_where(group_tb, period_end=period_end, account_id=account_id),
        )
        for period_end in (opening_date, closing_date)
        for account_id, statement in zip(intercompany["account_id"], intercompany["statement"])
        if statement == "BS" or period_end == closing_date
    ]


def group_balance_sheet_checks(group_bs: pd.DataFrame, period_ends: tuple[str, ...]) -> list[dict]:
    """The consolidated balance sheet balances at every date."""
    return [
        check_row(
            f"Consolidated balance sheet balances {period_end}",
            GROUP,
            amount_where(group_bs, period_end=period_end, line_item="Total assets"),
            amount_where(group_bs, period_end=period_end, line_item="Total liabilities and equity"),
        )
        for period_end in period_ends
    ]


def rollforward_checks(rollforward: pd.DataFrame, group_bs: pd.DataFrame, closing_date: str) -> list[dict]:
    """Each closing balance of the equity roll-forward equals the consolidated balance sheet."""
    return [
        check_row(
            f"Roll-forward closing = BS: {component}",
            GROUP,
            amount_where(group_bs, period_end=closing_date, line_item=component),
            amount_where(rollforward, component=component, line_item="Closing balance"),
        )
        for component in (*EQUITY_COMPONENTS, TOTAL_EQUITY_LINE)
    ]


def build_checks(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, results: dict[str, pd.DataFrame],
    opening_date: str, closing_date: str,
) -> pd.DataFrame:
    """Run every validation check of steps 1 and 2 and return them as one table."""
    entity_ids = tuple(inputs["entities"]["entity_id"])
    period_ends = (opening_date, closing_date)
    tb, opening_equity = inputs["trial_balances"], inputs["opening_equity"]
    entity_bs, entity_is = results["entity_bs"], results["entity_is"]
    step1 = (
        trial_balance_checks(tb, entity_ids, period_ends)
        + balance_sheet_checks(entity_bs, entity_ids, period_ends)
        + opening_cta_checks(entity_bs, opening_equity, entity_ids, opening_date)
        + equity_input_checks(tb, events_usd, entity_ids, opening_date, closing_date)
        + retained_earnings_checks(entity_bs, entity_is, opening_equity, events_usd, entity_ids, opening_date, closing_date)
        + cta_rollforward_checks(inputs, events_usd, entity_bs, opening_date, closing_date)
    )
    step2 = (
        elimination_balance_checks(results["eliminations"])
        + elimination_source_checks(
            results["eliminations"], results["ic_balances_usd"], results["ic_transactions_usd"], period_ends, closing_date
        )
        + intercompany_cleared_checks(results["group_tb"], inputs["accounts"], opening_date, closing_date)
        + group_balance_sheet_checks(results["group_bs"], period_ends)
        + rollforward_checks(results["rollforward"], results["group_bs"], closing_date)
    )
    return pd.DataFrame(step1 + step2, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


# ==========================================================================
# Output
# ==========================================================================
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


def print_banner(text: str) -> None:
    """Print a section banner."""
    print()
    print("#" * len(text))
    print(text)
    print("#" * len(text))


def by_date_view(rows: pd.DataFrame) -> pd.DataFrame:
    """Return balance-sheet rows with one column per date, in line-item order."""
    order = list(pd.unique(rows["line_item"]))
    view = rows.pivot(index="line_item", columns="period_end", values="amount_usd").reindex(order)
    return view.rename_axis(columns=None).reset_index()


def rollforward_view(rollforward: pd.DataFrame) -> pd.DataFrame:
    """Return the equity roll-forward with one column per component."""
    view = rollforward.pivot(index="line_item", columns="component", values="amount_usd")
    view = view.reindex(index=list(ROLLFORWARD_LINES), columns=[*EQUITY_COMPONENTS, TOTAL_EQUITY_LINE])
    return view.rename_axis(columns=None).reset_index()


def rates_subtitle(fx_rates: pd.DataFrame, currency: str, opening_date: str, closing_date: str) -> str:
    """Describe the closing and average rates applied to one currency."""
    return (
        f"Functional currency {currency}; USD per {currency}: "
        f"closing {opening_date} {closing_rate(fx_rates, currency, opening_date):.10g}, "
        f"closing {closing_date} {closing_rate(fx_rates, currency, closing_date):.10g}, "
        f"average {next_day(opening_date)} to {closing_date} "
        f"{average_rate(fx_rates, currency, opening_date, closing_date):.10g}"
    )


def print_entity_statements(
    inputs: dict[str, pd.DataFrame], outputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str
) -> None:
    """Print every entity's translated balance sheet and income statement."""
    entities, entity_bs, entity_is = inputs["entities"], outputs[ENTITY_BALANCE_SHEET_FILE], outputs[ENTITY_INCOME_STATEMENT_FILE]
    for entity_id, name, currency in zip(entities["entity_id"], entities["entity_name"], entities["functional_currency"]):
        print_table(
            f"Translated balance sheet (USD) - {entity_id} {name}",
            by_date_view(entity_bs.loc[entity_bs["entity_id"] == entity_id]),
            rates_subtitle(inputs["fx_rates"], currency, opening_date, closing_date),
        )
        print_table(
            f"Translated income statement {next_day(opening_date)} to {closing_date} (USD) - {entity_id} {name}",
            entity_is.loc[entity_is["entity_id"] == entity_id, ["line_item", "amount_usd"]],
        )


def print_group_statements(outputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> None:
    """Print the eliminations and the consolidated statements."""
    print_table("Elimination entries (USD; debit positive, credit negative)", outputs[ELIMINATIONS_FILE])
    print_table(
        f"Consolidated income statement {next_day(opening_date)} to {closing_date} (USD)",
        outputs[GROUP_INCOME_STATEMENT_FILE],
    )
    print_table("Consolidated balance sheet (USD)", by_date_view(outputs[GROUP_BALANCE_SHEET_FILE]))
    print_table(
        f"Consolidated equity roll-forward {next_day(opening_date)} to {closing_date} (USD)",
        rollforward_view(outputs[EQUITY_ROLLFORWARD_FILE]),
    )


def print_report(
    inputs: dict[str, pd.DataFrame], outputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str
) -> None:
    """Print the step 1 and step 2 results, then the validation checks."""
    print_banner("MERIDIAN TABLE FOODS - FY2025 CLOSE - STEP 1: TRANSLATION INTO USD (ASC 830-30)")
    print_entity_statements(inputs, outputs, opening_date, closing_date)
    print_banner("MERIDIAN TABLE FOODS - FY2025 CLOSE - STEP 2: CONSOLIDATION IN USD (ASC 810)")
    print_group_statements(outputs, opening_date, closing_date)
    checks = outputs[CHECKS_FILE]
    print_table("Validation checks", checks)
    failed = int((checks["status"] == "FAIL").sum())
    print()
    print(f"{len(checks) - failed} of {len(checks)} checks passed; {failed} failed.")


def write_outputs(tables: dict[str, pd.DataFrame]) -> None:
    """Save each output table as CSV in output/turn2/."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for file_name, frame in tables.items():
        frame.to_csv(OUTPUT_DIR / file_name, index=False, float_format="%.2f", encoding="utf-8", lineterminator="\n")
        print(f"Saved {OUTPUT_DIR / file_name}")


# ==========================================================================
# Main
# ==========================================================================
def run_close(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> dict[str, pd.DataFrame]:
    """Translate the entities, consolidate the group and run the checks; return every result table."""
    period_ends = (opening_date, closing_date)
    accounts, fx_rates = inputs["accounts"], inputs["fx_rates"]
    closing_accounts = (*income_accounts(accounts), DIVIDENDS_DECLARED)
    entity_ids = tuple(inputs["entities"]["entity_id"])
    events_usd = translate_equity_events(inputs["equity_events"], fx_rates)
    entity_tb = add_cta_rows(translate_all(inputs, events_usd, opening_date, closing_date))
    ic_transactions_usd = translate_intercompany_transactions(inputs["ic_transactions"], fx_rates)
    eliminations = build_eliminations(entity_tb, inputs, events_usd, ic_transactions_usd, opening_date, closing_date)
    group_tb = consolidated_trial_balance(entity_tb, eliminations)
    group_bs = build_group_balance_sheet(group_tb, closing_accounts, period_ends)
    group_is = build_group_income_statement(group_tb, closing_date)
    results = {
        "entity_bs": build_entity_balance_sheets(entity_tb, closing_accounts, entity_ids, period_ends),
        "entity_is": build_entity_income_statements(entity_tb, accounts, entity_ids, closing_date),
        "eliminations": eliminations,
        "group_tb": group_tb,
        "group_bs": group_bs,
        "group_is": group_is,
        "rollforward": build_equity_rollforward(
            group_bs, group_is, group_tb,
            group_other_comprehensive_income(inputs, events_usd, opening_date, closing_date),
            opening_date, closing_date,
        ),
        "ic_balances_usd": translate_intercompany_balances(inputs["ic_balances"], fx_rates),
        "ic_transactions_usd": ic_transactions_usd,
    }
    return {**results, "checks": build_checks(inputs, events_usd, results, opening_date, closing_date)}


def output_tables(results: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Select, order and round the output tables of steps 1 and 2."""
    return {
        ENTITY_BALANCE_SHEET_FILE: tidy_amounts(results["entity_bs"], ("amount_usd",)),
        ENTITY_INCOME_STATEMENT_FILE: tidy_amounts(results["entity_is"], ("amount_usd",)),
        ELIMINATIONS_FILE: tidy_amounts(
            results["eliminations"][["period_end", "elimination", "line_item", "amount_usd"]], ("amount_usd",)
        ),
        GROUP_INCOME_STATEMENT_FILE: tidy_amounts(results["group_is"], ("amount_usd",)),
        GROUP_BALANCE_SHEET_FILE: tidy_amounts(results["group_bs"], ("amount_usd",)),
        EQUITY_ROLLFORWARD_FILE: tidy_amounts(results["rollforward"], ("amount_usd",)),
        CHECKS_FILE: tidy_amounts(results["checks"], ("expected", "actual", "difference")),
    }


def main() -> None:
    """Run steps 1 and 2: load, validate, translate, consolidate, check, print and save."""
    inputs = load_inputs()
    opening_date, closing_date = close_dates(inputs["trial_balances"])
    validate_inputs(inputs, opening_date, closing_date)
    outputs = output_tables(run_close(inputs, opening_date, closing_date))
    print_report(inputs, outputs, opening_date, closing_date)
    print()
    write_outputs(outputs)


if __name__ == "__main__":
    main()
