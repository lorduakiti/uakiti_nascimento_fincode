"""Translate Meridian Table Foods entity trial balances into USD under ASC 830-30.

This first step of the FY2025 close produces, for every entity, the translated
balance sheet at 2024-12-31 and at 2025-12-31 (after closing) and the translated
2025 income statement, together with a table of validation checks.
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

DATA_DIR = "data"
OUTPUT_DIR = os.path.join("output", "turn1")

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

CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")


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
    """Load and type-cast every input file used by this step."""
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


def balance_sheet_spec(chart: pd.DataFrame) -> list[tuple[str, tuple[str, ...], str]]:
    """Map the chart of accounts to the required balance-sheet line items."""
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
# Translation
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


# ---------------------------------------------------------------------------
# Output tables
# ---------------------------------------------------------------------------

def balance_sheet_frame(results: list[dict[str, object]]) -> pd.DataFrame:
    """Build the long-format translated balance-sheet output table."""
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
    """Build the long-format translated income-statement output table."""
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
# Validation checks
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


def build_checks(
    inputs: dict[str, pd.DataFrame],
    results: list[dict[str, object]],
    rates: dict[str, dict[tuple, float]],
) -> pd.DataFrame:
    """Assemble all translation and consistency checks for this step."""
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
# Terminal presentation
# ---------------------------------------------------------------------------

def format_amount(value: float) -> str:
    """Format a USD amount for terminal display with thousands separators."""
    return f"{value:,.2f}"


def print_heading(title: str) -> None:
    """Print a table title surrounded by separators."""
    print()
    print("=" * 110)
    print(title)
    print("=" * 110)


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
    """Print one date's translated balance sheet with entities as columns."""
    subset = frame[frame["period_end"] == period_end]
    table = subset.pivot(index="line_item", columns="entity_id", values="amount_usd")
    table = table.reindex(index=BALANCE_SHEET_ORDER, columns=entity_order)
    print_heading(title)
    print(table.to_string(float_format=format_amount))


def print_income_statement(frame: pd.DataFrame, entity_order: list[str]) -> None:
    """Print the translated 2025 income statement with entities as columns."""
    table = frame.pivot(index="line_item", columns="entity_id", values="amount_usd")
    order = list(dict.fromkeys(frame["line_item"]))
    table = table.reindex(index=order, columns=entity_order)
    print_heading("TRANSLATED INCOME STATEMENT FOR FY2025 (USD)")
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
    """Run the FY2025 entity translation and write the three output files."""
    inputs = load_inputs(DATA_DIR)
    rates = build_rate_lookup(inputs["fx"])
    entity_order = list(inputs["entities"]["entity_id"])

    results = [
        translate_entity(row.entity_id, row.functional_currency, inputs, rates)
        for row in inputs["entities"].itertuples(index=False)
    ]

    balance_sheet = balance_sheet_frame(results)
    income_statement = income_statement_frame(results)
    checks = build_checks(inputs, results, rates)

    print_rate_table(inputs["entities"], rates)
    print_balance_sheet(
        "TRANSLATED BALANCE SHEET AT 2024-12-31 (USD)",
        balance_sheet,
        DATE_2024,
        entity_order,
    )
    print_balance_sheet(
        "TRANSLATED BALANCE SHEET AT 2025-12-31 AFTER CLOSING (USD)",
        balance_sheet,
        DATE_2025,
        entity_order,
    )
    print_income_statement(income_statement, entity_order)
    print_checks(checks)

    save_outputs(
        {
            "entity_balance_sheet_usd.csv": balance_sheet,
            "entity_income_statement_usd.csv": income_statement,
            "checks.csv": checks,
        },
        OUTPUT_DIR,
    )
    print(f"\nOutput written to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
