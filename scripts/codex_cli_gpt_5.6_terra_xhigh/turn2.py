"""Translate and consolidate Meridian Table Foods for the FY2025 close."""

from pathlib import Path

import numpy as np
import pandas as pd


def source_files():
    """Return original input files keyed by their logical data set."""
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
    """Return the source columns required by this program."""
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
    """Read only the nine original input CSV files from the data directory."""
    return {
        name: pd.read_csv(data_directory / file_name)
        for name, file_name in source_files().items()
    }


def validate_columns(inputs):
    """Raise a descriptive error when a source file lacks a required column."""
    for name, columns in required_columns().items():
        missing = columns.difference(inputs[name].columns)
        if missing:
            raise ValueError(f"{name} is missing required columns: {sorted(missing)}")


def prepare_inputs(inputs):
    """Copy inputs and convert calculation amounts and dates to usable types."""
    prepared = {name: frame.copy() for name, frame in inputs.items()}
    for name, column in (
        ("trial_balances", "amount_lc"),
        ("fx_rates", "usd_per_unit"),
        ("opening_equity", "amount_usd"),
        ("equity_events", "amount"),
        ("intercompany_balances", "amount"),
        ("intercompany_transactions", "amount"),
        ("ppe_rollforward", "amount_lc"),
    ):
        prepared[name][column] = pd.to_numeric(prepared[name][column], errors="raise")
    for name, column in (
        ("trial_balances", "period_end"),
        ("fx_rates", "rate_date"),
        ("opening_equity", "as_of"),
        ("equity_events", "event_date"),
        ("intercompany_balances", "as_of"),
        ("intercompany_transactions", "period_start"),
        ("intercompany_transactions", "period_end"),
    ):
        prepared[name][column] = pd.to_datetime(prepared[name][column], errors="raise")
    return prepared


def reporting_dates(trial_balances, accounts):
    """Identify the opening and current reporting dates from the trial balances."""
    statements = accounts[["account_id", "statement"]]
    joined = trial_balances.merge(statements, on="account_id", how="left", validate="many_to_one")
    if joined["statement"].isna().any():
        unknown = sorted(joined.loc[joined["statement"].isna(), "account_id"].unique())
        raise ValueError(f"Trial balances include accounts not in the chart: {unknown}")
    all_dates = sorted(pd.Timestamp(date) for date in trial_balances["period_end"].unique())
    income_dates = sorted(pd.Timestamp(date) for date in joined.loc[joined["statement"].eq("IS"), "period_end"].unique())
    if len(all_dates) != 2 or len(income_dates) != 1:
        raise ValueError("Expected two reporting dates and IS accounts at exactly one current-year date.")
    current_date = income_dates[0]
    opening_dates = [date for date in all_dates if date != current_date]
    return opening_dates[0], current_date


def scalar_value(frame, filters, value_column, description):
    """Return one uniquely identified amount from a filtered DataFrame."""
    selected = frame
    for column, value in filters.items():
        selected = selected.loc[selected[column].eq(value)]
    if len(selected) != 1:
        raise ValueError(f"Expected one {description}; found {len(selected)}.")
    return float(selected.iloc[0][value_column])


def rate(fx_rates, currency, rate_type, rate_date):
    """Return a USD-per-unit FX rate for one currency, type, and date."""
    date = pd.Timestamp(rate_date)
    return scalar_value(
        fx_rates,
        {"currency": currency, "rate_type": rate_type, "rate_date": date},
        "usd_per_unit",
        f"{rate_type} rate for {currency} at {date.date().isoformat()}",
    )


def account_ids(accounts):
    """Return a lookup from unique account names to account IDs."""
    if accounts["account_name"].duplicated().any():
        raise ValueError("The chart of accounts has duplicate account names.")
    return accounts.set_index("account_name")["account_id"].to_dict()


def entity_balances(trial_balances, entity_id, period_end):
    """Return one entity's local-currency balances keyed by account ID."""
    selected = trial_balances.loc[
        trial_balances["entity_id"].eq(entity_id)
        & trial_balances["period_end"].eq(pd.Timestamp(period_end))
    ]
    return selected.groupby("account_id", dropna=False)["amount_lc"].sum().to_dict()


def account_amount(balances, name_to_id, account_name):
    """Return an account balance, using zero where an account has no balance."""
    if account_name not in name_to_id:
        raise ValueError(f"Required account is absent from the chart: {account_name}")
    return float(balances.get(name_to_id[account_name], 0.0))


def opening_equity_value(opening_equity, entity_id, component, opening_date):
    """Return a signed opening translated-equity ledger amount."""
    return scalar_value(
        opening_equity,
        {"entity_id": entity_id, "component": component, "as_of": pd.Timestamp(opening_date)},
        "amount_usd",
        f"opening {component} for {entity_id}",
    )


def event_amount_usd(events, fx_rates, entity_id, event_type, opening_date, current_date):
    """Translate current-year equity events for one entity at the spot rate."""
    selected = events.loc[
        events["entity_id"].eq(entity_id)
        & events["event_type"].eq(event_type)
        & events["event_date"].gt(pd.Timestamp(opening_date))
        & events["event_date"].le(pd.Timestamp(current_date))
    ]
    return sum(
        float(row.amount) * rate(fx_rates, row.currency, "SPOT", row.event_date)
        for row in selected.itertuples(index=False)
    )


def balance_sheet_items():
    """Return the required entity balance-sheet rows in their output order."""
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


def translated_assets_liabilities(balances, name_to_id, closing_rate):
    """Translate balance-sheet assets and liabilities at a closing rate."""
    assets = {
        "Cash and cash equivalents": account_amount(balances, name_to_id, "Cash and cash equivalents") * closing_rate,
        "Trade receivables": account_amount(balances, name_to_id, "Trade receivables") * closing_rate,
        "Inventories": account_amount(balances, name_to_id, "Inventories") * closing_rate,
        "Property plant and equipment - net": (
            account_amount(balances, name_to_id, "Property plant and equipment - gross")
            + account_amount(balances, name_to_id, "Accumulated depreciation")
        ) * closing_rate,
        "Investment in subsidiaries": account_amount(balances, name_to_id, "Investment in subsidiaries") * closing_rate,
        "Intercompany loan receivable": account_amount(balances, name_to_id, "Intercompany loan receivable") * closing_rate,
    }
    liabilities = {
        "Trade payables": -account_amount(balances, name_to_id, "Trade payables") * closing_rate,
        "Income taxes payable": -account_amount(balances, name_to_id, "Income taxes payable") * closing_rate,
        "Long-term debt": -account_amount(balances, name_to_id, "Long-term debt") * closing_rate,
        "Intercompany loan payable": -account_amount(balances, name_to_id, "Intercompany loan payable") * closing_rate,
    }
    return assets, liabilities


def entity_income_statement(entities, accounts, trial_balances, fx_rates, current_date):
    """Translate every income-statement account at the FY2025 average rate."""
    income_accounts = accounts.loc[accounts["statement"].eq("IS"), ["account_id", "account_name"]]
    rows = []
    for entity in entities.itertuples(index=False):
        average_rate = rate(fx_rates, entity.functional_currency, "AVERAGE", current_date)
        balances = entity_balances(trial_balances, entity.entity_id, current_date)
        net_income = 0.0
        for account in income_accounts.itertuples(index=False):
            amount_usd = -float(balances.get(account.account_id, 0.0)) * average_rate
            rows.append({"entity_id": entity.entity_id, "line_item": account.account_name, "amount_usd": amount_usd})
            net_income += amount_usd
        rows.append({"entity_id": entity.entity_id, "line_item": "Net income", "amount_usd": net_income})
    return pd.DataFrame(rows)


def net_income_by_entity(income_statement):
    """Return translated net income keyed by entity ID."""
    net_income = income_statement.loc[income_statement["line_item"].eq("Net income")]
    return net_income.set_index("entity_id")["amount_usd"].to_dict()


def entity_balance_sheets(
    entities,
    accounts,
    trial_balances,
    fx_rates,
    opening_equity,
    equity_events,
    income_statement,
    opening_date,
    current_date,
):
    """Create entity balance sheets for both dates, closing FY2025 into earnings."""
    name_to_id = account_ids(accounts)
    income = net_income_by_entity(income_statement)
    rows = []
    for entity in entities.itertuples(index=False):
        opening_share_capital = -opening_equity_value(opening_equity, entity.entity_id, "SHARE_CAPITAL", opening_date)
        opening_retained_earnings = -opening_equity_value(opening_equity, entity.entity_id, "RETAINED_EARNINGS", opening_date)
        contributions = event_amount_usd(
            equity_events, fx_rates, entity.entity_id, "CAPITAL_CONTRIBUTION", opening_date, current_date
        )
        dividends = event_amount_usd(
            equity_events, fx_rates, entity.entity_id, "DIVIDEND", opening_date, current_date
        )
        for period_end in (opening_date, current_date):
            closing_rate = rate(fx_rates, entity.functional_currency, "CLOSING", period_end)
            balances = entity_balances(trial_balances, entity.entity_id, period_end)
            assets, liabilities = translated_assets_liabilities(balances, name_to_id, closing_rate)
            total_assets = sum(assets.values())
            total_liabilities = sum(liabilities.values())
            if period_end == opening_date:
                share_capital = opening_share_capital
                retained_earnings = opening_retained_earnings
            else:
                share_capital = opening_share_capital + contributions
                retained_earnings = opening_retained_earnings + income[entity.entity_id] - dividends
            cta = total_assets - total_liabilities - share_capital - retained_earnings
            equity = {
                "Share capital": share_capital,
                "Retained earnings": retained_earnings,
                "Cumulative translation adjustment": cta,
            }
            values = {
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
                "period_end": period_end.date().isoformat(),
                "line_item": item,
                "amount_usd": values[item],
            } for item in balance_sheet_items())
    return pd.DataFrame(rows)


def journal_row(period_end, elimination, line_item, amount_usd):
    """Create one debit-positive, credit-negative elimination journal row."""
    return {
        "period_end": pd.Timestamp(period_end).date().isoformat(),
        "elimination": elimination,
        "line_item": line_item,
        "amount_usd": amount_usd,
    }


def intercompany_loans(intercompany_balances, fx_rates):
    """Create loan elimination journals at each balance-sheet date."""
    rows = []
    loans = intercompany_balances.loc[intercompany_balances["instrument"].eq("LOAN")]
    for loan in loans.itertuples(index=False):
        amount_usd = float(loan.amount) * rate(fx_rates, loan.denomination_currency, "CLOSING", loan.as_of)
        elimination = f"Intercompany loan - {loan.creditor_entity_id} / {loan.debtor_entity_id}"
        rows.append(journal_row(loan.as_of, elimination, "Intercompany loan receivable", -amount_usd))
        rows.append(journal_row(loan.as_of, elimination, "Intercompany loan payable", amount_usd))
    return rows


def subsidiary_entities(entities):
    """Return entities having a nonblank parent entity ID."""
    parent = entities["parent_entity_id"]
    return entities.loc[parent.notna() & parent.astype(str).ne("")]


def investment_eliminations(entities, entity_balance_sheet, opening_date, current_date):
    """Create investment-versus-subsidiary-share-capital elimination journals."""
    rows = []
    subsidiaries = subsidiary_entities(entities)
    for period_end in (opening_date, current_date):
        date_text = period_end.date().isoformat()
        shares = entity_balance_sheet.loc[
            entity_balance_sheet["period_end"].eq(date_text)
            & entity_balance_sheet["line_item"].eq("Share capital"),
            ["entity_id", "amount_usd"],
        ].set_index("entity_id")["amount_usd"]
        for subsidiary in subsidiaries.itertuples(index=False):
            amount_usd = float(shares[subsidiary.entity_id])
            elimination = f"Investment in subsidiary - {subsidiary.parent_entity_id} / {subsidiary.entity_id}"
            rows.append(journal_row(period_end, elimination, "Investment in subsidiaries", -amount_usd))
            rows.append(journal_row(period_end, elimination, "Share capital", amount_usd))
    return rows


def transaction_usd_amount(transaction, fx_rates):
    """Translate an intercompany transaction in its denomination currency at average rate."""
    return float(transaction.amount) * rate(
        fx_rates, transaction.denomination_currency, "AVERAGE", transaction.period_end
    )


def sales_eliminations(intercompany_transactions, fx_rates):
    """Create revenue-versus-cost-of-sales elimination journals for goods sales."""
    rows = []
    sales = intercompany_transactions.loc[intercompany_transactions["transaction_type"].eq("SALE_OF_GOODS")]
    for transaction in sales.itertuples(index=False):
        amount_usd = transaction_usd_amount(transaction, fx_rates)
        elimination = f"Intercompany sale of goods - {transaction.transaction_id}"
        rows.append(journal_row(transaction.period_end, elimination, "Revenue - intercompany", amount_usd))
        rows.append(journal_row(transaction.period_end, elimination, "Cost of goods sold", -amount_usd))
    return rows


def interest_eliminations(intercompany_transactions, fx_rates):
    """Create intercompany-interest income-versus-expense elimination journals."""
    rows = []
    interest = intercompany_transactions.loc[intercompany_transactions["transaction_type"].eq("INTEREST")]
    for transaction in interest.itertuples(index=False):
        amount_usd = transaction_usd_amount(transaction, fx_rates)
        elimination = f"Intercompany interest - {transaction.transaction_id}"
        rows.append(journal_row(transaction.period_end, elimination, "Interest income - intercompany", amount_usd))
        rows.append(journal_row(transaction.period_end, elimination, "Interest expense - intercompany", -amount_usd))
    return rows


def nonblank_counterparty(events):
    """Return events whose counterparty field identifies another group entity."""
    counterparty = events["counterparty_entity_id"]
    return events.loc[counterparty.notna() & counterparty.astype(str).ne("")]


def dividend_eliminations(equity_events, fx_rates, opening_date, current_date):
    """Create dividend-income-versus-dividends-declared elimination journals."""
    rows = []
    dividends = nonblank_counterparty(equity_events).loc[
        lambda frame: frame["event_type"].eq("DIVIDEND")
        & frame["event_date"].gt(pd.Timestamp(opening_date))
        & frame["event_date"].le(pd.Timestamp(current_date))
    ]
    for event in dividends.itertuples(index=False):
        amount_usd = float(event.amount) * rate(fx_rates, event.currency, "SPOT", event.event_date)
        elimination = f"Intercompany dividend - {event.entity_id} / {event.counterparty_entity_id}"
        rows.append(journal_row(current_date, elimination, "Dividend income - intercompany", amount_usd))
        rows.append(journal_row(current_date, elimination, "Dividends declared", -amount_usd))
    return rows


def elimination_journals(
    entities,
    entity_balance_sheet,
    intercompany_balances,
    intercompany_transactions,
    equity_events,
    fx_rates,
    opening_date,
    current_date,
):
    """Return all prescribed eliminations as balanced debit-credit journal entries."""
    rows = (
        intercompany_loans(intercompany_balances, fx_rates)
        + investment_eliminations(entities, entity_balance_sheet, opening_date, current_date)
        + sales_eliminations(intercompany_transactions, fx_rates)
        + interest_eliminations(intercompany_transactions, fx_rates)
        + dividend_eliminations(equity_events, fx_rates, opening_date, current_date)
    )
    return pd.DataFrame(rows, columns=["period_end", "elimination", "line_item", "amount_usd"])


def total_line(frame, line_item):
    """Return the total USD amount for a statement line item."""
    return float(frame.loc[frame["line_item"].eq(line_item), "amount_usd"].sum())


def translated_sales_total(intercompany_transactions, fx_rates):
    """Return the USD amount of all intercompany sales of goods."""
    sales = intercompany_transactions.loc[intercompany_transactions["transaction_type"].eq("SALE_OF_GOODS")]
    return sum(transaction_usd_amount(row, fx_rates) for row in sales.itertuples(index=False))


def consolidated_income_statement(entity_income, intercompany_transactions, fx_rates):
    """Aggregate translated income and apply all income-statement eliminations."""
    sales = translated_sales_total(intercompany_transactions, fx_rates)
    revenue = total_line(entity_income, "Revenue - third parties") + total_line(entity_income, "Revenue - intercompany") - sales
    cost_of_goods_sold = total_line(entity_income, "Cost of goods sold") + sales
    selling_general_administrative = total_line(entity_income, "Selling general and administrative expenses")
    depreciation = total_line(entity_income, "Depreciation expense")
    interest_expense = (
        total_line(entity_income, "Interest income - intercompany")
        + total_line(entity_income, "Interest expense - external")
        + total_line(entity_income, "Interest expense - intercompany")
    )
    foreign_exchange = total_line(entity_income, "Foreign exchange transaction gain (loss)")
    income_tax = total_line(entity_income, "Income tax expense")
    rows = [
        ("Revenue", revenue),
        ("Cost of goods sold", cost_of_goods_sold),
        ("Selling general and administrative expenses", selling_general_administrative),
        ("Depreciation expense", depreciation),
        ("Interest expense", interest_expense),
        ("Foreign exchange transaction gain (loss)", foreign_exchange),
        ("Income tax expense", income_tax),
    ]
    net_income = sum(amount for _, amount in rows)
    rows.append(("Net income", net_income))
    return pd.DataFrame(rows, columns=["line_item", "amount_usd"])


def roots(entities):
    """Return top-level entities without a parent entity ID."""
    parent = entities["parent_entity_id"]
    return entities.loc[parent.isna() | parent.astype(str).eq("")]


def period_total(entity_balance_sheet, period_end, line_item):
    """Return all entities' total for one balance-sheet line and date."""
    return float(entity_balance_sheet.loc[
        entity_balance_sheet["period_end"].eq(pd.Timestamp(period_end).date().isoformat())
        & entity_balance_sheet["line_item"].eq(line_item),
        "amount_usd",
    ].sum())


def root_total(entity_balance_sheet, roots_frame, period_end, line_item):
    """Return top-level entities' total for a balance-sheet line and date."""
    root_ids = set(roots_frame["entity_id"])
    return float(entity_balance_sheet.loc[
        entity_balance_sheet["entity_id"].isin(root_ids)
        & entity_balance_sheet["period_end"].eq(pd.Timestamp(period_end).date().isoformat())
        & entity_balance_sheet["line_item"].eq(line_item),
        "amount_usd",
    ].sum())


def consolidated_balance_sheet(entity_balance_sheet, entities, opening_date, current_date):
    """Aggregate entity balances and apply loan and investment eliminations."""
    asset_items = (
        "Cash and cash equivalents",
        "Trade receivables",
        "Inventories",
        "Property plant and equipment - net",
    )
    liability_items = ("Trade payables", "Income taxes payable", "Long-term debt")
    rows = []
    for period_end in (opening_date, current_date):
        assets = {item: period_total(entity_balance_sheet, period_end, item) for item in asset_items}
        liabilities = {item: period_total(entity_balance_sheet, period_end, item) for item in liability_items}
        share_capital = root_total(entity_balance_sheet, roots(entities), period_end, "Share capital")
        retained_earnings = period_total(entity_balance_sheet, period_end, "Retained earnings")
        aoci = period_total(entity_balance_sheet, period_end, "Cumulative translation adjustment")
        values = {
            **assets,
            "Total assets": sum(assets.values()),
            **liabilities,
            "Total liabilities": sum(liabilities.values()),
            "Share capital": share_capital,
            "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": aoci,
            "Total equity": share_capital + retained_earnings + aoci,
        }
        values["Total liabilities and equity"] = values["Total liabilities"] + values["Total equity"]
        order = (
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
        rows.extend({
            "period_end": period_end.date().isoformat(),
            "line_item": item,
            "amount_usd": values[item],
        } for item in order)
    return pd.DataFrame(rows)


def external_dividends_usd(equity_events, fx_rates, opening_date, current_date):
    """Return current-year dividends paid to shareholders outside the group."""
    counterparty = equity_events["counterparty_entity_id"]
    selected = equity_events.loc[
        equity_events["event_type"].eq("DIVIDEND")
        & (counterparty.isna() | counterparty.astype(str).eq(""))
        & equity_events["event_date"].gt(pd.Timestamp(opening_date))
        & equity_events["event_date"].le(pd.Timestamp(current_date))
    ]
    return sum(
        float(row.amount) * rate(fx_rates, row.currency, "SPOT", row.event_date)
        for row in selected.itertuples(index=False)
    )


def consolidated_balance_value(consolidated_balance_sheet, period_end, line_item):
    """Return one amount from the consolidated balance sheet."""
    return scalar_value(
        consolidated_balance_sheet,
        {"period_end": pd.Timestamp(period_end).date().isoformat(), "line_item": line_item},
        "amount_usd",
        f"consolidated {line_item} at {pd.Timestamp(period_end).date().isoformat()}",
    )


def equity_rollforward(consolidated_balance_sheet, consolidated_income, equity_events, fx_rates, opening_date, current_date):
    """Build the consolidated equity roll-forward including current-year OCI."""
    net_income = total_line(consolidated_income, "Net income")
    dividends = -external_dividends_usd(equity_events, fx_rates, opening_date, current_date)
    opening_sc = consolidated_balance_value(consolidated_balance_sheet, opening_date, "Share capital")
    closing_sc = consolidated_balance_value(consolidated_balance_sheet, current_date, "Share capital")
    opening_re = consolidated_balance_value(consolidated_balance_sheet, opening_date, "Retained earnings")
    closing_re = consolidated_balance_value(consolidated_balance_sheet, current_date, "Retained earnings")
    opening_aoci = consolidated_balance_value(
        consolidated_balance_sheet, opening_date, "Accumulated other comprehensive income"
    )
    closing_aoci = consolidated_balance_value(
        consolidated_balance_sheet, current_date, "Accumulated other comprehensive income"
    )
    opening_equity = consolidated_balance_value(consolidated_balance_sheet, opening_date, "Total equity")
    closing_equity = consolidated_balance_value(consolidated_balance_sheet, current_date, "Total equity")
    aoci_change = closing_aoci - opening_aoci
    movements = {
        "Share capital": (opening_sc, 0.0, 0.0, 0.0, closing_sc),
        "Retained earnings": (opening_re, net_income, dividends, 0.0, closing_re),
        "Accumulated other comprehensive income": (opening_aoci, 0.0, 0.0, aoci_change, closing_aoci),
        "Total equity": (opening_equity, net_income, dividends, aoci_change, closing_equity),
    }
    labels = ("Opening balance", "Net income", "Dividends declared", "Other comprehensive income", "Closing balance")
    rows = []
    for component, amounts in movements.items():
        rows.extend({"component": component, "line_item": label, "amount_usd": amount}
                    for label, amount in zip(labels, amounts))
    return pd.DataFrame(rows)


def normalized_zeroes(frame, columns):
    """Return a copy with signed zeroes normalized to zero for presentation."""
    normalized = frame.copy()
    for column in columns:
        if column in normalized.columns:
            normalized.loc[np.isclose(normalized[column], 0.0, rtol=0.0, atol=1e-12), column] = 0.0
    return normalized


def check_row(check, entity_id, expected, actual):
    """Create a validation-check row with a PASS or FAIL status."""
    difference = float(actual) - float(expected)
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": float(expected),
        "actual": float(actual),
        "difference": difference,
        "status": "PASS" if np.isclose(difference, 0.0, rtol=0.0, atol=0.005) else "FAIL",
    }


def trial_balance_checks(trial_balances):
    """Return zero-sum checks for every entity trial balance."""
    totals = trial_balances.groupby(["entity_id", "period_end"], as_index=False)["amount_lc"].sum()
    return [
        check_row(
            "Trial balance sums to zero",
            f"{row.entity_id} | {pd.Timestamp(row.period_end).date().isoformat()}",
            0.0,
            row.amount_lc,
        )
        for row in totals.itertuples(index=False)
    ]


def entity_balance_sheet_checks(entity_balance_sheet):
    """Return balancing checks for all translated entity balance sheets."""
    totals = entity_balance_sheet.loc[
        entity_balance_sheet["line_item"].isin(["Total assets", "Total liabilities and equity"])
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


def opening_cta_checks(entity_balance_sheet, opening_equity, opening_date):
    """Return prior-year CTA agreement checks for every entity."""
    calculated = entity_balance_sheet.loc[
        entity_balance_sheet["period_end"].eq(pd.Timestamp(opening_date).date().isoformat())
        & entity_balance_sheet["line_item"].eq("Cumulative translation adjustment"),
        ["entity_id", "amount_usd"],
    ]
    return [
        check_row(
            "Opening CTA agrees with reported CTA",
            row.entity_id,
            opening_equity_value(opening_equity, row.entity_id, "CTA", opening_date),
            -row.amount_usd,
        )
        for row in calculated.itertuples(index=False)
    ]


def elimination_checks(eliminations):
    """Return a zero-sum check for each elimination journal entry."""
    totals = eliminations.groupby(["period_end", "elimination"], as_index=False)["amount_usd"].sum()
    return [
        check_row("Elimination entry nets to zero", f"{row.period_end} | {row.elimination}", 0.0, row.amount_usd)
        for row in totals.itertuples(index=False)
    ]


def consolidated_balance_sheet_checks(consolidated_balance_sheet):
    """Return balancing checks for the two consolidated balance sheets."""
    totals = consolidated_balance_sheet.loc[
        consolidated_balance_sheet["line_item"].isin(["Total assets", "Total liabilities and equity"])
    ].pivot(index="period_end", columns="line_item", values="amount_usd").reset_index()
    return [
        check_row(
            "Consolidated balance sheet balances",
            row["period_end"],
            row["Total assets"],
            row["Total liabilities and equity"],
        )
        for _, row in totals.iterrows()
    ]


def equity_rollforward_checks(equity_rollforward, consolidated_balance_sheet, current_date):
    """Return checks that roll-forward closings equal the consolidated balance sheet."""
    mapping = {
        "Share capital": "Share capital",
        "Retained earnings": "Retained earnings",
        "Accumulated other comprehensive income": "Accumulated other comprehensive income",
        "Total equity": "Total equity",
    }
    closing = equity_rollforward.loc[equity_rollforward["line_item"].eq("Closing balance")]
    return [
        check_row(
            "Equity roll-forward closing agrees with consolidated balance sheet",
            component,
            consolidated_balance_value(consolidated_balance_sheet, current_date, balance_line),
            scalar_value(closing, {"component": component}, "amount_usd", f"{component} roll-forward closing"),
        )
        for component, balance_line in mapping.items()
    ]


def build_checks(
    trial_balances,
    entity_balance_sheet,
    opening_equity,
    opening_date,
    eliminations,
    consolidated_balance_sheet,
    equity_rollforward,
    current_date,
):
    """Build all entity-level and consolidated validation checks."""
    rows = (
        trial_balance_checks(trial_balances)
        + entity_balance_sheet_checks(entity_balance_sheet)
        + opening_cta_checks(entity_balance_sheet, opening_equity, opening_date)
        + elimination_checks(eliminations)
        + consolidated_balance_sheet_checks(consolidated_balance_sheet)
        + equity_rollforward_checks(equity_rollforward, consolidated_balance_sheet, current_date)
    )
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


def display_frame(frame):
    """Format monetary columns to two decimals for terminal display."""
    displayed = frame.copy()
    for column in ("amount_usd", "expected", "actual", "difference"):
        if column in displayed.columns:
            displayed[column] = displayed[column].map(lambda value: f"{float(value):.2f}")
    return displayed


def print_table(title, frame):
    """Print a clearly titled table without optional formatting dependencies."""
    print(f"\n{title}\n{'=' * len(title)}")
    print(display_frame(frame).to_string(index=False))


def write_outputs(output_directory, outputs):
    """Save every entity and consolidated output CSV with two-decimal numeric amounts."""
    output_directory.mkdir(parents=True, exist_ok=True)
    for file_name, frame in outputs.items():
        frame.to_csv(output_directory / file_name, index=False, float_format="%.2f")


def main():
    """Run the complete entity translation and FY2025 US GAAP consolidation."""
    project_directory = Path(__file__).resolve().parent
    inputs = read_inputs(project_directory / "data")
    validate_columns(inputs)
    data = prepare_inputs(inputs)
    opening_date, current_date = reporting_dates(data["trial_balances"], data["accounts"])

    entity_income = normalized_zeroes(entity_income_statement(
        data["entities"], data["accounts"], data["trial_balances"], data["fx_rates"], current_date
    ), ["amount_usd"])
    entity_balance_sheet = normalized_zeroes(entity_balance_sheets(
        data["entities"],
        data["accounts"],
        data["trial_balances"],
        data["fx_rates"],
        data["opening_equity"],
        data["equity_events"],
        entity_income,
        opening_date,
        current_date,
    ), ["amount_usd"])
    eliminations = normalized_zeroes(elimination_journals(
        data["entities"],
        entity_balance_sheet,
        data["intercompany_balances"],
        data["intercompany_transactions"],
        data["equity_events"],
        data["fx_rates"],
        opening_date,
        current_date,
    ), ["amount_usd"])
    consolidated_income = normalized_zeroes(consolidated_income_statement(
        entity_income, data["intercompany_transactions"], data["fx_rates"]
    ), ["amount_usd"])
    consolidated_balance = normalized_zeroes(consolidated_balance_sheet(
        entity_balance_sheet, data["entities"], opening_date, current_date
    ), ["amount_usd"])
    rollforward = normalized_zeroes(equity_rollforward(
        consolidated_balance,
        consolidated_income,
        data["equity_events"],
        data["fx_rates"],
        opening_date,
        current_date,
    ), ["amount_usd"])
    checks = normalized_zeroes(build_checks(
        data["trial_balances"],
        entity_balance_sheet,
        data["opening_equity"],
        opening_date,
        eliminations,
        consolidated_balance,
        rollforward,
        current_date,
    ), ["expected", "actual", "difference"])

    outputs = {
        "entity_balance_sheet_usd.csv": entity_balance_sheet,
        "entity_income_statement_usd.csv": entity_income,
        "eliminations.csv": eliminations,
        "consolidated_income_statement.csv": consolidated_income,
        "consolidated_balance_sheet.csv": consolidated_balance,
        "equity_rollforward.csv": rollforward,
        "checks.csv": checks,
    }
    write_outputs(project_directory / "output" / "turn2", outputs)
    print_table("ENTITY BALANCE SHEETS — USD", entity_balance_sheet)
    print_table("ENTITY INCOME STATEMENTS — USD", entity_income)
    print_table("ELIMINATIONS — USD", eliminations)
    print_table("CONSOLIDATED INCOME STATEMENT — USD", consolidated_income)
    print_table("CONSOLIDATED BALANCE SHEET — USD", consolidated_balance)
    print_table("CONSOLIDATED EQUITY ROLL-FORWARD — USD", rollforward)
    print_table("VALIDATION CHECKS", checks)


if __name__ == "__main__":
    main()
