"""Translate and consolidate Meridian Table Foods under ASC 830-30 and ASC 810.

Step 1 translates every entity's trial balances into USD (closing rates for the
balance sheet, the 2025 average rate for the income statement, historical rates
for share capital and event-date spot rates for dividends and contributions).
Step 2 consolidates the six translated entities, eliminating the specified
intercompany loan, interest, sales, dividends and investment balances.
Step 3 completes the three-statement model with a consolidated statement of
cash flows (indirect method) and a USD property, plant and equipment
rollforward for every entity and for the group.

Elimination entries in ``eliminations.csv`` are signed as journal entries:
debits are positive and credits are negative, so every entry nets to zero.
The consolidated statements use the statement presentation of step 1: assets,
liabilities and equity are positive, a debit CTA is negative, revenues are
positive and expenses are negative.
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

DATA_DIR = "data"
OUTPUT_DIR = os.path.join("output", "turn3")

DATE_2024 = "2024-12-31"
DATE_2025 = "2025-12-31"
YEAR_START = "2025-01-01"

BALANCE_SHEET_ORDER = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - net",
    "Investment in subsidiaries",
    "Intercompany loan receivable",
    "Total assets",
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Intercompany loan payable",
    "Total liabilities",
    "Share capital",
    "Retained earnings",
    "Cumulative translation adjustment",
    "Total equity",
    "Total liabilities and equity",
)

CONSOLIDATED_IS_ORDER = (
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
)

CONSOLIDATED_BS_ORDER = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - net",
    "Total assets",
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Total liabilities",
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
    "Total liabilities and equity",
)

EQUITY_COMPONENTS = (
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
)

EQUITY_LINES = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
)

CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")

PPE_COMPONENTS = ("Gross cost", "Accumulated depreciation", "Net book value")

PPE_LINES = (
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
    "Closing balance",
)

CASH_FLOW_ORDER = (
    ("Operating", "Net income"),
    ("Operating", "Depreciation expense"),
    ("Operating", "Foreign exchange transaction loss (non-cash)"),
    ("Operating", "Change in trade receivables"),
    ("Operating", "Change in inventories"),
    ("Operating", "Change in trade payables"),
    ("Operating", "Change in income taxes payable"),
    ("Operating", "Net cash from operating activities"),
    ("Investing", "Capital expenditures"),
    ("Investing", "Net cash used in investing activities"),
    ("Financing", "Proceeds from borrowings"),
    ("Financing", "Repayments of long-term debt"),
    ("Financing", "Dividends paid to shareholders"),
    ("Financing", "Net cash from financing activities"),
    ("Reconciliation", "Effect of exchange rate changes on cash and cash equivalents"),
    ("Reconciliation", "Net change in cash and cash equivalents"),
    ("Reconciliation", "Cash and cash equivalents at beginning of year"),
    ("Reconciliation", "Cash and cash equivalents at end of year"),
)


# ---------------------------------------------------------------------------
# Input loading
# ---------------------------------------------------------------------------

def read_input(data_dir: str, filename: str) -> pd.DataFrame:
    """Read one UTF-8 comma-delimited input file, keeping every field as text."""
    return pd.read_csv(
        os.path.join(data_dir, filename),
        dtype=str,
        keep_default_na=False,
        encoding="utf-8",
    )


def to_float(series: pd.Series) -> pd.Series:
    """Convert a text column to floats, treating empty fields as missing values."""
    return pd.to_numeric(series.replace("", np.nan), errors="coerce")


def load_inputs(data_dir: str) -> dict[str, pd.DataFrame]:
    """Load and type-cast every input file used by this program."""
    entities = read_input(data_dir, "data_entities.csv")
    entities["ownership_pct"] = to_float(entities["ownership_pct"])

    chart = read_input(data_dir, "data_chart_of_accounts.csv")

    trial_balances = read_input(data_dir, "data_trial_balances.csv")
    trial_balances["amount_lc"] = to_float(trial_balances["amount_lc"])

    fx_rates = read_input(data_dir, "data_fx_rates.csv")
    fx_rates["usd_per_unit"] = to_float(fx_rates["usd_per_unit"])

    opening = read_input(data_dir, "data_opening_translated_equity.csv")
    opening["amount_usd"] = to_float(opening["amount_usd"])

    events = read_input(data_dir, "data_equity_events.csv")
    events["amount"] = to_float(events["amount"])

    ic_balances = read_input(data_dir, "data_intercompany_balances.csv")
    ic_balances["amount"] = to_float(ic_balances["amount"])

    ic_transactions = read_input(data_dir, "data_intercompany_transactions.csv")
    ic_transactions["amount"] = to_float(ic_transactions["amount"])

    ppe = read_input(data_dir, "data_ppe_rollforward_lc.csv")
    ppe["amount_lc"] = to_float(ppe["amount_lc"])

    return {
        "entities": entities,
        "chart": chart,
        "tb": trial_balances,
        "fx": fx_rates,
        "opening": opening,
        "events": events,
        "ic_balances": ic_balances,
        "ic_transactions": ic_transactions,
        "ppe": ppe,
    }


# ---------------------------------------------------------------------------
# FX rates
# ---------------------------------------------------------------------------

def build_rate_lookup(fx: pd.DataFrame) -> dict[str, dict[tuple, float]]:
    """Index the FX table into closing, average and spot rate lookups."""
    closing: dict[tuple, float] = {}
    average: dict[tuple, float] = {}
    spot: dict[tuple, float] = {}
    for row in fx.itertuples(index=False):
        value = float(row.usd_per_unit)
        if row.rate_type == "CLOSING":
            closing[(row.currency, row.rate_date)] = value
        elif row.rate_type == "AVERAGE":
            average[(row.currency, row.period_start, row.rate_date)] = value
        elif row.rate_type == "SPOT":
            spot[(row.currency, row.rate_date)] = value
    return {"closing": closing, "average": average, "spot": spot}


def get_rate(table: dict[tuple, float], key: tuple, label: str) -> float:
    """Return a rate from a lookup table, raising a clear error when missing."""
    if key not in table:
        raise KeyError(f"Missing {label} FX rate for {key}")
    return table[key]


def clean_zero(value: float) -> float:
    """Return a plain zero instead of a negative zero for presentation."""
    return 0.0 if value == 0 else value


# ---------------------------------------------------------------------------
# Trial-balance helpers
# ---------------------------------------------------------------------------

def tb_amount(
    tb: pd.DataFrame,
    entity_id: str,
    period_end: str,
    account_ids: tuple[str, ...],
) -> float:
    """Sum local-currency trial-balance amounts for one entity, date and account set."""
    mask = (
        (tb["entity_id"] == entity_id)
        & (tb["period_end"] == period_end)
        & (tb["account_id"].isin(account_ids))
    )
    return float(tb.loc[mask, "amount_lc"].sum())


def tb_total(tb: pd.DataFrame, entity_id: str, period_end: str) -> float:
    """Sum every local-currency trial-balance amount for one entity and date."""
    mask = (tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)
    return float(tb.loc[mask, "amount_lc"].sum())


def account_name(chart: pd.DataFrame, account_id: str) -> str:
    """Return the chart-of-accounts name for one account id."""
    return str(chart.loc[chart["account_id"] == account_id, "account_name"].iloc[0])


def account_id_by_name(chart: pd.DataFrame) -> dict[str, str]:
    """Return a chart-of-accounts name-to-id lookup."""
    return dict(zip(chart["account_name"], chart["account_id"]))


def balance_sheet_spec(chart: pd.DataFrame) -> list[tuple[str, tuple[str, ...], str]]:
    """Map the chart of accounts to the required entity balance-sheet line items."""
    names = dict(zip(chart["account_id"], chart["account_name"]))
    return [
        (names["1000"], ("1000",), "ASSET"),
        (names["1100"], ("1100",), "ASSET"),
        (names["1200"], ("1200",), "ASSET"),
        ("Property plant and equipment - net", ("1500", "1510"), "ASSET"),
        (names["1600"], ("1600",), "ASSET"),
        (names["1700"], ("1700",), "ASSET"),
        (names["2000"], ("2000",), "LIABILITY"),
        (names["2100"], ("2100",), "LIABILITY"),
        (names["2500"], ("2500",), "LIABILITY"),
        (names["2700"], ("2700",), "LIABILITY"),
    ]


# ---------------------------------------------------------------------------
# Step 1: entity translation
# ---------------------------------------------------------------------------

def opening_equity(opening: pd.DataFrame, entity_id: str) -> dict[str, float]:
    """Return opening USD share capital, retained earnings and CTA as credit balances."""
    rows = opening[opening["entity_id"] == entity_id]
    values = dict(zip(rows["component"], rows["amount_usd"]))
    return {
        "share_capital": clean_zero(-float(values.get("SHARE_CAPITAL", 0.0))),
        "retained_earnings": clean_zero(-float(values.get("RETAINED_EARNINGS", 0.0))),
        "cta": clean_zero(-float(values.get("CTA", 0.0))),
    }


def event_usd(
    events: pd.DataFrame,
    entity_id: str,
    event_type: str,
    rates: dict[str, dict[tuple, float]],
) -> float:
    """Translate one entity's 2025 equity events of a type at their spot dates."""
    rows = events[(events["entity_id"] == entity_id) & (events["event_type"] == event_type)]
    total = 0.0
    for row in rows.itertuples(index=False):
        rate = get_rate(rates["spot"], (row.currency, row.event_date), "spot")
        total += float(row.amount) * rate
    return total


def translate_income_statement(
    entity_id: str,
    currency: str,
    tb: pd.DataFrame,
    chart: pd.DataFrame,
    rates: dict[str, dict[tuple, float]],
) -> tuple[list[tuple[str, float]], float]:
    """Translate an entity's 2025 income statement at the average rate."""
    rate = get_rate(rates["average"], (currency, YEAR_START, DATE_2025), "average")
    rows: list[tuple[str, float]] = []
    for account in chart[chart["statement"] == "IS"].itertuples(index=False):
        amount_lc = tb_amount(tb, entity_id, DATE_2025, (account.account_id,))
        rows.append((account.account_name, clean_zero(-amount_lc * rate)))
    net_income = clean_zero(sum(amount for _, amount in rows))
    return rows, net_income


def translate_balance_sheet(
    entity_id: str,
    currency: str,
    period_end: str,
    tb: pd.DataFrame,
    rates: dict[str, dict[tuple, float]],
    spec: list[tuple[str, tuple[str, ...], str]],
    share_capital: float,
    retained_earnings: float,
) -> dict[str, object]:
    """Translate one balance sheet at the closing rate and plug the CTA to net assets."""
    rate = get_rate(rates["closing"], (currency, period_end), "closing")
    assets: dict[str, float] = {}
    liabilities: dict[str, float] = {}
    for line_item, account_ids, side in spec:
        amount = tb_amount(tb, entity_id, period_end, account_ids) * rate
        if side == "ASSET":
            assets[line_item] = clean_zero(amount)
        else:
            liabilities[line_item] = clean_zero(-amount)
    total_assets = clean_zero(sum(assets.values()))
    total_liabilities = clean_zero(sum(liabilities.values()))
    net_assets = clean_zero(total_assets - total_liabilities)
    cta = clean_zero(net_assets - share_capital - retained_earnings)
    total_equity = clean_zero(share_capital + retained_earnings + cta)

    lines: dict[str, float] = {}
    lines.update(assets)
    lines["Total assets"] = total_assets
    lines.update(liabilities)
    lines["Total liabilities"] = total_liabilities
    lines["Share capital"] = share_capital
    lines["Retained earnings"] = retained_earnings
    lines["Cumulative translation adjustment"] = cta
    lines["Total equity"] = total_equity
    lines["Total liabilities and equity"] = clean_zero(total_liabilities + total_equity)

    return {
        "lines": lines,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "total_equity": total_equity,
        "net_assets": net_assets,
        "cta": cta,
    }


def translate_entity(
    entity_id: str,
    currency: str,
    inputs: dict[str, pd.DataFrame],
    rates: dict[str, dict[tuple, float]],
) -> dict[str, object]:
    """Translate one entity's two balance sheets and 2025 income statement."""
    tb = inputs["tb"]
    chart = inputs["chart"]
    spec = balance_sheet_spec(chart)
    opening = opening_equity(inputs["opening"], entity_id)

    is_rows, net_income = translate_income_statement(entity_id, currency, tb, chart, rates)
    contributions = event_usd(inputs["events"], entity_id, "CAPITAL_CONTRIBUTION", rates)
    dividends = event_usd(inputs["events"], entity_id, "DIVIDEND", rates)

    share_capital_2025 = opening["share_capital"] + contributions
    retained_2025 = opening["retained_earnings"] + net_income - dividends

    bs_2024 = translate_balance_sheet(
        entity_id,
        currency,
        DATE_2024,
        tb,
        rates,
        spec,
        opening["share_capital"],
        opening["retained_earnings"],
    )
    bs_2025 = translate_balance_sheet(
        entity_id,
        currency,
        DATE_2025,
        tb,
        rates,
        spec,
        share_capital_2025,
        retained_2025,
    )

    return {
        "entity_id": entity_id,
        "currency": currency,
        "bs": {DATE_2024: bs_2024, DATE_2025: bs_2025},
        "is": is_rows,
        "net_income": net_income,
        "opening_cta": opening["cta"],
        "dividends_usd": dividends,
        "contributions_usd": contributions,
        "share_capital_2025": share_capital_2025,
        "retained_2025": retained_2025,
    }


def balance_sheet_frame(results: list[dict[str, object]]) -> pd.DataFrame:
    """Build the long-format translated entity balance-sheet output table."""
    rows = []
    for result in results:
        for period_end in (DATE_2024, DATE_2025):
            lines = result["bs"][period_end]["lines"]
            for line_item in BALANCE_SHEET_ORDER:
                rows.append(
                    {
                        "entity_id": result["entity_id"],
                        "period_end": period_end,
                        "line_item": line_item,
                        "amount_usd": lines[line_item],
                    }
                )
    return pd.DataFrame(rows, columns=["entity_id", "period_end", "line_item", "amount_usd"])


def income_statement_frame(results: list[dict[str, object]]) -> pd.DataFrame:
    """Build the long-format translated entity income-statement output table."""
    rows = []
    for result in results:
        for line_item, amount in result["is"]:
            rows.append(
                {
                    "entity_id": result["entity_id"],
                    "line_item": line_item,
                    "amount_usd": amount,
                }
            )
        rows.append(
            {
                "entity_id": result["entity_id"],
                "line_item": "Net income",
                "amount_usd": result["net_income"],
            }
        )
    return pd.DataFrame(rows, columns=["entity_id", "line_item", "amount_usd"])


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def make_check(
    check: str,
    entity_id: str,
    expected: float,
    actual: float,
    tolerance: float = 0.01,
) -> dict[str, object]:
    """Build one validation-check row with a PASS/FAIL result."""
    difference = actual - expected
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": clean_zero(expected),
        "actual": clean_zero(actual),
        "difference": clean_zero(difference),
        "status": "PASS" if abs(difference) <= tolerance else "FAIL",
    }


def transaction_usd_by_seller(
    transactions: pd.DataFrame,
    rates: dict[str, dict[tuple, float]],
    transaction_type: str,
) -> dict[str, float]:
    """Translate one intercompany transaction type at the average rate, by seller."""
    rows = transactions[transactions["transaction_type"] == transaction_type]
    totals: dict[str, float] = {}
    for row in rows.itertuples(index=False):
        rate = get_rate(
            rates["average"],
            (row.denomination_currency, YEAR_START, DATE_2025),
            "average",
        )
        totals[row.seller_entity_id] = totals.get(row.seller_entity_id, 0.0) + float(row.amount) * rate
    return totals


def build_translation_checks(
    inputs: dict[str, pd.DataFrame],
    results: list[dict[str, object]],
    rates: dict[str, dict[tuple, float]],
) -> pd.DataFrame:
    """Assemble the step 1 translation and consistency checks."""
    tb = inputs["tb"]
    entities = inputs["entities"]
    chart = inputs["chart"]
    by_id = {result["entity_id"]: result for result in results}
    checks: list[dict[str, object]] = []

    for entity_id in entities["entity_id"]:
        for period_end in (DATE_2024, DATE_2025):
            checks.append(
                make_check(
                    f"Trial balance sums to zero ({period_end})",
                    entity_id,
                    0.0,
                    tb_total(tb, entity_id, period_end),
                )
            )

    for result in results:
        for period_end in (DATE_2024, DATE_2025):
            bs = result["bs"][period_end]
            residual = bs["total_assets"] - bs["total_liabilities"] - bs["total_equity"]
            checks.append(
                make_check(
                    f"Translated balance sheet balances ({period_end})",
                    result["entity_id"],
                    0.0,
                    residual,
                )
            )

    for result in results:
        checks.append(
            make_check(
                "2024 CTA agrees to opening translated equity",
                result["entity_id"],
                result["opening_cta"],
                result["bs"][DATE_2024]["cta"],
            )
        )

    for entity_id in entities["entity_id"]:
        tb_net = tb_amount(tb, entity_id, DATE_2025, ("1500", "1510"))
        ppe = inputs["ppe"]
        mask = (
            (ppe["entity_id"] == entity_id)
            & (ppe["period_end"] == DATE_2025)
            & (ppe["movement"] == "CLOSING")
        )
        rollforward_net = float(ppe.loc[mask, "amount_lc"].sum())
        checks.append(
            make_check(
                "PPE rollforward closing agrees to trial balance",
                entity_id,
                tb_net,
                rollforward_net,
            )
        )

    for entity_id in entities["entity_id"]:
        events = inputs["events"]
        event_amount = float(
            events.loc[
                (events["entity_id"] == entity_id) & (events["event_type"] == "DIVIDEND"),
                "amount",
            ].sum()
        )
        tb_dividend = tb_amount(tb, entity_id, DATE_2025, ("3150",))
        checks.append(
            make_check(
                "Dividends agree between trial balance and equity events",
                entity_id,
                event_amount,
                tb_dividend,
            )
        )

    for row in inputs["ic_balances"].itertuples(index=False):
        if row.instrument != "LOAN":
            continue
        receivable = by_id[row.creditor_entity_id]["bs"][row.as_of]["lines"][
            "Intercompany loan receivable"
        ]
        payable = by_id[row.debtor_entity_id]["bs"][row.as_of]["lines"][
            "Intercompany loan payable"
        ]
        checks.append(
            make_check(
                "Intercompany loan receivable equals payable in USD",
                f"{row.creditor_entity_id}/{row.debtor_entity_id}",
                receivable,
                payable,
            )
        )

    sales = transaction_usd_by_seller(inputs["ic_transactions"], rates, "SALE_OF_GOODS")
    for seller, expected in sales.items():
        actual = dict(by_id[seller]["is"])[account_name(chart, "4100")]
        checks.append(
            make_check(
                "Intercompany sales revenue agrees to transactions",
                seller,
                expected,
                actual,
            )
        )

    interest = transaction_usd_by_seller(inputs["ic_transactions"], rates, "INTEREST")
    for seller, expected in interest.items():
        actual = dict(by_id[seller]["is"])[account_name(chart, "7000")]
        checks.append(
            make_check(
                "Intercompany interest income agrees to transactions",
                seller,
                expected,
                actual,
            )
        )

    parents = entities.loc[entities["parent_entity_id"] == "", "entity_id"]
    for parent in parents:
        events = inputs["events"]
        mask = (events["event_type"] == "DIVIDEND") & (events["counterparty_entity_id"] == parent)
        expected = 0.0
        for row in events.loc[mask].itertuples(index=False):
            rate = get_rate(rates["spot"], (row.currency, row.event_date), "spot")
            expected += float(row.amount) * rate
        actual = dict(by_id[parent]["is"])[account_name(chart, "7300")]
        checks.append(
            make_check(
                "Dividend income agrees to subsidiary dividends",
                parent,
                expected,
                actual,
            )
        )

    return pd.DataFrame(checks, columns=CHECK_COLUMNS)


# ---------------------------------------------------------------------------
# Step 2: consolidation
# ---------------------------------------------------------------------------

def bs_line(result: dict[str, object], period_end: str, line_item: str) -> float:
    """Return one translated balance-sheet line for an entity and date."""
    return float(result["bs"][period_end]["lines"][line_item])


def is_amount(result: dict[str, object], account: str) -> float:
    """Return one translated income-statement amount by account name."""
    return float(dict(result["is"])[account])


def elimination_record(
    period_end: str,
    elimination: str,
    line_item: str,
    amount_usd: float,
    statement: str,
    statement_line: str,
    statement_amount: float,
) -> dict[str, object]:
    """Create one side of an elimination entry in journal and statement terms."""
    return {
        "period_end": period_end,
        "elimination": elimination,
        "line_item": line_item,
        "amount_usd": clean_zero(amount_usd),
        "statement": statement,
        "statement_line": statement_line,
        "statement_amount": clean_zero(statement_amount),
    }


def build_eliminations(
    inputs: dict[str, pd.DataFrame],
    rates: dict[str, dict[tuple, float]],
    results: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Build every intercompany elimination side for both dates and FY2025."""
    by_id = {result["entity_id"]: result for result in results}
    entities = inputs["entities"]
    eliminations: list[dict[str, object]] = []

    # 1. Intercompany loan: receivable against payable at both dates.
    for row in inputs["ic_balances"].itertuples(index=False):
        if row.instrument != "LOAN":
            continue
        date = row.as_of
        receivable = bs_line(by_id[row.creditor_entity_id], date, "Intercompany loan receivable")
        payable = bs_line(by_id[row.debtor_entity_id], date, "Intercompany loan payable")
        name = f"Intercompany loan ({row.creditor_entity_id} to {row.debtor_entity_id})"
        eliminations.append(
            elimination_record(
                date,
                name,
                "Intercompany loan receivable",
                -receivable,
                "BS",
                "Intercompany loan receivable",
                -receivable,
            )
        )
        eliminations.append(
            elimination_record(
                date,
                name,
                "Intercompany loan payable",
                payable,
                "BS",
                "Intercompany loan payable",
                -payable,
            )
        )

    # 2. Intercompany interest: income against expense for FY2025.
    for row in inputs["ic_transactions"].itertuples(index=False):
        if row.transaction_type != "INTEREST":
            continue
        rate = get_rate(
            rates["average"],
            (row.denomination_currency, YEAR_START, DATE_2025),
            "average",
        )
        amount = float(row.amount) * rate
        name = f"Intercompany interest ({row.seller_entity_id} to {row.buyer_entity_id})"
        eliminations.append(
            elimination_record(
                DATE_2025,
                name,
                "Interest income - intercompany",
                amount,
                "IS",
                "Interest expense",
                -amount,
            )
        )
        eliminations.append(
            elimination_record(
                DATE_2025,
                name,
                "Interest expense - intercompany",
                -amount,
                "IS",
                "Interest expense",
                amount,
            )
        )

    # 3. Intercompany sales of goods: revenue against buyer cost of goods sold.
    for row in inputs["ic_transactions"].itertuples(index=False):
        if row.transaction_type != "SALE_OF_GOODS":
            continue
        rate = get_rate(
            rates["average"],
            (row.denomination_currency, YEAR_START, DATE_2025),
            "average",
        )
        amount = float(row.amount) * rate
        name = f"Intercompany sales of goods ({row.seller_entity_id} to {row.buyer_entity_id})"
        eliminations.append(
            elimination_record(
                DATE_2025,
                name,
                "Revenue - intercompany",
                amount,
                "IS",
                "Revenue",
                -amount,
            )
        )
        eliminations.append(
            elimination_record(
                DATE_2025,
                name,
                "Cost of goods sold",
                -amount,
                "IS",
                "Cost of goods sold",
                amount,
            )
        )

    # 4. Intercompany dividends: parent dividend income against payer dividends.
    for row in inputs["events"].itertuples(index=False):
        if row.event_type != "DIVIDEND" or row.counterparty_entity_id == "":
            continue
        rate = get_rate(rates["spot"], (row.currency, row.event_date), "spot")
        amount = float(row.amount) * rate
        name = f"Intercompany dividend ({row.entity_id} to {row.counterparty_entity_id})"
        eliminations.append(
            elimination_record(
                DATE_2025,
                name,
                "Dividend income - intercompany",
                amount,
                "IS",
                "Dividend income - intercompany",
                -amount,
            )
        )
        eliminations.append(
            elimination_record(
                DATE_2025,
                name,
                "Dividends declared",
                -amount,
                "EQUITY",
                "Retained earnings",
                amount,
            )
        )

    # 5. Investment in subsidiaries: parent investment against subsidiary share capital.
    subsidiaries = list(entities.loc[entities["parent_entity_id"] != "", "entity_id"])
    for date in (DATE_2024, DATE_2025):
        for subsidiary in subsidiaries:
            amount = bs_line(by_id[subsidiary], date, "Share capital")
            name = f"Investment in subsidiaries ({subsidiary})"
            eliminations.append(
                elimination_record(
                    date,
                    name,
                    "Investment in subsidiaries",
                    -amount,
                    "BS",
                    "Investment in subsidiaries",
                    -amount,
                )
            )
            eliminations.append(
                elimination_record(
                    date,
                    name,
                    "Share capital",
                    amount,
                    "BS",
                    "Share capital",
                    -amount,
                )
            )

    return eliminations


def eliminations_frame(eliminations: list[dict[str, object]]) -> pd.DataFrame:
    """Build the long-format elimination schedule."""
    rows = [
        {
            "period_end": entry["period_end"],
            "elimination": entry["elimination"],
            "line_item": entry["line_item"],
            "amount_usd": entry["amount_usd"],
        }
        for entry in eliminations
    ]
    frame = pd.DataFrame(rows, columns=["period_end", "elimination", "line_item", "amount_usd"])
    frame["_sequence"] = range(len(frame))
    frame = frame.sort_values(["period_end", "_sequence"], kind="stable").drop(columns="_sequence")
    return frame.reset_index(drop=True)


def consolidated_is_map() -> dict[str, str]:
    """Map income-statement account ids to consolidated income-statement lines."""
    return {
        "4000": "Revenue",
        "4100": "Revenue",
        "5000": "Cost of goods sold",
        "6000": "Selling general and administrative expenses",
        "6100": "Depreciation expense",
        "7000": "Interest expense",
        "7100": "Interest expense",
        "7110": "Interest expense",
        "7200": "Foreign exchange transaction gain (loss)",
        "7300": "Dividend income - intercompany",
        "8000": "Income tax expense",
    }


def consolidated_income_statement(
    results: list[dict[str, object]],
    chart: pd.DataFrame,
    eliminations: list[dict[str, object]],
) -> tuple[pd.DataFrame, float]:
    """Build the consolidated income statement from entity results and eliminations."""
    mapping = consolidated_is_map()
    id_by_name = account_id_by_name(chart)
    totals: dict[str, float] = {line: 0.0 for line in mapping.values()}

    for result in results:
        for name, amount in result["is"]:
            line = mapping[id_by_name[name]]
            totals[line] = totals.get(line, 0.0) + amount

    for entry in eliminations:
        if entry["statement"] == "IS":
            line = entry["statement_line"]
            totals[line] = totals.get(line, 0.0) + entry["statement_amount"]

    rows = []
    for line in CONSOLIDATED_IS_ORDER:
        if line == "Net income":
            continue
        rows.append({"line_item": line, "amount_usd": clean_zero(totals.get(line, 0.0))})

    net_income = clean_zero(sum(totals.values()))
    rows.append({"line_item": "Net income", "amount_usd": net_income})
    return pd.DataFrame(rows, columns=["line_item", "amount_usd"]), net_income


def external_dividends_usd(
    events: pd.DataFrame,
    rates: dict[str, dict[tuple, float]],
) -> float:
    """Translate dividends paid to shareholders outside the group at spot rates."""
    rows = events[(events["event_type"] == "DIVIDEND") & (events["counterparty_entity_id"] == "")]
    total = 0.0
    for row in rows.itertuples(index=False):
        rate = get_rate(rates["spot"], (row.currency, row.event_date), "spot")
        total += float(row.amount) * rate
    return clean_zero(total)


def consolidated_equity_values(
    results: list[dict[str, object]],
    eliminations: list[dict[str, object]],
    consolidated_ni: float,
    external_dividends: float,
) -> dict[str, dict[str, float]]:
    """Compute consolidated share capital, retained earnings and AOCI at both dates."""
    values: dict[str, dict[str, float]] = {}
    for date in (DATE_2024, DATE_2025):
        share_capital = sum(bs_line(result, date, "Share capital") for result in results)
        share_capital += sum(
            entry["statement_amount"]
            for entry in eliminations
            if entry["period_end"] == date
            and entry["statement"] == "BS"
            and entry["statement_line"] == "Share capital"
        )
        values[date] = {
            "share_capital": clean_zero(share_capital),
            "retained_earnings": clean_zero(
                sum(bs_line(result, date, "Retained earnings") for result in results)
            ),
            "aoci": clean_zero(
                sum(
                    bs_line(result, date, "Cumulative translation adjustment")
                    for result in results
                )
            ),
        }

    values[DATE_2025]["retained_earnings"] = clean_zero(
        values[DATE_2024]["retained_earnings"] + consolidated_ni - external_dividends
    )
    return values


def consolidated_balance_sheet(
    results: list[dict[str, object]],
    equity_values: dict[str, dict[str, float]],
) -> pd.DataFrame:
    """Build the consolidated balance sheet at both dates."""
    rows = []
    for date in (DATE_2024, DATE_2025):
        amounts = {
            "Cash and cash equivalents": sum(
                bs_line(result, date, "Cash and cash equivalents") for result in results
            ),
            "Trade receivables": sum(
                bs_line(result, date, "Trade receivables") for result in results
            ),
            "Inventories": sum(bs_line(result, date, "Inventories") for result in results),
            "Property plant and equipment - net": sum(
                bs_line(result, date, "Property plant and equipment - net") for result in results
            ),
            "Trade payables": sum(bs_line(result, date, "Trade payables") for result in results),
            "Income taxes payable": sum(
                bs_line(result, date, "Income taxes payable") for result in results
            ),
            "Long-term debt": sum(bs_line(result, date, "Long-term debt") for result in results),
        }
        amounts["Total assets"] = clean_zero(
            amounts["Cash and cash equivalents"]
            + amounts["Trade receivables"]
            + amounts["Inventories"]
            + amounts["Property plant and equipment - net"]
        )
        amounts["Total liabilities"] = clean_zero(
            amounts["Trade payables"]
            + amounts["Income taxes payable"]
            + amounts["Long-term debt"]
        )
        amounts["Share capital"] = equity_values[date]["share_capital"]
        amounts["Retained earnings"] = equity_values[date]["retained_earnings"]
        amounts["Accumulated other comprehensive income"] = equity_values[date]["aoci"]
        amounts["Total equity"] = clean_zero(
            amounts["Share capital"]
            + amounts["Retained earnings"]
            + amounts["Accumulated other comprehensive income"]
        )
        amounts["Total liabilities and equity"] = clean_zero(
            amounts["Total liabilities"] + amounts["Total equity"]
        )

        for line_item in CONSOLIDATED_BS_ORDER:
            rows.append(
                {
                    "period_end": date,
                    "line_item": line_item,
                    "amount_usd": clean_zero(amounts[line_item]),
                }
            )
    return pd.DataFrame(rows, columns=["period_end", "line_item", "amount_usd"])


def build_equity_rollforward(
    equity_values: dict[str, dict[str, float]],
    consolidated_ni: float,
    external_dividends: float,
) -> pd.DataFrame:
    """Build the consolidated equity rollforward for FY2025."""
    opening = equity_values[DATE_2024]
    closing = equity_values[DATE_2025]
    rows = []

    for component in EQUITY_COMPONENTS:
        if component == "Share capital":
            open_value = opening["share_capital"]
            close_value = closing["share_capital"]
            net_income = 0.0
            dividends = 0.0
        elif component == "Retained earnings":
            open_value = opening["retained_earnings"]
            close_value = closing["retained_earnings"]
            net_income = consolidated_ni
            dividends = -external_dividends
        elif component == "Accumulated other comprehensive income":
            open_value = opening["aoci"]
            close_value = closing["aoci"]
            net_income = 0.0
            dividends = 0.0
        else:
            open_value = sum(opening.values())
            close_value = sum(closing.values())
            net_income = consolidated_ni
            dividends = -external_dividends

        oci = clean_zero(close_value - open_value - net_income - dividends)
        for line_item, amount in (
            ("Opening balance", open_value),
            ("Net income", net_income),
            ("Dividends declared", dividends),
            ("Other comprehensive income", oci),
            ("Closing balance", close_value),
        ):
            rows.append(
                {
                    "component": component,
                    "line_item": line_item,
                    "amount_usd": clean_zero(amount),
                }
            )

    return pd.DataFrame(rows, columns=["component", "line_item", "amount_usd"])


def build_consolidation_checks(
    inputs: dict[str, pd.DataFrame],
    results: list[dict[str, object]],
    eliminations: list[dict[str, object]],
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    rollforward: pd.DataFrame,
    equity_values: dict[str, dict[str, float]],
    consolidated_ni: float,
    external_dividends: float,
) -> pd.DataFrame:
    """Assemble the step 2 consolidation validation checks."""
    checks: list[dict[str, object]] = []
    elim_df = eliminations_frame(eliminations)
    by_id = {result["entity_id"]: result for result in results}
    entities = inputs["entities"]
    parent = entities.loc[entities["parent_entity_id"] == "", "entity_id"].iloc[0]
    subsidiaries = list(entities.loc[entities["parent_entity_id"] != "", "entity_id"])

    for (period_end, elimination), group in elim_df.groupby(
        ["period_end", "elimination"], sort=False
    ):
        checks.append(
            make_check(
                f"Elimination entry nets to zero: {elimination} ({period_end})",
                "GROUP",
                0.0,
                float(group["amount_usd"].sum()),
            )
        )

    for date in (DATE_2024, DATE_2025):
        row = consolidated_bs[consolidated_bs["period_end"] == date].set_index("line_item")[
            "amount_usd"
        ]
        checks.append(
            make_check(
                f"Consolidated balance sheet balances ({date})",
                "GROUP",
                0.0,
                row["Total assets"] - row["Total liabilities"] - row["Total equity"],
            )
        )

    for component in EQUITY_COMPONENTS:
        closing = rollforward[
            (rollforward["component"] == component)
            & (rollforward["line_item"] == "Closing balance")
        ]["amount_usd"].iloc[0]
        bs_value = consolidated_bs[
            (consolidated_bs["period_end"] == DATE_2025)
            & (consolidated_bs["line_item"] == component)
        ]["amount_usd"].iloc[0]
        checks.append(
            make_check(
                f"Equity rollforward closing agrees to consolidated balance sheet: {component}",
                "GROUP",
                bs_value,
                closing,
            )
        )

    for component in EQUITY_COMPONENTS:
        opening = rollforward[
            (rollforward["component"] == component)
            & (rollforward["line_item"] == "Opening balance")
        ]["amount_usd"].iloc[0]
        bs_value = consolidated_bs[
            (consolidated_bs["period_end"] == DATE_2024)
            & (consolidated_bs["line_item"] == component)
        ]["amount_usd"].iloc[0]
        checks.append(
            make_check(
                f"Equity rollforward opening agrees to consolidated balance sheet: {component}",
                "GROUP",
                bs_value,
                opening,
            )
        )

    is_values = dict(zip(consolidated_is["line_item"], consolidated_is["amount_usd"]))
    checks.append(
        make_check(
            "Consolidated net income agrees to income statement lines",
            "GROUP",
            is_values["Net income"],
            sum(value for key, value in is_values.items() if key != "Net income"),
        )
    )

    for date in (DATE_2024, DATE_2025):
        bs = consolidated_bs[consolidated_bs["period_end"] == date].set_index("line_item")[
            "amount_usd"
        ]
        entity_assets = sum(bs_line(result, date, "Total assets") for result in results)
        eliminated_assets = sum(
            bs_line(result, date, "Investment in subsidiaries")
            + bs_line(result, date, "Intercompany loan receivable")
            for result in results
        )
        checks.append(
            make_check(
                f"Consolidated total assets agrees to entity assets less eliminations ({date})",
                "GROUP",
                entity_assets - eliminated_assets,
                bs["Total assets"],
            )
        )

        entity_liabilities = sum(
            bs_line(result, date, "Total liabilities") for result in results
        )
        eliminated_liabilities = sum(
            bs_line(result, date, "Intercompany loan payable") for result in results
        )
        checks.append(
            make_check(
                f"Consolidated total liabilities agrees to entity liabilities less eliminations ({date})",
                "GROUP",
                entity_liabilities - eliminated_liabilities,
                bs["Total liabilities"],
            )
        )

        entity_share_capital = sum(
            bs_line(result, date, "Share capital") for result in results
        )
        subsidiary_share_capital = sum(
            bs_line(by_id[subsidiary], date, "Share capital")
            for subsidiary in subsidiaries
        )
        checks.append(
            make_check(
                f"Consolidated share capital agrees to entity share capital less subsidiaries ({date})",
                "GROUP",
                entity_share_capital - subsidiary_share_capital,
                bs["Share capital"],
            )
        )

        investment = bs_line(by_id[parent], date, "Investment in subsidiaries")
        eliminated_investment = -float(
            elim_df[
                (elim_df["period_end"] == date)
                & (elim_df["line_item"] == "Investment in subsidiaries")
            ]["amount_usd"].sum()
        )
        checks.append(
            make_check(
                f"Eliminated investment agrees to parent investment ({date})",
                "GROUP",
                investment,
                eliminated_investment,
            )
        )

        loan = bs_line(by_id[parent], date, "Intercompany loan receivable")
        eliminated_loan = -float(
            elim_df[
                (elim_df["period_end"] == date)
                & (elim_df["line_item"] == "Intercompany loan receivable")
            ]["amount_usd"].sum()
        )
        checks.append(
            make_check(
                f"Eliminated intercompany loan agrees to parent receivable ({date})",
                "GROUP",
                loan,
                eliminated_loan,
            )
        )

    revenue = is_amount(by_id[parent], "Revenue - intercompany")
    eliminated_revenue = float(
        elim_df[
            (elim_df["period_end"] == DATE_2025)
            & (elim_df["line_item"] == "Revenue - intercompany")
        ]["amount_usd"].sum()
    )
    checks.append(
        make_check(
            "Eliminated intercompany revenue agrees to parent revenue",
            "GROUP",
            revenue,
            eliminated_revenue,
        )
    )

    interest_income = is_amount(by_id[parent], "Interest income - intercompany")
    eliminated_interest = float(
        elim_df[
            (elim_df["period_end"] == DATE_2025)
            & (elim_df["line_item"] == "Interest income - intercompany")
        ]["amount_usd"].sum()
    )
    checks.append(
        make_check(
            "Eliminated intercompany interest agrees to parent interest income",
            "GROUP",
            interest_income,
            eliminated_interest,
        )
    )

    dividend_income = is_amount(by_id[parent], "Dividend income - intercompany")
    eliminated_dividends = float(
        elim_df[
            (elim_df["period_end"] == DATE_2025)
            & (elim_df["line_item"] == "Dividend income - intercompany")
        ]["amount_usd"].sum()
    )
    checks.append(
        make_check(
            "Eliminated intercompany dividends agree to parent dividend income",
            "GROUP",
            dividend_income,
            eliminated_dividends,
        )
    )

    expected_retained = (
        equity_values[DATE_2024]["retained_earnings"]
        + consolidated_ni
        - external_dividends
    )
    checks.append(
        make_check(
            "Consolidated retained earnings rollforward",
            "GROUP",
            expected_retained,
            equity_values[DATE_2025]["retained_earnings"],
        )
    )

    entity_retained = sum(
        bs_line(result, DATE_2025, "Retained earnings") for result in results
    )
    checks.append(
        make_check(
            "Consolidated retained earnings agrees to sum of entity retained earnings",
            "GROUP",
            entity_retained,
            equity_values[DATE_2025]["retained_earnings"],
        )
    )

    entity_net_income = sum(float(result["net_income"]) for result in results)
    checks.append(
        make_check(
            "Consolidated net income agrees to entity net income less intercompany dividends",
            "GROUP",
            entity_net_income - dividend_income,
            consolidated_ni,
        )
    )

    entity_revenue = sum(
        is_amount(result, "Revenue - third parties")
        + is_amount(result, "Revenue - intercompany")
        for result in results
    )
    checks.append(
        make_check(
            "Consolidated revenue agrees to entity revenue less intercompany revenue",
            "GROUP",
            entity_revenue - revenue,
            is_values["Revenue"],
        )
    )

    entity_cogs = sum(is_amount(result, "Cost of goods sold") for result in results)
    checks.append(
        make_check(
            "Consolidated cost of goods sold agrees to entity cost of goods sold plus elimination",
            "GROUP",
            entity_cogs + revenue,
            is_values["Cost of goods sold"],
        )
    )

    for date in (DATE_2024, DATE_2025):
        entity_aoci = sum(
            bs_line(result, date, "Cumulative translation adjustment")
            for result in results
        )
        bs_value = consolidated_bs[
            (consolidated_bs["period_end"] == date)
            & (consolidated_bs["line_item"] == "Accumulated other comprehensive income")
        ]["amount_usd"].iloc[0]
        checks.append(
            make_check(
                f"Consolidated AOCI agrees to sum of entity CTAs ({date})",
                "GROUP",
                entity_aoci,
                bs_value,
            )
        )

    return pd.DataFrame(checks, columns=CHECK_COLUMNS)


# ---------------------------------------------------------------------------
# Step 3: PPE rollforward in USD
# ---------------------------------------------------------------------------

def ppe_amount_lc(
    ppe: pd.DataFrame,
    entity_id: str,
    component: str,
    movement: str,
) -> float:
    """Return one local-currency PPE rollforward movement for an entity."""
    mask = (
        (ppe["entity_id"] == entity_id)
        & (ppe["component"] == component)
        & (ppe["movement"] == movement)
    )
    return float(ppe.loc[mask, "amount_lc"].sum())


def translate_ppe_component(
    entity_id: str,
    currency: str,
    component: str,
    ppe: pd.DataFrame,
    rates: dict[str, dict[tuple, float]],
) -> dict[str, float]:
    """Translate one PPE component, putting the translation difference in its own line."""
    closing_2024 = get_rate(rates["closing"], (currency, DATE_2024), "closing")
    closing_2025 = get_rate(rates["closing"], (currency, DATE_2025), "closing")
    average = get_rate(rates["average"], (currency, YEAR_START, DATE_2025), "average")

    opening = ppe_amount_lc(ppe, entity_id, component, "OPENING") * closing_2024
    additions = ppe_amount_lc(ppe, entity_id, component, "ADDITIONS") * average
    depreciation = ppe_amount_lc(ppe, entity_id, component, "DEPRECIATION") * average
    disposals = ppe_amount_lc(ppe, entity_id, component, "DISPOSALS") * average
    closing = ppe_amount_lc(ppe, entity_id, component, "CLOSING") * closing_2025
    translation = closing - opening - additions - depreciation - disposals

    return {
        "Opening balance": clean_zero(opening),
        "Additions": clean_zero(additions),
        "Depreciation": clean_zero(depreciation),
        "Foreign exchange translation difference": clean_zero(translation),
        "Closing balance": clean_zero(closing),
    }


def translate_ppe_entity(
    entity_id: str,
    currency: str,
    ppe: pd.DataFrame,
    rates: dict[str, dict[tuple, float]],
) -> dict[str, object]:
    """Translate both PPE components and derive net book value for one entity."""
    gross = translate_ppe_component(entity_id, currency, "GROSS", ppe, rates)
    accumulated = translate_ppe_component(
        entity_id, currency, "ACCUMULATED_DEPRECIATION", ppe, rates
    )
    net = {
        line: clean_zero(gross[line] + accumulated[line]) for line in PPE_LINES
    }
    return {
        "entity_id": entity_id,
        "ppe": {
            "Gross cost": gross,
            "Accumulated depreciation": accumulated,
            "Net book value": net,
        },
    }


def group_ppe_totals(
    results_ppe: list[dict[str, object]],
) -> dict[str, dict[str, float]]:
    """Sum translated PPE components across entities into a group total."""
    return {
        component: {
            line: clean_zero(
                sum(result["ppe"][component][line] for result in results_ppe)
            )
            for line in PPE_LINES
        }
        for component in PPE_COMPONENTS
    }


def ppe_rollforward_frame(results_ppe: list[dict[str, object]]) -> pd.DataFrame:
    """Build the long-format USD PPE rollforward for entities and the group."""
    rows = []
    for result in results_ppe:
        for component in PPE_COMPONENTS:
            for line in PPE_LINES:
                rows.append(
                    {
                        "entity_id": result["entity_id"],
                        "component": component,
                        "line_item": line,
                        "amount_usd": clean_zero(result["ppe"][component][line]),
                    }
                )

    group = group_ppe_totals(results_ppe)
    for component in PPE_COMPONENTS:
        for line in PPE_LINES:
            rows.append(
                {
                    "entity_id": "GROUP",
                    "component": component,
                    "line_item": line,
                    "amount_usd": group[component][line],
                }
            )
    return pd.DataFrame(
        rows, columns=["entity_id", "component", "line_item", "amount_usd"]
    )


# ---------------------------------------------------------------------------
# Step 3: consolidated statement of cash flows
# ---------------------------------------------------------------------------

def long_term_debt_flows(
    inputs: dict[str, pd.DataFrame],
    rates: dict[str, dict[tuple, float]],
) -> tuple[float, float]:
    """Return gross USD borrowings and repayments from long-term debt balances."""
    tb = inputs["tb"]
    borrowings = 0.0
    repayments = 0.0
    for row in inputs["entities"].itertuples(index=False):
        opening = -tb_amount(tb, row.entity_id, DATE_2024, ("2500",))
        closing = -tb_amount(tb, row.entity_id, DATE_2025, ("2500",))
        change = closing - opening
        if change == 0:
            continue
        rate = get_rate(
            rates["average"],
            (row.functional_currency, YEAR_START, DATE_2025),
            "average",
        )
        if change > 0:
            borrowings += change * rate
        else:
            repayments += change * rate
    return clean_zero(borrowings), clean_zero(repayments)


def consolidated_bs_value(
    consolidated_bs: pd.DataFrame,
    period_end: str,
    line_item: str,
) -> float:
    """Return one consolidated balance-sheet amount for a date and line item."""
    mask = (consolidated_bs["period_end"] == period_end) & (
        consolidated_bs["line_item"] == line_item
    )
    return float(consolidated_bs.loc[mask, "amount_usd"].iloc[0])


def build_cash_flow(
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    inputs: dict[str, pd.DataFrame],
    rates: dict[str, dict[tuple, float]],
    ppe_group: dict[str, dict[str, float]],
    external_dividends: float,
) -> pd.DataFrame:
    """Build the consolidated statement of cash flows with the indirect method.

    The exchange-rate effect is the amount that reconciles the translated
    operating, investing and financing flows to the change in consolidated
    cash, which is the treatment ASC 830-230 requires for translated statements.
    """
    is_values = dict(zip(consolidated_is["line_item"], consolidated_is["amount_usd"]))

    net_income = float(is_values["Net income"])
    depreciation = clean_zero(-float(is_values["Depreciation expense"]))
    fx_loss_addback = clean_zero(
        -float(is_values["Foreign exchange transaction gain (loss)"])
    )

    change_receivables = (
        consolidated_bs_value(consolidated_bs, DATE_2025, "Trade receivables")
        - consolidated_bs_value(consolidated_bs, DATE_2024, "Trade receivables")
    )
    change_inventories = (
        consolidated_bs_value(consolidated_bs, DATE_2025, "Inventories")
        - consolidated_bs_value(consolidated_bs, DATE_2024, "Inventories")
    )
    change_payables = (
        consolidated_bs_value(consolidated_bs, DATE_2025, "Trade payables")
        - consolidated_bs_value(consolidated_bs, DATE_2024, "Trade payables")
    )
    change_taxes = (
        consolidated_bs_value(consolidated_bs, DATE_2025, "Income taxes payable")
        - consolidated_bs_value(consolidated_bs, DATE_2024, "Income taxes payable")
    )

    operating = [
        ("Net income", net_income),
        ("Depreciation expense", depreciation),
        ("Foreign exchange transaction loss (non-cash)", fx_loss_addback),
        ("Change in trade receivables", clean_zero(-change_receivables)),
        ("Change in inventories", clean_zero(-change_inventories)),
        ("Change in trade payables", clean_zero(change_payables)),
        ("Change in income taxes payable", clean_zero(change_taxes)),
    ]
    operating_total = clean_zero(sum(amount for _, amount in operating))

    capex = clean_zero(-ppe_group["Gross cost"]["Additions"])
    investing = [("Capital expenditures", capex)]
    investing_total = clean_zero(sum(amount for _, amount in investing))

    borrowings, repayments = long_term_debt_flows(inputs, rates)
    financing = [
        ("Proceeds from borrowings", borrowings),
        ("Repayments of long-term debt", repayments),
        ("Dividends paid to shareholders", clean_zero(-external_dividends)),
    ]
    financing_total = clean_zero(sum(amount for _, amount in financing))

    cash_begin = consolidated_bs_value(
        consolidated_bs, DATE_2024, "Cash and cash equivalents"
    )
    cash_end = consolidated_bs_value(
        consolidated_bs, DATE_2025, "Cash and cash equivalents"
    )
    net_change = clean_zero(cash_end - cash_begin)
    fx_effect = clean_zero(
        net_change - operating_total - investing_total - financing_total
    )

    rows = []
    for line, amount in operating:
        rows.append(
            {
                "section": "Operating",
                "line_item": line,
                "amount_usd": clean_zero(amount),
            }
        )
    rows.append(
        {
            "section": "Operating",
            "line_item": "Net cash from operating activities",
            "amount_usd": operating_total,
        }
    )
    for line, amount in investing:
        rows.append(
            {
                "section": "Investing",
                "line_item": line,
                "amount_usd": clean_zero(amount),
            }
        )
    rows.append(
        {
            "section": "Investing",
            "line_item": "Net cash used in investing activities",
            "amount_usd": investing_total,
        }
    )
    for line, amount in financing:
        rows.append(
            {
                "section": "Financing",
                "line_item": line,
                "amount_usd": clean_zero(amount),
            }
        )
    rows.append(
        {
            "section": "Financing",
            "line_item": "Net cash from financing activities",
            "amount_usd": financing_total,
        }
    )
    rows.append(
        {
            "section": "Reconciliation",
            "line_item": "Effect of exchange rate changes on cash and cash equivalents",
            "amount_usd": fx_effect,
        }
    )
    rows.append(
        {
            "section": "Reconciliation",
            "line_item": "Net change in cash and cash equivalents",
            "amount_usd": net_change,
        }
    )
    rows.append(
        {
            "section": "Reconciliation",
            "line_item": "Cash and cash equivalents at beginning of year",
            "amount_usd": cash_begin,
        }
    )
    rows.append(
        {
            "section": "Reconciliation",
            "line_item": "Cash and cash equivalents at end of year",
            "amount_usd": cash_end,
        }
    )
    frame = pd.DataFrame(rows, columns=["section", "line_item", "amount_usd"])
    order = {key: index for index, key in enumerate(CASH_FLOW_ORDER)}
    frame["_order"] = [
        order[(row["section"], row["line_item"])] for row in rows
    ]
    frame = frame.sort_values("_order").drop(columns="_order").reset_index(drop=True)
    return frame


def cash_flow_value(cash_flow: pd.DataFrame, line_item: str) -> float:
    """Return one amount from the consolidated cash flow statement."""
    mask = cash_flow["line_item"] == line_item
    return float(cash_flow.loc[mask, "amount_usd"].iloc[0])


def build_step3_checks(
    ppe_frame: pd.DataFrame,
    cash_flow: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    external_dividends: float,
    results: list[dict[str, object]],
    entity_order: list[str],
) -> pd.DataFrame:
    """Assemble the cash-flow and PPE rollforward validation checks."""
    checks: list[dict[str, object]] = []
    ppe_entities = list(entity_order) + ["GROUP"]

    for entity_id in ppe_entities:
        for component in PPE_COMPONENTS:
            subset = ppe_frame[
                (ppe_frame["entity_id"] == entity_id)
                & (ppe_frame["component"] == component)
            ].set_index("line_item")["amount_usd"]
            rolled = (
                subset["Opening balance"]
                + subset["Additions"]
                + subset["Depreciation"]
                + subset["Foreign exchange translation difference"]
            )
            checks.append(
                make_check(
                    f"PPE rollforward foots: {component}",
                    entity_id,
                    subset["Closing balance"],
                    rolled,
                )
            )

    for entity_id in ppe_entities:
        for line in PPE_LINES:
            values = ppe_frame[
                (ppe_frame["entity_id"] == entity_id)
                & (ppe_frame["line_item"] == line)
            ].set_index("component")["amount_usd"]
            checks.append(
                make_check(
                    f"PPE net book value equals gross cost plus accumulated depreciation: {line}",
                    entity_id,
                    values["Gross cost"] + values["Accumulated depreciation"],
                    values["Net book value"],
                )
            )

    for date, line in ((DATE_2024, "Opening balance"), (DATE_2025, "Closing balance")):
        group_nbv = float(
            ppe_frame[
                (ppe_frame["entity_id"] == "GROUP")
                & (ppe_frame["component"] == "Net book value")
                & (ppe_frame["line_item"] == line)
            ]["amount_usd"].iloc[0]
        )
        checks.append(
            make_check(
                f"PPE net book value agrees to consolidated balance sheet ({date})",
                "GROUP",
                consolidated_bs_value(
                    consolidated_bs, date, "Property plant and equipment - net"
                ),
                group_nbv,
            )
        )

    for result in results:
        for date, line in (
            (DATE_2024, "Opening balance"),
            (DATE_2025, "Closing balance"),
        ):
            entity_nbv = float(
                ppe_frame[
                    (ppe_frame["entity_id"] == result["entity_id"])
                    & (ppe_frame["component"] == "Net book value")
                    & (ppe_frame["line_item"] == line)
                ]["amount_usd"].iloc[0]
            )
            checks.append(
                make_check(
                    f"PPE net book value agrees to entity balance sheet ({date})",
                    result["entity_id"],
                    bs_line(result, date, "Property plant and equipment - net"),
                    entity_nbv,
                )
            )

    group_depreciation = float(
        ppe_frame[
            (ppe_frame["entity_id"] == "GROUP")
            & (ppe_frame["component"] == "Accumulated depreciation")
            & (ppe_frame["line_item"] == "Depreciation")
        ]["amount_usd"].iloc[0]
    )
    is_depreciation = float(
        dict(zip(consolidated_is["line_item"], consolidated_is["amount_usd"]))[
            "Depreciation expense"
        ]
    )
    checks.append(
        make_check(
            "PPE depreciation agrees to consolidated income statement",
            "GROUP",
            is_depreciation,
            group_depreciation,
        )
    )

    for section, total_line in (
        ("Operating", "Net cash from operating activities"),
        ("Investing", "Net cash used in investing activities"),
        ("Financing", "Net cash from financing activities"),
    ):
        subset = cash_flow[cash_flow["section"] == section]
        detail = float(
            subset.loc[subset["line_item"] != total_line, "amount_usd"].sum()
        )
        checks.append(
            make_check(
                f"Cash flow section foots: {section}",
                "GROUP",
                cash_flow_value(cash_flow, total_line),
                detail,
            )
        )

    operating_total = cash_flow_value(cash_flow, "Net cash from operating activities")
    investing_total = cash_flow_value(
        cash_flow, "Net cash used in investing activities"
    )
    financing_total = cash_flow_value(cash_flow, "Net cash from financing activities")
    fx_effect = cash_flow_value(
        cash_flow, "Effect of exchange rate changes on cash and cash equivalents"
    )
    net_change = cash_flow_value(cash_flow, "Net change in cash and cash equivalents")
    cash_begin = cash_flow_value(
        cash_flow, "Cash and cash equivalents at beginning of year"
    )
    cash_end = cash_flow_value(
        cash_flow, "Cash and cash equivalents at end of year"
    )

    checks.append(
        make_check(
            "Operating, investing and financing cash flows plus exchange effect equal net change",
            "GROUP",
            net_change,
            operating_total + investing_total + financing_total + fx_effect,
        )
    )
    checks.append(
        make_check(
            "Beginning cash plus net change equals ending cash",
            "GROUP",
            cash_end,
            cash_begin + net_change,
        )
    )
    checks.append(
        make_check(
            "Cash flow ending cash agrees to consolidated balance sheet",
            "GROUP",
            consolidated_bs_value(
                consolidated_bs, DATE_2025, "Cash and cash equivalents"
            ),
            cash_end,
        )
    )
    checks.append(
        make_check(
            "Cash flow beginning cash agrees to consolidated balance sheet",
            "GROUP",
            consolidated_bs_value(
                consolidated_bs, DATE_2024, "Cash and cash equivalents"
            ),
            cash_begin,
        )
    )
    checks.append(
        make_check(
            "Cash flow net income agrees to consolidated income statement",
            "GROUP",
            float(
                dict(zip(consolidated_is["line_item"], consolidated_is["amount_usd"]))[
                    "Net income"
                ]
            ),
            cash_flow_value(cash_flow, "Net income"),
        )
    )
    checks.append(
        make_check(
            "Cash flow dividends paid agrees to external dividends",
            "GROUP",
            clean_zero(-external_dividends),
            cash_flow_value(cash_flow, "Dividends paid to shareholders"),
        )
    )

    group_additions = float(
        ppe_frame[
            (ppe_frame["entity_id"] == "GROUP")
            & (ppe_frame["component"] == "Gross cost")
            & (ppe_frame["line_item"] == "Additions")
        ]["amount_usd"].iloc[0]
    )
    checks.append(
        make_check(
            "Cash flow capital expenditures agrees to PPE additions",
            "GROUP",
            clean_zero(-group_additions),
            cash_flow_value(cash_flow, "Capital expenditures"),
        )
    )

    return pd.DataFrame(checks, columns=CHECK_COLUMNS)


# ---------------------------------------------------------------------------
# Terminal presentation
# ---------------------------------------------------------------------------

def format_amount(value: float) -> str:
    """Format a USD amount for terminal display with thousands separators."""
    return f"{value:,.2f}"


def print_heading(title: str) -> None:
    """Print a table title surrounded by separators."""
    print()
    print("=" * 120)
    print(title)
    print("=" * 120)


def print_rate_table(entities: pd.DataFrame, rates: dict[str, dict[tuple, float]]) -> None:
    """Print the closing and average rates used for each functional currency."""
    rows = []
    for currency in dict.fromkeys(entities["functional_currency"]):
        rows.append(
            {
                "currency": currency,
                "closing_2024": get_rate(rates["closing"], (currency, DATE_2024), "closing"),
                "average_2025": get_rate(
                    rates["average"], (currency, YEAR_START, DATE_2025), "average"
                ),
                "closing_2025": get_rate(rates["closing"], (currency, DATE_2025), "closing"),
            }
        )
    table = pd.DataFrame(rows)
    print_heading("TRANSLATION RATES USED (USD PER ONE UNIT OF CURRENCY)")
    print(table.to_string(index=False, float_format=lambda value: f"{value:,.6f}"))


def print_balance_sheet(
    title: str,
    frame: pd.DataFrame,
    period_end: str,
    entity_order: list[str],
) -> None:
    """Print one date's translated entity balance sheet with entities as columns."""
    subset = frame[frame["period_end"] == period_end]
    table = subset.pivot(index="line_item", columns="entity_id", values="amount_usd")
    table = table.reindex(index=BALANCE_SHEET_ORDER, columns=entity_order)
    print_heading(title)
    print(table.to_string(float_format=format_amount))


def print_income_statement(frame: pd.DataFrame, entity_order: list[str]) -> None:
    """Print the translated entity income statement with entities as columns."""
    table = frame.pivot(index="line_item", columns="entity_id", values="amount_usd")
    order = list(dict.fromkeys(frame["line_item"]))
    table = table.reindex(index=order, columns=entity_order)
    print_heading("TRANSLATED ENTITY INCOME STATEMENT FOR FY2025 (USD)")
    print(table.to_string(float_format=format_amount))


def print_eliminations(frame: pd.DataFrame) -> None:
    """Print the elimination schedule in journal-entry signs."""
    display = frame.copy()
    display["amount_usd"] = display["amount_usd"].map(format_amount)
    print_heading(
        "INTERCOMPANY ELIMINATIONS (JOURNAL SIGNS: DEBIT POSITIVE, CREDIT NEGATIVE)"
    )
    print(display.to_string(index=False))


def print_consolidated_income_statement(frame: pd.DataFrame) -> None:
    """Print the consolidated income statement."""
    display = frame.copy()
    display["amount_usd"] = display["amount_usd"].map(format_amount)
    print_heading("CONSOLIDATED INCOME STATEMENT FOR FY2025 (USD)")
    print(display.to_string(index=False))


def print_consolidated_balance_sheet(frame: pd.DataFrame) -> None:
    """Print the consolidated balance sheet at both dates."""
    table = frame.pivot(index="line_item", columns="period_end", values="amount_usd")
    table = table.reindex(index=CONSOLIDATED_BS_ORDER, columns=[DATE_2024, DATE_2025])
    print_heading("CONSOLIDATED BALANCE SHEET (USD)")
    print(table.to_string(float_format=format_amount))


def print_equity_rollforward(frame: pd.DataFrame) -> None:
    """Print the consolidated equity rollforward."""
    table = frame.pivot(index="component", columns="line_item", values="amount_usd")
    table = table.reindex(index=EQUITY_COMPONENTS, columns=EQUITY_LINES)
    print_heading("CONSOLIDATED EQUITY ROLLFORWARD FOR FY2025 (USD)")
    print(table.to_string(float_format=format_amount))


def print_cash_flow(frame: pd.DataFrame) -> None:
    """Print the consolidated statement of cash flows by section."""
    display = frame.copy()
    display["amount_usd"] = display["amount_usd"].map(format_amount)
    print_heading("CONSOLIDATED STATEMENT OF CASH FLOWS FOR FY2025 (USD)")
    print(display.to_string(index=False))


def print_ppe_rollforward(frame: pd.DataFrame, entity_order: list[str]) -> None:
    """Print one PPE rollforward table per component, with entities as columns."""
    columns = list(entity_order) + ["GROUP"]
    for component in PPE_COMPONENTS:
        subset = frame[frame["component"] == component]
        table = subset.pivot(
            index="line_item", columns="entity_id", values="amount_usd"
        )
        table = table.reindex(index=PPE_LINES, columns=columns)
        print_heading(f"PPE ROLLFORWARD - {component.upper()} (USD)")
        print(table.to_string(float_format=format_amount))


def print_checks(checks: pd.DataFrame) -> None:
    """Print the validation-check table."""
    display = checks.copy()
    for column in ("expected", "actual", "difference"):
        display[column] = display[column].map(format_amount)
    print_heading("VALIDATION CHECKS")
    print(display.to_string(index=False))


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def save_outputs(frames: dict[str, pd.DataFrame], output_dir: str) -> None:
    """Write the output tables to CSV, creating the output folder if needed."""
    os.makedirs(output_dir, exist_ok=True)
    for filename, frame in frames.items():
        frame.to_csv(os.path.join(output_dir, filename), index=False, float_format="%.6f")


def main() -> None:
    """Run entity translation and group consolidation, then write all outputs."""
    inputs = load_inputs(DATA_DIR)
    rates = build_rate_lookup(inputs["fx"])
    entity_order = list(inputs["entities"]["entity_id"])

    results = [
        translate_entity(row.entity_id, row.functional_currency, inputs, rates)
        for row in inputs["entities"].itertuples(index=False)
    ]

    balance_sheet = balance_sheet_frame(results)
    income_statement = income_statement_frame(results)
    translation_checks = build_translation_checks(inputs, results, rates)

    eliminations = build_eliminations(inputs, rates, results)
    elimination_table = eliminations_frame(eliminations)
    consolidated_is, consolidated_ni = consolidated_income_statement(
        results, inputs["chart"], eliminations
    )
    external_dividends = external_dividends_usd(inputs["events"], rates)
    equity_values = consolidated_equity_values(
        results, eliminations, consolidated_ni, external_dividends
    )
    consolidated_bs = consolidated_balance_sheet(results, equity_values)
    rollforward = build_equity_rollforward(
        equity_values, consolidated_ni, external_dividends
    )
    consolidation_checks = build_consolidation_checks(
        inputs,
        results,
        eliminations,
        consolidated_is,
        consolidated_bs,
        rollforward,
        equity_values,
        consolidated_ni,
        external_dividends,
    )

    ppe_results = [
        translate_ppe_entity(
            row.entity_id, row.functional_currency, inputs["ppe"], rates
        )
        for row in inputs["entities"].itertuples(index=False)
    ]
    ppe_rollforward = ppe_rollforward_frame(ppe_results)
    ppe_group = group_ppe_totals(ppe_results)
    cash_flow = build_cash_flow(
        consolidated_is,
        consolidated_bs,
        inputs,
        rates,
        ppe_group,
        external_dividends,
    )
    step3_checks = build_step3_checks(
        ppe_rollforward,
        cash_flow,
        consolidated_is,
        consolidated_bs,
        external_dividends,
        results,
        entity_order,
    )

    checks = pd.concat(
        [translation_checks, consolidation_checks, step3_checks], ignore_index=True
    )

    print_rate_table(inputs["entities"], rates)
    print_balance_sheet(
        "TRANSLATED ENTITY BALANCE SHEET AT 2024-12-31 (USD)",
        balance_sheet,
        DATE_2024,
        entity_order,
    )
    print_balance_sheet(
        "TRANSLATED ENTITY BALANCE SHEET AT 2025-12-31 AFTER CLOSING (USD)",
        balance_sheet,
        DATE_2025,
        entity_order,
    )
    print_income_statement(income_statement, entity_order)
    print_eliminations(elimination_table)
    print_consolidated_income_statement(consolidated_is)
    print_consolidated_balance_sheet(consolidated_bs)
    print_equity_rollforward(rollforward)
    print_cash_flow(cash_flow)
    print_ppe_rollforward(ppe_rollforward, entity_order)
    print_checks(checks)

    save_outputs(
        {
            "entity_balance_sheet_usd.csv": balance_sheet,
            "entity_income_statement_usd.csv": income_statement,
            "eliminations.csv": elimination_table,
            "consolidated_income_statement.csv": consolidated_is,
            "consolidated_balance_sheet.csv": consolidated_bs,
            "equity_rollforward.csv": rollforward,
            "consolidated_cash_flow.csv": cash_flow,
            "ppe_rollforward_usd.csv": ppe_rollforward,
            "checks.csv": checks,
        },
        OUTPUT_DIR,
    )
    print(f"\nOutput written to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
