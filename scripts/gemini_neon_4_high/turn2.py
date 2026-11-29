"""FY2025 Year-End Close & Consolidation - Steps 1 & 2: Translation & Consolidation.

Step 1: Translates each Meridian Table Foods group entity's 2024-12-31 and
2025-12-31 trial balances into USD under ASC 830-30 (current-rate method).
Step 2: Consolidates the six translated entities under ASC 810, records all
intercompany eliminations, produces consolidated financial statements and the
consolidated equity roll-forward, and runs full validation checks.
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

ENTITY_BS_LINE_ORDER: tuple[str, ...] = (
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

CONSOLIDATED_IS_LINE_ORDER: tuple[str, ...] = (
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
)

CONSOLIDATED_BS_LINE_ORDER: tuple[str, ...] = (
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

EQUITY_COMPONENTS: tuple[str, ...] = (
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
)

EQUITY_ROLLFORWARD_LINES: tuple[str, ...] = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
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
    """Load all nine source CSV files from the data directory as raw strings."""
    file_map = {
        "entities": "data_entities.csv",
        "coa": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "ic_balances": "data_intercompany_balances.csv",
        "ic_transactions": "data_intercompany_transactions.csv",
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
    """Compute period dividends and capital contributions in local currency and USD."""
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
        for line_item in ENTITY_BS_LINE_ORDER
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

    return pd.DataFrame(bs_rows), pd.DataFrame(is_rows), bs_summary


def build_eliminations(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    is_df: pd.DataFrame,
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> pd.DataFrame:
    """Build double-entry consolidation eliminations (debit positive, credit negative)."""
    entities = inputs["entities"]
    fx_rates = inputs["fx_rates"]
    ic_transactions = inputs["ic_transactions"]
    equity_events = inputs["equity_events"]

    entity_ids = entities["entity_id"].tolist()
    parent_ids = entities.loc[entities["parent_entity_id"] == "", "entity_id"].tolist()
    sub_ids = entities.loc[entities["parent_entity_id"] != "", "entity_id"].tolist()
    is_combined = is_df.groupby("line_item")["amount_usd"].sum().to_dict()

    rows: list[dict[str, Any]] = []

    def add_entry(
        period_end: str,
        elimination: str,
        debit_line: str,
        debit_amount: Decimal,
        credit_line: str,
        credit_amount: Decimal,
    ) -> None:
        """Append the debit and credit sides of one elimination entry."""
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": debit_line,
                "amount_usd": debit_amount,
            }
        )
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": credit_line,
                "amount_usd": credit_amount,
            }
        )

    # Opening-date balance-sheet eliminations (2024-12-31)
    open_loan_dr = sum(
        (bs_summary[(eid, opening_period)]["Intercompany loan payable"] for eid in entity_ids),
        ZERO,
    )
    open_loan_cr = -sum(
        (bs_summary[(eid, opening_period)]["Intercompany loan receivable"] for eid in entity_ids),
        ZERO,
    )
    add_entry(
        opening_period,
        "Intercompany loan",
        "Intercompany loan payable",
        open_loan_dr,
        "Intercompany loan receivable",
        open_loan_cr,
    )

    open_inv_dr = sum(
        (bs_summary[(sid, opening_period)]["Share capital"] for sid in sub_ids), ZERO
    )
    open_inv_cr = -sum(
        (bs_summary[(pid, opening_period)]["Investment in subsidiaries"] for pid in parent_ids),
        ZERO,
    )
    add_entry(
        opening_period,
        "Investment in subsidiaries",
        "Share capital",
        open_inv_dr,
        "Investment in subsidiaries",
        open_inv_cr,
    )

    # Closing-date balance-sheet and income-statement eliminations (2025-12-31)
    close_loan_dr = sum(
        (bs_summary[(eid, closing_period)]["Intercompany loan payable"] for eid in entity_ids),
        ZERO,
    )
    close_loan_cr = -sum(
        (bs_summary[(eid, closing_period)]["Intercompany loan receivable"] for eid in entity_ids),
        ZERO,
    )
    add_entry(
        closing_period,
        "Intercompany loan",
        "Intercompany loan payable",
        close_loan_dr,
        "Intercompany loan receivable",
        close_loan_cr,
    )

    add_entry(
        closing_period,
        "Intercompany interest",
        "Interest income - intercompany",
        is_combined["Interest income - intercompany"],
        "Interest expense - intercompany",
        is_combined["Interest expense - intercompany"],
    )

    sales_rows = ic_transactions.loc[
        (ic_transactions["transaction_type"] == "SALE_OF_GOODS")
        & (ic_transactions["period_end"] == closing_period)
    ]
    ic_cogs_cr = -sum(
        (
            to_decimal(row["amount"])
            * get_fx_rate(
                fx_rates,
                row["denomination_currency"],
                "AVERAGE",
                closing_period,
                period_start,
            )
            for _, row in sales_rows.iterrows()
        ),
        ZERO,
    )
    add_entry(
        closing_period,
        "Intercompany sales of goods",
        "Revenue - intercompany",
        is_combined["Revenue - intercompany"],
        "Cost of goods sold",
        ic_cogs_cr,
    )

    ic_div_events = equity_events.loc[
        (equity_events["event_type"] == "DIVIDEND")
        & (equity_events["counterparty_entity_id"] != "")
        & (equity_events["event_date"] >= period_start)
        & (equity_events["event_date"] <= closing_period)
    ]
    ic_div_cr = -sum(
        (
            to_decimal(row["amount"])
            * get_fx_rate(fx_rates, row["currency"], "SPOT", row["event_date"])
            for _, row in ic_div_events.iterrows()
        ),
        ZERO,
    )
    add_entry(
        closing_period,
        "Intercompany dividends",
        "Dividend income - intercompany",
        is_combined["Dividend income - intercompany"],
        "Dividends declared",
        ic_div_cr,
    )

    close_inv_dr = sum(
        (bs_summary[(sid, closing_period)]["Share capital"] for sid in sub_ids), ZERO
    )
    close_inv_cr = -sum(
        (bs_summary[(pid, closing_period)]["Investment in subsidiaries"] for pid in parent_ids),
        ZERO,
    )
    add_entry(
        closing_period,
        "Investment in subsidiaries",
        "Share capital",
        close_inv_dr,
        "Investment in subsidiaries",
        close_inv_cr,
    )

    return pd.DataFrame(rows)


def sum_eliminations_by_line(
    eliminations_df: pd.DataFrame, period_end: str
) -> dict[str, Decimal]:
    """Aggregate elimination journal entries (debit positive) by line item for one date."""
    subset = eliminations_df.loc[eliminations_df["period_end"] == period_end]
    totals: dict[str, Decimal] = {}
    for _, row in subset.iterrows():
        line_item = row["line_item"]
        totals[line_item] = totals.get(line_item, ZERO) + row["amount_usd"]
    return totals


def consolidate_income_statement(
    is_df: pd.DataFrame,
    eliminations_df: pd.DataFrame,
    closing_period: str,
) -> tuple[pd.DataFrame, dict[str, Decimal]]:
    """Build the consolidated income statement from translated entities and eliminations."""
    combined = is_df.groupby("line_item")["amount_usd"].sum().to_dict()
    elims = sum_eliminations_by_line(eliminations_df, closing_period)

    # In IS presentation (credit positive, debit negative), subtracting Dr+/Cr- applies the entry.
    def post_elim(line_item: str) -> Decimal:
        """Apply elimination adjustment to a combined IS line item."""
        return combined.get(line_item, ZERO) - elims.get(line_item, ZERO)

    revenue = post_elim("Revenue - third parties") + post_elim("Revenue - intercompany")
    cogs = post_elim("Cost of goods sold")
    sga = post_elim("Selling general and administrative expenses")
    depreciation = post_elim("Depreciation expense")
    interest = (
        post_elim("Interest income - intercompany")
        + post_elim("Interest expense - external")
        + post_elim("Interest expense - intercompany")
    )
    fx_gain_loss = post_elim("Foreign exchange transaction gain (loss)")
    dividend_income = post_elim("Dividend income - intercompany")
    tax_expense = post_elim("Income tax expense")
    net_income = (
        revenue
        + cogs
        + sga
        + depreciation
        + interest
        + fx_gain_loss
        + dividend_income
        + tax_expense
    )

    values = {
        "Revenue": revenue,
        "Cost of goods sold": cogs,
        "Selling general and administrative expenses": sga,
        "Depreciation expense": depreciation,
        "Interest expense": interest,
        "Foreign exchange transaction gain (loss)": fx_gain_loss,
        "Income tax expense": tax_expense,
        "Net income": net_income,
    }
    rows = [
        {"line_item": line_item, "amount_usd": values[line_item]}
        for line_item in CONSOLIDATED_IS_LINE_ORDER
    ]
    return pd.DataFrame(rows), values


def consolidate_balance_sheets(
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    eliminations_df: pd.DataFrame,
    entity_ids: list[str],
    opening_period: str,
    closing_period: str,
) -> tuple[pd.DataFrame, dict[str, dict[str, Decimal]], dict[str, dict[str, Decimal]]]:
    """Build consolidated balance sheets at both dates and track eliminated IC residuals."""
    rows: list[dict[str, Any]] = []
    cons_bs_summary: dict[str, dict[str, Decimal]] = {}
    ic_residuals: dict[str, dict[str, Decimal]] = {}

    for period_end in (opening_period, closing_period):
        combined = {
            line_item: sum(
                (bs_summary[(eid, period_end)][line_item] for eid in entity_ids), ZERO
            )
            for line_item in ENTITY_BS_LINE_ORDER
        }
        elims = sum_eliminations_by_line(eliminations_df, period_end)

        # Assets are debit-normal (+elim); liabilities and equity are credit-normal (-elim).
        inv_residual = combined["Investment in subsidiaries"] + elims.get(
            "Investment in subsidiaries", ZERO
        )
        loan_rec_residual = combined["Intercompany loan receivable"] + elims.get(
            "Intercompany loan receivable", ZERO
        )
        loan_pay_residual = combined["Intercompany loan payable"] - elims.get(
            "Intercompany loan payable", ZERO
        )
        ic_residuals[period_end] = {
            "Investment in subsidiaries": inv_residual,
            "Intercompany loan receivable": loan_rec_residual,
            "Intercompany loan payable": loan_pay_residual,
        }

        cash = combined["Cash and cash equivalents"]
        receivables = combined["Trade receivables"]
        inventories = combined["Inventories"]
        ppe_net = combined["Property plant and equipment - net"]
        total_assets = (
            cash + receivables + inventories + ppe_net + inv_residual + loan_rec_residual
        )

        payables = combined["Trade payables"]
        tax_payable = combined["Income taxes payable"]
        lt_debt = combined["Long-term debt"]
        total_liabilities = payables + tax_payable + lt_debt + loan_pay_residual

        share_capital = combined["Share capital"] - elims.get("Share capital", ZERO)
        retained_earnings = combined["Retained earnings"]
        aoci = combined["Cumulative translation adjustment"]
        total_equity = share_capital + retained_earnings + aoci
        total_liab_and_equity = total_liabilities + total_equity

        values = {
            "Cash and cash equivalents": cash,
            "Trade receivables": receivables,
            "Inventories": inventories,
            "Property plant and equipment - net": ppe_net,
            "Total assets": total_assets,
            "Trade payables": payables,
            "Income taxes payable": tax_payable,
            "Long-term debt": lt_debt,
            "Total liabilities": total_liabilities,
            "Share capital": share_capital,
            "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": aoci,
            "Total equity": total_equity,
            "Total liabilities and equity": total_liab_and_equity,
        }
        cons_bs_summary[period_end] = values

        for line_item in CONSOLIDATED_BS_LINE_ORDER:
            rows.append(
                {
                    "period_end": period_end,
                    "line_item": line_item,
                    "amount_usd": values[line_item],
                }
            )

    return pd.DataFrame(rows), cons_bs_summary, ic_residuals


def compute_translation_oci_usd(
    inputs: dict[str, pd.DataFrame],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> Decimal:
    """Compute FY2025 group OCI independently from ASC 830-30 rate differentials."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    equity_events = inputs["equity_events"]

    bs_na_accounts = set(
        coa.loc[
            (coa["statement"] == "BS")
            & (coa["account_type"].isin(["ASSET", "LIABILITY"])),
            "account_id",
        ]
    )
    is_accounts = set(coa.loc[coa["statement"] == "IS", "account_id"])

    total_oci = ZERO
    for _, entity in entities.iterrows():
        entity_id = entity["entity_id"]
        currency = entity["functional_currency"]
        rate_open = get_fx_rate(fx_rates, currency, "CLOSING", opening_period)
        rate_close = get_fx_rate(fx_rates, currency, "CLOSING", closing_period)
        rate_avg = get_fx_rate(fx_rates, currency, "AVERAGE", closing_period, period_start)

        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)

        open_na_lc = sum((tb_open.get(acc, ZERO) for acc in bs_na_accounts), ZERO)
        ni_lc = -sum((tb_close.get(acc, ZERO) for acc in is_accounts), ZERO)

        entity_oci = open_na_lc * (rate_close - rate_open) + ni_lc * (rate_close - rate_avg)

        ev_subset = equity_events.loc[
            (equity_events["entity_id"] == entity_id)
            & (equity_events["event_date"] >= period_start)
            & (equity_events["event_date"] <= closing_period)
        ]
        for _, event in ev_subset.iterrows():
            amount_lc = to_decimal(event["amount"])
            spot_rate = get_fx_rate(fx_rates, event["currency"], "SPOT", event["event_date"])
            if event["event_type"] == "DIVIDEND":
                entity_oci -= amount_lc * (rate_close - spot_rate)
            elif event["event_type"] == "CAPITAL_CONTRIBUTION":
                entity_oci += amount_lc * (rate_close - spot_rate)
        total_oci += entity_oci

    return total_oci


def build_equity_rollforward(
    inputs: dict[str, pd.DataFrame],
    cons_bs_summary: dict[str, dict[str, Decimal]],
    cons_is_values: dict[str, Decimal],
    eliminations_df: pd.DataFrame,
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> tuple[pd.DataFrame, dict[tuple[str, str], Decimal]]:
    """Build the FY2025 consolidated statement of changes in equity roll-forward."""
    entity_ids = inputs["entities"]["entity_id"].tolist()
    elims_close = sum_eliminations_by_line(eliminations_df, closing_period)

    combined_div_usd = sum(
        (
            translate_equity_events(
                inputs["equity_events"],
                inputs["fx_rates"],
                eid,
                period_start,
                closing_period,
            )["dividends_usd"]
            for eid in entity_ids
        ),
        ZERO,
    )
    # Dividends declared is negative in equity roll-forward; Cr elimination reduces outflow.
    cons_dividends = -combined_div_usd - elims_close.get("Dividends declared", ZERO)
    oci_usd = compute_translation_oci_usd(
        inputs, opening_period, closing_period, period_start
    )

    open_bs = cons_bs_summary[opening_period]
    sc_open = open_bs["Share capital"]
    re_open = open_bs["Retained earnings"]
    aoci_open = open_bs["Accumulated other comprehensive income"]
    ni = cons_is_values["Net income"]

    grid: dict[tuple[str, str], Decimal] = {
        ("Share capital", "Opening balance"): sc_open,
        ("Share capital", "Net income"): ZERO,
        ("Share capital", "Dividends declared"): ZERO,
        ("Share capital", "Other comprehensive income"): ZERO,
        ("Share capital", "Closing balance"): sc_open,
        ("Retained earnings", "Opening balance"): re_open,
        ("Retained earnings", "Net income"): ni,
        ("Retained earnings", "Dividends declared"): cons_dividends,
        ("Retained earnings", "Other comprehensive income"): ZERO,
        ("Retained earnings", "Closing balance"): re_open + ni + cons_dividends,
        ("Accumulated other comprehensive income", "Opening balance"): aoci_open,
        ("Accumulated other comprehensive income", "Net income"): ZERO,
        ("Accumulated other comprehensive income", "Dividends declared"): ZERO,
        ("Accumulated other comprehensive income", "Other comprehensive income"): oci_usd,
        ("Accumulated other comprehensive income", "Closing balance"): aoci_open + oci_usd,
    }

    for line_item in EQUITY_ROLLFORWARD_LINES:
        grid[("Total equity", line_item)] = (
            grid[("Share capital", line_item)]
            + grid[("Retained earnings", line_item)]
            + grid[("Accumulated other comprehensive income", line_item)]
        )

    rows = [
        {
            "component": component,
            "line_item": line_item,
            "amount_usd": grid[(component, line_item)],
        }
        for component in EQUITY_COMPONENTS
        for line_item in EQUITY_ROLLFORWARD_LINES
    ]
    return pd.DataFrame(rows), grid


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


def run_entity_checks(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> list[dict[str, Any]]:
    """Run Step 1 entity-level trial balance, translation, equity, and PPE checks."""
    entities = inputs["entities"]
    trial_balances = inputs["trial_balances"]
    opening_equity = inputs["opening_equity"]
    equity_events = inputs["equity_events"]
    fx_rates = inputs["fx_rates"]
    ppe_rf = inputs["ppe_rollforward"]

    checks: list[dict[str, Any]] = []
    entity_rows = list(entities.iterrows())

    for period_end in (opening_period, closing_period):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_sum = sum(build_tb_lookup(trial_balances, entity_id, period_end).values(), ZERO)
            checks.append(
                build_check_row(f"trial_balance_zero_{period_end}", entity_id, ZERO, tb_sum)
            )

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

    for _, entity in entity_rows:
        if entity["functional_currency"] == "USD":
            entity_id = entity["entity_id"]
            computed_cta = bs_summary[(entity_id, closing_period)][
                "Cumulative translation adjustment"
            ]
            checks.append(
                build_check_row(
                    f"usd_entity_cta_zero_{closing_period}", entity_id, ZERO, computed_cta
                )
            )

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

    for movement, period_end in (("OPENING", opening_period), ("CLOSING", closing_period)):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_lookup = build_tb_lookup(trial_balances, entity_id, period_end)
            tb_ppe_net = tb_lookup.get("1500", ZERO) + tb_lookup.get("1510", ZERO)
            rf_subset = ppe_rf.loc[
                (ppe_rf["entity_id"] == entity_id) & (ppe_rf["movement"] == movement)
            ]
            rf_ppe_net = sum((to_decimal(v) for v in rf_subset["amount_lc"]), ZERO)
            checks.append(
                build_check_row(
                    f"ppe_net_lc_matches_subledger_{period_end}",
                    entity_id,
                    rf_ppe_net,
                    tb_ppe_net,
                )
            )

    return checks


def run_consolidation_checks(
    inputs: dict[str, pd.DataFrame],
    eliminations_df: pd.DataFrame,
    is_df: pd.DataFrame,
    cons_is_values: dict[str, Decimal],
    cons_bs_summary: dict[str, dict[str, Decimal]],
    ic_residuals: dict[str, dict[str, Decimal]],
    eq_grid: dict[tuple[str, str], Decimal],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> list[dict[str, Any]]:
    """Run Step 2 elimination, consolidated balance sheet, IS, and equity checks."""
    checks: list[dict[str, Any]] = []
    group_id = "CONSOLIDATED"

    # 1. Every elimination entry nets to zero
    for (period_end, elimination), group in eliminations_df.groupby(
        ["period_end", "elimination"], sort=False
    ):
        entry_sum = sum(group["amount_usd"], ZERO)
        slug = elimination.lower().replace(" ", "_")
        checks.append(
            build_check_row(
                f"elimination_nets_to_zero_{slug}_{period_end}",
                group_id,
                ZERO,
                entry_sum,
            )
        )

    # 2. IC loan eliminations match data_intercompany_balances.csv
    ic_balances = inputs["ic_balances"]
    fx_rates = inputs["fx_rates"]
    for period_end in (opening_period, closing_period):
        bal_rows = ic_balances.loc[ic_balances["as_of"] == period_end]
        expected_loan = sum(
            (
                to_decimal(r["amount"])
                * get_fx_rate(fx_rates, r["denomination_currency"], "CLOSING", period_end)
                for _, r in bal_rows.iterrows()
            ),
            ZERO,
        )
        actual_loan = sum(
            eliminations_df.loc[
                (eliminations_df["period_end"] == period_end)
                & (eliminations_df["elimination"] == "Intercompany loan")
                & (eliminations_df["line_item"] == "Intercompany loan payable"),
                "amount_usd",
            ],
            ZERO,
        )
        checks.append(
            build_check_row(
                f"ic_loan_elim_matches_schedule_{period_end}",
                group_id,
                expected_loan,
                actual_loan,
            )
        )

    # 3. IC interest elimination matches data_intercompany_transactions.csv
    int_rows = inputs["ic_transactions"].loc[
        (inputs["ic_transactions"]["transaction_type"] == "INTEREST")
        & (inputs["ic_transactions"]["period_end"] == closing_period)
    ]
    expected_int = sum(
        (
            to_decimal(r["amount"])
            * get_fx_rate(
                fx_rates, r["denomination_currency"], "AVERAGE", closing_period, period_start
            )
            for _, r in int_rows.iterrows()
        ),
        ZERO,
    )
    actual_int = sum(
        eliminations_df.loc[
            (eliminations_df["period_end"] == closing_period)
            & (eliminations_df["elimination"] == "Intercompany interest")
            & (eliminations_df["line_item"] == "Interest income - intercompany"),
            "amount_usd",
        ],
        ZERO,
    )
    checks.append(
        build_check_row(
            f"ic_interest_elim_matches_schedule_{closing_period}",
            group_id,
            expected_int,
            actual_int,
        )
    )

    # 4. Eliminated IC balance-sheet lines are zero at both dates
    for period_end in (opening_period, closing_period):
        for line_item, residual in ic_residuals[period_end].items():
            slug = line_item.lower().replace(" ", "_")
            checks.append(
                build_check_row(
                    f"eliminated_bs_line_zero_{slug}_{period_end}",
                    group_id,
                    ZERO,
                    residual,
                )
            )

    # 5. Consolidated balance sheet balances at both dates
    for period_end in (opening_period, closing_period):
        bs_vals = cons_bs_summary[period_end]
        checks.append(
            build_check_row(
                f"consolidated_balance_sheet_balances_{period_end}",
                group_id,
                bs_vals["Total assets"],
                bs_vals["Total liabilities and equity"],
            )
        )

    # 6. Consolidated net income reconciles to combined entity NI less IC dividend elim
    combined_ni = sum(
        is_df.loc[is_df["line_item"] == "Net income", "amount_usd"], ZERO
    )
    ic_div_elim = sum(
        eliminations_df.loc[
            (eliminations_df["period_end"] == closing_period)
            & (eliminations_df["elimination"] == "Intercompany dividends")
            & (eliminations_df["line_item"] == "Dividend income - intercompany"),
            "amount_usd",
        ],
        ZERO,
    )
    checks.append(
        build_check_row(
            f"consolidated_net_income_reconciles_{closing_period}",
            group_id,
            combined_ni - ic_div_elim,
            cons_is_values["Net income"],
        )
    )

    # 7. External dividends in equity roll-forward match external dividend events
    ext_divs = inputs["equity_events"].loc[
        (inputs["equity_events"]["event_type"] == "DIVIDEND")
        & (inputs["equity_events"]["counterparty_entity_id"] == "")
        & (inputs["equity_events"]["event_date"] >= period_start)
        & (inputs["equity_events"]["event_date"] <= closing_period)
    ]
    expected_ext_div = -sum(
        (
            to_decimal(r["amount"])
            * get_fx_rate(fx_rates, r["currency"], "SPOT", r["event_date"])
            for _, r in ext_divs.iterrows()
        ),
        ZERO,
    )
    checks.append(
        build_check_row(
            f"consolidated_dividends_match_external_{closing_period}",
            group_id,
            expected_ext_div,
            eq_grid[("Retained earnings", "Dividends declared")],
        )
    )

    # 8. Each closing balance in equity roll-forward equals consolidated balance sheet
    close_bs = cons_bs_summary[closing_period]
    for component in EQUITY_COMPONENTS:
        slug = component.lower().replace(" ", "_")
        checks.append(
            build_check_row(
                f"equity_rollforward_closing_matches_bs_{slug}",
                group_id,
                close_bs[component],
                eq_grid[(component, "Closing balance")],
            )
        )

    return checks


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
    """Print an entity-level financial statement with entities as columns."""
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
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, set(range(1, len(headers)))))


def print_eliminations(eliminations_df: pd.DataFrame) -> None:
    """Print all consolidation elimination entries (debit positive, credit negative)."""
    title = "Consolidation Eliminations (USD; Debit Positive / Credit Negative)"
    headers = ["period_end", "elimination", "line_item", "amount_usd"]
    rows = [
        [
            str(row["period_end"]),
            str(row["elimination"]),
            str(row["line_item"]),
            format_display_amount(row["amount_usd"]),
        ]
        for _, row in eliminations_df.iterrows()
    ]
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {3}))


def print_consolidated_is(
    cons_is_df: pd.DataFrame, period_start: str, closing_period: str
) -> None:
    """Print the consolidated income statement table."""
    title = f"Consolidated Income Statement ({period_start} to {closing_period}) - USD"
    headers = ["Line item", "Amount (USD)"]
    rows = [
        [str(row["line_item"]), format_display_amount(row["amount_usd"])]
        for _, row in cons_is_df.iterrows()
    ]
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {1}))


def print_consolidated_bs(
    cons_bs_summary: dict[str, dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
) -> None:
    """Print comparative consolidated balance sheets for both year-end dates."""
    title = f"Consolidated Balance Sheet ({opening_period} and {closing_period}) - USD"
    headers = ["Line item", opening_period, closing_period]
    rows = [
        [
            line_item,
            format_display_amount(cons_bs_summary[opening_period][line_item]),
            format_display_amount(cons_bs_summary[closing_period][line_item]),
        ]
        for line_item in CONSOLIDATED_BS_LINE_ORDER
    ]
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {1, 2}))


def print_equity_rollforward(
    eq_grid: dict[tuple[str, str], Decimal], period_start: str, closing_period: str
) -> None:
    """Print the consolidated equity roll-forward table."""
    title = f"Consolidated Equity Roll-Forward ({period_start} to {closing_period}) - USD"
    headers = ["Line item"] + list(EQUITY_COMPONENTS)
    rows = [
        [line_item]
        + [
            format_display_amount(eq_grid[(component, line_item)])
            for component in EQUITY_COMPONENTS
        ]
        for line_item in EQUITY_ROLLFORWARD_LINES
    ]
    print(f"\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, set(range(1, len(headers)))))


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
    eliminations_df: pd.DataFrame,
    cons_is_df: pd.DataFrame,
    cons_bs_df: pd.DataFrame,
    equity_rf_df: pd.DataFrame,
    checks_df: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write all Step 1 and Step 2 CSV files with plain numeric formatting (>= 2 decimals)."""
    output_dir.mkdir(parents=True, exist_ok=True)

    pd.DataFrame(
        {
            "entity_id": bs_df["entity_id"],
            "period_end": bs_df["period_end"],
            "line_item": bs_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in bs_df["amount_usd"]],
        }
    ).to_csv(output_dir / "entity_balance_sheet_usd.csv", index=False)

    pd.DataFrame(
        {
            "entity_id": is_df["entity_id"],
            "line_item": is_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in is_df["amount_usd"]],
        }
    ).to_csv(output_dir / "entity_income_statement_usd.csv", index=False)

    pd.DataFrame(
        {
            "period_end": eliminations_df["period_end"],
            "elimination": eliminations_df["elimination"],
            "line_item": eliminations_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in eliminations_df["amount_usd"]],
        }
    ).to_csv(output_dir / "eliminations.csv", index=False)

    pd.DataFrame(
        {
            "line_item": cons_is_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in cons_is_df["amount_usd"]],
        }
    ).to_csv(output_dir / "consolidated_income_statement.csv", index=False)

    pd.DataFrame(
        {
            "period_end": cons_bs_df["period_end"],
            "line_item": cons_bs_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in cons_bs_df["amount_usd"]],
        }
    ).to_csv(output_dir / "consolidated_balance_sheet.csv", index=False)

    pd.DataFrame(
        {
            "component": equity_rf_df["component"],
            "line_item": equity_rf_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in equity_rf_df["amount_usd"]],
        }
    ).to_csv(output_dir / "equity_rollforward.csv", index=False)

    pd.DataFrame(
        {
            "check": checks_df["check"],
            "entity_id": checks_df["entity_id"],
            "expected": [format_csv_amount(v) for v in checks_df["expected"]],
            "actual": [format_csv_amount(v) for v in checks_df["actual"]],
            "difference": [format_csv_amount(v) for v in checks_df["difference"]],
            "status": checks_df["status"],
        }
    ).to_csv(output_dir / "checks.csv", index=False)


def main(
    data_dir: Path = Path("data"),
    output_dir: Path = Path("output") / "turn2",
) -> None:
    """Execute Steps 1 & 2: translation, consolidation, checks, printing, and export."""
    inputs = load_inputs(data_dir)
    opening_period, closing_period, period_start = identify_periods(
        inputs["trial_balances"], inputs["fx_rates"]
    )
    entity_order = inputs["entities"]["entity_id"].tolist()

    bs_df, is_df, bs_summary = translate_all_entities(
        inputs, opening_period, closing_period, period_start
    )
    eliminations_df = build_eliminations(
        inputs, bs_summary, is_df, opening_period, closing_period, period_start
    )
    cons_is_df, cons_is_values = consolidate_income_statement(
        is_df, eliminations_df, closing_period
    )
    cons_bs_df, cons_bs_summary, ic_residuals = consolidate_balance_sheets(
        bs_summary, eliminations_df, entity_order, opening_period, closing_period
    )
    equity_rf_df, eq_grid = build_equity_rollforward(
        inputs,
        cons_bs_summary,
        cons_is_values,
        eliminations_df,
        opening_period,
        closing_period,
        period_start,
    )

    checks = run_entity_checks(
        inputs, bs_summary, opening_period, closing_period, period_start
    ) + run_consolidation_checks(
        inputs,
        eliminations_df,
        is_df,
        cons_is_values,
        cons_bs_summary,
        ic_residuals,
        eq_grid,
        opening_period,
        closing_period,
        period_start,
    )
    checks_df = pd.DataFrame(checks)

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
            list(ENTITY_BS_LINE_ORDER),
            entity_order,
        )

    print_statement_matrix(
        f"Translated Entity Income Statements ({period_start} to {closing_period}) - USD",
        is_df,
        is_line_order,
        entity_order,
    )
    print_eliminations(eliminations_df)
    print_consolidated_is(cons_is_df, period_start, closing_period)
    print_consolidated_bs(cons_bs_summary, opening_period, closing_period)
    print_equity_rollforward(eq_grid, period_start, closing_period)
    print_validation_checks(checks_df)

    save_outputs(
        bs_df,
        is_df,
        eliminations_df,
        cons_is_df,
        cons_bs_df,
        equity_rf_df,
        checks_df,
        output_dir,
    )
    print(f"Saved output files to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()