"""FY2025 Year-End Close & Consolidation - Step 1: ASC 830-30 Entity Translation.

Translates each Meridian Table Foods group entity's 2024-12-31 and 2025-12-31
trial balances into USD under the current-rate method (ASC 830-30), outputs
post-closing balance sheets, 2025 income statements, and validation checks.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ASSET_LINE_ACCOUNTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
    ("Investment in subsidiaries", ("1600",)),
    ("Intercompany loan receivable", ("1700",)),
)

LIABILITY_LINE_ACCOUNTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
    ("Intercompany loan payable", ("2700",)),
)

BALANCE_SHEET_LINE_ORDER: tuple[str, ...] = (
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

TOLERANCE: Decimal = Decimal("0.000001")
ZERO: Decimal = Decimal("0")


def to_decimal(value: Any) -> Decimal:
    """Convert a scalar value to an exact Decimal."""
    if isinstance(value, Decimal):
        return value
    text = str(value).strip()
    if text == "" or text.lower() == "nan":
        return ZERO
    return Decimal(text)


def format_csv_amount(value: Decimal) -> str:
    """Format a Decimal as a plain number with no separators and at least 2 decimals."""
    if value == ZERO:
        return "0.00"
    text = f"{value.normalize():f}"
    if "." not in text:
        return f"{text}.00"
    integer_part, fractional_part = text.split(".")
    if len(fractional_part) < 2:
        fractional_part = fractional_part.ljust(2, "0")
    return f"{integer_part}.{fractional_part}"


def format_display_amount(value: Decimal) -> str:
    """Format a Decimal with thousands separators and 2 decimals for terminal tables."""
    rounded = value.quantize(Decimal("0.01"))
    if rounded == ZERO:
        rounded = Decimal("0.00")
    return f"{rounded:,.2f}"


def load_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all source CSV files from the data directory as raw strings."""
    file_map = {
        "entities": "data_entities.csv",
        "coa": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "ppe_rollforward": "data_ppe_rollforward_lc.csv",
    }
    return {
        key: pd.read_csv(data_dir / filename, dtype=str, keep_default_na=False)
        for key, filename in file_map.items()
    }


def identify_periods(
    trial_balances: pd.DataFrame, fx_rates: pd.DataFrame
) -> tuple[str, str, str]:
    """Derive opening period-end, closing period-end, and reporting period-start dates."""
    post_dates = sorted(
        trial_balances.loc[
            trial_balances["tb_stage"] == "POST_CLOSING", "period_end"
        ].unique()
    )
    pre_dates = sorted(
        trial_balances.loc[
            trial_balances["tb_stage"] == "PRE_CLOSING", "period_end"
        ].unique()
    )
    if len(post_dates) != 1 or len(pre_dates) != 1:
        raise ValueError(
            f"Expected 1 POST_CLOSING and 1 PRE_CLOSING period; got {post_dates}, {pre_dates}"
        )
    opening_period = post_dates[0]
    closing_period = pre_dates[0]
    avg_starts = sorted(
        fx_rates.loc[
            (fx_rates["rate_type"] == "AVERAGE")
            & (fx_rates["rate_date"] == closing_period),
            "period_start",
        ].unique()
    )
    if len(avg_starts) != 1:
        raise ValueError(f"Expected 1 average-rate period_start; got {avg_starts}")
    return opening_period, closing_period, avg_starts[0]


def get_fx_rate(
    fx_rates: pd.DataFrame,
    currency: str,
    rate_type: str,
    rate_date: str,
    period_start: str | None = None,
) -> Decimal:
    """Look up a single USD-per-unit FX rate for the requested currency and date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == rate_type)
        & (fx_rates["rate_date"] == rate_date)
    )
    if period_start is not None:
        mask = mask & (fx_rates["period_start"] == period_start)
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        raise ValueError(
            f"Expected 1 FX rate for ({currency}, {rate_type}, {rate_date}, {period_start}), "
            f"found {len(matches)}"
        )
    return to_decimal(matches.iloc[0])


def build_tb_lookup(
    trial_balances: pd.DataFrame, entity_id: str, period_end: str
) -> dict[str, Decimal]:
    """Build an account_id to local-currency balance lookup for one entity and date."""
    subset = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ]
    lookup: dict[str, Decimal] = {}
    for _, row in subset.iterrows():
        account_id = row["account_id"]
        lookup[account_id] = lookup.get(account_id, ZERO) + to_decimal(row["amount_lc"])
    return lookup


def get_opening_equity_usd(
    opening_equity: pd.DataFrame, entity_id: str, as_of: str
) -> dict[str, Decimal]:
    """Return opening USD equity components in presentation sign (credit positive)."""
    subset = opening_equity.loc[
        (opening_equity["entity_id"] == entity_id) & (opening_equity["as_of"] == as_of)
    ]
    return {
        row["component"]: -to_decimal(row["amount_usd"])
        for _, row in subset.iterrows()
    }


def translate_equity_events(
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
    entity_id: str,
    period_start: str,
    period_end: str,
) -> dict[str, Decimal]:
    """Compute 2025 dividends and capital contributions in local currency and USD."""
    subset = equity_events.loc[
        (equity_events["entity_id"] == entity_id)
        & (equity_events["event_date"] >= period_start)
        & (equity_events["event_date"] <= period_end)
    ]
    totals = {
        "dividends_lc": ZERO,
        "dividends_usd": ZERO,
        "contributions_lc": ZERO,
        "contributions_usd": ZERO,
    }
    for _, row in subset.iterrows():
        amount_lc = to_decimal(row["amount"])
        spot_rate = get_fx_rate(fx_rates, row["currency"], "SPOT", row["event_date"])
        amount_usd = amount_lc * spot_rate
        if row["event_type"] == "DIVIDEND":
            totals["dividends_lc"] += amount_lc
            totals["dividends_usd"] += amount_usd
        elif row["event_type"] == "CAPITAL_CONTRIBUTION":
            totals["contributions_lc"] += amount_lc
            totals["contributions_usd"] += amount_usd
        else:
            raise ValueError(f"Unsupported equity event_type: {row['event_type']}")
    return totals


def translate_entity_income_statement(
    entity_id: str,
    currency: str,
    period_start: str,
    closing_period: str,
    tb_lookup: dict[str, Decimal],
    coa: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> tuple[list[dict[str, Any]], Decimal]:
    """Translate all income-statement accounts for one entity at the average rate."""
    avg_rate = get_fx_rate(fx_rates, currency, "AVERAGE", closing_period, period_start)
    is_accounts = coa.loc[coa["statement"] == "IS"].sort_values(
        by="account_id", key=lambda col: col.astype(int)
    )
    rows: list[dict[str, Any]] = []
    net_income_usd = ZERO
    for _, account in is_accounts.iterrows():
        amount_lc = tb_lookup.get(account["account_id"], ZERO)
        amount_usd = -amount_lc * avg_rate
        net_income_usd += amount_usd
        rows.append(
            {
                "entity_id": entity_id,
                "line_item": account["account_name"],
                "amount_usd": amount_usd,
            }
        )
    rows.append(
        {
            "entity_id": entity_id,
            "line_item": "Net income",
            "amount_usd": net_income_usd,
        }
    )
    return rows, net_income_usd


def translate_entity_balance_sheet(
    entity_id: str,
    period_end: str,
    currency: str,
    tb_lookup: dict[str, Decimal],
    fx_rates: pd.DataFrame,
    share_capital_usd: Decimal,
    retained_earnings_usd: Decimal,
) -> tuple[list[dict[str, Any]], dict[str, Decimal]]:
    """Translate one entity's balance sheet at the closing rate and derive CTA."""
    closing_rate = get_fx_rate(fx_rates, currency, "CLOSING", period_end)
    line_values: dict[str, Decimal] = {}

    total_assets = ZERO
    for line_item, account_ids in ASSET_LINE_ACCOUNTS:
        amount_lc = sum((tb_lookup.get(acc, ZERO) for acc in account_ids), ZERO)
        amount_usd = amount_lc * closing_rate
        line_values[line_item] = amount_usd
        total_assets += amount_usd
    line_values["Total assets"] = total_assets

    total_liabilities = ZERO
    for line_item, account_ids in LIABILITY_LINE_ACCOUNTS:
        amount_lc = sum((tb_lookup.get(acc, ZERO) for acc in account_ids), ZERO)
        amount_usd = -amount_lc * closing_rate
        line_values[line_item] = amount_usd
        total_liabilities += amount_usd
    line_values["Total liabilities"] = total_liabilities

    net_assets = total_assets - total_liabilities
    cta_usd = net_assets - share_capital_usd - retained_earnings_usd
    total_equity = share_capital_usd + retained_earnings_usd + cta_usd
    total_liab_and_equity = total_liabilities + total_equity

    line_values["Share capital"] = share_capital_usd
    line_values["Retained earnings"] = retained_earnings_usd
    line_values["Cumulative translation adjustment"] = cta_usd
    line_values["Total equity"] = total_equity
    line_values["Total liabilities and equity"] = total_liab_and_equity

    rows = [
        {
            "entity_id": entity_id,
            "period_end": period_end,
            "line_item": line_item,
            "amount_usd": line_values[line_item],
        }
        for line_item in BALANCE_SHEET_LINE_ORDER
    ]
    return rows, line_values


def translate_all_entities(
    inputs: dict[str, pd.DataFrame],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[tuple[str, str], dict[str, Decimal]]]:
    """Translate 2024/2025 balance sheets and 2025 income statements for all entities."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    opening_equity = inputs["opening_equity"]
    equity_events = inputs["equity_events"]

    bs_rows: list[dict[str, Any]] = []
    is_rows: list[dict[str, Any]] = []
    bs_summary: dict[tuple[str, str], dict[str, Decimal]] = {}

    for _, entity in entities.iterrows():
        entity_id = entity["entity_id"]
        currency = entity["functional_currency"]

        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)
        open_eq = get_opening_equity_usd(opening_equity, entity_id, opening_period)
        event_totals = translate_equity_events(
            equity_events, fx_rates, entity_id, period_start, closing_period
        )

        entity_is_rows, net_income_usd = translate_entity_income_statement(
            entity_id, currency, period_start, closing_period, tb_close, coa, fx_rates
        )
        is_rows.extend(entity_is_rows)

        open_sc = open_eq["SHARE_CAPITAL"]
        open_re = open_eq["RETAINED_EARNINGS"]
        bs_open_rows, open_lines = translate_entity_balance_sheet(
            entity_id, opening_period, currency, tb_open, fx_rates, open_sc, open_re
        )
        bs_rows.extend(bs_open_rows)
        bs_summary[(entity_id, opening_period)] = open_lines

        close_sc = open_sc + event_totals["contributions_usd"]
        close_re = open_re + net_income_usd - event_totals["dividends_usd"]
        bs_close_rows, close_lines = translate_entity_balance_sheet(
            entity_id, closing_period, currency, tb_close, fx_rates, close_sc, close_re
        )
        bs_rows.extend(bs_close_rows)
        bs_summary[(entity_id, closing_period)] = close_lines

    bs_df = pd.DataFrame(bs_rows)
    is_df = pd.DataFrame(is_rows)
    return bs_df, is_df, bs_summary


def build_check_row(
    check: str, entity_id: str, expected: Decimal, actual: Decimal
) -> dict[str, Any]:
    """Create a single validation check record with exact difference and PASS/FAIL."""
    difference = actual - expected
    status = "PASS" if abs(difference) <= TOLERANCE else "FAIL"
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": expected,
        "actual": actual,
        "difference": difference,
        "status": status,
    }


def run_validation_checks(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> pd.DataFrame:
    """Run accounting and translation integrity checks across all entities and periods."""
    entities = inputs["entities"]
    trial_balances = inputs["trial_balances"]
    opening_equity = inputs["opening_equity"]
    equity_events = inputs["equity_events"]
    fx_rates = inputs["fx_rates"]
    ppe_rf = inputs["ppe_rollforward"]

    checks: list[dict[str, Any]] = []
    entity_rows = list(entities.iterrows())

    # 1. Trial balances sum to zero at both dates
    for period_end in (opening_period, closing_period):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_lookup = build_tb_lookup(trial_balances, entity_id, period_end)
            tb_sum = sum(tb_lookup.values(), ZERO)
            checks.append(
                build_check_row(
                    f"trial_balance_zero_{period_end}", entity_id, ZERO, tb_sum
                )
            )

    # 2. Translated balance sheets balance at both dates
    for period_end in (opening_period, closing_period):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            lines = bs_summary[(entity_id, period_end)]
            checks.append(
                build_check_row(
                    f"balance_sheet_balances_{period_end}",
                    entity_id,
                    lines["Total assets"],
                    lines["Total liabilities and equity"],
                )
            )

    # 3. Computed 2024-12-31 CTA matches prior-year reported CTA
    for _, entity in entity_rows:
        entity_id = entity["entity_id"]
        open_eq = get_opening_equity_usd(opening_equity, entity_id, opening_period)
        computed_cta = bs_summary[(entity_id, opening_period)][
            "Cumulative translation adjustment"
        ]
        checks.append(
            build_check_row(
                f"opening_cta_matches_prior_year_{opening_period}",
                entity_id,
                open_eq["CTA"],
                computed_cta,
            )
        )

    # 4. Reporting-currency entities have zero CTA at closing date
    for _, entity in entity_rows:
        if entity["functional_currency"] == "USD":
            entity_id = entity["entity_id"]
            computed_cta = bs_summary[(entity_id, closing_period)][
                "Cumulative translation adjustment"
            ]
            checks.append(
                build_check_row(
                    f"usd_entity_cta_zero_{closing_period}",
                    entity_id,
                    ZERO,
                    computed_cta,
                )
            )

    # 5. Equity events in LC tie to trial balance accounts 3000, 3100, and 3150
    for _, entity in entity_rows:
        entity_id = entity["entity_id"]
        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)
        event_totals = translate_equity_events(
            equity_events, fx_rates, entity_id, period_start, closing_period
        )
        checks.append(
            build_check_row(
                f"dividends_lc_match_tb_{closing_period}",
                entity_id,
                tb_close.get("3150", ZERO),
                event_totals["dividends_lc"],
            )
        )
        sc_change_lc = -(tb_close.get("3000", ZERO) - tb_open.get("3000", ZERO))
        checks.append(
            build_check_row(
                f"capital_contributions_lc_match_tb_{closing_period}",
                entity_id,
                sc_change_lc,
                event_totals["contributions_lc"],
            )
        )
        checks.append(
            build_check_row(
                f"opening_retained_earnings_lc_continuity_{closing_period}",
                entity_id,
                tb_open.get("3100", ZERO),
                tb_close.get("3100", ZERO),
            )
        )

    # 6. PPE net LC ties to fixed-asset rollforward sub-ledger
    for movement, period_end in (("OPENING", opening_period), ("CLOSING", closing_period)):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_lookup = build_tb_lookup(trial_balances, entity_id, period_end)
            tb_ppe_net = tb_lookup.get("1500", ZERO) + tb_lookup.get("1510", ZERO)
            rf_subset = ppe_rf.loc[
                (ppe_rf["entity_id"] == entity_id) & (ppe_rf["movement"] == movement)
            ]
            rf_ppe_net = sum(
                (to_decimal(v) for v in rf_subset["amount_lc"]), ZERO
            )
            checks.append(
                build_check_row(
                    f"ppe_net_lc_matches_subledger_{period_end}",
                    entity_id,
                    rf_ppe_net,
                    tb_ppe_net,
                )
            )

    return pd.DataFrame(checks)


def format_text_table(
    headers: list[str], rows: list[list[str]], right_align_cols: set[int]
) -> str:
    """Render a clean fixed-width ASCII table without optional third-party libraries."""
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    def render_row(cells: list[str]) -> str:
        """Format a single row with column-specific alignment."""
        parts = [
            cell.rjust(widths[idx]) if idx in right_align_cols else cell.ljust(widths[idx])
            for idx, cell in enumerate(cells)
        ]
        return " | ".join(parts)

    separator = "-+-".join("-" * width for width in widths)
    lines = [render_row(headers), separator]
    lines.extend(render_row(row) for row in rows)
    return "\n".join(lines)


def print_statement_matrix(
    title: str,
    df: pd.DataFrame,
    line_order: list[str],
    entity_order: list[str],
) -> None:
    """Print a financial statement with line items as rows and entities as columns."""
    lookup = {
        (row["entity_id"], row["line_item"]): row["amount_usd"]
        for _, row in df.iterrows()
    }
    headers = ["Line item (USD)"] + entity_order
    rows = [
        [line_item]
        + [format_display_amount(lookup[(eid, line_item)]) for eid in entity_order]
        for line_item in line_order
    ]
    right_cols = set(range(1, len(headers)))
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, right_cols))


def print_validation_checks(checks_df: pd.DataFrame) -> None:
    """Print the validation checks table and overall pass/fail summary."""
    title = "Validation Checks"
    headers = ["check", "entity_id", "expected", "actual", "difference", "status"]
    rows = [
        [
            str(row["check"]),
            str(row["entity_id"]),
            format_display_amount(row["expected"]),
            format_display_amount(row["actual"]),
            format_display_amount(row["difference"]),
            str(row["status"]),
        ]
        for _, row in checks_df.iterrows()
    ]
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {2, 3, 4}))
    n_pass = int(np.sum(checks_df["status"].to_numpy() == "PASS"))
    n_total = len(checks_df)
    print(f"\nValidation summary: {n_pass}/{n_total} checks passed.")


def save_outputs(
    bs_df: pd.DataFrame,
    is_df: pd.DataFrame,
    checks_df: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write all output CSV files with plain numeric formatting (>= 2 decimals)."""
    output_dir.mkdir(parents=True, exist_ok=True)

    bs_out = pd.DataFrame(
        {
            "entity_id": bs_df["entity_id"],
            "period_end": bs_df["period_end"],
            "line_item": bs_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in bs_df["amount_usd"]],
        }
    )
    bs_out.to_csv(output_dir / "entity_balance_sheet_usd.csv", index=False)

    is_out = pd.DataFrame(
        {
            "entity_id": is_df["entity_id"],
            "line_item": is_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in is_df["amount_usd"]],
        }
    )
    is_out.to_csv(output_dir / "entity_income_statement_usd.csv", index=False)

    checks_out = pd.DataFrame(
        {
            "check": checks_df["check"],
            "entity_id": checks_df["entity_id"],
            "expected": [format_csv_amount(v) for v in checks_df["expected"]],
            "actual": [format_csv_amount(v) for v in checks_df["actual"]],
            "difference": [format_csv_amount(v) for v in checks_df["difference"]],
            "status": checks_df["status"],
        }
    )
    checks_out.to_csv(output_dir / "checks.csv", index=False)


def main(
    data_dir: Path = Path("data"),
    output_dir: Path = Path("output") / "turn1",
) -> None:
    """Execute Step 1 entity trial-balance translation, checks, printing, and export."""
    inputs = load_inputs(data_dir)
    opening_period, closing_period, period_start = identify_periods(
        inputs["trial_balances"], inputs["fx_rates"]
    )
    entity_order = inputs["entities"]["entity_id"].tolist()

    bs_df, is_df, bs_summary = translate_all_entities(
        inputs, opening_period, closing_period, period_start
    )
    checks_df = run_validation_checks(
        inputs, bs_summary, opening_period, closing_period, period_start
    )

    is_line_order = (
        inputs["coa"]
        .loc[inputs["coa"]["statement"] == "IS"]
        .sort_values(by="account_id", key=lambda col: col.astype(int))["account_name"]
        .tolist()
        + ["Net income"]
    )

    for period_end in (opening_period, closing_period):
        period_bs = bs_df.loc[bs_df["period_end"] == period_end]
        print_statement_matrix(
            f"Translated Entity Balance Sheets ({period_end}, Post-Closing) - USD",
            period_bs,
            list(BALANCE_SHEET_LINE_ORDER),
            entity_order,
        )

    print_statement_matrix(
        f"Translated Entity Income Statements ({period_start} to {closing_period}) - USD",
        is_df,
        is_line_order,
        entity_order,
    )
    print_validation_checks(checks_df)
    save_outputs(bs_df, is_df, checks_df, output_dir)
    print(f"Saved output files to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()