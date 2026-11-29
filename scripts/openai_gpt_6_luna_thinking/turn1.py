"""Translate Meridian Table Foods FY2025 entity trial balances into USD."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd


OPENING_DATE = "2024-12-31"
CLOSING_DATE = "2025-12-31"
AVERAGE_PERIOD_START = "2025-01-01"
TOLERANCE_USD = 0.01
TOLERANCE_LC = 0.01

INPUT_COLUMNS = (
    (
        "data_entities.csv",
        (
            "entity_id",
            "entity_name",
            "country_code",
            "functional_currency",
            "parent_entity_id",
            "ownership_pct",
            "formation_date",
        ),
    ),
    (
        "data_chart_of_accounts.csv",
        ("account_id", "account_name", "account_type", "statement", "is_intercompany"),
    ),
    (
        "data_trial_balances.csv",
        ("entity_id", "period_end", "tb_stage", "account_id", "currency", "amount_lc"),
    ),
    (
        "data_fx_rates.csv",
        ("currency", "rate_type", "rate_date", "period_start", "usd_per_unit"),
    ),
    (
        "data_opening_translated_equity.csv",
        ("entity_id", "as_of", "component", "amount_usd"),
    ),
    (
        "data_equity_events.csv",
        (
            "event_id",
            "entity_id",
            "event_type",
            "event_date",
            "counterparty_entity_id",
            "currency",
            "amount",
        ),
    ),
)

BALANCE_SHEET_LINE_ITEMS = (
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

BALANCE_SHEET_ACCOUNTS = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - gross",
    "Accumulated depreciation",
    "Investment in subsidiaries",
    "Intercompany loan receivable",
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Intercompany loan payable",
)

OPENING_EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")


def read_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Read the six source files required for entity-level USD translation."""
    missing = [name for name, _ in INPUT_COLUMNS if not (data_dir / name).is_file()]
    if missing:
        names = ", ".join(missing)
        raise FileNotFoundError(
            f"Missing required input file(s) in '{data_dir}': {names}"
        )

    dtypes = {
        "data_entities.csv": {"entity_id": "string", "parent_entity_id": "string"},
        "data_chart_of_accounts.csv": {"account_id": "string"},
        "data_trial_balances.csv": {
            "entity_id": "string",
            "account_id": "string",
        },
        "data_fx_rates.csv": {"currency": "string", "rate_type": "string"},
        "data_opening_translated_equity.csv": {
            "entity_id": "string",
            "component": "string",
        },
        "data_equity_events.csv": {
            "event_id": "string",
            "entity_id": "string",
            "event_type": "string",
            "counterparty_entity_id": "string",
            "currency": "string",
        },
    }

    inputs = {
        name: pd.read_csv(data_dir / name, dtype=dtypes.get(name), encoding="utf-8")
        for name, _ in INPUT_COLUMNS
    }
    for name, required in INPUT_COLUMNS:
        absent = [column for column in required if column not in inputs[name].columns]
        if absent:
            raise ValueError(f"{name} is missing required column(s): {', '.join(absent)}")
    return inputs


def normalize_inputs(inputs: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Normalize text fields and numeric columns without changing source files."""
    result = {name: frame.copy() for name, frame in inputs.items()}
    text_columns = {
        "data_entities.csv": ("entity_id", "functional_currency"),
        "data_chart_of_accounts.csv": (
            "account_id",
            "account_name",
            "account_type",
            "statement",
        ),
        "data_trial_balances.csv": (
            "entity_id",
            "period_end",
            "tb_stage",
            "account_id",
            "currency",
        ),
        "data_fx_rates.csv": (
            "currency",
            "rate_type",
            "rate_date",
            "period_start",
        ),
        "data_opening_translated_equity.csv": (
            "entity_id",
            "as_of",
            "component",
        ),
        "data_equity_events.csv": (
            "event_id",
            "entity_id",
            "event_type",
            "event_date",
            "currency",
        ),
    }
    numeric_columns = {
        "data_trial_balances.csv": ("amount_lc",),
        "data_fx_rates.csv": ("usd_per_unit",),
        "data_opening_translated_equity.csv": ("amount_usd",),
        "data_equity_events.csv": ("amount",),
    }

    for name, columns in text_columns.items():
        for column in columns:
            result[name][column] = result[name][column].astype("string").str.strip()
    for name, columns in numeric_columns.items():
        for column in columns:
            result[name][column] = pd.to_numeric(result[name][column], errors="raise")

    result["data_fx_rates.csv"]["rate_type"] = (
        result["data_fx_rates.csv"]["rate_type"].str.upper()
    )
    result["data_opening_translated_equity.csv"]["component"] = (
        result["data_opening_translated_equity.csv"]["component"].str.upper()
    )
    result["data_equity_events.csv"]["event_type"] = (
        result["data_equity_events.csv"]["event_type"].str.upper()
    )
    result["data_equity_events.csv"]["currency"] = (
        result["data_equity_events.csv"]["currency"].str.upper()
    )
    result["data_trial_balances.csv"]["currency"] = (
        result["data_trial_balances.csv"]["currency"].str.upper()
    )
    result["data_entities.csv"]["functional_currency"] = (
        result["data_entities.csv"]["functional_currency"].str.upper()
    )
    result["data_fx_rates.csv"]["currency"] = (
        result["data_fx_rates.csv"]["currency"].str.upper()
    )
    return result


def validate_inputs(inputs: dict[str, pd.DataFrame]) -> None:
    """Validate identifiers, periods, currencies, and required opening equity."""
    entities = inputs["data_entities.csv"]
    chart = inputs["data_chart_of_accounts.csv"]
    trial_balances = inputs["data_trial_balances.csv"]
    opening_equity = inputs["data_opening_translated_equity.csv"]
    events = inputs["data_equity_events.csv"]

    if entities["entity_id"].isna().any() or entities["entity_id"].duplicated().any():
        raise ValueError("data_entities.csv must contain unique, nonblank entity_id values")
    if chart["account_id"].isna().any() or chart["account_id"].duplicated().any():
        raise ValueError("data_chart_of_accounts.csv must contain unique, nonblank account_id values")
    if chart["account_name"].duplicated().any():
        raise ValueError("data_chart_of_accounts.csv contains duplicate account_name values")

    entity_ids = set(entities["entity_id"].dropna())
    if not set(trial_balances["entity_id"].dropna()).issubset(entity_ids):
        raise ValueError("Trial balances contain an entity_id absent from data_entities.csv")
    if not set(trial_balances["account_id"].dropna()).issubset(
        set(chart["account_id"].dropna())
    ):
        raise ValueError("Trial balances contain an account_id absent from the chart of accounts")

    required_dates = {OPENING_DATE, CLOSING_DATE}
    actual_dates = set(trial_balances["period_end"].dropna())
    if not required_dates.issubset(actual_dates):
        raise ValueError(
            "Trial balances must include both 2024-12-31 and 2025-12-31"
        )
    required_entity_periods = {
        (entity_id, period_end)
        for entity_id in entity_ids
        for period_end in (OPENING_DATE, CLOSING_DATE)
    }
    actual_entity_periods = set(
        trial_balances[["entity_id", "period_end"]].itertuples(index=False, name=None)
    )
    missing_entity_periods = required_entity_periods.difference(actual_entity_periods)
    if missing_entity_periods:
        details = ", ".join(
            f"{entity}/{period}" for entity, period in sorted(missing_entity_periods)
        )
        raise ValueError(f"Trial balances are missing entity/period combinations: {details}")
    if trial_balances["amount_lc"].isna().any():
        raise ValueError("Trial balances contain blank amount_lc values")
    if opening_equity["amount_usd"].isna().any():
        raise ValueError("Opening translated equity contains blank amount_usd values")
    if opening_equity.duplicated(["entity_id", "as_of", "component"]).any():
        raise ValueError("Opening translated equity contains duplicate entity/date/component rows")

    expected_stages = {OPENING_DATE: "POST_CLOSING", CLOSING_DATE: "PRE_CLOSING"}
    for period_end, expected_stage in expected_stages.items():
        stages = set(
            trial_balances.loc[
                trial_balances["period_end"].eq(period_end), "tb_stage"
            ].dropna()
        )
        if stages != {expected_stage}:
            raise ValueError(
                f"Trial balance stage for {period_end} must be {expected_stage}; found {sorted(stages)}"
            )

    functional_currencies = entities.set_index("entity_id")["functional_currency"]
    for entity_id, group in trial_balances.groupby("entity_id", sort=False):
        expected_currency = functional_currencies.loc[entity_id]
        currencies = set(group["currency"].dropna())
        if currencies != {expected_currency}:
            raise ValueError(
                f"Trial balance currency for {entity_id} is {sorted(currencies)}, "
                f"but its functional currency is {expected_currency}"
            )

    required_names = set(BALANCE_SHEET_ACCOUNTS)
    absent_names = required_names.difference(set(chart["account_name"]))
    if absent_names:
        raise ValueError(
            "Chart of accounts is missing required balance-sheet account(s): "
            + ", ".join(sorted(absent_names))
        )
    if not chart["statement"].astype(str).str.upper().eq("IS").any():
        raise ValueError("Chart of accounts contains no income-statement accounts (statement='IS')")

    expected_equity_rows = {
        (entity_id, OPENING_DATE, component)
        for entity_id in entity_ids
        for component in OPENING_EQUITY_COMPONENTS
    }
    actual_equity_rows = set(
        opening_equity[["entity_id", "as_of", "component"]]
        .itertuples(index=False, name=None)
    )
    missing_equity = expected_equity_rows.difference(actual_equity_rows)
    if missing_equity:
        details = ", ".join(
            f"{entity}/{date}/{component}"
            for entity, date, component in sorted(missing_equity)
        )
        raise ValueError(f"Opening translated equity is missing: {details}")

    if not events.empty:
        if events[["entity_id", "event_type", "event_date", "currency", "amount"]].isna().any().any():
            raise ValueError("Equity events contain a blank entity, type, date, currency, or amount")
        if not set(events["entity_id"]).issubset(entity_ids):
            raise ValueError("Equity events contain an entity_id absent from data_entities.csv")
        if (events["amount"] < 0).any():
            raise ValueError("Equity event amounts must be positive under the stated convention")
        event_dates = events["event_date"].astype(str)
        if ((event_dates < "2025-01-01") | (event_dates > CLOSING_DATE)).any():
            raise ValueError("data_equity_events.csv contains an event outside calendar 2025")


def get_fx_rate(
    fx_rates: pd.DataFrame,
    currency: str,
    rate_type: str,
    rate_date: str,
    period_start: str | None = None,
) -> float:
    """Return the unique USD-per-unit rate matching the currency and rate key."""
    selected = fx_rates.loc[
        fx_rates["currency"].eq(currency.upper())
        & fx_rates["rate_type"].eq(rate_type.upper())
        & fx_rates["rate_date"].eq(rate_date)
    ]
    if period_start is not None:
        selected = selected.loc[selected["period_start"].eq(period_start)]
    if len(selected) != 1:
        key = f"{currency}/{rate_type}/{rate_date}"
        if period_start is not None:
            key += f"/{period_start}"
        raise ValueError(f"Expected one FX rate for {key}; found {len(selected)}")
    rate = float(selected.iloc[0]["usd_per_unit"])
    if not np.isfinite(rate) or rate <= 0:
        raise ValueError(f"FX rate must be positive and finite for {currency}/{rate_type}/{rate_date}")
    return rate


def opening_equity_amount(
    opening_equity: pd.DataFrame, entity_id: str, component: str
) -> float:
    """Return one reported opening equity component in signed USD source convention."""
    selected = opening_equity.loc[
        opening_equity["entity_id"].eq(entity_id)
        & opening_equity["as_of"].eq(OPENING_DATE)
        & opening_equity["component"].eq(component)
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one opening equity row for {entity_id}/{component}; found {len(selected)}"
        )
    return float(selected.iloc[0]["amount_usd"])


def classify_equity_event(event_type: str) -> str:
    """Map a source event type to DIVIDEND or CAPITAL_CONTRIBUTION."""
    normalized = str(event_type).strip().upper().replace("-", "_").replace(" ", "_")
    if "DIVIDEND" in normalized:
        return "DIVIDEND"
    if "CONTRIBUT" in normalized or normalized in {"CAPITAL_INJECTION", "SHARE_ISSUANCE"}:
        return "CAPITAL_CONTRIBUTION"
    raise ValueError(f"Unsupported equity event_type: {event_type!r}")


def translate_equity_events(
    events: pd.DataFrame, fx_rates: pd.DataFrame, entity_ids: list[str]
) -> dict[str, dict[str, float]]:
    """Translate 2025 dividends and capital contributions at their event-date spot rates."""
    totals = {
        entity_id: {"DIVIDEND": 0.0, "CAPITAL_CONTRIBUTION": 0.0}
        for entity_id in entity_ids
    }
    for event in events.itertuples(index=False):
        event_class = classify_equity_event(event.event_type)
        rate = get_fx_rate(
            fx_rates,
            str(event.currency),
            "SPOT",
            str(event.event_date),
        )
        totals[str(event.entity_id)][event_class] += float(event.amount) * rate
    return totals


def translate_income_statement(
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Translate each 2025 income-statement account at the weighted-average rate."""
    income_accounts = chart.loc[
        chart["statement"].astype(str).str.upper().eq("IS")
    ].copy()
    rows: list[dict[str, object]] = []
    net_income_by_entity: dict[str, float] = {}

    for entity in entities.itertuples(index=False):
        entity_id = str(entity.entity_id)
        currency = str(entity.functional_currency).upper()
        average_rate = get_fx_rate(
            fx_rates,
            currency,
            "AVERAGE",
            CLOSING_DATE,
            AVERAGE_PERIOD_START,
        )
        entity_tb = trial_balances.loc[
            trial_balances["entity_id"].eq(entity_id)
            & trial_balances["period_end"].eq(CLOSING_DATE)
        ]
        local_by_account = entity_tb.groupby("account_id")["amount_lc"].sum().to_dict()
        entity_total = 0.0

        for account in income_accounts.itertuples(index=False):
            local_amount = float(local_by_account.get(str(account.account_id), 0.0))
            # Source trial balances use credits as negative; reporting revenues positive
            # and expenses negative therefore requires reversing the signed TB amount.
            usd_amount = -local_amount * average_rate
            rows.append(
                {
                    "entity_id": entity_id,
                    "line_item": str(account.account_name),
                    "amount_usd": usd_amount,
                }
            )
            entity_total += usd_amount

        rows.append(
            {"entity_id": entity_id, "line_item": "Net income", "amount_usd": entity_total}
        )
        net_income_by_entity[entity_id] = entity_total

    return pd.DataFrame(rows, columns=["entity_id", "line_item", "amount_usd"]), net_income_by_entity


def balance_sheet_account_amount(
    local_by_account: dict[str, float], account_id_by_name: dict[str, str], account_name: str
) -> float:
    """Retrieve a local-currency balance by its chart account name."""
    account_id = account_id_by_name[account_name]
    return float(local_by_account.get(account_id, 0.0))


def build_entity_balance_sheets(
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
    opening_equity: pd.DataFrame,
    event_totals: dict[str, dict[str, float]],
    net_income_by_entity: dict[str, float],
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Build 2024 and 2025 translated balance sheets, closing 2025 earnings to equity."""
    account_id_by_name = dict(zip(chart["account_name"], chart["account_id"]))
    rows: list[dict[str, object]] = []
    opening_cta_by_entity: dict[str, float] = {}

    for entity in entities.itertuples(index=False):
        entity_id = str(entity.entity_id)
        currency = str(entity.functional_currency).upper()
        opening_share_capital = -opening_equity_amount(
            opening_equity, entity_id, "SHARE_CAPITAL"
        )
        opening_retained_earnings = -opening_equity_amount(
            opening_equity, entity_id, "RETAINED_EARNINGS"
        )
        for period_end in (OPENING_DATE, CLOSING_DATE):
            closing_rate = get_fx_rate(fx_rates, currency, "CLOSING", period_end)
            entity_tb = trial_balances.loc[
                trial_balances["entity_id"].eq(entity_id)
                & trial_balances["period_end"].eq(period_end)
            ]
            local_by_account = (
                entity_tb.groupby("account_id")["amount_lc"].sum().to_dict()
            )

            def translated_asset(account_name: str) -> float:
                """Translate an asset or contra-asset account at the closing rate."""
                return balance_sheet_account_amount(
                    local_by_account, account_id_by_name, account_name
                ) * closing_rate

            def translated_liability(account_name: str) -> float:
                """Reverse the credit-normal local liability into positive presentation."""
                return -balance_sheet_account_amount(
                    local_by_account, account_id_by_name, account_name
                ) * closing_rate

            assets = {
                "Cash and cash equivalents": translated_asset("Cash and cash equivalents"),
                "Trade receivables": translated_asset("Trade receivables"),
                "Inventories": translated_asset("Inventories"),
                "Property plant and equipment - net": (
                    translated_asset("Property plant and equipment - gross")
                    + translated_asset("Accumulated depreciation")
                ),
                "Investment in subsidiaries": translated_asset("Investment in subsidiaries"),
                "Intercompany loan receivable": translated_asset("Intercompany loan receivable"),
            }
            total_assets = float(sum(assets.values()))

            liabilities = {
                "Trade payables": translated_liability("Trade payables"),
                "Income taxes payable": translated_liability("Income taxes payable"),
                "Long-term debt": translated_liability("Long-term debt"),
                "Intercompany loan payable": translated_liability("Intercompany loan payable"),
            }
            total_liabilities = float(sum(liabilities.values()))

            if period_end == OPENING_DATE:
                share_capital = opening_share_capital
                retained_earnings = opening_retained_earnings
            else:
                share_capital = (
                    opening_share_capital
                    + event_totals[entity_id]["CAPITAL_CONTRIBUTION"]
                )
                retained_earnings = (
                    opening_retained_earnings
                    + net_income_by_entity[entity_id]
                    - event_totals[entity_id]["DIVIDEND"]
                )

            cumulative_translation_adjustment = (
                total_assets - total_liabilities - share_capital - retained_earnings
            )
            if period_end == OPENING_DATE:
                # The source equity file uses debit-positive signs; presentation CTA
                # uses a debit/loss as a negative equity amount.
                opening_cta_by_entity[entity_id] = cumulative_translation_adjustment

            total_equity = (
                share_capital + retained_earnings + cumulative_translation_adjustment
            )
            values = {
                **assets,
                "Total assets": total_assets,
                **liabilities,
                "Total liabilities": total_liabilities,
                "Share capital": share_capital,
                "Retained earnings": retained_earnings,
                "Cumulative translation adjustment": cumulative_translation_adjustment,
                "Total equity": total_equity,
                "Total liabilities and equity": total_liabilities + total_equity,
            }
            for line_item in BALANCE_SHEET_LINE_ITEMS:
                rows.append(
                    {
                        "entity_id": entity_id,
                        "period_end": period_end,
                        "line_item": line_item,
                        "amount_usd": float(values[line_item]),
                    }
                )

    return (
        pd.DataFrame(
            rows,
            columns=["entity_id", "period_end", "line_item", "amount_usd"],
        ),
        opening_cta_by_entity,
    )


def build_validation_checks(
    trial_balances: pd.DataFrame,
    balance_sheet: pd.DataFrame,
    opening_equity: pd.DataFrame,
    calculated_opening_cta: dict[str, float],
) -> pd.DataFrame:
    """Create trial-balance, translated-balance-sheet, and opening-CTA checks."""
    checks: list[dict[str, object]] = []

    for (entity_id, period_end), group in trial_balances.groupby(
        ["entity_id", "period_end"], sort=False
    ):
        actual = float(group["amount_lc"].sum())
        checks.append(
            make_check(
                f"Trial balance sums to zero ({period_end})",
                str(entity_id),
                0.0,
                actual,
                TOLERANCE_LC,
            )
        )

    for (entity_id, period_end), group in balance_sheet.groupby(
        ["entity_id", "period_end"], sort=False
    ):
        amounts = group.set_index("line_item")["amount_usd"]
        actual = float(
            amounts.loc["Total assets"] - amounts.loc["Total liabilities and equity"]
        )
        checks.append(
            make_check(
                f"Translated balance sheet balances ({period_end})",
                str(entity_id),
                0.0,
                actual,
                TOLERANCE_USD,
            )
        )

    for entity_id, calculated_cta in calculated_opening_cta.items():
        reported_source_sign = opening_equity.loc[
            opening_equity["entity_id"].eq(entity_id)
            & opening_equity["as_of"].eq(OPENING_DATE)
            & opening_equity["component"].eq("CTA"),
            "amount_usd",
        ].iloc[0]
        reported_presentation_sign = -float(reported_source_sign)
        checks.append(
            make_check(
                "2024-12-31 CTA agrees to opening translated equity",
                entity_id,
                reported_presentation_sign,
                calculated_cta,
                TOLERANCE_USD,
            )
        )

    return pd.DataFrame(
        checks,
        columns=["check", "entity_id", "expected", "actual", "difference", "status"],
    )


def make_check(
    check_name: str,
    entity_id: str,
    expected: float,
    actual: float,
    tolerance: float,
) -> dict[str, object]:
    """Format one numeric validation result with a tolerance-based status."""
    difference = float(actual - expected)
    status = "PASS" if np.isclose(actual, expected, atol=tolerance, rtol=1e-10) else "FAIL"
    return {
        "check": check_name,
        "entity_id": entity_id,
        "expected": float(expected),
        "actual": float(actual),
        "difference": difference,
        "status": status,
    }


def save_outputs(
    output_dir: Path,
    balance_sheet: pd.DataFrame,
    income_statement: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Write the three requested CSV deliverables with two decimal places."""
    output_dir.mkdir(parents=True, exist_ok=True)
    balance_sheet.to_csv(
        output_dir / "entity_balance_sheet_usd.csv",
        index=False,
        encoding="utf-8",
        float_format="%.2f",
    )
    income_statement.to_csv(
        output_dir / "entity_income_statement_usd.csv",
        index=False,
        encoding="utf-8",
        float_format="%.2f",
    )
    checks.to_csv(
        output_dir / "checks.csv",
        index=False,
        encoding="utf-8",
        float_format="%.2f",
    )


def print_table(title: str, table: pd.DataFrame) -> None:
    """Print a titled table with consistent two-decimal numeric formatting."""
    print(f"\n{title}")
    print("=" * len(title))
    if table.empty:
        print("(no rows)")
    else:
        print(table.to_string(index=False, float_format=lambda value: f"{value:.2f}"))


def main() -> None:
    """Run the translation, print results and checks, and save output CSV files."""
    project_dir = Path(__file__).resolve().parent
    data_dir = project_dir / "data"
    output_dir = project_dir / "output" / "turn1"

    try:
        inputs = normalize_inputs(read_inputs(data_dir))
        validate_inputs(inputs)

        entities = inputs["data_entities.csv"]
        chart = inputs["data_chart_of_accounts.csv"]
        trial_balances = inputs["data_trial_balances.csv"]
        fx_rates = inputs["data_fx_rates.csv"]
        opening_equity = inputs["data_opening_translated_equity.csv"]
        equity_events = inputs["data_equity_events.csv"]

        entity_ids = entities["entity_id"].astype(str).tolist()
        event_totals = translate_equity_events(equity_events, fx_rates, entity_ids)
        income_statement, net_income_by_entity = translate_income_statement(
            entities, chart, trial_balances, fx_rates
        )
        balance_sheet, calculated_opening_cta = build_entity_balance_sheets(
            entities,
            chart,
            trial_balances,
            fx_rates,
            opening_equity,
            event_totals,
            net_income_by_entity,
        )
        checks = build_validation_checks(
            trial_balances,
            balance_sheet,
            opening_equity,
            calculated_opening_cta,
        )

        save_outputs(output_dir, balance_sheet, income_statement, checks)

        print_table("ENTITY BALANCE SHEET - USD", balance_sheet)
        print_table("ENTITY INCOME STATEMENT - USD", income_statement)
        print_table(
            "VALIDATION CHECKS (PASS/FAIL)",
            checks[["check", "entity_id", "expected", "actual", "difference", "status"]],
        )
        print(f"\nOutput files saved to: {output_dir}")

        if checks["status"].ne("PASS").any():
            raise SystemExit(1)
    except SystemExit:
        raise
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
