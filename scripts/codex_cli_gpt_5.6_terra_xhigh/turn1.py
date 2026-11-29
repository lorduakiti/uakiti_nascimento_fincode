"""Translate Meridian Table Foods entity trial balances to USD for FY2025."""

from pathlib import Path

import numpy as np
import pandas as pd


def input_file_names():
    """Return the original input CSV names keyed by their logical dataset."""
    return {
        "entities": "data_entities.csv",
        "accounts": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "intercompany_balances": "data_intercompany_balances.csv",
        "intercompany_transactions": "data_intercompany_transactions.csv",
        "ppe_rollforward": "data_ppe_rollforward_lc.csv",
    }


def required_columns():
    """Return the required columns for each source dataset."""
    return {
        "entities": {
            "entity_id", "entity_name", "country_code", "functional_currency",
            "parent_entity_id", "ownership_pct", "formation_date",
        },
        "accounts": {
            "account_id", "account_name", "account_type", "statement",
            "is_intercompany",
        },
        "trial_balances": {
            "entity_id", "period_end", "tb_stage", "account_id", "currency",
            "amount_lc",
        },
        "fx_rates": {"currency", "rate_type", "rate_date", "period_start", "usd_per_unit"},
        "opening_equity": {"entity_id", "as_of", "component", "amount_usd"},
        "equity_events": {
            "event_id", "entity_id", "event_type", "event_date",
            "counterparty_entity_id", "currency", "amount",
        },
        "intercompany_balances": {
            "as_of", "creditor_entity_id", "debtor_entity_id", "instrument",
            "denomination_currency", "amount", "maturity_date",
        },
        "intercompany_transactions": {
            "transaction_id", "period_start", "period_end", "seller_entity_id",
            "buyer_entity_id", "transaction_type", "denomination_currency", "amount",
        },
        "ppe_rollforward": {
            "entity_id", "period_start", "period_end", "component", "movement",
            "currency", "amount_lc",
        },
    }


def read_inputs(data_directory):
    """Read only the original CSV input files from the supplied data directory."""
    return {
        dataset: pd.read_csv(data_directory / file_name)
        for dataset, file_name in input_file_names().items()
    }


def validate_input_columns(inputs):
    """Raise a clear error when an input file has a missing required column."""
    for dataset, required in required_columns().items():
        missing = required.difference(inputs[dataset].columns)
        if missing:
            raise ValueError(f"{dataset} is missing required columns: {sorted(missing)}")


def prepare_inputs(inputs):
    """Convert monetary and date fields to consistent calculation types."""
    prepared = {name: frame.copy() for name, frame in inputs.items()}
    for dataset, column in (
        ("trial_balances", "amount_lc"),
        ("fx_rates", "usd_per_unit"),
        ("opening_equity", "amount_usd"),
        ("equity_events", "amount"),
        ("intercompany_balances", "amount"),
        ("intercompany_transactions", "amount"),
        ("ppe_rollforward", "amount_lc"),
    ):
        prepared[dataset][column] = pd.to_numeric(prepared[dataset][column], errors="raise")
    for dataset, column in (
        ("trial_balances", "period_end"),
        ("fx_rates", "rate_date"),
        ("opening_equity", "as_of"),
        ("equity_events", "event_date"),
    ):
        prepared[dataset][column] = pd.to_datetime(prepared[dataset][column], errors="raise")
    return prepared


def reporting_periods(trial_balances, accounts):
    """Identify the opening and FY2025 reporting dates from the trial balances."""
    account_statement = accounts[["account_id", "statement"]]
    merged = trial_balances.merge(account_statement, on="account_id", how="left", validate="many_to_one")
    if merged["statement"].isna().any():
        unknown = sorted(merged.loc[merged["statement"].isna(), "account_id"].unique())
        raise ValueError(f"Trial balance contains account IDs absent from the chart: {unknown}")
    income_dates = sorted(merged.loc[merged["statement"].eq("IS"), "period_end"].unique())
    all_dates = sorted(trial_balances["period_end"].unique())
    if len(income_dates) != 1 or len(all_dates) != 2:
        raise ValueError("Expected two balance-sheet dates and income-statement accounts at one current-year date.")
    current_date = pd.Timestamp(income_dates[0])
    opening_dates = [pd.Timestamp(date) for date in all_dates if pd.Timestamp(date) != current_date]
    return opening_dates[0], current_date


def scalar_amount(frame, filters, value_column, description):
    """Return one uniquely identified numeric amount from a DataFrame."""
    selection = frame
    for column, value in filters.items():
        selection = selection.loc[selection[column].eq(value)]
    if len(selection) != 1:
        raise ValueError(f"Expected one {description}; found {len(selection)}.")
    return float(selection.iloc[0][value_column])


def fx_rate(fx_rates, currency, rate_type, rate_date):
    """Return the USD-per-unit exchange rate for one currency, type, and date."""
    return scalar_amount(
        fx_rates,
        {"currency": currency, "rate_type": rate_type, "rate_date": pd.Timestamp(rate_date)},
        "usd_per_unit",
        f"{rate_type} FX rate for {currency} on {pd.Timestamp(rate_date).date()}",
    )


def account_name_to_id(accounts):
    """Return a lookup from chart-of-accounts name to account ID."""
    if accounts["account_name"].duplicated().any():
        raise ValueError("Chart of accounts contains duplicate account names.")
    return accounts.set_index("account_name")["account_id"].to_dict()


def amount_by_account(trial_balances, entity_id, period_end):
    """Return local-currency balances by account ID for one entity and date."""
    selected = trial_balances.loc[
        trial_balances["entity_id"].eq(entity_id)
        & trial_balances["period_end"].eq(pd.Timestamp(period_end))
    ]
    return selected.groupby("account_id", dropna=False)["amount_lc"].sum().to_dict()


def account_balance(amounts, name_to_id, account_name):
    """Return a local balance for an account name, treating an absent account as zero."""
    if account_name not in name_to_id:
        raise ValueError(f"Required chart account is missing: {account_name}")
    return float(amounts.get(name_to_id[account_name], 0.0))


def translated_income_statement(entities, accounts, trial_balances, fx_rates, current_date):
    """Translate every FY2025 income-statement account at the average rate."""
    income_accounts = accounts.loc[accounts["statement"].eq("IS"), ["account_id", "account_name"]]
    rows = []
    for entity in entities.itertuples(index=False):
        rate = fx_rate(fx_rates, entity.functional_currency, "AVERAGE", current_date)
        balances = amount_by_account(trial_balances, entity.entity_id, current_date)
        net_income = 0.0
        for account in income_accounts.itertuples(index=False):
            local_amount = float(balances.get(account.account_id, 0.0))
            translated_amount = -local_amount * rate
            rows.append({
                "entity_id": entity.entity_id,
                "line_item": account.account_name,
                "amount_usd": translated_amount,
            })
            net_income += translated_amount
        rows.append({
            "entity_id": entity.entity_id,
            "line_item": "Net income",
            "amount_usd": net_income,
        })
    return pd.DataFrame(rows)


def opening_equity_amount(opening_equity, entity_id, component, opening_date):
    """Return a prior-year translated equity balance using its ledger sign."""
    return scalar_amount(
        opening_equity,
        {"entity_id": entity_id, "component": component, "as_of": pd.Timestamp(opening_date)},
        "amount_usd",
        f"opening {component} amount for {entity_id}",
    )


def event_usd_amount(equity_events, fx_rates, entity_id, event_type, opening_date, current_date):
    """Translate current-year equity events for an entity at their spot rates."""
    selected = equity_events.loc[
        equity_events["entity_id"].eq(entity_id)
        & equity_events["event_type"].eq(event_type)
        & equity_events["event_date"].gt(pd.Timestamp(opening_date))
        & equity_events["event_date"].le(pd.Timestamp(current_date))
    ]
    return sum(
        float(row.amount) * fx_rate(fx_rates, row.currency, "SPOT", row.event_date)
        for row in selected.itertuples(index=False)
    )


def balance_line_items():
    """Return required balance-sheet line items in presentation order."""
    return (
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


def translated_assets_and_liabilities(amounts, name_to_id, closing_rate):
    """Translate asset and liability presentation amounts at the closing rate."""
    assets = {
        "Cash and cash equivalents": account_balance(amounts, name_to_id, "Cash and cash equivalents") * closing_rate,
        "Trade receivables": account_balance(amounts, name_to_id, "Trade receivables") * closing_rate,
        "Inventories": account_balance(amounts, name_to_id, "Inventories") * closing_rate,
        "Property plant and equipment - net": (
            account_balance(amounts, name_to_id, "Property plant and equipment - gross")
            + account_balance(amounts, name_to_id, "Accumulated depreciation")
        ) * closing_rate,
        "Investment in subsidiaries": account_balance(amounts, name_to_id, "Investment in subsidiaries") * closing_rate,
        "Intercompany loan receivable": account_balance(amounts, name_to_id, "Intercompany loan receivable") * closing_rate,
    }
    liabilities = {
        "Trade payables": -account_balance(amounts, name_to_id, "Trade payables") * closing_rate,
        "Income taxes payable": -account_balance(amounts, name_to_id, "Income taxes payable") * closing_rate,
        "Long-term debt": -account_balance(amounts, name_to_id, "Long-term debt") * closing_rate,
        "Intercompany loan payable": -account_balance(amounts, name_to_id, "Intercompany loan payable") * closing_rate,
    }
    return assets, liabilities


def net_income_lookup(income_statement):
    """Return each entity's translated FY2025 net income."""
    net_income = income_statement.loc[income_statement["line_item"].eq("Net income")]
    return net_income.set_index("entity_id")["amount_usd"].to_dict()


def translated_balance_sheets(
    entities,
    trial_balances,
    fx_rates,
    opening_equity,
    equity_events,
    income_statement,
    accounts,
    opening_date,
    current_date,
):
    """Build opening and post-closing current-year USD balance sheets for all entities."""
    name_to_id = account_name_to_id(accounts)
    net_income = net_income_lookup(income_statement)
    rows = []
    for entity in entities.itertuples(index=False):
        opening_share_capital = -opening_equity_amount(
            opening_equity, entity.entity_id, "SHARE_CAPITAL", opening_date
        )
        opening_retained_earnings = -opening_equity_amount(
            opening_equity, entity.entity_id, "RETAINED_EARNINGS", opening_date
        )
        contribution_usd = event_usd_amount(
            equity_events, fx_rates, entity.entity_id, "CAPITAL_CONTRIBUTION", opening_date, current_date
        )
        dividends_usd = event_usd_amount(
            equity_events, fx_rates, entity.entity_id, "DIVIDEND", opening_date, current_date
        )
        for period_end in (opening_date, current_date):
            rate = fx_rate(fx_rates, entity.functional_currency, "CLOSING", period_end)
            balances = amount_by_account(trial_balances, entity.entity_id, period_end)
            assets, liabilities = translated_assets_and_liabilities(balances, name_to_id, rate)
            total_assets = sum(assets.values())
            total_liabilities = sum(liabilities.values())
            if period_end == opening_date:
                share_capital = opening_share_capital
                retained_earnings = opening_retained_earnings
            else:
                share_capital = opening_share_capital + contribution_usd
                retained_earnings = opening_retained_earnings + net_income[entity.entity_id] - dividends_usd
            cta = total_assets - total_liabilities - share_capital - retained_earnings
            equity = {
                "Share capital": share_capital,
                "Retained earnings": retained_earnings,
                "Cumulative translation adjustment": cta,
            }
            presented = {
                **assets,
                "Total assets": total_assets,
                **liabilities,
                "Total liabilities": total_liabilities,
                **equity,
                "Total equity": sum(equity.values()),
                "Total liabilities and equity": total_liabilities + sum(equity.values()),
            }
            rows.extend({
                "entity_id": entity.entity_id,
                "period_end": pd.Timestamp(period_end).date().isoformat(),
                "line_item": line_item,
                "amount_usd": presented[line_item],
            } for line_item in balance_line_items())
    return pd.DataFrame(rows)


def check_row(check, entity_id, expected, actual):
    """Create a standardized validation result row."""
    difference = float(actual) - float(expected)
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": float(expected),
        "actual": float(actual),
        "difference": difference,
        "status": "PASS" if np.isclose(difference, 0.0, rtol=0.0, atol=0.005) else "FAIL",
    }


def normalize_zeroes(frame, columns):
    """Replace numerical signed zeroes with ordinary zeroes for clean presentation."""
    normalized = frame.copy()
    for column in columns:
        if column in normalized.columns:
            normalized.loc[np.isclose(normalized[column], 0.0, rtol=0.0, atol=1e-12), column] = 0.0
    return normalized


def trial_balance_checks(trial_balances):
    """Check that every local-currency trial balance has a zero total."""
    grouped = trial_balances.groupby(["entity_id", "period_end"], as_index=False)["amount_lc"].sum()
    return [
        check_row(
            "Trial balance sums to zero",
            f"{row.entity_id} | {pd.Timestamp(row.period_end).date().isoformat()}",
            0.0,
            row.amount_lc,
        )
        for row in grouped.itertuples(index=False)
    ]


def translated_balance_sheet_checks(balance_sheets):
    """Check that each USD balance sheet has equal assets and liabilities plus equity."""
    totals = balance_sheets.loc[
        balance_sheets["line_item"].isin(["Total assets", "Total liabilities and equity"])
    ].pivot(index=["entity_id", "period_end"], columns="line_item", values="amount_usd").reset_index()
    return [
        check_row(
            "Translated balance sheet balances",
            f"{row['entity_id']} | {row['period_end']}",
            row["Total assets"],
            row["Total liabilities and equity"],
        )
        for _, row in totals.iterrows()
    ]


def opening_cta_checks(balance_sheets, opening_equity, opening_date):
    """Check that computed opening CTA agrees with the prior reported CTA."""
    calculated = balance_sheets.loc[
        balance_sheets["period_end"].eq(pd.Timestamp(opening_date).date().isoformat())
        & balance_sheets["line_item"].eq("Cumulative translation adjustment"),
        ["entity_id", "amount_usd"],
    ]
    return [
        check_row(
            "Opening CTA agrees with reported CTA",
            row.entity_id,
            opening_equity_amount(opening_equity, row.entity_id, "CTA", opening_date),
            -row.amount_usd,
        )
        for row in calculated.itertuples(index=False)
    ]


def build_checks(trial_balances, balance_sheets, opening_equity, opening_date):
    """Build all required validation checks in a single output table."""
    rows = (
        trial_balance_checks(trial_balances)
        + translated_balance_sheet_checks(balance_sheets)
        + opening_cta_checks(balance_sheets, opening_equity, opening_date)
    )
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


def printable_table(frame):
    """Return a copy with monetary values formatted to two decimal places for display."""
    formatted = frame.copy()
    for column in ("amount_usd", "expected", "actual", "difference"):
        if column in formatted.columns:
            formatted[column] = formatted[column].map(lambda value: f"{float(value):.2f}")
    return formatted


def print_table(title, frame):
    """Print a clearly titled table without optional third-party formatting packages."""
    print(f"\n{title}\n{'=' * len(title)}")
    print(printable_table(frame).to_string(index=False))


def write_outputs(output_directory, balance_sheets, income_statement, checks):
    """Write the three prescribed CSV outputs with plain two-decimal USD amounts."""
    output_directory.mkdir(parents=True, exist_ok=True)
    balance_sheets.to_csv(output_directory / "entity_balance_sheet_usd.csv", index=False, float_format="%.2f")
    income_statement.to_csv(output_directory / "entity_income_statement_usd.csv", index=False, float_format="%.2f")
    checks.to_csv(output_directory / "checks.csv", index=False, float_format="%.2f")


def main():
    """Run the FY2025 entity translation and save and print all required outputs."""
    project_directory = Path(__file__).resolve().parent
    inputs = read_inputs(project_directory / "data")
    validate_input_columns(inputs)
    data = prepare_inputs(inputs)
    opening_date, current_date = reporting_periods(data["trial_balances"], data["accounts"])
    income_statement = translated_income_statement(
        data["entities"], data["accounts"], data["trial_balances"], data["fx_rates"], current_date
    )
    income_statement = normalize_zeroes(income_statement, ["amount_usd"])
    balance_sheets = translated_balance_sheets(
        data["entities"],
        data["trial_balances"],
        data["fx_rates"],
        data["opening_equity"],
        data["equity_events"],
        income_statement,
        data["accounts"],
        opening_date,
        current_date,
    )
    balance_sheets = normalize_zeroes(balance_sheets, ["amount_usd"])
    checks = build_checks(data["trial_balances"], balance_sheets, data["opening_equity"], opening_date)
    checks = normalize_zeroes(checks, ["expected", "actual", "difference"])
    write_outputs(project_directory / "output" / "turn1", balance_sheets, income_statement, checks)
    print_table("ENTITY BALANCE SHEETS — USD", balance_sheets)
    print_table("ENTITY INCOME STATEMENTS — USD", income_statement)
    print_table("VALIDATION CHECKS", checks)


if __name__ == "__main__":
    main()
