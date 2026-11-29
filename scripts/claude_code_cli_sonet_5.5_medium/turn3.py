"""FY2025 close, steps 1 to 3.

Step 1 translates each entity's trial balances into USD (ASC 830-30).
Step 2 consolidates the translated entities in USD (ASC 810, all subsidiaries 100% owned).
Step 3 adds the consolidated cash flow statement (ASC 230, ASC 830-230) and the
property, plant and equipment roll-forward in USD.

Run from any folder with `python turn3.py`; the script reads `data/` and writes
`output/turn3/` next to itself.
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

# Consolidated income-statement lines and the entity accounts they collect.
CONSOLIDATED_INCOME_LINES = (
    ("Revenue", (4000, 4100)),
    ("Cost of goods sold", (5000,)),
    ("Selling general and administrative expenses", (6000,)),
    ("Depreciation expense", (6100,)),
    ("Interest expense", (7100, 7110)),
    ("Foreign exchange transaction gain (loss)", (7200,)),
    ("Income tax expense", (8000,)),
)
INTERCOMPANY_REVENUE_ACCOUNT = 4100
COST_OF_SALES_ACCOUNT = 5000
INTERCOMPANY_INTEREST_INCOME_ACCOUNT = 7000
INTERCOMPANY_INTEREST_EXPENSE_ACCOUNT = 7110
INTERCOMPANY_DIVIDEND_INCOME_ACCOUNT = 7300
# Intercompany income accounts that must be zero after eliminations.
INTERCOMPANY_INCOME_ACCOUNTS = (
    INTERCOMPANY_REVENUE_ACCOUNT,
    INTERCOMPANY_INTEREST_INCOME_ACCOUNT,
    INTERCOMPANY_INTEREST_EXPENSE_ACCOUNT,
    INTERCOMPANY_DIVIDEND_INCOME_ACCOUNT,
)
# Income accounts that have no consolidated line because they are fully eliminated.
UNPRESENTED_INCOME_ACCOUNTS = (
    INTERCOMPANY_INTEREST_INCOME_ACCOUNT,
    INTERCOMPANY_DIVIDEND_INCOME_ACCOUNT,
)

# Entity balance-sheet lines that remain in the consolidated balance sheet.
CONSOLIDATED_ASSETS = tuple(name for name, _ in ASSET_LINES[:4])
CONSOLIDATED_LIABILITIES = tuple(name for name, _ in LIABILITY_LINES[:3])
# (consolidated line, entity line)
CONSOLIDATED_EQUITY = (
    ("Share capital", "Share capital"),
    ("Retained earnings", "Retained earnings"),
    ("Accumulated other comprehensive income", "Cumulative translation adjustment"),
)
ELIMINATED_BALANCE_LINES = (
    "Investment in subsidiaries",
    "Intercompany loan receivable",
    "Intercompany loan payable",
)
# Lines with a credit nature: they count negatively when an entry is netted.
CREDIT_LINES = ("Intercompany loan payable", "Share capital")

CASH_ACCOUNT = 1000
GROSS_PPE_ACCOUNT = 1500
ACCUMULATED_DEPRECIATION_ACCOUNT = 1510
INVESTMENT_ACCOUNT = 1600
LONG_TERM_DEBT_ACCOUNT = 2500
INTERCOMPANY_LOAN_PAYABLE_ACCOUNT = 2700
DEPRECIATION_ACCOUNT = 6100
EXCHANGE_DIFFERENCE_ACCOUNT = 7200

# (cash flow line, balance-sheet account whose movement drives it)
WORKING_CAPITAL_LINES = (
    ("(Increase) decrease in trade receivables", 1100),
    ("(Increase) decrease in inventories", 1200),
    ("Increase (decrease) in trade payables", 2000),
    ("Increase (decrease) in income taxes payable", 2100),
)
LOAN_REMEASUREMENT_LINE = "Unrealized foreign exchange loss on intercompany loan"
# (section, subtotal line, detail lines of the consolidated statement)
CASH_FLOW_LAYOUT = (
    (
        "Operating",
        "Net cash from operating activities",
        ("Net income", "Depreciation expense", LOAN_REMEASUREMENT_LINE)
        + tuple(line for line, _ in WORKING_CAPITAL_LINES),
    ),
    ("Investing", "Net cash used in investing activities", ("Capital expenditures",)),
    (
        "Financing",
        "Net cash from financing activities",
        (
            "Proceeds from long-term debt",
            "Repayments of long-term debt",
            "Dividends paid to shareholders",
        ),
    ),
)
# Entity cash flows that stay inside the group and are left out when consolidating.
INVESTMENT_FLOW = "Intercompany investment in subsidiaries"
CONTRIBUTION_FLOW = "Intercompany capital contributions received"
INTERCOMPANY_DIVIDEND_FLOW = "Intercompany dividends paid"
EXCHANGE_EFFECT_LINE = "Effect of exchange rate changes on cash and cash equivalents"

# (output component, sub-ledger component, trial balance account)
PPE_COMPONENTS = (
    ("Gross cost", "GROSS", GROSS_PPE_ACCOUNT),
    ("Accumulated depreciation", "ACCUMULATED_DEPRECIATION", ACCUMULATED_DEPRECIATION_ACCOUNT),
)
PPE_LINES = (
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
    "Closing balance",
)
GROUP_ID = "GROUP"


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
    """Return a dict with every input table needed for steps 1 to 3."""
    files = (
        ("entities", "data_entities.csv"),
        ("accounts", "data_chart_of_accounts.csv"),
        ("trial_balances", "data_trial_balances.csv"),
        ("rates", "data_fx_rates.csv"),
        ("opening_equity", "data_opening_translated_equity.csv"),
        ("events", "data_equity_events.csv"),
        ("ic_balances", "data_intercompany_balances.csv"),
        ("ic_transactions", "data_intercompany_transactions.csv"),
        ("ppe", "data_ppe_rollforward_lc.csv"),
    )
    return {key: read_csv(data_dir, file_name) for key, file_name in files}


def validate_inputs(inputs):
    """Stop with a clear message if the inputs cannot be processed safely."""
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

    presented = {a for _, ids in CONSOLIDATED_INCOME_LINES for a in ids}
    presented |= set(UNPRESENTED_INCOME_ACCOUNTS)
    unpresented = set(accounts.loc[accounts["statement"] == "IS", "account_id"]) - presented
    if unpresented:
        raise ValueError(f"Income accounts without a consolidated line: {sorted(unpresented)}")

    if inputs["entities"]["parent_entity_id"].isna().sum() != 1:
        raise ValueError("Expected exactly one entity without a parent.")

    expected = {(e, d) for e in functional.index for d in BALANCE_DATES}
    found = set(zip(tb["entity_id"], tb["period_end"]))
    if expected - found:
        raise ValueError(f"Missing trial balances: {sorted(expected - found)}")


def validate_cash_flow_inputs(inputs):
    """Stop if the data holds a case the cash flow or PP&E roll-forward cannot present."""
    ppe, events, loans = inputs["ppe"], inputs["events"], inputs["ic_balances"]

    if (ppe.loc[ppe["movement"] == "DISPOSALS", "amount_lc"] != 0).any():
        raise ValueError("PP&E disposals are not supported by this roll-forward.")

    contributions = events["event_type"] == "CAPITAL_CONTRIBUTION"
    if events.loc[contributions, "counterparty_entity_id"].isna().any():
        raise ValueError("Capital contributions from external shareholders are not supported.")

    functional = inputs["entities"].set_index("entity_id")["functional_currency"]
    if (events["currency"] != events["entity_id"].map(functional)).any():
        raise ValueError("Equity events must be in the entity's functional currency.")

    principal = loans.pivot_table(
        index=["creditor_entity_id", "debtor_entity_id", "instrument", "denomination_currency"],
        columns="as_of",
        values="amount",
        aggfunc="sum",
    ).reindex(columns=list(BALANCE_DATES))
    if not np.allclose(principal[OPENING_DATE], principal[CLOSING_DATE]):
        raise ValueError("Intercompany loan principal movements are not supported.")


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
# Consolidation: eliminations
# ---------------------------------------------------------------------------

def parent_id(entities):
    """Return the id of the only entity without a parent."""
    return entities.loc[entities["parent_entity_id"].isna(), "entity_id"].iloc[0]


def subsidiary_ids(entities):
    """Return the ids of all entities that have a parent."""
    return tuple(entities.loc[entities["parent_entity_id"].notna(), "entity_id"])


def account_name(accounts, account_id):
    """Return the chart-of-accounts name of one account."""
    return accounts.loc[accounts["account_id"] == account_id, "account_name"].iloc[0]


def balance_amount(balance_sheet, entity_ids, period_end, line_item):
    """Sum one translated balance-sheet line over the given entities."""
    mask = (
        balance_sheet["entity_id"].isin(entity_ids)
        & (balance_sheet["period_end"] == period_end)
        & (balance_sheet["line_item"] == line_item)
    )
    return float(balance_sheet.loc[mask, "amount_usd"].sum())


def income_amount(income_statement, entity_ids, line_item):
    """Sum one translated income-statement line over the given entities."""
    mask = income_statement["entity_id"].isin(entity_ids) & (
        income_statement["line_item"] == line_item
    )
    return float(income_statement.loc[mask, "amount_usd"].sum())


def intercompany_transactions_usd(inputs, transaction_type):
    """Translate the parent's 2025 sales to or charges on subsidiaries at average rates."""
    transactions = inputs["ic_transactions"]
    mask = (
        (transactions["seller_entity_id"] == parent_id(inputs["entities"]))
        & (transactions["transaction_type"] == transaction_type)
        & (transactions["period_start"] == PERIOD_START)
        & (transactions["period_end"] == CLOSING_DATE)
    )
    return sum(
        (
            row.amount
            * lookup_rate(inputs["rates"], row.denomination_currency, "AVERAGE", CLOSING_DATE)
            for row in transactions.loc[mask].itertuples()
        ),
        0.0,
    )


def intercompany_loan_usd(inputs, period_end):
    """Translate the parent's intercompany loans of one date at closing rates."""
    balances = inputs["ic_balances"]
    mask = (
        (balances["creditor_entity_id"] == parent_id(inputs["entities"]))
        & (balances["instrument"] == "LOAN")
        & (balances["as_of"] == period_end)
    )
    return sum(
        (
            row.amount
            * lookup_rate(inputs["rates"], row.denomination_currency, "CLOSING", period_end)
            for row in balances.loc[mask].itertuples()
        ),
        0.0,
    )


def intercompany_dividends_usd(inputs):
    """Translate the dividends the subsidiaries declared to the parent at spot rates."""
    events, entities = inputs["events"], inputs["entities"]
    to_parent = events.loc[events["counterparty_entity_id"] == parent_id(entities)]
    return sum(
        (
            events_at_spot(to_parent, inputs["rates"], entity_id, "DIVIDEND")
            for entity_id in subsidiary_ids(entities)
        ),
        0.0,
    )


def elimination_entry(period_end, name, sides):
    """Return the rows of one elimination entry from (line item, amount) pairs.

    Each amount is the signed adjustment to the line as it is presented.
    """
    return [
        {"period_end": period_end, "elimination": name, "line_item": line, "amount_usd": amount}
        for line, amount in sides
    ]


def balance_eliminations(inputs, balance_sheet, period_end):
    """Eliminate the intercompany loan and the investment in subsidiaries at one date."""
    parent = (parent_id(inputs["entities"]),)
    subsidiaries = subsidiary_ids(inputs["entities"])
    entries = (
        (
            "Intercompany loan",
            (("Intercompany loan receivable", parent), ("Intercompany loan payable", subsidiaries)),
        ),
        (
            "Investment in subsidiaries",
            (("Investment in subsidiaries", parent), ("Share capital", subsidiaries)),
        ),
    )
    return [
        row
        for name, sides in entries
        for row in elimination_entry(
            period_end,
            name,
            [
                (line, -balance_amount(balance_sheet, ids, period_end, line))
                for line, ids in sides
            ],
        )
    ]


def income_eliminations(inputs, income_statement):
    """Eliminate 2025 intercompany interest, sales of goods and dividends.

    Each side is measured from its own source, so an entry nets to zero only if
    both sides agree.
    """
    accounts = inputs["accounts"]
    parent = (parent_id(inputs["entities"]),)
    subsidiaries = subsidiary_ids(inputs["entities"])
    interest_income = account_name(accounts, INTERCOMPANY_INTEREST_INCOME_ACCOUNT)
    interest_expense = account_name(accounts, INTERCOMPANY_INTEREST_EXPENSE_ACCOUNT)
    revenue = account_name(accounts, INTERCOMPANY_REVENUE_ACCOUNT)
    dividend_income = account_name(accounts, INTERCOMPANY_DIVIDEND_INCOME_ACCOUNT)
    interest = elimination_entry(
        CLOSING_DATE,
        "Intercompany interest",
        [
            (interest_income, -income_amount(income_statement, parent, interest_income)),
            (interest_expense, -income_amount(income_statement, subsidiaries, interest_expense)),
        ],
    )
    sales = elimination_entry(
        CLOSING_DATE,
        "Intercompany sales of goods",
        [
            (revenue, -income_amount(income_statement, parent, revenue)),
            (
                account_name(accounts, COST_OF_SALES_ACCOUNT),
                intercompany_transactions_usd(inputs, "SALE_OF_GOODS"),
            ),
        ],
    )
    dividends = elimination_entry(
        CLOSING_DATE,
        "Intercompany dividends",
        [
            (dividend_income, -income_amount(income_statement, parent, dividend_income)),
            (account_name(accounts, DIVIDENDS_ACCOUNT), intercompany_dividends_usd(inputs)),
        ],
    )
    return interest + sales + dividends


def build_eliminations(inputs, balance_sheet, income_statement):
    """Return all elimination rows for both balance-sheet dates and 2025."""
    rows = (
        balance_eliminations(inputs, balance_sheet, OPENING_DATE)
        + balance_eliminations(inputs, balance_sheet, CLOSING_DATE)
        + income_eliminations(inputs, income_statement)
    )
    return pd.DataFrame(rows)


def elimination_amount(eliminations, period_end, line_item):
    """Sum the elimination adjustments to one line at one date."""
    mask = (eliminations["period_end"] == period_end) & (eliminations["line_item"] == line_item)
    return float(eliminations.loc[mask, "amount_usd"].sum())


# ---------------------------------------------------------------------------
# Consolidation: statements
# ---------------------------------------------------------------------------

def consolidated_income_account(inputs, income_statement, eliminations, account_id):
    """Return one income account's group total after eliminations."""
    name = account_name(inputs["accounts"], account_id)
    entity_ids = tuple(inputs["entities"]["entity_id"])
    return income_amount(income_statement, entity_ids, name) + elimination_amount(
        eliminations, CLOSING_DATE, name
    )


def consolidated_balance_line(inputs, balance_sheet, eliminations, period_end, line_item):
    """Return one balance-sheet line's group total after eliminations."""
    entity_ids = tuple(inputs["entities"]["entity_id"])
    return balance_amount(balance_sheet, entity_ids, period_end, line_item) + elimination_amount(
        eliminations, period_end, line_item
    )


def consolidate_income_statement(inputs, income_statement, eliminations):
    """Build the 2025 consolidated income statement."""
    rows = [
        (
            line,
            sum(
                consolidated_income_account(inputs, income_statement, eliminations, account_id)
                for account_id in account_ids
            ),
        )
        for line, account_ids in CONSOLIDATED_INCOME_LINES
    ]
    rows.append(("Net income", sum(amount for _, amount in rows)))
    return pd.DataFrame(rows, columns=["line_item", "amount_usd"])


def consolidated_balance_rows(inputs, balance_sheet, eliminations, period_end):
    """Build the consolidated balance sheet of one date."""

    def total(line_item):
        """Return the consolidated amount of one entity line."""
        return consolidated_balance_line(
            inputs, balance_sheet, eliminations, period_end, line_item
        )

    assets = [(line, total(line)) for line in CONSOLIDATED_ASSETS]
    liabilities = [(line, total(line)) for line in CONSOLIDATED_LIABILITIES]
    equity = [(line, total(source)) for line, source in CONSOLIDATED_EQUITY]
    total_assets, total_liabilities, total_equity = (
        sum(amount for _, amount in section) for section in (assets, liabilities, equity)
    )
    rows = [
        *assets,
        ("Total assets", total_assets),
        *liabilities,
        ("Total liabilities", total_liabilities),
        *equity,
        ("Total equity", total_equity),
        ("Total liabilities and equity", total_liabilities + total_equity),
    ]
    return pd.DataFrame(rows, columns=["line_item", "amount_usd"]).assign(period_end=period_end)


def consolidate_balance_sheet(inputs, balance_sheet, eliminations):
    """Build the consolidated balance sheet at both dates."""
    table = pd.concat(
        [
            consolidated_balance_rows(inputs, balance_sheet, eliminations, date)
            for date in BALANCE_DATES
        ],
        ignore_index=True,
    )
    return table[["period_end", "line_item", "amount_usd"]]


def table_amount(table, **criteria):
    """Return the amount of the single row matching all column=value criteria."""
    mask = np.logical_and.reduce([table[column] == value for column, value in criteria.items()])
    matches = table.loc[mask, "amount_usd"]
    if len(matches) != 1:
        raise ValueError(f"Expected one row for {criteria}, found {len(matches)}.")
    return float(matches.iloc[0])


def group_other_comprehensive_income(inputs):
    """Return 2025 translation gains (losses) from the independent CTA roll-forwards."""
    return sum(
        expected_closing_cta(inputs, row.entity_id, row.functional_currency)
        + opening_equity_amount(inputs["opening_equity"], row.entity_id, "CTA")
        for row in inputs["entities"].itertuples()
    )


def group_dividends(inputs, eliminations):
    """Return dividends to external shareholders in USD as a negative equity movement."""
    declared = sum(
        events_at_spot(inputs["events"], inputs["rates"], entity_id, "DIVIDEND")
        for entity_id in inputs["entities"]["entity_id"]
    )
    name = account_name(inputs["accounts"], DIVIDENDS_ACCOUNT)
    return -declared + elimination_amount(eliminations, CLOSING_DATE, name)


def build_equity_rollforward(inputs, consolidated_bs, consolidated_is, eliminations):
    """Roll consolidated equity forward from the opening balances and 2025 movements."""
    # (net income, dividends declared, other comprehensive income)
    movements = {
        "Share capital": (0.0, 0.0, 0.0),
        "Retained earnings": (
            table_amount(consolidated_is, line_item="Net income"),
            group_dividends(inputs, eliminations),
            0.0,
        ),
        "Accumulated other comprehensive income": (
            0.0,
            0.0,
            group_other_comprehensive_income(inputs),
        ),
    }
    components = {
        component: (
            table_amount(consolidated_bs, period_end=OPENING_DATE, line_item=component),
            *amounts,
        )
        for component, amounts in movements.items()
    }
    total = tuple(np.sum(list(components.values()), axis=0))
    line_items = (
        "Opening balance",
        "Net income",
        "Dividends declared",
        "Other comprehensive income",
        "Closing balance",
    )
    rows = [
        (component, line_item, float(amount))
        for component, amounts in (*components.items(), ("Total equity", total))
        for line_item, amount in zip(line_items, (*amounts, sum(amounts)))
    ]
    return pd.DataFrame(rows, columns=["component", "line_item", "amount_usd"])


def consolidate(inputs, balance_sheet, income_statement):
    """Return eliminations, consolidated statements and the equity roll-forward."""
    eliminations = build_eliminations(inputs, balance_sheet, income_statement)
    consolidated_is = consolidate_income_statement(inputs, income_statement, eliminations)
    consolidated_bs = consolidate_balance_sheet(inputs, balance_sheet, eliminations)
    rollforward = build_equity_rollforward(inputs, consolidated_bs, consolidated_is, eliminations)
    return eliminations, consolidated_is, consolidated_bs, rollforward


# ---------------------------------------------------------------------------
# Consolidation: checks
# ---------------------------------------------------------------------------

def elimination_checks(inputs, income_statement, eliminations):
    """Check that entries net to zero and agree with the intercompany files."""
    sign = np.where(eliminations["line_item"].isin(CREDIT_LINES), -1.0, 1.0)
    nets = (
        eliminations.assign(net=eliminations["amount_usd"] * sign)
        .groupby(["period_end", "elimination"], sort=False)["net"]
        .sum()
    )
    netting = [
        make_check(f"Elimination nets to zero: {name} {date}", "GROUP", 0.0, float(net))
        for (date, name), net in nets.items()
    ]
    receivable = [
        make_check(
            f"Intercompany loan file equals eliminated receivable {date}",
            "GROUP",
            intercompany_loan_usd(inputs, date),
            -elimination_amount(eliminations, date, "Intercompany loan receivable"),
        )
        for date in BALANCE_DATES
    ]
    interest_name = account_name(inputs["accounts"], INTERCOMPANY_INTEREST_INCOME_ACCOUNT)
    interest = make_check(
        "Intercompany interest file equals parent interest income 2025",
        "GROUP",
        intercompany_transactions_usd(inputs, "INTEREST"),
        income_amount(income_statement, (parent_id(inputs["entities"]),), interest_name),
    )
    return netting + receivable + [interest]


def full_elimination_checks(inputs, balance_sheet, income_statement, eliminations):
    """Check that nothing is left on any intercompany line after eliminations."""
    balances = [
        make_check(
            f"Nothing left after elimination: {line} {date}",
            "GROUP",
            0.0,
            consolidated_balance_line(inputs, balance_sheet, eliminations, date, line),
        )
        for date in BALANCE_DATES
        for line in ELIMINATED_BALANCE_LINES
    ]
    incomes = [
        make_check(
            f"Nothing left after elimination: {account_name(inputs['accounts'], account_id)} 2025",
            "GROUP",
            0.0,
            consolidated_income_account(inputs, income_statement, eliminations, account_id),
        )
        for account_id in INTERCOMPANY_INCOME_ACCOUNTS
    ]
    return balances + incomes


def statement_checks(
    inputs, income_statement, eliminations, consolidated_is, consolidated_bs, rollforward
):
    """Check balancing, consolidated net income and the equity roll-forward."""
    balancing = [
        make_check(
            f"Consolidated balance sheet balances (USD) {date}",
            "GROUP",
            table_amount(consolidated_bs, period_end=date, line_item="Total assets"),
            table_amount(
                consolidated_bs, period_end=date, line_item="Total liabilities and equity"
            ),
        )
        for date in BALANCE_DATES
    ]
    dividend_name = account_name(inputs["accounts"], INTERCOMPANY_DIVIDEND_INCOME_ACCOUNT)
    net_income = make_check(
        "Consolidated net income equals entity total less intercompany dividends 2025",
        "GROUP",
        income_amount(income_statement, tuple(inputs["entities"]["entity_id"]), "Net income")
        + elimination_amount(eliminations, CLOSING_DATE, dividend_name),
        table_amount(consolidated_is, line_item="Net income"),
    )
    closing = [
        make_check(
            f"Equity roll-forward closing equals balance sheet: {component} {CLOSING_DATE}",
            "GROUP",
            table_amount(consolidated_bs, period_end=CLOSING_DATE, line_item=component),
            table_amount(rollforward, component=component, line_item="Closing balance"),
        )
        for component in rollforward["component"].unique()
    ]
    return balancing + [net_income] + closing


# ---------------------------------------------------------------------------
# Cash flows
# ---------------------------------------------------------------------------

def ppe_movement(ppe, entity_id, component, movement):
    """Return one 2025 amount of the local-currency fixed-asset sub-ledger."""
    mask = (
        (ppe["entity_id"] == entity_id)
        & (ppe["component"] == component)
        & (ppe["movement"] == movement)
        & (ppe["period_start"] == PERIOD_START)
        & (ppe["period_end"] == CLOSING_DATE)
    )
    matches = ppe.loc[mask, "amount_lc"]
    if len(matches) != 1:
        raise ValueError(
            f"Expected one {component} {movement} for {entity_id}, found {len(matches)}."
        )
    return float(matches.iloc[0])


def account_movement(tb, entity_id, account_id):
    """Return closing less opening local-currency balance of an account (debit positive)."""
    opening, closing = (
        sum_accounts(entity_balances(tb, entity_id, date), [account_id])
        for date in BALANCE_DATES
    )
    return closing - opening


def evenly_spread_flows(inputs, entity_id):
    """Return (line, local amount) pairs of the cash-flow items translated at average rate.

    Inflows are positive. The loan remeasurement is the non-cash change in the
    intercompany loan payable, whose principal did not move.
    """
    tb = inputs["trial_balances"]
    closing = entity_balances(tb, entity_id, CLOSING_DATE)
    income_ids = inputs["accounts"].loc[inputs["accounts"]["statement"] == "IS", "account_id"]
    debt = -account_movement(tb, entity_id, LONG_TERM_DEBT_ACCOUNT)
    return [
        ("Net income", -sum_accounts(closing, income_ids)),
        ("Depreciation expense", sum_accounts(closing, [DEPRECIATION_ACCOUNT])),
        (
            LOAN_REMEASUREMENT_LINE,
            -account_movement(tb, entity_id, INTERCOMPANY_LOAN_PAYABLE_ACCOUNT),
        ),
        *(
            (line, -account_movement(tb, entity_id, account_id))
            for line, account_id in WORKING_CAPITAL_LINES
        ),
        (
            "Capital expenditures",
            -ppe_movement(inputs["ppe"], entity_id, "GROSS", "ADDITIONS"),
        ),
        ("Proceeds from long-term debt", max(debt, 0.0)),
        ("Repayments of long-term debt", min(debt, 0.0)),
        (INVESTMENT_FLOW, -account_movement(tb, entity_id, INVESTMENT_ACCOUNT)),
    ]


def event_flows(inputs, entity_id):
    """Return (line, local amount, USD amount) of dividends and contributions at spot."""
    events, rates = inputs["events"], inputs["rates"]
    external = events["counterparty_entity_id"].isna()
    flows = (
        ("Dividends paid to shareholders", events.loc[external], "DIVIDEND", -1.0),
        (INTERCOMPANY_DIVIDEND_FLOW, events.loc[~external], "DIVIDEND", -1.0),
        (CONTRIBUTION_FLOW, events.loc[~external], "CAPITAL_CONTRIBUTION", 1.0),
    )
    return [
        (
            line,
            sign * float(entity_events(subset, entity_id, event_type)["amount"].sum()),
            sign * events_at_spot(subset, rates, entity_id, event_type),
        )
        for line, subset, event_type, sign in flows
    ]


def entity_cash_flows(inputs, entity_id, currency):
    """Return one entity's 2025 cash-flow items in local currency and USD."""
    average_rate = lookup_rate(inputs["rates"], currency, "AVERAGE", CLOSING_DATE)
    rows = [
        (line, amount, amount * average_rate)
        for line, amount in evenly_spread_flows(inputs, entity_id)
    ] + event_flows(inputs, entity_id)
    return pd.DataFrame(rows, columns=["line_item", "amount_lc", "amount_usd"]).assign(
        entity_id=entity_id
    )


def group_cash_flows(inputs):
    """Return the cash-flow items of every entity in one table."""
    return pd.concat(
        [
            entity_cash_flows(inputs, row.entity_id, row.functional_currency)
            for row in inputs["entities"].itertuples()
        ],
        ignore_index=True,
    )


def exchange_rate_effect(inputs, flows, entity_id, currency):
    """Return the effect of exchange rate changes on one entity's cash in USD.

    Rate change on opening cash, plus for each cash flow the difference between
    the closing rate and the rate at which the flow was translated.
    """
    opening_rate, closing_rate = (
        lookup_rate(inputs["rates"], currency, "CLOSING", date) for date in BALANCE_DATES
    )
    opening_cash = sum_accounts(
        entity_balances(inputs["trial_balances"], entity_id, OPENING_DATE), [CASH_ACCOUNT]
    )
    own = flows.loc[flows["entity_id"] == entity_id]
    return opening_cash * (closing_rate - opening_rate) + float(
        (own["amount_lc"] * closing_rate - own["amount_usd"]).sum()
    )


def build_cash_flow(inputs, flows, consolidated_is, consolidated_bs):
    """Build the 2025 consolidated statement of cash flows (indirect method)."""
    totals = flows.groupby("line_item")["amount_usd"].sum()

    def line_amount(line):
        """Return a detail line: consolidated net income or the sum over entities."""
        if line == "Net income":
            return table_amount(consolidated_is, line_item=line)
        return float(totals[line])

    rows, subtotals = [], []
    for section, subtotal_line, lines in CASH_FLOW_LAYOUT:
        details = [(section, line, line_amount(line)) for line in lines]
        subtotals.append(sum(amount for _, _, amount in details))
        rows += details + [(section, subtotal_line, subtotals[-1])]

    effect = sum(
        exchange_rate_effect(inputs, flows, row.entity_id, row.functional_currency)
        for row in inputs["entities"].itertuples()
    )
    beginning, end = (
        table_amount(consolidated_bs, period_end=date, line_item="Cash and cash equivalents")
        for date in BALANCE_DATES
    )
    rows += [
        ("Reconciliation", EXCHANGE_EFFECT_LINE, effect),
        (
            "Reconciliation",
            "Net change in cash and cash equivalents",
            sum(subtotals) + effect,
        ),
        ("Reconciliation", "Cash and cash equivalents at beginning of year", beginning),
        ("Reconciliation", "Cash and cash equivalents at end of year", end),
    ]
    return pd.DataFrame(rows, columns=["section", "line_item", "amount_usd"])


def supplemental_cash_disclosures(consolidated_is, cash_flow):
    """Return interest and income taxes paid (the chart has no accrued interest account)."""
    interest = -table_amount(consolidated_is, line_item="Interest expense")
    taxes = -table_amount(consolidated_is, line_item="Income tax expense") - table_amount(
        cash_flow, line_item="Increase (decrease) in income taxes payable"
    )
    return pd.DataFrame(
        [("Interest paid", interest), ("Income taxes paid", taxes)],
        columns=["line_item", "amount_usd"],
    )


# ---------------------------------------------------------------------------
# Property, plant and equipment roll-forward
# ---------------------------------------------------------------------------

def ppe_component_amounts(inputs, entity_id, currency, component):
    """Translate one sub-ledger component into the five USD roll-forward amounts.

    The translation difference is computed from the rates, and the closing
    balance is the sum of the opening balance and the movements.
    """
    ppe, rates = inputs["ppe"], inputs["rates"]
    opening_rate, closing_rate = (
        lookup_rate(rates, currency, "CLOSING", date) for date in BALANCE_DATES
    )
    average_rate = lookup_rate(rates, currency, "AVERAGE", CLOSING_DATE)
    opening = ppe_movement(ppe, entity_id, component, "OPENING")
    additions = (
        ppe_movement(ppe, entity_id, component, "ADDITIONS") if component == "GROSS" else 0.0
    )
    depreciation = (
        0.0
        if component == "GROSS"
        else ppe_movement(ppe, entity_id, component, "DEPRECIATION")
    )
    difference = opening * (closing_rate - opening_rate) + (additions + depreciation) * (
        closing_rate - average_rate
    )
    movements = (
        opening * opening_rate,
        additions * average_rate,
        depreciation * average_rate,
        difference,
    )
    return np.array([*movements, sum(movements)])


def entity_ppe_amounts(inputs, entity_id, currency):
    """Return a table of gross, accumulated and net amounts (columns) by line (rows)."""
    components = {
        name: ppe_component_amounts(inputs, entity_id, currency, source)
        for name, source, _ in PPE_COMPONENTS
    }
    table = pd.DataFrame(components, index=list(PPE_LINES))
    return table.assign(**{"Net book value": table.sum(axis=1)})


def ppe_long_format(entity_id, table):
    """Reshape one wide PP&E table into the output columns."""
    return pd.DataFrame(
        [
            (entity_id, component, line, float(table.at[line, component]))
            for component in table.columns
            for line in table.index
        ],
        columns=["entity_id", "component", "line_item", "amount_usd"],
    )


def build_ppe_rollforward(inputs):
    """Build the USD PP&E roll-forward for every entity and the group."""
    tables = {
        row.entity_id: entity_ppe_amounts(inputs, row.entity_id, row.functional_currency)
        for row in inputs["entities"].itertuples()
    }
    group = sum(tables.values())
    return pd.concat(
        [ppe_long_format(key, table) for key, table in (*tables.items(), (GROUP_ID, group))],
        ignore_index=True,
    )


# ---------------------------------------------------------------------------
# Cash flow and PP&E checks
# ---------------------------------------------------------------------------

def sub_ledger_checks(inputs, entity_id):
    """Check the fixed-asset sub-ledger against itself and the trial balances."""
    tb, ppe = inputs["trial_balances"], inputs["ppe"]
    rows = []
    for name, component, account_id in PPE_COMPONENTS:
        amounts = {
            movement: ppe_movement(ppe, entity_id, component, movement)
            for movement in ("OPENING", "DISPOSALS", "CLOSING")
        }
        movement_name = "ADDITIONS" if component == "GROSS" else "DEPRECIATION"
        movement = ppe_movement(ppe, entity_id, component, movement_name)
        rows.append(
            make_check(
                f"PP&E sub-ledger rolls forward (LC): {name} {CLOSING_DATE}",
                entity_id,
                amounts["CLOSING"],
                amounts["OPENING"] + movement + amounts["DISPOSALS"],
            )
        )
        rows += [
            make_check(
                f"PP&E sub-ledger equals trial balance (LC): {name} {date}",
                entity_id,
                sum_accounts(entity_balances(tb, entity_id, date), [account_id]),
                amounts[key],
            )
            for date, key in zip(BALANCE_DATES, ("OPENING", "CLOSING"))
        ]
    rows.append(
        make_check(
            "Depreciation expense equals PP&E sub-ledger (LC) 2025",
            entity_id,
            -ppe_movement(ppe, entity_id, "ACCUMULATED_DEPRECIATION", "DEPRECIATION"),
            sum_accounts(
                entity_balances(tb, entity_id, CLOSING_DATE), [DEPRECIATION_ACCOUNT]
            ),
        )
    )
    return rows


def entity_cash_checks(inputs, flows, entity_id):
    """Check that local-currency cash flows explain the cash and loan movements."""
    tb = inputs["trial_balances"]
    own = flows.loc[flows["entity_id"] == entity_id]
    remeasurement = own.loc[own["line_item"] == LOAN_REMEASUREMENT_LINE, "amount_lc"].sum()
    closing = entity_balances(tb, entity_id, CLOSING_DATE)
    return [
        make_check(
            "Cash flows explain cash movement (LC) 2025",
            entity_id,
            account_movement(tb, entity_id, CASH_ACCOUNT),
            float(own["amount_lc"].sum()),
        ),
        make_check(
            "Loan remeasurement equals exchange loss in income statement (LC) 2025",
            entity_id,
            sum_accounts(closing, [EXCHANGE_DIFFERENCE_ACCOUNT]),
            float(remeasurement),
        ),
    ]


def ppe_tie_checks(inputs, ppe_rollforward, balance_sheet, consolidated_bs):
    """Check opening and closing net book values against the balance sheets."""
    line = "Property plant and equipment - net"
    entity_ids = tuple(inputs["entities"]["entity_id"])
    rows = []
    for entity_id in (*entity_ids, GROUP_ID):
        for date, ppe_line in zip(BALANCE_DATES, ("Opening balance", "Closing balance")):
            expected = (
                table_amount(consolidated_bs, period_end=date, line_item=line)
                if entity_id == GROUP_ID
                else balance_amount(balance_sheet, (entity_id,), date, line)
            )
            actual = table_amount(
                ppe_rollforward,
                entity_id=entity_id,
                component="Net book value",
                line_item=ppe_line,
            )
            rows.append(
                make_check(
                    f"Net book value equals PP&E - net on balance sheet {date}",
                    entity_id,
                    expected,
                    actual,
                )
            )
    return rows


def ppe_translation_checks(inputs, ppe_rollforward):
    """Check closing gross cost and accumulated depreciation against the closing rate."""
    rows = []
    for row in inputs["entities"].itertuples():
        rate = lookup_rate(inputs["rates"], row.functional_currency, "CLOSING", CLOSING_DATE)
        balances = entity_balances(inputs["trial_balances"], row.entity_id, CLOSING_DATE)
        rows += [
            make_check(
                f"PP&E closing balance equals trial balance at closing rate: {name}",
                row.entity_id,
                sum_accounts(balances, [account_id]) * rate,
                table_amount(
                    ppe_rollforward,
                    entity_id=row.entity_id,
                    component=name,
                    line_item="Closing balance",
                ),
            )
            for name, _, account_id in PPE_COMPONENTS
        ]
    return rows


def cash_flow_checks(inputs, flows, cash_flow, ppe_rollforward, income_statement, consolidated_bs):
    """Check the consolidated cash flow statement and its links to other statements."""

    def amount(line):
        """Return one amount of the cash flow statement."""
        return table_amount(cash_flow, line_item=line)

    net_change = amount("Net change in cash and cash equivalents")
    end = amount("Cash and cash equivalents at end of year")
    totals = flows.groupby("line_item")["amount_usd"].sum()
    dividend_name = account_name(inputs["accounts"], INTERCOMPANY_DIVIDEND_INCOME_ACCOUNT)
    parent = (parent_id(inputs["entities"]),)

    def group_ppe(component, line):
        """Return one group amount of the PP&E roll-forward."""
        return table_amount(
            ppe_rollforward, entity_id=GROUP_ID, component=component, line_item=line
        )

    comparisons = (
        (
            "Cash at beginning of year + net change = cash at end of year",
            end,
            amount("Cash and cash equivalents at beginning of year") + net_change,
        ),
        (
            "Cash at end of year equals consolidated balance-sheet cash",
            table_amount(
                consolidated_bs, period_end=CLOSING_DATE, line_item="Cash and cash equivalents"
            ),
            end,
        ),
        (
            "Operating + investing + financing + exchange effect = net change in cash",
            net_change,
            sum(amount(subtotal) for _, subtotal, _ in CASH_FLOW_LAYOUT)
            + amount(EXCHANGE_EFFECT_LINE),
        ),
        (
            "Intercompany dividends received and paid net to zero",
            0.0,
            income_amount(income_statement, parent, dividend_name)
            + float(totals[INTERCOMPANY_DIVIDEND_FLOW]),
        ),
        (
            "Intercompany capital contributions paid and received net to zero",
            0.0,
            float(totals[INVESTMENT_FLOW] + totals[CONTRIBUTION_FLOW]),
        ),
        (
            "Capital expenditures equal PP&E additions",
            -group_ppe("Gross cost", "Additions"),
            amount("Capital expenditures"),
        ),
        (
            "Depreciation add-back equals PP&E roll-forward depreciation",
            -group_ppe("Accumulated depreciation", "Depreciation"),
            amount("Depreciation expense"),
        ),
    )
    return [
        make_check(f"{name} 2025", GROUP_ID, expected, actual)
        for name, expected, actual in comparisons
    ]


def step_three_checks(
    inputs, flows, cash_flow, ppe_rollforward, balance_sheet, income_statement, consolidated_bs
):
    """Return all checks of the cash flow statement and the PP&E roll-forward."""
    entity_rows = [
        check
        for entity_id in inputs["entities"]["entity_id"]
        for check in (
            sub_ledger_checks(inputs, entity_id) + entity_cash_checks(inputs, flows, entity_id)
        )
    ]
    return (
        entity_rows
        + ppe_tie_checks(inputs, ppe_rollforward, balance_sheet, consolidated_bs)
        + ppe_translation_checks(inputs, ppe_rollforward)
        + cash_flow_checks(
            inputs, flows, cash_flow, ppe_rollforward, income_statement, consolidated_bs
        )
    )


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


def pivot_columns(table, columns):
    """Show a long table with line items as rows and one column per value, keeping order."""
    wide = table.pivot(index="line_item", columns=columns, values="amount_usd")
    wide = wide.reindex(index=table["line_item"].unique(), columns=table[columns].unique())
    return wide.rename_axis(index=None, columns=None)


def print_results(
    balance_sheet,
    income_statement,
    eliminations,
    consolidated_is,
    consolidated_bs,
    rollforward,
    cash_flow,
    ppe_rollforward,
    checks,
    supplemental,
):
    """Print every output table of steps 1 to 3, then the validation checks."""
    for date in BALANCE_DATES:
        subset = balance_sheet.loc[balance_sheet["period_end"] == date]
        print_table(
            f"Translated balance sheet at {date} (USD)",
            pivot_columns(subset, "entity_id"),
            True,
        )
    print_table(
        "Translated income statement 2025 (USD; income positive, expense negative)",
        pivot_columns(income_statement, "entity_id"),
        True,
    )
    print_table("Eliminations (USD; signed adjustment to the presented line)", eliminations)
    print_table(
        "Consolidated income statement 2025 (USD; income positive, expense negative)",
        consolidated_is,
    )
    print_table(
        "Consolidated balance sheet (USD)",
        pivot_columns(consolidated_bs, "period_end"),
        True,
    )
    print_table(
        "Consolidated equity roll-forward 2025 (USD)",
        pivot_columns(rollforward, "component"),
        True,
    )
    print_table("Consolidated statement of cash flows 2025 (USD)", cash_flow)
    print_table(
        "Supplemental cash flow information 2025 (USD; printed only, not saved)", supplemental
    )
    for component in ppe_rollforward["component"].unique():
        subset = ppe_rollforward.loc[ppe_rollforward["component"] == component]
        print_table(
            f"PP&E roll-forward 2025: {component} (USD)",
            pivot_columns(subset, "entity_id"),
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
    """Load the data, build all statements, check them, print and save."""
    root = Path(__file__).resolve().parent
    inputs = load_inputs(root / "data")
    validate_inputs(inputs)
    validate_cash_flow_inputs(inputs)
    balance_sheet, income_statement = translate_group(inputs)
    eliminations, consolidated_is, consolidated_bs, rollforward = consolidate(
        inputs, balance_sheet, income_statement
    )
    group_checks = pd.DataFrame(
        elimination_checks(inputs, income_statement, eliminations)
        + full_elimination_checks(inputs, balance_sheet, income_statement, eliminations)
        + statement_checks(
            inputs, income_statement, eliminations, consolidated_is, consolidated_bs, rollforward
        )
    )
    flows = group_cash_flows(inputs)
    cash_flow = build_cash_flow(inputs, flows, consolidated_is, consolidated_bs)
    ppe_rollforward = build_ppe_rollforward(inputs)
    cash_checks = pd.DataFrame(
        step_three_checks(
            inputs,
            flows,
            cash_flow,
            ppe_rollforward,
            balance_sheet,
            income_statement,
            consolidated_bs,
        )
    )
    checks = pd.concat(
        [run_checks(inputs, balance_sheet), group_checks, cash_checks], ignore_index=True
    )
    outputs = (
        ("entity_balance_sheet_usd.csv", balance_sheet),
        ("entity_income_statement_usd.csv", income_statement),
        ("eliminations.csv", eliminations),
        ("consolidated_income_statement.csv", consolidated_is),
        ("consolidated_balance_sheet.csv", consolidated_bs),
        ("equity_rollforward.csv", rollforward),
        ("consolidated_cash_flow.csv", cash_flow),
        ("ppe_rollforward_usd.csv", ppe_rollforward),
        ("checks.csv", checks),
    )
    file_names, tables = zip(*outputs)
    tables = tuple(map(clean_amounts, tables))
    supplemental = supplemental_cash_disclosures(consolidated_is, cash_flow)
    print_results(*tables, clean_amounts(supplemental))
    save_outputs(root / "output" / "turn3", tuple(zip(file_names, tables)))


if __name__ == "__main__":
    main()
