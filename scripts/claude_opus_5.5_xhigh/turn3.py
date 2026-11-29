"""Meridian Table Foods - FY2025 year-end close: translation, consolidation and three-statement model.

Step 1 - translate each entity into USD (ASC 830-30, current-rate method):
  * assets and liabilities at the closing rate of each balance-sheet date;
  * income-statement accounts at the 2025 average rate;
  * share capital at historical USD (prior-year report) plus 2025 contributions at spot;
  * dividends at the spot rate of the declaration date;
  * retained earnings = opening retained earnings + net income - dividends;
  * cumulative translation adjustment (CTA) = translated net assets - other equity.

Step 2 - consolidate the translated entities (ASC 810, all subsidiaries 100% owned):
  eliminate the intercompany loan, interest, sales of goods and dividends and the investment
  in subsidiaries; present the CTA as accumulated other comprehensive income (AOCI).

Step 3 - complete the three-statement model:
  * consolidated statement of cash flows, indirect method (ASC 230 / ASC 830-230): each entity's
    cash flows are translated at the rates of the flows (average rate; spot rate for dividends and
    capital contributions), intra-group flows are eliminated, and the effect of exchange rate
    changes on cash is computed separately from opening cash and the flows;
  * PPE roll-forward in USD for each entity and the group, with the translation difference shown
    as its own line.

Each entity is translated into a USD trial balance (debit positive) in which a CTA pseudo-account
makes the balances sum to zero; entity statements, consolidation worksheets and consolidated
statements are all derived from these trial balances.

Run from the project root, next to the data/ folder:  python turn3.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "turn3"

TOLERANCE = 0.01  # absolute PASS/FAIL tolerance, in the unit of the amounts compared

# Chart accounts with a specific role in translation, consolidation or cash flows.
CASH_ACCOUNT = "1000"
RECEIVABLES_ACCOUNT = "1100"
INVENTORIES_ACCOUNT = "1200"
GROSS_PPE_ACCOUNT = "1500"
ACCUMULATED_DEPRECIATION_ACCOUNT = "1510"
INVESTMENT_ACCOUNT = "1600"
IC_LOAN_RECEIVABLE_ACCOUNT = "1700"
PAYABLES_ACCOUNT = "2000"
INCOME_TAXES_PAYABLE_ACCOUNT = "2100"
DEBT_ACCOUNT = "2500"
IC_LOAN_PAYABLE_ACCOUNT = "2700"
SHARE_CAPITAL_ACCOUNT = "3000"
RETAINED_EARNINGS_ACCOUNT = "3100"
DIVIDENDS_ACCOUNT = "3150"
IC_REVENUE_ACCOUNT = "4100"
COGS_ACCOUNT = "5000"
DEPRECIATION_ACCOUNT = "6100"
IC_INTEREST_INCOME_ACCOUNT = "7000"
IC_INTEREST_EXPENSE_ACCOUNT = "7110"
IC_DIVIDEND_INCOME_ACCOUNT = "7300"
PPE_ACCOUNTS = (GROSS_PPE_ACCOUNT, ACCUMULATED_DEPRECIATION_ACCOUNT)
CTA_ACCOUNT = "CTA"  # pseudo-account carrying the translation adjustment in USD trial balances

# Statement line items.
CASH_LINE = "Cash and cash equivalents"
PPE_LINE = "Property plant and equipment - net"
TOTAL_ASSETS = "Total assets"
TOTAL_LIABILITIES = "Total liabilities"
SHARE_CAPITAL = "Share capital"
RETAINED_EARNINGS = "Retained earnings"
CTA_LINE = "Cumulative translation adjustment"
AOCI_LINE = "Accumulated other comprehensive income"
TOTAL_EQUITY = "Total equity"
TOTAL_LIABILITIES_AND_EQUITY = "Total liabilities and equity"
NET_INCOME = "Net income"
DEPRECIATION_EXPENSE_LINE = "Depreciation expense"
OPENING_BALANCE = "Opening balance"
CLOSING_BALANCE = "Closing balance"
ROLLFORWARD_LINES = (OPENING_BALANCE, NET_INCOME, "Dividends declared", "Other comprehensive income",
                     CLOSING_BALANCE)

# Entity balance sheet (step 1): (line item, chart accounts), in output order.
ASSET_LINES = (
    (CASH_LINE, (CASH_ACCOUNT,)),
    ("Trade receivables", (RECEIVABLES_ACCOUNT,)),
    ("Inventories", (INVENTORIES_ACCOUNT,)),
    (PPE_LINE, PPE_ACCOUNTS),
    ("Investment in subsidiaries", (INVESTMENT_ACCOUNT,)),
    ("Intercompany loan receivable", (IC_LOAN_RECEIVABLE_ACCOUNT,)),
)
LIABILITY_LINES = (
    ("Trade payables", (PAYABLES_ACCOUNT,)),
    ("Income taxes payable", (INCOME_TAXES_PAYABLE_ACCOUNT,)),
    ("Long-term debt", (DEBT_ACCOUNT,)),
    ("Intercompany loan payable", (IC_LOAN_PAYABLE_ACCOUNT,)),
)

# Consolidated statements (step 2): intercompany accounts deliberately have no line, so any
# residual after elimination breaks the balance-sheet and net-income checks.
CONSOLIDATED_ASSET_LINES = (
    (CASH_LINE, (CASH_ACCOUNT,)),
    ("Trade receivables", (RECEIVABLES_ACCOUNT,)),
    ("Inventories", (INVENTORIES_ACCOUNT,)),
    (PPE_LINE, PPE_ACCOUNTS),
)
CONSOLIDATED_LIABILITY_LINES = (
    ("Trade payables", (PAYABLES_ACCOUNT,)),
    ("Income taxes payable", (INCOME_TAXES_PAYABLE_ACCOUNT,)),
    ("Long-term debt", (DEBT_ACCOUNT,)),
)
CONSOLIDATED_INCOME_LINES = (
    ("Revenue", ("4000",)),
    ("Cost of goods sold", (COGS_ACCOUNT,)),
    ("Selling general and administrative expenses", ("6000",)),
    (DEPRECIATION_EXPENSE_LINE, (DEPRECIATION_ACCOUNT,)),
    ("Interest expense", ("7100",)),
    ("Foreign exchange transaction gain (loss)", ("7200",)),
    ("Income tax expense", ("8000",)),
)

# Cash flow statement (step 3).
OPERATING, INVESTING, FINANCING, RECONCILIATION = "Operating", "Investing", "Financing", "Reconciliation"
DEPRECIATION_LINE = "Depreciation"
UNREALIZED_FX_LINE = "Unrealized foreign exchange loss (gain) on intercompany loans"
RECEIVABLES_CHANGE_LINE = "(Increase) decrease in trade receivables"
INVENTORIES_CHANGE_LINE = "(Increase) decrease in inventories"
PAYABLES_CHANGE_LINE = "Increase (decrease) in trade payables"
TAXES_PAYABLE_CHANGE_LINE = "Increase (decrease) in income taxes payable"
CAPEX_LINE = "Capital expenditures"
CONTRIBUTIONS_TO_SUBSIDIARIES_LINE = "Capital contributions to subsidiaries"
DEBT_PROCEEDS_LINE = "Proceeds from long-term debt"
DEBT_REPAYMENTS_LINE = "Repayments of long-term debt"
SHARE_ISSUE_LINE = "Proceeds from issuance of share capital"
CONTRIBUTIONS_FROM_PARENT_LINE = "Capital contributions received from parent"
DIVIDENDS_PAID_LINE = "Dividends paid to shareholders"
DIVIDENDS_TO_PARENT_LINE = "Dividends paid to parent"
FX_EFFECT_LINE = "Effect of exchange rate changes on cash and cash equivalents"
NET_CHANGE_LINE = "Net change in cash and cash equivalents"
CASH_BEGIN_LINE = "Cash and cash equivalents at beginning of year"
CASH_END_LINE = "Cash and cash equivalents at end of year"

# Balance-sheet accounts whose change, at the average rate, is a cash flow or a non-cash adjustment.
# Long-term debt (proceeds vs repayments) and the equity accounts (equity events) are handled apart.
BALANCE_SHEET_CASH_FLOWS = (
    (ACCUMULATED_DEPRECIATION_ACCOUNT, OPERATING, DEPRECIATION_LINE),
    (IC_LOAN_RECEIVABLE_ACCOUNT, OPERATING, UNREALIZED_FX_LINE),
    (IC_LOAN_PAYABLE_ACCOUNT, OPERATING, UNREALIZED_FX_LINE),
    (RECEIVABLES_ACCOUNT, OPERATING, RECEIVABLES_CHANGE_LINE),
    (INVENTORIES_ACCOUNT, OPERATING, INVENTORIES_CHANGE_LINE),
    (PAYABLES_ACCOUNT, OPERATING, PAYABLES_CHANGE_LINE),
    (INCOME_TAXES_PAYABLE_ACCOUNT, OPERATING, TAXES_PAYABLE_CHANGE_LINE),
    (GROSS_PPE_ACCOUNT, INVESTING, CAPEX_LINE),
    (INVESTMENT_ACCOUNT, INVESTING, CONTRIBUTIONS_TO_SUBSIDIARIES_LINE),
)
# (section, line item, always shown in the consolidated statement, intra-group only), in output order.
CASH_FLOW_LINES = (
    (OPERATING, NET_INCOME, True, False),
    (OPERATING, DEPRECIATION_LINE, False, False),
    (OPERATING, UNREALIZED_FX_LINE, False, False),
    (OPERATING, RECEIVABLES_CHANGE_LINE, False, False),
    (OPERATING, INVENTORIES_CHANGE_LINE, False, False),
    (OPERATING, PAYABLES_CHANGE_LINE, False, False),
    (OPERATING, TAXES_PAYABLE_CHANGE_LINE, False, False),
    (INVESTING, CAPEX_LINE, True, False),
    (INVESTING, CONTRIBUTIONS_TO_SUBSIDIARIES_LINE, False, True),
    (FINANCING, DEBT_PROCEEDS_LINE, False, False),
    (FINANCING, DEBT_REPAYMENTS_LINE, False, False),
    (FINANCING, SHARE_ISSUE_LINE, False, False),
    (FINANCING, CONTRIBUTIONS_FROM_PARENT_LINE, False, True),
    (FINANCING, DIVIDENDS_PAID_LINE, True, False),
    (FINANCING, DIVIDENDS_TO_PARENT_LINE, False, True),
)
CASH_FLOW_SECTIONS = (
    (OPERATING, "Net cash from operating activities"),
    (INVESTING, "Net cash used in investing activities"),
    (FINANCING, "Net cash from financing activities"),
)

# PPE roll-forward (step 3).
GROSS_COST = "Gross cost"
ACCUMULATED_DEPRECIATION = "Accumulated depreciation"
NET_BOOK_VALUE = "Net book value"
PPE_COMPONENTS = ((GROSS_COST, "GROSS"), (ACCUMULATED_DEPRECIATION, "ACCUMULATED_DEPRECIATION"))
ADDITIONS_LINE = "Additions"
PPE_FX_LINE = "Foreign exchange translation difference"
PPE_ROLLFORWARD_LINES = (OPENING_BALANCE, ADDITIONS_LINE, DEPRECIATION_LINE, PPE_FX_LINE, CLOSING_BALANCE)

DIVIDEND = "DIVIDEND"
CAPITAL_CONTRIBUTION = "CAPITAL_CONTRIBUTION"
SALE_OF_GOODS = "SALE_OF_GOODS"
INTEREST = "INTEREST"
LOAN = "LOAN"
EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")
GROUP = "GROUP"

OUTPUT_FILES = (
    ("entity_balance_sheet_usd.csv", "entity_balance_sheet"),
    ("entity_income_statement_usd.csv", "entity_income_statement"),
    ("checks.csv", "checks"),
    ("eliminations.csv", "eliminations"),
    ("consolidated_income_statement.csv", "consolidated_income_statement"),
    ("consolidated_balance_sheet.csv", "consolidated_balance_sheet"),
    ("equity_rollforward.csv", "equity_rollforward"),
    ("consolidated_cash_flow.csv", "consolidated_cash_flow"),
    ("ppe_rollforward_usd.csv", "ppe_rollforward"),
)


# --------------------------------------------------------------------------- loading


def read_input(file_name: str, text_columns: tuple[str, ...]) -> pd.DataFrame:
    """Read one original input CSV from data/, keeping identifier and date columns as text."""
    return pd.read_csv(
        DATA_DIR / file_name,
        encoding="utf-8",
        sep=",",
        decimal=".",
        dtype={column: str for column in text_columns},
    )


def load_inputs() -> dict[str, pd.DataFrame]:
    """Load the input tables used by steps 1 to 3."""
    return {
        "entities": read_input("data_entities.csv", ("entity_id", "functional_currency", "parent_entity_id")),
        "coa": read_input(
            "data_chart_of_accounts.csv",
            ("account_id", "account_name", "account_type", "statement", "is_intercompany"),
        ),
        "tb": read_input("data_trial_balances.csv", ("entity_id", "period_end", "tb_stage", "account_id", "currency")),
        "fx": read_input("data_fx_rates.csv", ("currency", "rate_type", "rate_date", "period_start")),
        "opening_equity": read_input("data_opening_translated_equity.csv", ("entity_id", "as_of", "component")),
        "events": read_input(
            "data_equity_events.csv",
            ("event_id", "entity_id", "event_type", "event_date", "counterparty_entity_id", "currency"),
        ),
        "ppe": read_input("data_ppe_rollforward_lc.csv", ("entity_id", "period_end", "component", "movement")),
        "ic_balances": read_input(
            "data_intercompany_balances.csv",
            ("as_of", "creditor_entity_id", "debtor_entity_id", "instrument", "denomination_currency"),
        ),
        "ic_transactions": read_input(
            "data_intercompany_transactions.csv",
            ("transaction_id", "period_start", "period_end", "seller_entity_id", "buyer_entity_id",
             "transaction_type", "denomination_currency"),
        ),
    }


# --------------------------------------------------------------------------- periods and validation


def single_value(values: pd.Series, label: str) -> str:
    """Return the only distinct non-empty value of a column; raise if there is not exactly one."""
    distinct = sorted(set(values.dropna()))
    if len(distinct) != 1:
        raise ValueError(f"Expected exactly one {label}, found {distinct}")
    return str(distinct[0])


def period_dates(tb: pd.DataFrame) -> dict[str, str]:
    """Derive the opening date, closing date and first day of the period from the trial-balance stages."""
    opening = single_value(tb.loc[tb["tb_stage"] == "POST_CLOSING", "period_end"], "post-closing TB date")
    closing = single_value(tb.loc[tb["tb_stage"] == "PRE_CLOSING", "period_end"], "pre-closing TB date")
    start = (pd.Timestamp(opening) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    return {"opening": opening, "closing": closing, "start": start}


def lines_accounts(lines) -> set[str]:
    """Return every chart account used by a set of (line item, accounts) definitions."""
    return {account for _, accounts in lines for account in accounts}


def raise_if_any(problems: list[str], step: str) -> None:
    """Raise one error listing every input problem found, if there is any."""
    if problems:
        raise ValueError(f"Input validation failed ({step}):\n  - " + "\n  - ".join(problems))


def currency_mismatches(frame: pd.DataFrame, entities: pd.DataFrame, label: str) -> list[str]:
    """List entities whose rows in a table are not in the entity's functional currency."""
    merged = frame.merge(entities[["entity_id", "functional_currency"]], on="entity_id", how="left")
    bad = merged.loc[merged["currency"] != merged["functional_currency"], ["entity_id", "currency"]]
    return [
        f"{label} of {entity} is in {currency}, not its functional currency"
        for entity, currency in bad.drop_duplicates().itertuples(index=False, name=None)
    ]


def validate_inputs(data: dict[str, pd.DataFrame], dates: dict[str, str]) -> None:
    """Stop with a clear message when the inputs break an assumption of the translation step."""
    entities, coa, tb, events = data["entities"], data["coa"], data["tb"], data["events"]
    presented = lines_accounts(ASSET_LINES + LIABILITY_LINES) | {
        SHARE_CAPITAL_ACCOUNT, RETAINED_EARNINGS_ACCOUNT, DIVIDENDS_ACCOUNT,
    }
    balance_sheet_accounts = set(coa.loc[coa["statement"] == "BS", "account_id"])
    problems = [
        *[f"TB account {a} is not in the chart of accounts"
          for a in sorted(set(tb["account_id"]) - set(coa["account_id"]))],
        *[f"balance-sheet account {a} has no line item" for a in sorted(balance_sheet_accounts - presented)],
        *[f"{e} has no trial balance at {d}"
          for e in entities["entity_id"] for d in (dates["opening"], dates["closing"])
          if not ((tb["entity_id"] == e) & (tb["period_end"] == d)).any()],
        *currency_mismatches(tb, entities, "trial balance"),
        *currency_mismatches(events, entities, "equity event"),
        *[f"unknown equity event type {t}"
          for t in sorted(set(events["event_type"]) - {DIVIDEND, CAPITAL_CONTRIBUTION})],
    ]
    raise_if_any(problems, "translation")


def validate_consolidation_inputs(data: dict[str, pd.DataFrame], dates: dict[str, str]) -> None:
    """Stop with a clear message when the inputs fall outside what this consolidation supports."""
    entities, coa = data["entities"], data["coa"]
    balances, transactions = data["ic_balances"], data["ic_transactions"]
    group = set(entities["entity_id"])
    subsidiaries = entities.loc[entities["parent_entity_id"].notna()]
    third_party = coa.loc[coa["is_intercompany"] == "N"]
    third_party_bs = set(third_party.loc[third_party["account_type"].isin(("ASSET", "LIABILITY")), "account_id"])
    third_party_is = set(third_party.loc[third_party["statement"] == "IS", "account_id"])
    parties = (
        set(balances["creditor_entity_id"]) | set(balances["debtor_entity_id"])
        | set(transactions["seller_entity_id"]) | set(transactions["buyer_entity_id"])
        | set(subsidiaries["parent_entity_id"])
    )
    consolidated_bs_accounts = lines_accounts(CONSOLIDATED_ASSET_LINES + CONSOLIDATED_LIABILITY_LINES)
    problems = [
        *[f"{entity} is {share:.0%} owned; non-controlling interests are not supported"
          for entity, share in subsidiaries[["entity_id", "ownership_pct"]].itertuples(index=False, name=None)
          if abs(share - 1.0) > 1e-9],
        *[f"{entity} is used as a parent or intercompany counterparty but is not a group entity"
          for entity in sorted(parties - group)],
        *[f"third-party account {a} has no consolidated balance-sheet line"
          for a in sorted(third_party_bs - consolidated_bs_accounts)],
        *[f"third-party account {a} has no consolidated income-statement line"
          for a in sorted(third_party_is - lines_accounts(CONSOLIDATED_INCOME_LINES))],
        *[f"unsupported intercompany instrument {i}" for i in sorted(set(balances["instrument"]) - {LOAN})],
        *[f"unsupported intercompany transaction type {t}"
          for t in sorted(set(transactions["transaction_type"]) - {SALE_OF_GOODS, INTEREST})],
        *[f"intercompany transaction {t} does not cover {dates['start']} to {dates['closing']}"
          for t, start, end in transactions[["transaction_id", "period_start", "period_end"]].itertuples(
              index=False, name=None)
          if start != dates["start"] or end != dates["closing"]],
    ]
    raise_if_any(problems, "consolidation")


def validate_cash_flow_inputs(data: dict[str, pd.DataFrame], dates: dict[str, str]) -> None:
    """Stop with a clear message when the inputs fall outside what the cash-flow step supports."""
    coa, ppe, balances = data["coa"], data["ppe"], data["ic_balances"]
    classified = {account for account, _, _ in BALANCE_SHEET_CASH_FLOWS} | {
        CASH_ACCOUNT, DEBT_ACCOUNT, SHARE_CAPITAL_ACCOUNT, RETAINED_EARNINGS_ACCOUNT, DIVIDENDS_ACCOUNT,
    }
    keys = ["creditor_entity_id", "debtor_entity_id", "instrument", "denomination_currency"]
    principal = {
        d: balances.loc[balances["as_of"] == d].groupby(keys)["amount"].sum()
        for d in (dates["opening"], dates["closing"])
    }
    moved = principal[dates["closing"]].subtract(principal[dates["opening"]], fill_value=0.0)
    disposals = ppe.loc[(ppe["movement"] == "DISPOSALS") & (ppe["amount_lc"].abs() > 1e-9), "entity_id"]
    problems = [
        *[f"balance-sheet account {a} has no cash-flow classification"
          for a in sorted(set(coa.loc[coa["statement"] == "BS", "account_id"]) - classified)],
        *[f"intercompany balance {'/'.join(key)} changed principal; principal cash flows are not supported"
          for key, change in moved.items() if abs(change) > 1e-9],
        *[f"{entity} has PPE disposals; disposals are not supported" for entity in sorted(set(disposals))],
    ]
    raise_if_any(problems, "cash flow")


# --------------------------------------------------------------------------- rates and balances


def lookup_rate(fx: pd.DataFrame, currency: str, rate_type: str, rate_date: str,
                period_start: str | None = None) -> float:
    """Return USD per unit of a currency for one rate type and date; raise if missing or ambiguous."""
    mask = (fx["currency"] == currency) & (fx["rate_type"] == rate_type) & (fx["rate_date"] == rate_date)
    if period_start is not None:
        mask = mask & (fx["period_start"] == period_start)
    matches = fx.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        detail = f" for the period from {period_start}" if period_start else ""
        raise ValueError(f"Expected one {rate_type} rate for {currency} on {rate_date}{detail}, found {len(matches)}")
    return float(matches.iloc[0])


def entity_rates(fx: pd.DataFrame, currency: str, dates: dict[str, str]) -> dict[str, float]:
    """Collect the opening closing rate, the closing rate and the period average rate for one currency."""
    return {
        "opening": lookup_rate(fx, currency, "CLOSING", dates["opening"]),
        "closing": lookup_rate(fx, currency, "CLOSING", dates["closing"]),
        "average": lookup_rate(fx, currency, "AVERAGE", dates["closing"], dates["start"]),
    }


def account_balances(tb: pd.DataFrame, coa: pd.DataFrame, entity_id: str, period_end: str) -> pd.Series:
    """Return an entity's local-currency balance for every chart account at one date (debit positive)."""
    rows = tb.loc[(tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)]
    return rows.groupby("account_id")["amount_lc"].sum().reindex(coa["account_id"], fill_value=0.0)


def tb_total(tb: pd.DataFrame, entity_id: str, period_end: str) -> float:
    """Sum every trial-balance row of an entity at one date, straight from the input."""
    mask = (tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)
    return float(tb.loc[mask, "amount_lc"].sum())


def accounts_where(coa: pd.DataFrame, column: str, values: tuple[str, ...]) -> list[str]:
    """Return the chart accounts whose given attribute takes one of the given values."""
    return list(coa.loc[coa[column].isin(values), "account_id"])


def line_amount(balances: pd.Series, accounts) -> float:
    """Sum the balances of the accounts that make up one line."""
    return float(balances.loc[list(accounts)].sum())


def net_assets_lc(balances: pd.Series, coa: pd.DataFrame) -> float:
    """Net assets in local currency: the sum of all asset and liability balances."""
    return line_amount(balances, accounts_where(coa, "account_type", ("ASSET", "LIABILITY")))


def net_income_lc(balances: pd.Series, coa: pd.DataFrame) -> float:
    """Net income in local currency from the open income-statement accounts (profit positive)."""
    return 0.0 - line_amount(balances, accounts_where(coa, "statement", ("IS",)))


def ppe_amount(ppe: pd.DataFrame, entity_id: str, period_end: str, movement: str,
               component: str | None = None) -> float:
    """Sum the fixed-asset sub-ledger for one entity and movement, optionally for one component."""
    mask = (ppe["entity_id"] == entity_id) & (ppe["period_end"] == period_end) & (ppe["movement"] == movement)
    if component is not None:
        mask = mask & (ppe["component"] == component)
    return float(ppe.loc[mask, "amount_lc"].sum())


# --------------------------------------------------------------------------- equity inputs


def prior_year_equity(opening_equity: pd.DataFrame, entity_id: str, as_of: str) -> dict[str, float]:
    """Return the entity's equity in USD as reported at the opening date, credit balances positive."""
    rows = opening_equity.loc[(opening_equity["entity_id"] == entity_id) & (opening_equity["as_of"] == as_of)]
    amounts = rows.groupby("component")["amount_usd"].sum()
    missing = [component for component in EQUITY_COMPONENTS if component not in amounts.index]
    if missing:
        raise ValueError(f"{entity_id}: no prior-year translated equity {missing} at {as_of}")
    return {component: 0.0 - float(amounts[component]) for component in EQUITY_COMPONENTS}


def translate_equity_events(events: pd.DataFrame, fx: pd.DataFrame, dates: dict[str, str]) -> pd.DataFrame:
    """Translate the period's dividends and capital contributions at the spot rate of each event date."""
    in_period = events.loc[(events["event_date"] >= dates["start"]) & (events["event_date"] <= dates["closing"])]
    spot_rates = [
        lookup_rate(fx, currency, "SPOT", event_date)
        for currency, event_date in zip(in_period["currency"], in_period["event_date"])
    ]
    return (
        in_period.assign(spot_rate=spot_rates, amount_usd=lambda frame: frame["amount"] * frame["spot_rate"])
        .reset_index(drop=True)
    )


def event_total(events: pd.DataFrame, event_type: str, column: str) -> float:
    """Sum one column ('amount' in local currency or 'amount_usd') of an entity's events of one type."""
    return float(events.loc[events["event_type"] == event_type, column].sum())


def dividends_total(events_usd: pd.DataFrame, group_ids: list[str], to_group: bool) -> float:
    """Sum the USD dividends declared to group entities (to_group=True) or to external shareholders."""
    dividends = events_usd.loc[events_usd["event_type"] == DIVIDEND]
    within = dividends["counterparty_entity_id"].isin(group_ids)
    return float(dividends.loc[within == to_group, "amount_usd"].sum())


# --------------------------------------------------------------------------- step 1: translation


def account_rate_vector(coa: pd.DataFrame, closing_rate: float, average_rate: float) -> np.ndarray:
    """Rate per chart account: closing for assets and liabilities, average for the income statement, 0 for equity."""
    is_balance = coa["account_type"].isin(("ASSET", "LIABILITY")).to_numpy()
    is_income = (coa["statement"] == "IS").to_numpy()
    return np.where(is_balance, closing_rate, np.where(is_income, average_rate, 0.0))


def usd_trial_balance(balances_lc: pd.Series, coa: pd.DataFrame, closing_rate: float, average_rate: float,
                      share_capital: float, retained_earnings: float, dividends: float) -> pd.Series:
    """Translate a local-currency trial balance into USD (debit positive) with the CTA as balancing amount.

    Equity is not translated from local currency: share capital and opening retained earnings come in
    historical USD and dividends at spot; the CTA pseudo-account makes the USD balances sum to zero.
    """
    equity = pd.Series({
        SHARE_CAPITAL_ACCOUNT: 0.0 - share_capital,
        RETAINED_EARNINGS_ACCOUNT: 0.0 - retained_earnings,
        DIVIDENDS_ACCOUNT: dividends,
    }).reindex(balances_lc.index, fill_value=0.0)
    translated = balances_lc * account_rate_vector(coa, closing_rate, average_rate) + equity
    return pd.concat([translated, pd.Series({CTA_ACCOUNT: 0.0 - float(translated.sum())})])


def chart_income_lines(coa: pd.DataFrame) -> tuple:
    """Entity income-statement lines: one per income-statement account, named as in the chart."""
    accounts = coa.loc[coa["statement"] == "IS"]
    return tuple((name, (account,)) for account, name in zip(accounts["account_id"], accounts["account_name"]))


def present_income_statement(usd_tb: pd.Series, lines) -> pd.DataFrame:
    """Present income-statement lines from a USD trial balance; revenues/gains +, expenses/losses -."""
    amounts = [0.0 - line_amount(usd_tb, accounts) for _, accounts in lines]
    return pd.DataFrame({
        "line_item": [name for name, _ in lines] + [NET_INCOME],
        "amount_usd": amounts + [float(sum(amounts))],
    })


def present_balance_sheet(usd_tb: pd.Series, asset_lines, liability_lines, income_accounts: list[str],
                          cta_label: str) -> pd.Series:
    """Present a USD trial balance as a balance sheet after closing; assets, liabilities and equity positive.

    Retained earnings absorb the open income-statement accounts and the dividends declared.
    """
    assets = {name: line_amount(usd_tb, accounts) for name, accounts in asset_lines}
    liabilities = {name: 0.0 - line_amount(usd_tb, accounts) for name, accounts in liability_lines}
    equity = {
        SHARE_CAPITAL: 0.0 - line_amount(usd_tb, (SHARE_CAPITAL_ACCOUNT,)),
        RETAINED_EARNINGS: 0.0 - line_amount(
            usd_tb, (RETAINED_EARNINGS_ACCOUNT, DIVIDENDS_ACCOUNT, *income_accounts)
        ),
        cta_label: 0.0 - line_amount(usd_tb, (CTA_ACCOUNT,)),
    }
    total_liabilities = sum(liabilities.values())
    total_equity = sum(equity.values())
    return pd.Series(
        {
            **assets,
            TOTAL_ASSETS: sum(assets.values()),
            **liabilities,
            TOTAL_LIABILITIES: total_liabilities,
            **equity,
            TOTAL_EQUITY: total_equity,
            TOTAL_LIABILITIES_AND_EQUITY: total_liabilities + total_equity,
        },
        dtype=float,
    )


def build_context(entity: pd.Series, data: dict[str, pd.DataFrame], dates: dict[str, str],
                  events_usd: pd.DataFrame) -> dict:
    """Gather one entity's local-currency balances, translation rates and translated equity events."""
    entity_id, currency = entity["entity_id"], entity["functional_currency"]
    return {
        "entity_id": entity_id,
        "currency": currency,
        "rates": entity_rates(data["fx"], currency, dates),
        "opening_lc": account_balances(data["tb"], data["coa"], entity_id, dates["opening"]),
        "closing_lc": account_balances(data["tb"], data["coa"], entity_id, dates["closing"]),
        "events": events_usd.loc[events_usd["entity_id"] == entity_id],
    }


def translate_entity(ctx: dict, data: dict[str, pd.DataFrame], dates: dict[str, str]) -> dict:
    """Translate one entity into USD trial balances at both dates and present its statements."""
    rates, coa = ctx["rates"], data["coa"]
    prior = prior_year_equity(data["opening_equity"], ctx["entity_id"], dates["opening"])
    contributions = event_total(ctx["events"], CAPITAL_CONTRIBUTION, "amount_usd")
    dividends = event_total(ctx["events"], DIVIDEND, "amount_usd")
    tb_open = usd_trial_balance(ctx["opening_lc"], coa, rates["opening"], rates["average"],
                                prior["SHARE_CAPITAL"], prior["RETAINED_EARNINGS"], 0.0)
    tb_close = usd_trial_balance(ctx["closing_lc"], coa, rates["closing"], rates["average"],
                                 prior["SHARE_CAPITAL"] + contributions, prior["RETAINED_EARNINGS"], dividends)
    income_accounts = accounts_where(coa, "statement", ("IS",))
    income = present_income_statement(tb_close, chart_income_lines(coa))
    return {
        "prior": prior,
        "contributions": contributions,
        "dividends": dividends,
        "tb_open": tb_open,
        "tb_close": tb_close,
        "income": income,
        "net_income": float(income["amount_usd"].iloc[-1]),
        "bs_open": present_balance_sheet(tb_open, ASSET_LINES, LIABILITY_LINES, income_accounts, CTA_LINE),
        "bs_close": present_balance_sheet(tb_close, ASSET_LINES, LIABILITY_LINES, income_accounts, CTA_LINE),
    }


# --------------------------------------------------------------------------- step 1: checks


def check_row(check: str, entity_id: str, expected: float, actual: float) -> dict:
    """Build one check record; the difference is actual minus expected."""
    difference = float(actual) - float(expected)
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": float(expected),
        "actual": float(actual),
        "difference": difference,
        "status": "PASS" if abs(difference) <= TOLERANCE else "FAIL",
    }


def analytical_cta_movement(ctx: dict, coa: pd.DataFrame) -> float:
    """Recompute the year's translation adjustment from its drivers, independently of the CTA plug.

    Opening net assets move from the opening to the closing rate, net income from the average to
    the closing rate, and each contribution (+) or dividend (-) from its spot to the closing rate.
    """
    rates, events = ctx["rates"], ctx["events"]
    on_net_assets = net_assets_lc(ctx["opening_lc"], coa) * (rates["closing"] - rates["opening"])
    on_net_income = net_income_lc(ctx["closing_lc"], coa) * (rates["closing"] - rates["average"])
    direction = np.where((events["event_type"] == CAPITAL_CONTRIBUTION).to_numpy(), 1.0, -1.0)
    on_events = float(np.sum(
        direction
        * events["amount"].to_numpy(dtype=float)
        * (rates["closing"] - events["spot_rate"].to_numpy(dtype=float))
    ))
    return on_net_assets + on_net_income + on_events


def entity_checks(ctx: dict, translated: dict, data: dict[str, pd.DataFrame], dates: dict[str, str]) -> list[dict]:
    """Build the translation checks for one entity, in a fixed order."""
    entity_id, coa, tb, ppe = ctx["entity_id"], data["coa"], data["tb"], data["ppe"]
    opening, closing = dates["opening"], dates["closing"]
    opening_lc, closing_lc = ctx["opening_lc"], ctx["closing_lc"]
    opening_bs, closing_bs = translated["bs_open"], translated["bs_close"]
    return [
        check_row(f"TB sums to zero (LC) at {opening}", entity_id, 0.0, tb_total(tb, entity_id, opening)),
        check_row(f"TB sums to zero (LC) at {closing}", entity_id, 0.0, tb_total(tb, entity_id, closing)),
        check_row(f"BS balances (USD) at {opening}: assets = liabilities + equity", entity_id,
                  opening_bs[TOTAL_ASSETS], opening_bs[TOTAL_LIABILITIES_AND_EQUITY]),
        check_row(f"BS balances (USD) at {closing}: assets = liabilities + equity", entity_id,
                  closing_bs[TOTAL_ASSETS], closing_bs[TOTAL_LIABILITIES_AND_EQUITY]),
        check_row(f"CTA at {opening} = prior-year reported CTA (USD)", entity_id,
                  translated["prior"]["CTA"], opening_bs[CTA_LINE]),
        check_row("CTA movement = analytical translation adjustment (USD)", entity_id,
                  analytical_cta_movement(ctx, coa), closing_bs[CTA_LINE] - opening_bs[CTA_LINE]),
        check_row(f"Opening RE carried forward (LC): account {RETAINED_EARNINGS_ACCOUNT} {closing} = {opening}",
                  entity_id, opening_lc[RETAINED_EARNINGS_ACCOUNT], closing_lc[RETAINED_EARNINGS_ACCOUNT]),
        check_row(f"Dividends (LC): account {DIVIDENDS_ACCOUNT} = equity events", entity_id,
                  event_total(ctx["events"], DIVIDEND, "amount"), closing_lc[DIVIDENDS_ACCOUNT]),
        check_row(f"Share capital increase (LC): account {SHARE_CAPITAL_ACCOUNT} = contributions", entity_id,
                  event_total(ctx["events"], CAPITAL_CONTRIBUTION, "amount"),
                  opening_lc[SHARE_CAPITAL_ACCOUNT] - closing_lc[SHARE_CAPITAL_ACCOUNT]),
        check_row(f"PPE net (LC) at {opening}: TB = fixed-asset sub-ledger", entity_id,
                  ppe_amount(ppe, entity_id, closing, "OPENING"), line_amount(opening_lc, PPE_ACCOUNTS)),
        check_row(f"PPE net (LC) at {closing}: TB = fixed-asset sub-ledger", entity_id,
                  ppe_amount(ppe, entity_id, closing, "CLOSING"), line_amount(closing_lc, PPE_ACCOUNTS)),
        check_row(f"Depreciation (LC): account {DEPRECIATION_ACCOUNT} = sub-ledger", entity_id,
                  0.0 - ppe_amount(ppe, entity_id, closing, "DEPRECIATION", "ACCUMULATED_DEPRECIATION"),
                  closing_lc[DEPRECIATION_ACCOUNT]),
    ]


def collect_checks(contexts: list[dict], translated: list[dict], data: dict[str, pd.DataFrame],
                   dates: dict[str, str]) -> pd.DataFrame:
    """Run every entity's translation checks and list them grouped by check, then by entity."""
    frames = [
        pd.DataFrame(entity_checks(ctx, tr, data, dates)).assign(
            check_order=lambda frame: np.arange(len(frame)), entity_order=position
        )
        for position, (ctx, tr) in enumerate(zip(contexts, translated))
    ]
    return (
        pd.concat(frames, ignore_index=True)
        .sort_values(["check_order", "entity_order"], kind="stable")
        .drop(columns=["check_order", "entity_order"])
        .reset_index(drop=True)
    )


# --------------------------------------------------------------------------- step 2: eliminations


def elimination_side(period_end: str, elimination: str, account_id: str, amount_usd: float) -> dict:
    """One side of an elimination entry; debits positive, credits negative."""
    return {"period_end": period_end, "elimination": elimination, "account_id": account_id,
            "amount_usd": float(amount_usd)}


def two_sided_entry(period_end: str, elimination: str, debit_account: str, credit_account: str,
                    amount_usd: float) -> tuple[dict, dict]:
    """Return the debit and credit sides of an elimination entry for one amount."""
    return (
        elimination_side(period_end, elimination, debit_account, amount_usd),
        elimination_side(period_end, elimination, credit_account, 0.0 - float(amount_usd)),
    )


def loan_eliminations(ic_balances: pd.DataFrame, fx: pd.DataFrame, period_end: str) -> list[dict]:
    """Eliminate each intercompany loan at one date: debtor's payable against creditor's receivable."""
    loans = ic_balances.loc[(ic_balances["instrument"] == LOAN) & (ic_balances["as_of"] == period_end)]
    columns = ["creditor_entity_id", "debtor_entity_id", "denomination_currency", "amount"]
    return [
        side
        for creditor, debtor, currency, amount in loans[columns].itertuples(index=False, name=None)
        for side in two_sided_entry(
            period_end, f"Intercompany loan: {creditor} to {debtor}",
            IC_LOAN_PAYABLE_ACCOUNT, IC_LOAN_RECEIVABLE_ACCOUNT,
            amount * lookup_rate(fx, currency, "CLOSING", period_end),
        )
    ]


def transaction_eliminations(ic_transactions: pd.DataFrame, fx: pd.DataFrame, dates: dict[str, str],
                             transaction_type: str, template: str, debit_account: str,
                             credit_account: str) -> list[dict]:
    """Eliminate the period's intercompany transactions of one type at the average rate of their currency."""
    selected = ic_transactions.loc[
        (ic_transactions["transaction_type"] == transaction_type)
        & (ic_transactions["period_end"] == dates["closing"])
    ]
    columns = ["transaction_id", "seller_entity_id", "buyer_entity_id", "denomination_currency", "amount"]
    return [
        side
        for txn, seller, buyer, currency, amount in selected[columns].itertuples(index=False, name=None)
        for side in two_sided_entry(
            dates["closing"], template.format(id=txn, seller=seller, buyer=buyer),
            debit_account, credit_account,
            amount * lookup_rate(fx, currency, "AVERAGE", dates["closing"], dates["start"]),
        )
    ]


def dividend_eliminations(events_usd: pd.DataFrame, group_ids: list[str], period_end: str) -> list[dict]:
    """Eliminate dividends paid to a group entity: receiver's dividend income against payer's dividends declared."""
    intra_group = events_usd.loc[
        (events_usd["event_type"] == DIVIDEND) & events_usd["counterparty_entity_id"].isin(group_ids)
    ]
    columns = ["event_id", "entity_id", "counterparty_entity_id", "amount_usd"]
    return [
        side
        for event_id, payer, receiver, amount_usd in intra_group[columns].itertuples(index=False, name=None)
        for side in two_sided_entry(
            period_end, f"Intercompany dividend {event_id}: {payer} to {receiver}",
            IC_DIVIDEND_INCOME_ACCOUNT, DIVIDENDS_ACCOUNT, amount_usd,
        )
    ]


def subsidiaries_of(entities: pd.DataFrame, parent_id: str) -> list[str]:
    """Return the direct subsidiaries of one entity, in input order."""
    return list(entities.loc[entities["parent_entity_id"] == parent_id, "entity_id"])


def investment_eliminations(entities: pd.DataFrame, by_entity: dict[str, dict], period_end: str,
                            tb_key: str) -> list[dict]:
    """Eliminate each parent's investment in subsidiaries against the subsidiaries' share capital in USD.

    The sides come from different books - the subsidiaries' share capital at historical USD (debit)
    and the parent's investment balance (credit) - so the entry nets to zero only if they agree.
    """
    parents = list(dict.fromkeys(entities["parent_entity_id"].dropna()))
    return [
        side
        for parent in parents
        for side in (
            elimination_side(
                period_end, f"Investment in subsidiaries: {parent}", SHARE_CAPITAL_ACCOUNT,
                0.0 - sum(float(by_entity[sub][tb_key][SHARE_CAPITAL_ACCOUNT])
                          for sub in subsidiaries_of(entities, parent)),
            ),
            elimination_side(
                period_end, f"Investment in subsidiaries: {parent}", INVESTMENT_ACCOUNT,
                0.0 - float(by_entity[parent][tb_key][INVESTMENT_ACCOUNT]),
            ),
        )
    ]


def account_names(coa: pd.DataFrame) -> pd.Series:
    """Map every account id, including the CTA pseudo-account, to its name."""
    return pd.concat([coa.set_index("account_id")["account_name"], pd.Series({CTA_ACCOUNT: CTA_LINE})])


def build_eliminations(data: dict[str, pd.DataFrame], dates: dict[str, str], events_usd: pd.DataFrame,
                       by_entity: dict[str, dict]) -> pd.DataFrame:
    """Build every elimination entry (debit positive, credit negative), one row per side, in a fixed order."""
    entities, fx = data["entities"], data["fx"]
    opening, closing = dates["opening"], dates["closing"]
    rows = [
        *loan_eliminations(data["ic_balances"], fx, opening),
        *investment_eliminations(entities, by_entity, opening, "tb_open"),
        *loan_eliminations(data["ic_balances"], fx, closing),
        *transaction_eliminations(data["ic_transactions"], fx, dates, INTEREST,
                                  "Intercompany interest {id}: {buyer} to {seller}",
                                  IC_INTEREST_INCOME_ACCOUNT, IC_INTEREST_EXPENSE_ACCOUNT),
        *transaction_eliminations(data["ic_transactions"], fx, dates, SALE_OF_GOODS,
                                  "Intercompany sale of goods {id}: {seller} to {buyer}",
                                  IC_REVENUE_ACCOUNT, COGS_ACCOUNT),
        *dividend_eliminations(events_usd, list(entities["entity_id"]), closing),
        *investment_eliminations(entities, by_entity, closing, "tb_close"),
    ]
    frame = pd.DataFrame(rows, columns=["period_end", "elimination", "account_id", "amount_usd"])
    return frame.assign(line_item=frame["account_id"].map(account_names(data["coa"])))


# --------------------------------------------------------------------------- step 2: consolidation


def consolidation_worksheet(trial_balances: list[pd.Series], eliminations: pd.DataFrame, period_end: str,
                            names: pd.Series) -> pd.DataFrame:
    """Aggregate the entities' USD trial balances and apply one date's eliminations, account by account."""
    aggregate = pd.concat(trial_balances, axis=1).sum(axis=1)
    entries = eliminations.loc[eliminations["period_end"] == period_end].groupby("account_id")["amount_usd"].sum()
    unknown = sorted(set(entries.index) - set(aggregate.index))
    if unknown:
        raise ValueError(f"Eliminations at {period_end} post to unknown accounts {unknown}")
    adjustments = entries.reindex(aggregate.index, fill_value=0.0)
    return pd.DataFrame({
        "account_id": list(aggregate.index),
        "account_name": list(names.reindex(aggregate.index)),
        "aggregate": aggregate.to_numpy(dtype=float),
        "eliminations": adjustments.to_numpy(dtype=float),
        "consolidated": (aggregate + adjustments).to_numpy(dtype=float),
    })


def equity_rollforward(opening_bs: pd.Series, net_income: float, external_dividends: float,
                       oci: float) -> pd.DataFrame:
    """Roll each consolidated equity component from the opening balance sheet through the year's movements.

    The movements come from sources independent of the closing balance sheet: consolidated net income,
    dividends to external shareholders at spot, and OCI recomputed from each entity's translation drivers.
    """
    movements = {
        SHARE_CAPITAL: (float(opening_bs[SHARE_CAPITAL]), 0.0, 0.0, 0.0),
        RETAINED_EARNINGS: (float(opening_bs[RETAINED_EARNINGS]), net_income, 0.0 - external_dividends, 0.0),
        AOCI_LINE: (float(opening_bs[AOCI_LINE]), 0.0, 0.0, oci),
    }
    with_total = {**movements, TOTAL_EQUITY: tuple(sum(column) for column in zip(*movements.values()))}
    return pd.DataFrame([
        {"component": component, "line_item": line, "amount_usd": amount}
        for component, values in with_total.items()
        for line, amount in zip(ROLLFORWARD_LINES, (*values, sum(values)))
    ])


def consolidate(data: dict[str, pd.DataFrame], dates: dict[str, str], events_usd: pd.DataFrame,
                contexts: list[dict], translated: list[dict]) -> dict:
    """Consolidate the translated entities: eliminations, worksheets, statements and equity roll-forward."""
    coa = data["coa"]
    by_entity = {ctx["entity_id"]: tr for ctx, tr in zip(contexts, translated)}
    group_ids = list(by_entity)
    eliminations = build_eliminations(data, dates, events_usd, by_entity)
    names = account_names(coa)
    worksheet_open = consolidation_worksheet([tr["tb_open"] for tr in translated], eliminations,
                                             dates["opening"], names)
    worksheet_close = consolidation_worksheet([tr["tb_close"] for tr in translated], eliminations,
                                              dates["closing"], names)
    tb_open = worksheet_open.set_index("account_id")["consolidated"]
    tb_close = worksheet_close.set_index("account_id")["consolidated"]
    income_accounts = accounts_where(coa, "statement", ("IS",))
    bs_open = present_balance_sheet(tb_open, CONSOLIDATED_ASSET_LINES, CONSOLIDATED_LIABILITY_LINES,
                                    income_accounts, AOCI_LINE)
    bs_close = present_balance_sheet(tb_close, CONSOLIDATED_ASSET_LINES, CONSOLIDATED_LIABILITY_LINES,
                                     income_accounts, AOCI_LINE)
    income = present_income_statement(tb_close, CONSOLIDATED_INCOME_LINES)
    net_income = float(income["amount_usd"].iloc[-1])
    oci = float(sum(analytical_cta_movement(ctx, coa) for ctx in contexts))
    return {
        "eliminations": eliminations,
        "worksheet_open": worksheet_open,
        "worksheet_close": worksheet_close,
        "tb_open": tb_open,
        "tb_close": tb_close,
        "bs_open": bs_open,
        "bs_close": bs_close,
        "income": income,
        "net_income": net_income,
        "entity_net_income": float(sum(tr["net_income"] for tr in translated)),
        "ic_dividends": dividends_total(events_usd, group_ids, to_group=True),
        "rollforward": equity_rollforward(bs_open, net_income,
                                          dividends_total(events_usd, group_ids, to_group=False), oci),
    }


def consolidation_checks(group: dict, coa: pd.DataFrame, dates: dict[str, str]) -> list[dict]:
    """Build the validation checks of the consolidation."""
    entry_totals = group["eliminations"].groupby(["period_end", "elimination"], sort=False)["amount_usd"].sum()
    ic_accounts = coa.loc[coa["is_intercompany"] == "Y", ["account_id", "account_name", "statement"]]
    tb_by_date = {dates["opening"]: group["tb_open"], dates["closing"]: group["tb_close"]}
    bs_by_date = {dates["opening"]: group["bs_open"], dates["closing"]: group["bs_close"]}
    rollforward = group["rollforward"]
    closing_rows = rollforward.loc[rollforward["line_item"] == CLOSING_BALANCE].set_index("component")["amount_usd"]
    income_accounts = accounts_where(coa, "statement", ("IS",))
    return [
        *[check_row(f"Elimination nets to zero at {period_end}: {name}", GROUP, 0.0, total)
          for (period_end, name), total in entry_totals.items()],
        *[check_row(f"Consolidated BS balances at {d}: assets = liabilities + equity", GROUP,
                    bs[TOTAL_ASSETS], bs[TOTAL_LIABILITIES_AND_EQUITY])
          for d, bs in bs_by_date.items()],
        *[check_row(f"Intercompany account {account} {name} fully eliminated at {d}", GROUP, 0.0, tb[account])
          for d, tb in tb_by_date.items()
          for account, name, statement in ic_accounts.itertuples(index=False, name=None)
          if statement == "BS" or d == dates["closing"]],
        check_row("Consolidated net income: presented lines = consolidated trial balance", GROUP,
                  0.0 - line_amount(group["tb_close"], income_accounts), group["net_income"]),
        check_row("Consolidated net income = entities' net income - intercompany dividends", GROUP,
                  group["entity_net_income"] - group["ic_dividends"], group["net_income"]),
        *[check_row(f"Equity roll-forward closing = consolidated BS: {component}", GROUP,
                    group["bs_close"][component], closing_rows[component])
          for component in (SHARE_CAPITAL, RETAINED_EARNINGS, AOCI_LINE, TOTAL_EQUITY)],
    ]


# --------------------------------------------------------------------------- step 3: cash flows


def event_cash_flow(event_type: str, counterparty, amount: float, spot_rate: float,
                    group_ids: list[str]) -> tuple[str, str, float, float]:
    """Classify one dividend (outflow) or capital contribution (inflow) as a financing cash flow."""
    intra_group = counterparty in group_ids
    if event_type == DIVIDEND:
        return FINANCING, DIVIDENDS_TO_PARENT_LINE if intra_group else DIVIDENDS_PAID_LINE, 0.0 - amount, spot_rate
    return FINANCING, CONTRIBUTIONS_FROM_PARENT_LINE if intra_group else SHARE_ISSUE_LINE, amount, spot_rate


def entity_cash_flows(ctx: dict, coa: pd.DataFrame, group_ids: list[str]) -> pd.DataFrame:
    """List one entity's cash flows: local-currency amount, translation rate and USD amount.

    Net income and the changes in balance-sheet accounts come from the trial balances and are translated
    at the average rate (the flows occur evenly); dividends and capital contributions come from the
    equity events at their spot rates.
    """
    change = ctx["closing_lc"] - ctx["opening_lc"]
    average = ctx["rates"]["average"]
    debt_flow = 0.0 - float(change[DEBT_ACCOUNT])
    events = ctx["events"][["event_type", "counterparty_entity_id", "amount", "spot_rate"]]
    rows = [
        (OPERATING, NET_INCOME, net_income_lc(ctx["closing_lc"], coa), average),
        *[(section, line, 0.0 - float(change[account]), average)
          for account, section, line in BALANCE_SHEET_CASH_FLOWS],
        (FINANCING, DEBT_PROCEEDS_LINE if debt_flow > 0 else DEBT_REPAYMENTS_LINE, debt_flow, average),
        *[event_cash_flow(event_type, counterparty, amount, spot_rate, group_ids)
          for event_type, counterparty, amount, spot_rate in events.itertuples(index=False, name=None)],
    ]
    frame = pd.DataFrame(rows, columns=["section", "line_item", "amount_lc", "rate"])
    return frame.assign(entity_id=ctx["entity_id"], amount_usd=frame["amount_lc"] * frame["rate"])


def cash_fx_effect(ctx: dict, flows: pd.DataFrame) -> float:
    """Effect of exchange rate changes on an entity's cash: opening cash and each flow retranslated to closing."""
    rates = ctx["rates"]
    on_opening_cash = float(ctx["opening_lc"][CASH_ACCOUNT]) * (rates["closing"] - rates["opening"])
    on_flows = float((flows["amount_lc"] * (rates["closing"] - flows["rate"])).sum())
    return on_opening_cash + on_flows


def flow_totals(flows: pd.DataFrame) -> dict[str, float]:
    """Sum USD cash flows by line item."""
    totals = flows.groupby("line_item", sort=False)["amount_usd"].sum()
    return {line: float(amount) for line, amount in totals.items()}


def section_rows(section: str, subtotal: str, flows: dict[str, float],
                 drop_empty_optional: bool) -> list[tuple[str, str, float]]:
    """Return one section's lines (optionally without empty optional lines) followed by its subtotal."""
    amounts = [
        (line, required, float(flows.get(line, 0.0)))
        for line_section, line, required, _ in CASH_FLOW_LINES if line_section == section
    ]
    shown = [
        (section, line, amount) for line, required, amount in amounts
        if required or not drop_empty_optional or clean_number(amount) != 0.0
    ]
    return shown + [(section, subtotal, float(sum(amount for _, _, amount in amounts)))]


def cash_flow_statement(flows: dict[str, float], fx_effect: float, opening_cash: float,
                        drop_empty_optional: bool) -> pd.DataFrame:
    """Lay out a statement of cash flows: sections with subtotals, then the reconciliation of cash."""
    sections = [section_rows(section, subtotal, flows, drop_empty_optional)
                for section, subtotal in CASH_FLOW_SECTIONS]
    net_change = float(sum(rows[-1][2] for rows in sections)) + fx_effect
    reconciliation = [
        (RECONCILIATION, FX_EFFECT_LINE, fx_effect),
        (RECONCILIATION, NET_CHANGE_LINE, net_change),
        (RECONCILIATION, CASH_BEGIN_LINE, opening_cash),
        (RECONCILIATION, CASH_END_LINE, opening_cash + net_change),
    ]
    return pd.DataFrame([row for rows in sections for row in rows] + reconciliation,
                        columns=["section", "line_item", "amount_usd"])


def consolidate_cash_flows(entity_flows: list[pd.DataFrame], fx_effects: list[float], opening_cash: list[float],
                           consolidated_net_income: float) -> dict:
    """Aggregate the entities' USD cash flows, eliminate intra-group flows and present the group statement.

    Consolidated net income replaces the entities' net income (the difference is the intercompany dividend
    income), and intra-group capital contributions and dividends are removed from both sides.
    """
    aggregate = flow_totals(pd.concat(entity_flows, ignore_index=True))
    eliminations = {
        NET_INCOME: consolidated_net_income - aggregate.get(NET_INCOME, 0.0),
        **{line: 0.0 - aggregate.get(line, 0.0) for _, line, _, intra_group in CASH_FLOW_LINES if intra_group},
    }
    consolidated = {line: aggregate.get(line, 0.0) + eliminations.get(line, 0.0) for _, line, _, _ in CASH_FLOW_LINES}
    fx_effect, beginning = float(sum(fx_effects)), float(sum(opening_cash))
    columns = {
        "aggregate": cash_flow_statement(aggregate, fx_effect, beginning, False),
        "eliminations": cash_flow_statement(eliminations, 0.0, 0.0, False),
        "consolidated": cash_flow_statement(consolidated, fx_effect, beginning, False),
    }
    worksheet = columns["aggregate"][["section", "line_item"]].assign(
        **{name: frame["amount_usd"].to_numpy(dtype=float) for name, frame in columns.items()}
    )
    return {"worksheet": worksheet, "statement": cash_flow_statement(consolidated, fx_effect, beginning, True)}


def build_cash_flows(contexts: list[dict], translated: list[dict], group: dict, coa: pd.DataFrame) -> dict:
    """Build every entity's USD cash flows and the consolidated statement of cash flows."""
    group_ids = [ctx["entity_id"] for ctx in contexts]
    entity_flows = [entity_cash_flows(ctx, coa, group_ids) for ctx in contexts]
    fx_effects = [cash_fx_effect(ctx, flows) for ctx, flows in zip(contexts, entity_flows)]
    opening_cash = [float(tr["bs_open"][CASH_LINE]) for tr in translated]
    entity_statements = pd.concat(
        [cash_flow_statement(flow_totals(flows), fx, cash, False).assign(entity_id=ctx["entity_id"])
         for ctx, flows, fx, cash in zip(contexts, entity_flows, fx_effects, opening_cash)],
        ignore_index=True,
    )
    return {
        "entity_flows": entity_flows,
        "entity_statements": entity_statements,
        **consolidate_cash_flows(entity_flows, fx_effects, opening_cash, group["net_income"]),
    }


# --------------------------------------------------------------------------- step 3: PPE roll-forward


def ppe_component_amounts(ppe: pd.DataFrame, entity_id: str, period_end: str, component: str,
                          rates: dict[str, float]) -> list[float]:
    """Return opening, additions, depreciation, translation difference and closing in USD for one component.

    The opening balance is translated at the opening rate and the year's movements at the average rate;
    the translation difference retranslates both to the closing rate, so the closing balance is rolled.
    """
    opening_lc, additions_lc, depreciation_lc = (
        ppe_amount(ppe, entity_id, period_end, movement, component)
        for movement in ("OPENING", "ADDITIONS", "DEPRECIATION")
    )
    opening = opening_lc * rates["opening"]
    additions = additions_lc * rates["average"]
    depreciation = depreciation_lc * rates["average"]
    translation = (opening_lc * (rates["closing"] - rates["opening"])
                   + (additions_lc + depreciation_lc) * (rates["closing"] - rates["average"]))
    return [opening, additions, depreciation, translation, opening + additions + depreciation + translation]


def entity_ppe_rollforward(ppe: pd.DataFrame, ctx: dict, period_end: str) -> pd.DataFrame:
    """Roll one entity's PPE in USD for gross cost, accumulated depreciation and net book value."""
    components = {
        label: ppe_component_amounts(ppe, ctx["entity_id"], period_end, code, ctx["rates"])
        for label, code in PPE_COMPONENTS
    }
    with_nbv = {**components, NET_BOOK_VALUE: [sum(values) for values in zip(*components.values())]}
    return pd.DataFrame([
        {"entity_id": ctx["entity_id"], "component": component, "line_item": line, "amount_usd": amount}
        for component, values in with_nbv.items()
        for line, amount in zip(PPE_ROLLFORWARD_LINES, values)
    ])


def ppe_rollforward(ppe: pd.DataFrame, contexts: list[dict], period_end: str) -> pd.DataFrame:
    """Build the USD PPE roll-forward of every entity and of the group (the sum of the entities)."""
    entities = pd.concat([entity_ppe_rollforward(ppe, ctx, period_end) for ctx in contexts], ignore_index=True)
    group = (
        entities.groupby(["component", "line_item"], sort=False)["amount_usd"].sum().reset_index()
        .assign(entity_id=GROUP)[["entity_id", "component", "line_item", "amount_usd"]]
    )
    return pd.concat([entities, group], ignore_index=True)


# --------------------------------------------------------------------------- step 3: checks


def statement_value(frame: pd.DataFrame, line_item: str) -> float:
    """Return the amount of one line of a presented statement (0 if the line is absent)."""
    return float(frame.loc[frame["line_item"] == line_item, "amount_usd"].sum())


def rollforward_value(frame: pd.DataFrame, entity_id: str, component: str, line_item: str) -> float:
    """Return one amount of the PPE roll-forward."""
    mask = (frame["entity_id"] == entity_id) & (frame["component"] == component) & (frame["line_item"] == line_item)
    return float(frame.loc[mask, "amount_usd"].sum())


def cash_flow_checks(cash_flows: dict, contexts: list[dict], group: dict, ppe_roll: pd.DataFrame,
                     dates: dict[str, str]) -> list[dict]:
    """Build the validation checks of the statement of cash flows."""
    statement, worksheet = cash_flows["statement"], cash_flows["worksheet"]
    begin, change, end = (statement_value(statement, line) for line in (CASH_BEGIN_LINE, NET_CHANGE_LINE, CASH_END_LINE))
    opening_cash, closing_cash = float(group["bs_open"][CASH_LINE]), float(group["bs_close"][CASH_LINE])
    subtotals = sum(statement_value(statement, subtotal) for _, subtotal in CASH_FLOW_SECTIONS)
    return [
        *[check_row("Cash flows (LC) explain the change in cash (LC)", ctx["entity_id"],
                    float(ctx["closing_lc"][CASH_ACCOUNT] - ctx["opening_lc"][CASH_ACCOUNT]),
                    float(flows["amount_lc"].sum()))
          for ctx, flows in zip(contexts, cash_flows["entity_flows"])],
        check_row("Cash-flow eliminations net to zero (USD)", GROUP, 0.0,
                  float(worksheet.loc[worksheet["line_item"] == NET_CHANGE_LINE, "eliminations"].sum())),
        *[check_row(f"CF {section} lines add up to '{subtotal}'", GROUP, statement_value(statement, subtotal),
                    float(statement.loc[(statement["section"] == section)
                                        & (statement["line_item"] != subtotal), "amount_usd"].sum()))
          for section, subtotal in CASH_FLOW_SECTIONS],
        check_row("CF: operating + investing + financing + FX effect = net change in cash", GROUP,
                  change, subtotals + statement_value(statement, FX_EFFECT_LINE)),
        check_row(f"CF: cash at beginning of year = consolidated BS cash at {dates['opening']}", GROUP,
                  opening_cash, begin),
        check_row("CF: cash at beginning of year + net change = cash at end of year", GROUP, end, begin + change),
        check_row(f"CF: cash at end of year = consolidated BS cash at {dates['closing']}", GROUP, closing_cash, end),
        check_row("CF: net change in cash = change in consolidated BS cash", GROUP,
                  closing_cash - opening_cash, change),
        check_row("CF: capital expenditures = PPE roll-forward additions (gross cost, GROUP)", GROUP,
                  0.0 - rollforward_value(ppe_roll, GROUP, GROSS_COST, ADDITIONS_LINE),
                  statement_value(statement, CAPEX_LINE)),
        check_row("CF: depreciation add-back = consolidated depreciation expense", GROUP,
                  0.0 - statement_value(group["income"], DEPRECIATION_EXPENSE_LINE),
                  statement_value(statement, DEPRECIATION_LINE)),
    ]


def ppe_checks(ppe_roll: pd.DataFrame, contexts: list[dict], translated: list[dict], group: dict,
               dates: dict[str, str]) -> list[dict]:
    """Tie the net book values of the PPE roll-forward to the entity and consolidated balance sheets."""
    return [
        *[check_row(f"PPE roll-forward closing NBV = BS PPE - net at {dates['closing']}", ctx["entity_id"],
                    tr["bs_close"][PPE_LINE],
                    rollforward_value(ppe_roll, ctx["entity_id"], NET_BOOK_VALUE, CLOSING_BALANCE))
          for ctx, tr in zip(contexts, translated)],
        check_row(f"PPE roll-forward opening NBV = consolidated BS PPE - net at {dates['opening']}", GROUP,
                  group["bs_open"][PPE_LINE], rollforward_value(ppe_roll, GROUP, NET_BOOK_VALUE, OPENING_BALANCE)),
        check_row(f"PPE roll-forward closing NBV = consolidated BS PPE - net at {dates['closing']}", GROUP,
                  group["bs_close"][PPE_LINE], rollforward_value(ppe_roll, GROUP, NET_BOOK_VALUE, CLOSING_BALANCE)),
    ]


# --------------------------------------------------------------------------- result tables


def statement_rows(statement: pd.Series, **labels: str) -> pd.DataFrame:
    """Turn a presented statement (line item -> amount) into long rows, led by constant label columns."""
    return pd.DataFrame({
        **labels,
        "line_item": list(statement.index),
        "amount_usd": statement.to_numpy(dtype=float),
    })


def rates_table(contexts: list[dict], dates: dict[str, str]) -> pd.DataFrame:
    """Tabulate the rates applied to each entity (USD per unit of functional currency)."""
    return pd.DataFrame([
        {
            "entity_id": ctx["entity_id"],
            "currency": ctx["currency"],
            f"closing {dates['opening']}": ctx["rates"]["opening"],
            f"closing {dates['closing']}": ctx["rates"]["closing"],
            f"average {dates['start']} to {dates['closing']}": ctx["rates"]["average"],
        }
        for ctx in contexts
    ])


def events_table(events_usd: pd.DataFrame) -> pd.DataFrame:
    """Select the translated equity events for display."""
    columns = ["event_id", "entity_id", "event_type", "event_date", "counterparty_entity_id", "currency",
               "amount", "spot_rate", "amount_usd"]
    return events_usd[columns].rename(columns={"amount": "amount_lc"})


def rollforward_column(translated: dict) -> dict[str, float]:
    """Return one entity's equity movements in USD, from the prior-year report to the closing balance sheet."""
    opening_bs, closing_bs, prior = translated["bs_open"], translated["bs_close"], translated["prior"]
    return {
        "Share capital - opening (historical)": prior["SHARE_CAPITAL"],
        "Capital contributions (spot rate)": translated["contributions"],
        "Share capital - closing": closing_bs[SHARE_CAPITAL],
        "Retained earnings - opening": prior["RETAINED_EARNINGS"],
        "Net income (average rate)": translated["net_income"],
        "Dividends declared (spot rate)": 0.0 - translated["dividends"],
        "Retained earnings - closing": closing_bs[RETAINED_EARNINGS],
        "CTA - opening (recomputed)": opening_bs[CTA_LINE],
        "CTA - translation adjustment for the year": closing_bs[CTA_LINE] - opening_bs[CTA_LINE],
        "CTA - closing": closing_bs[CTA_LINE],
        "Total equity - closing": closing_bs[TOTAL_EQUITY],
    }


def rollforward_table(contexts: list[dict], translated: list[dict]) -> pd.DataFrame:
    """Lay out every entity's translated equity roll-forward side by side."""
    columns = {ctx["entity_id"]: rollforward_column(tr) for ctx, tr in zip(contexts, translated)}
    components = list(next(iter(columns.values())).keys())
    return pd.DataFrame({
        "component": components,
        **{entity: [values[c] for c in components] for entity, values in columns.items()},
    })


def build_results(contexts: list[dict], translated: list[dict], group: dict, cash_flows: dict,
                  ppe_roll: pd.DataFrame, events_usd: pd.DataFrame, checks: pd.DataFrame,
                  dates: dict[str, str]) -> dict[str, pd.DataFrame]:
    """Assemble every result table of steps 1 to 3 in its output layout."""
    pairs = list(zip(contexts, translated))
    return {
        "rates": rates_table(contexts, dates),
        "events": events_table(events_usd),
        "entity_balance_sheet": pd.concat(
            [statement_rows(tr[key], entity_id=ctx["entity_id"], period_end=dates[date_key])
             for ctx, tr in pairs for key, date_key in (("bs_open", "opening"), ("bs_close", "closing"))],
            ignore_index=True,
        ),
        "entity_income_statement": pd.concat(
            [tr["income"].assign(entity_id=ctx["entity_id"])[["entity_id", "line_item", "amount_usd"]]
             for ctx, tr in pairs],
            ignore_index=True,
        ),
        "entity_rollforward": rollforward_table(contexts, translated),
        "eliminations": group["eliminations"][["period_end", "elimination", "line_item", "amount_usd"]],
        "consolidated_income_statement": group["income"],
        "consolidated_balance_sheet": pd.concat(
            [statement_rows(group["bs_open"], period_end=dates["opening"]),
             statement_rows(group["bs_close"], period_end=dates["closing"])],
            ignore_index=True,
        ),
        "equity_rollforward": group["rollforward"],
        "entity_cash_flows": cash_flows["entity_statements"],
        "cash_flow_worksheet": cash_flows["worksheet"],
        "consolidated_cash_flow": cash_flows["statement"],
        "ppe_rollforward": ppe_roll,
        "checks": checks,
    }


# --------------------------------------------------------------------------- display and output


def clean_number(value: float) -> float:
    """Round away floating-point noise and negative zero before display or export."""
    return round(float(value), 6) + 0.0


def format_cell(value, pattern: str | None) -> str:
    """Format one cell: numbers with the given pattern, text as is, empty values blank."""
    if pattern is None:
        return "" if pd.isna(value) else str(value)
    return pattern.format(clean_number(value))


def align_row(cells: list[str], widths: list[int], numeric: list[bool]) -> str:
    """Pad cells to their column widths: numbers right-aligned, text left-aligned."""
    return "  ".join(c.rjust(w) if n else c.ljust(w) for c, w, n in zip(cells, widths, numeric))


def render_table(frame: pd.DataFrame, title: str, number_format: str = "{:,.2f}",
                 formats: dict[str, str] | None = None) -> str:
    """Render a DataFrame as a titled plain-text table."""
    overrides = formats or {}
    headers = [str(column) for column in frame.columns]
    numeric = [pd.api.types.is_numeric_dtype(frame[column]) for column in frame.columns]
    patterns = [overrides.get(h, number_format) if n else None for h, n in zip(headers, numeric)]
    rows = [
        [format_cell(value, pattern) for value, pattern in zip(record, patterns)]
        for record in frame.itertuples(index=False, name=None)
    ]
    widths = [max([len(h), *(len(row[i]) for row in rows)]) for i, h in enumerate(headers)]
    body = [
        align_row(headers, widths, numeric),
        align_row(["-" * w for w in widths], widths, numeric),
        *(align_row(row, widths, numeric) for row in rows),
    ]
    return "\n".join([title, "=" * len(title), *body])


def wide_table(long_frame: pd.DataFrame, column: str, column_order: list[str],
               keys: tuple[str, ...] = ("line_item",)) -> pd.DataFrame:
    """Pivot long rows into one row per key combination (first-seen order) and one column per `column` value."""
    key_list = list(keys)
    row_keys = long_frame[key_list].drop_duplicates()
    wide = long_frame.pivot(index=key_list, columns=column, values="amount_usd").reindex(columns=column_order)
    return row_keys.merge(wide.reset_index(), on=key_list, how="left")


def translation_sections(results: dict, dates: dict[str, str], entity_order: list[str]) -> list[str]:
    """Render the step-1 tables: rates, equity events, entity statements and entity equity roll-forward."""
    balance_sheet = results["entity_balance_sheet"]
    period = f"{dates['start']} to {dates['closing']}"
    return [
        render_table(results["rates"], "Step 1 - Translation rates (USD per unit of functional currency)",
                     number_format="{:.6f}"),
        render_table(results["events"],
                     f"Step 1 - Equity events {period}, translated at the spot rate of the event date",
                     formats={"spot_rate": "{:.6f}"}),
        *[render_table(wide_table(balance_sheet.loc[balance_sheet["period_end"] == d], "entity_id", entity_order),
                       f"Step 1 - Translated balance sheet at {d}{suffix} (USD)")
          for d, suffix in ((dates["opening"], ""), (dates["closing"], ", after closing"))],
        render_table(wide_table(results["entity_income_statement"], "entity_id", entity_order),
                     f"Step 1 - Translated income statement {period} (USD)"),
        render_table(results["entity_rollforward"], f"Step 1 - Translated equity roll-forward {period} (USD)"),
    ]


def consolidation_sections(results: dict, group: dict, dates: dict[str, str]) -> list[str]:
    """Render the step-2 tables: eliminations, worksheets, consolidated statements and equity roll-forward."""
    period = f"{dates['start']} to {dates['closing']}"
    rollforward = results["equity_rollforward"]
    return [
        render_table(results["eliminations"], "Step 2 - Elimination entries (USD, debit + / credit -)"),
        *[render_table(group[key], f"Step 2 - Consolidation worksheet at {d} (USD, debit + / credit -)")
          for key, d in (("worksheet_open", dates["opening"]), ("worksheet_close", dates["closing"]))],
        render_table(results["consolidated_income_statement"],
                     f"Step 2 - Consolidated income statement {period} (USD)"),
        render_table(wide_table(results["consolidated_balance_sheet"], "period_end",
                                [dates["opening"], dates["closing"]]),
                     "Step 2 - Consolidated balance sheet (USD)"),
        render_table(wide_table(rollforward, "component", list(dict.fromkeys(rollforward["component"]))),
                     f"Step 2 - Consolidated equity roll-forward {period} (USD)"),
    ]


def cash_flow_sections(results: dict, dates: dict[str, str], entity_order: list[str]) -> list[str]:
    """Render the step-3 tables: entity cash flows, cash-flow consolidation, group statement and PPE."""
    period = f"{dates['start']} to {dates['closing']}"
    return [
        render_table(wide_table(results["entity_cash_flows"], "entity_id", entity_order, ("section", "line_item")),
                     f"Step 3 - Entity cash flows {period} (USD, flows at average or spot rates)"),
        render_table(results["cash_flow_worksheet"], f"Step 3 - Cash-flow consolidation worksheet {period} (USD)"),
        render_table(results["consolidated_cash_flow"],
                     f"Step 3 - Consolidated statement of cash flows {period} (USD, indirect method)"),
        render_table(wide_table(results["ppe_rollforward"], "entity_id", [*entity_order, GROUP],
                                ("component", "line_item")),
                     f"Step 3 - Property, plant and equipment roll-forward {period} (USD)"),
    ]


def print_report(results: dict, group: dict, dates: dict[str, str], entity_order: list[str]) -> None:
    """Print every result table of steps 1 to 3, then the validation checks and a pass/fail summary."""
    checks = results["checks"]
    sections = [
        *translation_sections(results, dates, entity_order),
        *consolidation_sections(results, group, dates),
        *cash_flow_sections(results, dates, entity_order),
        render_table(checks, "Validation checks"),
    ]
    failed = int((checks["status"] == "FAIL").sum())
    summary = f"{len(checks) - failed} of {len(checks)} checks passed" + (f"; {failed} FAILED" if failed else "")
    print("\n\n".join(sections) + "\n\n" + summary)


def write_output(frame: pd.DataFrame, file_name: str) -> Path:
    """Save a result table to output/turn3/ with plain two-decimal numbers (no thousands separators)."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    numeric = frame.select_dtypes(include="number").columns
    cleaned = frame.assign(**{column: frame[column].map(clean_number) for column in numeric})
    path = OUTPUT_DIR / file_name
    cleaned.to_csv(path, index=False, float_format="%.2f", encoding="utf-8", lineterminator="\n")
    return path


# --------------------------------------------------------------------------- main


def main() -> None:
    """Run steps 1 to 3: validate, translate, consolidate, build cash flows and PPE, check, print and save."""
    data = load_inputs()
    dates = period_dates(data["tb"])
    validate_inputs(data, dates)
    validate_consolidation_inputs(data, dates)
    validate_cash_flow_inputs(data, dates)
    events_usd = translate_equity_events(data["events"], data["fx"], dates)
    contexts = [build_context(entity, data, dates, events_usd) for _, entity in data["entities"].iterrows()]
    translated = [translate_entity(ctx, data, dates) for ctx in contexts]
    group = consolidate(data, dates, events_usd, contexts, translated)
    cash_flows = build_cash_flows(contexts, translated, group, data["coa"])
    ppe_roll = ppe_rollforward(data["ppe"], contexts, dates["closing"])
    checks = pd.concat(
        [collect_checks(contexts, translated, data, dates),
         pd.DataFrame(consolidation_checks(group, data["coa"], dates)),
         pd.DataFrame(cash_flow_checks(cash_flows, contexts, group, ppe_roll, dates)),
         pd.DataFrame(ppe_checks(ppe_roll, contexts, translated, group, dates))],
        ignore_index=True,
    )
    results = build_results(contexts, translated, group, cash_flows, ppe_roll, events_usd, checks, dates)
    print_report(results, group, dates, list(data["entities"]["entity_id"]))
    saved = [write_output(results[key], file_name) for file_name, key in OUTPUT_FILES]
    print("\nOutput files:\n" + "\n".join(f"  {path.relative_to(BASE_DIR)}" for path in saved))


if __name__ == "__main__":
    main()
