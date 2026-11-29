"""Meridian Table Foods - FY2025 year-end close, steps 1 to 3.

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

Step 3 - cash flows (ASC 230, ASC 830-230) and PP&E roll-forward
----------------------------------------------------------------
Each entity's cash flows are derived in local currency with the indirect
method (net income, non-cash items, working-capital changes, capital
expenditures from the fixed-asset sub-ledger, borrowings, equity events) and
translated at the rates in effect when they occurred: the average rate, or
the spot rate for dividends and capital contributions. Intercompany cash
flows are eliminated. The effect of exchange-rate changes on cash is rebuilt
entity by entity from local-currency cash and flows. The PP&E roll-forward
translates the sub-ledger the same way (opening at the opening closing rate,
additions and depreciation at the average rate) with the translation
difference rebuilt from rate changes, so the closing balances prove the tie
to the balance sheet rather than being forced to it.

Sign conventions
----------------
Inside the program and in eliminations.csv: debits positive, credits
negative. In the statements: assets, liabilities and equity positive (a
debit CTA / AOCI is negative); revenues and gains positive, expenses and
losses negative; in the equity roll-forward balances and increases positive,
dividends negative; in the cash-flow statement inflows positive, outflows
negative; in the PP&E roll-forward accumulated depreciation and depreciation
negative.

Usage (from the project root, next to the data/ folder):  python turn3.py
"""

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "turn3"

CHECK_TOLERANCE = 0.005  # absolute tolerance of a check, in currency units
GROUP = "GROUP"  # entity_id used for the consolidated figures
PRESENTATION_CURRENCY = "USD"  # the group reports in USD

# Chart-of-accounts structure used by the translation, eliminations and cash flows.
CASH = "1000"
PPE_GROSS_ACCOUNT = "1500"
ACCUMULATED_DEPRECIATION_ACCOUNT = "1510"
INVESTMENT_IN_SUBSIDIARIES = "1600"
IC_LOAN_RECEIVABLE = "1700"
IC_LOAN_PAYABLE = "2700"
LONG_TERM_DEBT = "2500"
SHARE_CAPITAL = "3000"
RETAINED_EARNINGS = "3100"
DIVIDENDS_DECLARED = "3150"
REVENUE_INTERCOMPANY = "4100"
COST_OF_GOODS_SOLD = "5000"
INTEREST_INCOME_INTERCOMPANY = "7000"
INTEREST_EXPENSE_INTERCOMPANY = "7110"
FX_TRANSACTION_RESULT = "7200"
DIVIDEND_INCOME_INTERCOMPANY = "7300"
CTA_ACCOUNT = "CTA"  # balancing pseudo-account added to each translated trial balance
HISTORICAL_EQUITY_ACCOUNTS = (SHARE_CAPITAL, RETAINED_EARNINGS, DIVIDENDS_DECLARED)

OPENING_EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")
EVENT_TYPES = ("DIVIDEND", "CAPITAL_CONTRIBUTION")
IC_INSTRUMENTS = ("LOAN",)
IC_TRANSACTION_TYPES = ("SALE_OF_GOODS", "INTEREST")

# Statement line items.
CASH_LINE = "Cash and cash equivalents"
PPE_LINE = "Property plant and equipment - net"
SHARE_CAPITAL_LINE = "Share capital"
RETAINED_EARNINGS_LINE = "Retained earnings"
CTA_LINE = "Cumulative translation adjustment"
AOCI_LINE = "Accumulated other comprehensive income"
TOTAL_EQUITY_LINE = "Total equity"
NET_INCOME_LINE = "Net income"

# Entity balance-sheet layout (step 1): (line item, accounts).
ASSET_LINES = (
    (CASH_LINE, (CASH,)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    (PPE_LINE, (PPE_GROSS_ACCOUNT, ACCUMULATED_DEPRECIATION_ACCOUNT)),
    ("Investment in subsidiaries", (INVESTMENT_IN_SUBSIDIARIES,)),
    ("Intercompany loan receivable", (IC_LOAN_RECEIVABLE,)),
)
LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", (LONG_TERM_DEBT,)),
    ("Intercompany loan payable", (IC_LOAN_PAYABLE,)),
)
ENTITY_EQUITY_LINES = (
    (SHARE_CAPITAL_LINE, (SHARE_CAPITAL,)),
    (RETAINED_EARNINGS_LINE, (RETAINED_EARNINGS,)),
    (CTA_LINE, (CTA_ACCOUNT,)),
)

# Consolidated layouts (step 2).
GROUP_ASSET_LINES = (
    (CASH_LINE, (CASH,)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    (PPE_LINE, (PPE_GROSS_ACCOUNT, ACCUMULATED_DEPRECIATION_ACCOUNT)),
)
GROUP_LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", (LONG_TERM_DEBT,)),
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
    ("Foreign exchange transaction gain (loss)", (FX_TRANSACTION_RESULT,)),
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

# Cash-flow statement (step 3).
WORKING_CAPITAL_LINES = (
    ("Change in trade receivables", "1100"),
    ("Change in inventories", "1200"),
    ("Change in trade payables", "2000"),
    ("Change in income taxes payable", "2100"),
)
DEPRECIATION_LINE = "Depreciation"
UNREALIZED_FX_LINE = "Unrealized foreign exchange transaction loss (gain)"
CAPEX_LINE = "Capital expenditures"
DEBT_PROCEEDS_LINE = "Proceeds from long-term debt"
DEBT_REPAYMENTS_LINE = "Repayments of long-term debt"
DIVIDENDS_PAID_LINE = "Dividends paid to shareholders"
IC_INVESTMENT_LINE = "Investment in subsidiaries"
IC_LOANS_GRANTED_LINE = "Intercompany loans granted"
IC_BORROWINGS_LINE = "Intercompany borrowings"
IC_CONTRIBUTIONS_LINE = "Capital contributions from group entities"
IC_DIVIDENDS_PAID_LINE = "Dividends paid to group entities"
OPERATING_TOTAL = "Net cash from operating activities"
INVESTING_TOTAL = "Net cash used in investing activities"
FINANCING_TOTAL = "Net cash from financing activities"
FX_EFFECT_LINE = "Effect of exchange rate changes on cash and cash equivalents"
NET_CHANGE_LINE = "Net change in cash and cash equivalents"
CASH_BEGIN_LINE = "Cash and cash equivalents at beginning of year"
CASH_END_LINE = "Cash and cash equivalents at end of year"
OPERATING_ADJUSTMENT_LINES = (
    DEPRECIATION_LINE,
    UNREALIZED_FX_LINE,
    *(name for name, _ in WORKING_CAPITAL_LINES),
)
INVESTING_LINES = (CAPEX_LINE,)
FINANCING_LINES = (DEBT_PROCEEDS_LINE, DEBT_REPAYMENTS_LINE, DIVIDENDS_PAID_LINE)
CASH_FLOW_ACCOUNTS = (
    CASH,
    *(account for _, account in WORKING_CAPITAL_LINES),
    PPE_GROSS_ACCOUNT,
    ACCUMULATED_DEPRECIATION_ACCOUNT,
    INVESTMENT_IN_SUBSIDIARIES,
    IC_LOAN_RECEIVABLE,
    IC_LOAN_PAYABLE,
    LONG_TERM_DEBT,
    *HISTORICAL_EQUITY_ACCOUNTS,
)

# PP&E roll-forward (step 3).
PPE_GROSS = "GROSS"
PPE_ACCUMULATED = "ACCUMULATED_DEPRECIATION"
PPE_REQUIRED_MOVEMENTS = (
    (PPE_GROSS, "OPENING"),
    (PPE_GROSS, "ADDITIONS"),
    (PPE_GROSS, "CLOSING"),
    (PPE_ACCUMULATED, "OPENING"),
    (PPE_ACCUMULATED, "DEPRECIATION"),
    (PPE_ACCUMULATED, "CLOSING"),
)
GROSS_COST = "Gross cost"
ACCUMULATED_DEPRECIATION = "Accumulated depreciation"
NET_BOOK_VALUE = "Net book value"
PPE_COMPONENTS = (GROSS_COST, ACCUMULATED_DEPRECIATION, NET_BOOK_VALUE)
PPE_LINES = (
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
    "Closing balance",
)

# Output files.
ENTITY_BALANCE_SHEET_FILE = "entity_balance_sheet_usd.csv"
ENTITY_INCOME_STATEMENT_FILE = "entity_income_statement_usd.csv"
ELIMINATIONS_FILE = "eliminations.csv"
GROUP_INCOME_STATEMENT_FILE = "consolidated_income_statement.csv"
GROUP_BALANCE_SHEET_FILE = "consolidated_balance_sheet.csv"
EQUITY_ROLLFORWARD_FILE = "equity_rollforward.csv"
CASH_FLOW_FILE = "consolidated_cash_flow.csv"
PPE_ROLLFORWARD_FILE = "ppe_rollforward_usd.csv"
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
    """Load the original input files that steps 1 to 3 use."""
    return {
        "entities": read_input("data_entities.csv", ("ownership_pct",)),
        "accounts": read_input("data_chart_of_accounts.csv"),
        "trial_balances": read_input("data_trial_balances.csv", ("amount_lc",)),
        "fx_rates": read_input("data_fx_rates.csv", ("usd_per_unit",)),
        "opening_equity": read_input("data_opening_translated_equity.csv", ("amount_usd",)),
        "equity_events": read_input("data_equity_events.csv", ("amount",)),
        "ic_balances": read_input("data_intercompany_balances.csv", ("amount",)),
        "ic_transactions": read_input("data_intercompany_transactions.csv", ("amount",)),
        "ppe": read_input("data_ppe_rollforward_lc.csv", ("amount_lc",)),
    }


def income_accounts(accounts: pd.DataFrame) -> tuple[str, ...]:
    """Return the income-statement account ids in chart order."""
    return tuple(accounts.loc[accounts["statement"] == "IS", "account_id"])


def account_names(accounts: pd.DataFrame) -> dict[str, str]:
    """Map each account_id to its account name."""
    return dict(zip(accounts["account_id"], accounts["account_name"]))


def entity_currencies(entities: pd.DataFrame) -> list[tuple[str, str]]:
    """Return (entity_id, functional currency) pairs in entity order."""
    return list(zip(entities["entity_id"], entities["functional_currency"]))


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


def local_per_unit(fx_rates: pd.DataFrame, denomination: str, local: str, rate_date: str) -> float:
    """Return local-currency units per unit of a denomination currency at a closing date."""
    return closing_rate(fx_rates, denomination, rate_date) / closing_rate(fx_rates, local, rate_date)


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
    """List accounts that the entity, consolidated or cash-flow layouts cannot place."""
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
    if balance_sheet - set(CASH_FLOW_ACCOUNTS):
        problems.append(f"balance-sheet accounts without a cash-flow treatment: {sorted(balance_sheet - set(CASH_FLOW_ACCOUNTS))}")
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


def cash_flow_problems(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> list[str]:
    """List situations the cash-flow derivation does not support."""
    entities, events, balances = inputs["entities"], inputs["equity_events"], inputs["ic_balances"]
    functional = functional_currencies(entities)
    problems = []
    holders = set(entities["parent_entity_id"].dropna()) | set(events["counterparty_entity_id"].dropna())
    foreign_holders = sorted(entity_id for entity_id in holders if functional.get(entity_id) != PRESENTATION_CURRENCY)
    if foreign_holders:
        problems.append(f"parents or equity-event counterparties not in {PRESENTATION_CURRENCY}: {foreign_holders}")
    external_capital = events.loc[(events["event_type"] == "CAPITAL_CONTRIBUTION") & events["counterparty_entity_id"].isna()]
    if not external_capital.empty:
        problems.append(f"capital contributions from outside the group are not supported: {list(external_capital['event_id'])}")
    key = ["creditor_entity_id", "debtor_entity_id", "instrument", "denomination_currency"]
    loans = balances.loc[balances["as_of"] == opening_date, [*key, "amount"]].merge(
        balances.loc[balances["as_of"] == closing_date, [*key, "amount"]],
        on=key, how="outer", suffixes=("_open", "_close"),
    )
    if not np.isclose(loans["amount_open"].fillna(np.inf), loans["amount_close"].fillna(-np.inf)).all():
        problems.append("intercompany loan principal changed during the year (principal cash flows are not supported)")
    return problems


def ppe_problems(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> list[str]:
    """List problems in the fixed-asset sub-ledger."""
    ppe = inputs["ppe"]
    functional = functional_currencies(inputs["entities"])
    year = ppe.loc[(ppe["period_start"] == next_day(opening_date)) & (ppe["period_end"] == closing_date)]
    counts = year.groupby(["entity_id", "component", "movement"]).size()
    problems = []
    missing = [
        f"{entity_id} {component} {movement}"
        for entity_id in functional
        for component, movement in PPE_REQUIRED_MOVEMENTS
        if counts.get((entity_id, component, movement), 0) != 1
    ]
    if missing:
        problems.append(f"fixed-asset sub-ledger needs exactly one row per movement: {missing}")
    disposals = year.loc[(year["movement"] == "DISPOSALS") & ~np.isclose(year["amount_lc"], 0.0)]
    if not disposals.empty:
        problems.append(f"PP&E disposals are not supported: {sorted(set(disposals['entity_id']))}")
    wrong_currency = year.loc[year["currency"] != year["entity_id"].map(functional)]
    if not wrong_currency.empty:
        problems.append(f"sub-ledger rows not in the functional currency: {sorted(set(wrong_currency['entity_id']))}")
    return problems


def validate_inputs(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> None:
    """Stop with a clear message if the inputs cannot be processed reliably."""
    problems = (
        trial_balance_problems(inputs, opening_date, closing_date)
        + layout_problems(inputs["accounts"])
        + equity_problems(inputs, opening_date)
        + group_problems(inputs)
        + cash_flow_problems(inputs, opening_date, closing_date)
        + ppe_problems(inputs, opening_date, closing_date)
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
    tb, fx_rates = inputs["trial_balances"], inputs["fx_rates"]
    parts = [
        translate_entity_period(
            tb.loc[(tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)],
            inputs["accounts"],
            closing_rate(fx_rates, currency, period_end),
            average_rate(fx_rates, currency, opening_date, closing_date) if period_end == closing_date else None,
            historical_equity(entity_id, period_end, opening_date, inputs["opening_equity"], events_usd),
        )
        for entity_id, currency in entity_currencies(inputs["entities"])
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
    return sum(
        analytical_cta_movement(inputs, events_usd, entity_id, currency, opening_date, closing_date)
        for entity_id, currency in entity_currencies(inputs["entities"])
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
# Step 3 - PP&E roll-forward
# ==========================================================================
def ppe_amount(
    ppe: pd.DataFrame, entity_id: str, component: str, movement: str, opening_date: str, closing_date: str
) -> float:
    """Return one signed local-currency movement of the fixed-asset sub-ledger for the year."""
    mask = (
        (ppe["entity_id"] == entity_id)
        & (ppe["component"] == component)
        & (ppe["movement"] == movement)
        & (ppe["period_start"] == next_day(opening_date))
        & (ppe["period_end"] == closing_date)
    )
    return float(ppe.loc[mask, "amount_lc"].sum())


def ppe_component_values(
    opening_lc: float, additions_lc: float, depreciation_lc: float,
    rate_open: float, rate_close: float, rate_average: float,
) -> tuple[float, ...]:
    """Translate one sub-ledger component: opening, additions, depreciation, FX difference, closing.

    Opening at the opening closing rate, movements at the average rate; the
    translation difference is rebuilt from the rate changes, and the closing
    balance is the sum of the lines.
    """
    opening = opening_lc * rate_open
    additions = additions_lc * rate_average
    depreciation = depreciation_lc * rate_average
    translation = opening_lc * (rate_close - rate_open) + (additions_lc + depreciation_lc) * (rate_close - rate_average)
    return opening, additions, depreciation, translation, opening + additions + depreciation + translation


def entity_ppe_rollforward(
    inputs: dict[str, pd.DataFrame], entity_id: str, currency: str, opening_date: str, closing_date: str
) -> list[dict]:
    """Return one entity's PP&E roll-forward in USD (gross cost, accumulated depreciation, net book value)."""
    ppe, fx_rates = inputs["ppe"], inputs["fx_rates"]
    rates = (
        closing_rate(fx_rates, currency, opening_date),
        closing_rate(fx_rates, currency, closing_date),
        average_rate(fx_rates, currency, opening_date, closing_date),
    )
    gross = ppe_component_values(
        ppe_amount(ppe, entity_id, PPE_GROSS, "OPENING", opening_date, closing_date),
        ppe_amount(ppe, entity_id, PPE_GROSS, "ADDITIONS", opening_date, closing_date),
        0.0,
        *rates,
    )
    accumulated = ppe_component_values(
        ppe_amount(ppe, entity_id, PPE_ACCUMULATED, "OPENING", opening_date, closing_date),
        0.0,
        ppe_amount(ppe, entity_id, PPE_ACCUMULATED, "DEPRECIATION", opening_date, closing_date),
        *rates,
    )
    net = tuple(g + a for g, a in zip(gross, accumulated))
    return [
        {"entity_id": entity_id, "component": component, "line_item": line_item, "amount_usd": amount}
        for component, values in zip(PPE_COMPONENTS, (gross, accumulated, net))
        for line_item, amount in zip(PPE_LINES, values)
    ]


def build_ppe_rollforward(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> pd.DataFrame:
    """Build the PP&E roll-forward of every entity and of the group (sum of the entities)."""
    entity_rows = pd.DataFrame(
        [
            row
            for entity_id, currency in entity_currencies(inputs["entities"])
            for row in entity_ppe_rollforward(inputs, entity_id, currency, opening_date, closing_date)
        ],
        columns=["entity_id", "component", "line_item", "amount_usd"],
    )
    group_rows = pd.DataFrame(
        [
            {
                "entity_id": GROUP,
                "component": component,
                "line_item": line_item,
                "amount_usd": amount_where(entity_rows, component=component, line_item=line_item),
            }
            for component in PPE_COMPONENTS
            for line_item in PPE_LINES
        ],
        columns=entity_rows.columns,
    )
    return pd.concat([entity_rows, group_rows], ignore_index=True)


# ==========================================================================
# Step 3 - cash flows
# ==========================================================================
def balance_change(tb: pd.DataFrame, entity_id: str, account_id: str, opening_date: str, closing_date: str) -> float:
    """Return the signed local-currency change of one account over the year."""
    return tb_amount(tb, entity_id, closing_date, (account_id,)) - tb_amount(tb, entity_id, opening_date, (account_id,))


def loan_remeasurement(
    inputs: dict[str, pd.DataFrame], entity_id: str, currency: str, opening_date: str, closing_date: str
) -> dict[str, float]:
    """Return the signed LC change of the entity's intercompany loan accounts caused by exchange rates.

    With unchanged principal, a loan moves in local currency only through
    remeasurement: principal x (LC per unit at closing - LC per unit at opening).
    The lender's receivable (debit) and the borrower's payable (credit) both
    grow in local currency when the local currency weakens.
    """
    balances, fx_rates = inputs["ic_balances"], inputs["fx_rates"]
    loans = balances.loc[(balances["as_of"] == opening_date) & (balances["instrument"] == "LOAN")]

    def remeasured(rows: pd.DataFrame) -> float:
        """Sum principal x change in LC-per-unit over the given loans."""
        return sum(
            amount * (local_per_unit(fx_rates, denomination, currency, closing_date)
                      - local_per_unit(fx_rates, denomination, currency, opening_date))
            for amount, denomination in zip(rows["amount"], rows["denomination_currency"])
        )

    return {
        IC_LOAN_RECEIVABLE: remeasured(loans.loc[loans["creditor_entity_id"] == entity_id]),
        IC_LOAN_PAYABLE: -remeasured(loans.loc[loans["debtor_entity_id"] == entity_id]),
    }


def cash_flow_row(
    entity_id: str, section: str, line_item: str, intercompany: bool, amount_lc: float, rate: float
) -> dict:
    """Return one entity cash flow in local currency and in USD at the rate of the flow."""
    return {
        "entity_id": entity_id,
        "section": section,
        "line_item": line_item,
        "intercompany": intercompany,
        "amount_lc": amount_lc,
        "rate": rate,
        "amount_usd": amount_lc * rate,
    }


def equity_event_cash_flows(events_usd: pd.DataFrame, entity_id: str, opening_date: str, closing_date: str) -> list[dict]:
    """Return the cash flows of the capital an entity received and the dividends it paid, at spot rates."""
    contributions = entity_events(events_usd, entity_id, "CAPITAL_CONTRIBUTION", opening_date, closing_date)
    dividends = entity_events(events_usd, entity_id, "DIVIDEND", opening_date, closing_date)
    received = [
        cash_flow_row(entity_id, "Financing", IC_CONTRIBUTIONS_LINE, True, amount, spot)
        for amount, spot in zip(contributions["amount"], contributions["spot_rate"])
    ]
    paid = [
        cash_flow_row(
            entity_id,
            "Financing",
            IC_DIVIDENDS_PAID_LINE if pd.notna(counterparty) else DIVIDENDS_PAID_LINE,
            bool(pd.notna(counterparty)),
            -amount,
            spot,
        )
        for amount, spot, counterparty in zip(dividends["amount"], dividends["spot_rate"], dividends["counterparty_entity_id"])
    ]
    return received + paid


def entity_cash_flow_rows(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, entity_id: str, currency: str,
    opening_date: str, closing_date: str,
) -> list[dict]:
    """Return one entity's cash flows of the year (indirect method) in LC and USD.

    Every flow is translated at the average rate except dividends and capital
    contributions, which use the spot rate of their date. Lines marked
    intercompany are eliminated in the consolidated statement.
    """
    tb, ppe, accounts = inputs["trial_balances"], inputs["ppe"], inputs["accounts"]
    average = average_rate(inputs["fx_rates"], currency, opening_date, closing_date)
    remeasured = loan_remeasurement(inputs, entity_id, currency, opening_date, closing_date)
    debt_flow = -balance_change(tb, entity_id, LONG_TERM_DEBT, opening_date, closing_date)
    at_average = [
        ("Operating", NET_INCOME_LINE, False, -tb_amount(tb, entity_id, closing_date, income_accounts(accounts))),
        ("Operating", DEPRECIATION_LINE, False,
         -ppe_amount(ppe, entity_id, PPE_ACCUMULATED, "DEPRECIATION", opening_date, closing_date)),
        ("Operating", UNREALIZED_FX_LINE, False, -(remeasured[IC_LOAN_RECEIVABLE] + remeasured[IC_LOAN_PAYABLE])),
        *(
            ("Operating", name, False, -balance_change(tb, entity_id, account_id, opening_date, closing_date))
            for name, account_id in WORKING_CAPITAL_LINES
        ),
        ("Investing", CAPEX_LINE, False, -ppe_amount(ppe, entity_id, PPE_GROSS, "ADDITIONS", opening_date, closing_date)),
        ("Investing", IC_INVESTMENT_LINE, True,
         -balance_change(tb, entity_id, INVESTMENT_IN_SUBSIDIARIES, opening_date, closing_date)),
        ("Investing", IC_LOANS_GRANTED_LINE, True,
         -(balance_change(tb, entity_id, IC_LOAN_RECEIVABLE, opening_date, closing_date) - remeasured[IC_LOAN_RECEIVABLE])),
        ("Financing", IC_BORROWINGS_LINE, True,
         -(balance_change(tb, entity_id, IC_LOAN_PAYABLE, opening_date, closing_date) - remeasured[IC_LOAN_PAYABLE])),
        ("Financing", DEBT_PROCEEDS_LINE if debt_flow > 0 else DEBT_REPAYMENTS_LINE, False, debt_flow),
    ]
    rows = [
        cash_flow_row(entity_id, section, line_item, intercompany, amount, average)
        for section, line_item, intercompany, amount in at_average
    ]
    return rows + equity_event_cash_flows(events_usd, entity_id, opening_date, closing_date)


def build_entity_cash_flows(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, opening_date: str, closing_date: str
) -> pd.DataFrame:
    """Build the cash flows of every entity, in local currency and in USD."""
    return pd.DataFrame(
        [
            row
            for entity_id, currency in entity_currencies(inputs["entities"])
            for row in entity_cash_flow_rows(inputs, events_usd, entity_id, currency, opening_date, closing_date)
        ],
        columns=["entity_id", "section", "line_item", "intercompany", "amount_lc", "rate", "amount_usd"],
    )


def entity_cash_fx_effect(
    inputs: dict[str, pd.DataFrame], entity_cf: pd.DataFrame, entity_id: str, currency: str,
    opening_date: str, closing_date: str,
) -> float:
    """Return the effect of exchange-rate changes on one entity's cash, in USD.

    Effect = opening cash x (closing rate - opening rate)
           + each cash flow x (closing rate - rate used to translate it).
    """
    fx_rates = inputs["fx_rates"]
    rate_open = closing_rate(fx_rates, currency, opening_date)
    rate_close = closing_rate(fx_rates, currency, closing_date)
    flows = entity_cf.loc[entity_cf["entity_id"] == entity_id]
    opening_cash = tb_amount(inputs["trial_balances"], entity_id, opening_date, (CASH,))
    return opening_cash * (rate_close - rate_open) + float((flows["amount_lc"] * (rate_close - flows["rate"])).sum())


def group_cash_fx_effect(
    inputs: dict[str, pd.DataFrame], entity_cf: pd.DataFrame, opening_date: str, closing_date: str
) -> float:
    """Return the effect of exchange-rate changes on the group's cash (sum over the entities)."""
    return sum(
        entity_cash_fx_effect(inputs, entity_cf, entity_id, currency, opening_date, closing_date)
        for entity_id, currency in entity_currencies(inputs["entities"])
    )


def external_line_totals(entity_cf: pd.DataFrame, names: tuple[str, ...]) -> list[tuple[str, float]]:
    """Sum the non-intercompany entity cash flows of each listed line, in USD."""
    totals = entity_cf.loc[~entity_cf["intercompany"]].groupby("line_item")["amount_usd"].sum()
    return [(name, float(totals.get(name, 0.0))) for name in names]


def cash_flow_section(section: str, lines: list[tuple[str, float]], total_label: str) -> list[dict]:
    """Return the records of one cash-flow section followed by its total."""
    records = [{"section": section, "line_item": name, "amount_usd": amount} for name, amount in lines]
    return [*records, {"section": section, "line_item": total_label, "amount_usd": sum(amount for _, amount in lines)}]


def build_group_cash_flow(
    entity_cf: pd.DataFrame, group_is: pd.DataFrame, group_bs: pd.DataFrame, fx_effect: float, opening_date: str
) -> pd.DataFrame:
    """Build the consolidated statement of cash flows (indirect method from consolidated net income)."""
    operating = cash_flow_section(
        "Operating",
        [(NET_INCOME_LINE, amount_where(group_is, line_item=NET_INCOME_LINE)),
         *external_line_totals(entity_cf, OPERATING_ADJUSTMENT_LINES)],
        OPERATING_TOTAL,
    )
    investing = cash_flow_section("Investing", external_line_totals(entity_cf, INVESTING_LINES), INVESTING_TOTAL)
    financing = cash_flow_section("Financing", external_line_totals(entity_cf, FINANCING_LINES), FINANCING_TOTAL)
    net_change = operating[-1]["amount_usd"] + investing[-1]["amount_usd"] + financing[-1]["amount_usd"] + fx_effect
    opening_cash = amount_where(group_bs, period_end=opening_date, line_item=CASH_LINE)
    reconciliation = [
        {"section": "Reconciliation", "line_item": line_item, "amount_usd": amount}
        for line_item, amount in (
            (FX_EFFECT_LINE, fx_effect),
            (NET_CHANGE_LINE, net_change),
            (CASH_BEGIN_LINE, opening_cash),
            (CASH_END_LINE, opening_cash + net_change),
        )
    ]
    return pd.DataFrame(operating + investing + financing + reconciliation, columns=["section", "line_item", "amount_usd"])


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
    return [
        check_row(
            f"CTA (USD) {closing_date} = analytical roll-forward",
            entity_id,
            -opening_component(inputs["opening_equity"], entity_id, "CTA", opening_date)
            + analytical_cta_movement(inputs, events_usd, entity_id, currency, opening_date, closing_date),
            amount_where(entity_bs, entity_id=entity_id, period_end=closing_date, line_item=CTA_LINE),
        )
        for entity_id, currency in entity_currencies(inputs["entities"])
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


def cash_flow_checks(group_cf: pd.DataFrame, group_bs: pd.DataFrame, closing_date: str) -> list[dict]:
    """The cash-flow statement adds up and its closing cash equals the consolidated balance sheet."""
    begin = amount_where(group_cf, line_item=CASH_BEGIN_LINE)
    net_change = amount_where(group_cf, line_item=NET_CHANGE_LINE)
    end = amount_where(group_cf, line_item=CASH_END_LINE)
    activities = sum(
        amount_where(group_cf, line_item=line_item)
        for line_item in (OPERATING_TOTAL, INVESTING_TOTAL, FINANCING_TOTAL, FX_EFFECT_LINE)
    )
    return [
        check_row("Cash flow: beginning cash + net change = ending cash", GROUP, end, begin + net_change),
        check_row(
            "Cash flow: ending cash = consolidated BS cash",
            GROUP,
            amount_where(group_bs, period_end=closing_date, line_item=CASH_LINE),
            end,
        ),
        check_row("Cash flow: operating + investing + financing + FX = net change", GROUP, net_change, activities),
    ]


def entity_cash_checks(
    entity_cf: pd.DataFrame, tb: pd.DataFrame, entity_ids: tuple[str, ...], opening_date: str, closing_date: str
) -> list[dict]:
    """Each entity's local-currency cash flows explain its change in cash."""
    return [
        check_row(
            "Cash flows (LC) = change in cash (LC)",
            entity_id,
            balance_change(tb, entity_id, CASH, opening_date, closing_date),
            float(entity_cf.loc[entity_cf["entity_id"] == entity_id, "amount_lc"].sum()),
        )
        for entity_id in entity_ids
    ]


def remeasurement_checks(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> list[dict]:
    """The FX transaction result (LC) is the remeasurement of intercompany loans, so it is non-cash."""
    tb = inputs["trial_balances"]
    return [
        check_row(
            "FX transaction loss (LC) = IC loan remeasurement",
            entity_id,
            -sum(loan_remeasurement(inputs, entity_id, currency, opening_date, closing_date).values()),
            tb_amount(tb, entity_id, closing_date, (FX_TRANSACTION_RESULT,)),
        )
        for entity_id, currency in entity_currencies(inputs["entities"])
    ]


def intercompany_cash_flow_checks(entity_cf: pd.DataFrame, group_is: pd.DataFrame) -> list[dict]:
    """Intercompany cash flows cancel: intercompany lines + intercompany income removed from net income = 0."""
    intercompany = float(entity_cf.loc[entity_cf["intercompany"], "amount_usd"].sum())
    income_removed = amount_where(entity_cf, line_item=NET_INCOME_LINE) - amount_where(group_is, line_item=NET_INCOME_LINE)
    return [check_row("Intercompany cash flows net to zero", GROUP, 0.0, intercompany + income_removed)]


def dividend_tie_checks(group_cf: pd.DataFrame, rollforward: pd.DataFrame) -> list[dict]:
    """Dividends paid in the cash-flow statement equal dividends declared in the equity roll-forward."""
    return [
        check_row(
            "Dividends paid = dividends declared (roll-forward)",
            GROUP,
            amount_where(rollforward, component=RETAINED_EARNINGS_LINE, line_item="Dividends declared"),
            amount_where(group_cf, line_item=DIVIDENDS_PAID_LINE),
        )
    ]


def ppe_balance_checks(
    ppe_rf: pd.DataFrame, entity_bs: pd.DataFrame, group_bs: pd.DataFrame,
    entity_ids: tuple[str, ...], opening_date: str, closing_date: str,
) -> list[dict]:
    """Opening and closing net book values equal PP&E - net on the entity and consolidated balance sheets."""
    balance_sheets = [(entity_id, entity_bs.loc[entity_bs["entity_id"] == entity_id]) for entity_id in entity_ids]
    balance_sheets.append((GROUP, group_bs))
    return [
        check_row(
            f"PP&E {line_item.split()[0].lower()} NBV = BS PP&E - net {period_end}",
            entity_id,
            amount_where(balance_sheet, period_end=period_end, line_item=PPE_LINE),
            amount_where(ppe_rf, entity_id=entity_id, component=NET_BOOK_VALUE, line_item=line_item),
        )
        for period_end, line_item in ((opening_date, "Opening balance"), (closing_date, "Closing balance"))
        for entity_id, balance_sheet in balance_sheets
    ]


def build_checks(
    inputs: dict[str, pd.DataFrame], events_usd: pd.DataFrame, results: dict[str, pd.DataFrame],
    opening_date: str, closing_date: str,
) -> pd.DataFrame:
    """Run every validation check of steps 1 to 3 and return them as one table."""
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
    step3 = (
        cash_flow_checks(results["group_cf"], results["group_bs"], closing_date)
        + entity_cash_checks(results["entity_cf"], tb, entity_ids, opening_date, closing_date)
        + remeasurement_checks(inputs, opening_date, closing_date)
        + intercompany_cash_flow_checks(results["entity_cf"], results["group_is"])
        + dividend_tie_checks(results["group_cf"], results["rollforward"])
        + ppe_balance_checks(results["ppe_rf"], entity_bs, results["group_bs"], entity_ids, opening_date, closing_date)
    )
    return pd.DataFrame(step1 + step2 + step3, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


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


def by_component_view(rows: pd.DataFrame, line_order: tuple[str, ...], components: tuple[str, ...]) -> pd.DataFrame:
    """Return roll-forward rows with one column per component, in line-item order."""
    view = rows.pivot(index="line_item", columns="component", values="amount_usd")
    view = view.reindex(index=list(line_order), columns=list(components))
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
        by_component_view(outputs[EQUITY_ROLLFORWARD_FILE], ROLLFORWARD_LINES, (*EQUITY_COMPONENTS, TOTAL_EQUITY_LINE)),
    )


def print_step3_statements(
    inputs: dict[str, pd.DataFrame], outputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str
) -> None:
    """Print the consolidated cash-flow statement and the PP&E roll-forwards."""
    print_table(
        f"Consolidated statement of cash flows {next_day(opening_date)} to {closing_date} (USD)",
        outputs[CASH_FLOW_FILE],
    )
    ppe_rf = outputs[PPE_ROLLFORWARD_FILE]
    names = {**dict(zip(inputs["entities"]["entity_id"], inputs["entities"]["entity_name"])), GROUP: "consolidated"}
    for entity_id in pd.unique(ppe_rf["entity_id"]):
        print_table(
            f"PP&E roll-forward {next_day(opening_date)} to {closing_date} (USD) - {entity_id} {names[entity_id]}",
            by_component_view(ppe_rf.loc[ppe_rf["entity_id"] == entity_id], PPE_LINES, PPE_COMPONENTS),
        )


def print_report(
    inputs: dict[str, pd.DataFrame], outputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str
) -> None:
    """Print the results of steps 1 to 3, then the validation checks."""
    print_banner("MERIDIAN TABLE FOODS - FY2025 CLOSE - STEP 1: TRANSLATION INTO USD (ASC 830-30)")
    print_entity_statements(inputs, outputs, opening_date, closing_date)
    print_banner("MERIDIAN TABLE FOODS - FY2025 CLOSE - STEP 2: CONSOLIDATION IN USD (ASC 810)")
    print_group_statements(outputs, opening_date, closing_date)
    print_banner("MERIDIAN TABLE FOODS - FY2025 CLOSE - STEP 3: CASH FLOWS (ASC 230 / 830-230) AND PP&E")
    print_step3_statements(inputs, outputs, opening_date, closing_date)
    checks = outputs[CHECKS_FILE]
    print_table("Validation checks", checks)
    failed = int((checks["status"] == "FAIL").sum())
    print()
    print(f"{len(checks) - failed} of {len(checks)} checks passed; {failed} failed.")


def write_outputs(tables: dict[str, pd.DataFrame]) -> None:
    """Save each output table as CSV in output/turn3/."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for file_name, frame in tables.items():
        frame.to_csv(OUTPUT_DIR / file_name, index=False, float_format="%.2f", encoding="utf-8", lineterminator="\n")
        print(f"Saved {OUTPUT_DIR / file_name}")


# ==========================================================================
# Main
# ==========================================================================
def run_close(inputs: dict[str, pd.DataFrame], opening_date: str, closing_date: str) -> dict[str, pd.DataFrame]:
    """Translate, consolidate, build cash flows and PP&E roll-forwards, and run the checks."""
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
    entity_cf = build_entity_cash_flows(inputs, events_usd, opening_date, closing_date)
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
        "entity_cf": entity_cf,
        "group_cf": build_group_cash_flow(
            entity_cf, group_is, group_bs,
            group_cash_fx_effect(inputs, entity_cf, opening_date, closing_date),
            opening_date,
        ),
        "ppe_rf": build_ppe_rollforward(inputs, opening_date, closing_date),
    }
    return {**results, "checks": build_checks(inputs, events_usd, results, opening_date, closing_date)}


def output_tables(results: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Select, order and round the output tables of steps 1 to 3."""
    return {
        ENTITY_BALANCE_SHEET_FILE: tidy_amounts(results["entity_bs"], ("amount_usd",)),
        ENTITY_INCOME_STATEMENT_FILE: tidy_amounts(results["entity_is"], ("amount_usd",)),
        ELIMINATIONS_FILE: tidy_amounts(
            results["eliminations"][["period_end", "elimination", "line_item", "amount_usd"]], ("amount_usd",)
        ),
        GROUP_INCOME_STATEMENT_FILE: tidy_amounts(results["group_is"], ("amount_usd",)),
        GROUP_BALANCE_SHEET_FILE: tidy_amounts(results["group_bs"], ("amount_usd",)),
        EQUITY_ROLLFORWARD_FILE: tidy_amounts(results["rollforward"], ("amount_usd",)),
        CASH_FLOW_FILE: tidy_amounts(results["group_cf"], ("amount_usd",)),
        PPE_ROLLFORWARD_FILE: tidy_amounts(results["ppe_rf"], ("amount_usd",)),
        CHECKS_FILE: tidy_amounts(results["checks"], ("expected", "actual", "difference")),
    }


def main() -> None:
    """Run steps 1 to 3: load, validate, translate, consolidate, build cash flows and PP&E, check, print, save."""
    inputs = load_inputs()
    opening_date, closing_date = close_dates(inputs["trial_balances"])
    validate_inputs(inputs, opening_date, closing_date)
    outputs = output_tables(run_close(inputs, opening_date, closing_date))
    print_report(inputs, outputs, opening_date, closing_date)
    print()
    write_outputs(outputs)


if __name__ == "__main__":
    main()
