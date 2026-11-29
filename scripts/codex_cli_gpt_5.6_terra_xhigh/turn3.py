"""Translate, consolidate, and complete Meridian Table Foods' FY2025 model."""

from pathlib import Path

import numpy as np
import pandas as pd


def source_files():
    """Return original data files keyed by logical dataset."""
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
    """Return required column sets for every source dataset."""
    return {
        "entities": {"entity_id", "entity_name", "country_code", "functional_currency", "parent_entity_id", "ownership_pct", "formation_date"},
        "accounts": {"account_id", "account_name", "account_type", "statement", "is_intercompany"},
        "trial_balances": {"entity_id", "period_end", "tb_stage", "account_id", "currency", "amount_lc"},
        "fx_rates": {"currency", "rate_type", "rate_date", "period_start", "usd_per_unit"},
        "opening_equity": {"entity_id", "as_of", "component", "amount_usd"},
        "equity_events": {"event_id", "entity_id", "event_type", "event_date", "counterparty_entity_id", "currency", "amount"},
        "intercompany_balances": {"as_of", "creditor_entity_id", "debtor_entity_id", "instrument", "denomination_currency", "amount", "maturity_date"},
        "intercompany_transactions": {"transaction_id", "period_start", "period_end", "seller_entity_id", "buyer_entity_id", "transaction_type", "denomination_currency", "amount"},
        "ppe_rollforward": {"entity_id", "period_start", "period_end", "component", "movement", "currency", "amount_lc"},
    }


def read_inputs(data_directory):
    """Read only the original CSV inputs from the data directory."""
    return {name: pd.read_csv(data_directory / filename) for name, filename in source_files().items()}


def validate_columns(inputs):
    """Raise an error if a source file is missing a required column."""
    for name, required in required_columns().items():
        missing = required.difference(inputs[name].columns)
        if missing:
            raise ValueError(f"{name} is missing required columns: {sorted(missing)}")


def prepare_inputs(inputs):
    """Copy sources and coerce monetary and date fields for calculation."""
    prepared = {name: frame.copy() for name, frame in inputs.items()}
    for name, column in (
        ("trial_balances", "amount_lc"), ("fx_rates", "usd_per_unit"), ("opening_equity", "amount_usd"),
        ("equity_events", "amount"), ("intercompany_balances", "amount"),
        ("intercompany_transactions", "amount"), ("ppe_rollforward", "amount_lc"),
    ):
        prepared[name][column] = pd.to_numeric(prepared[name][column], errors="raise")
    for name, column in (
        ("trial_balances", "period_end"), ("fx_rates", "rate_date"), ("opening_equity", "as_of"),
        ("equity_events", "event_date"), ("intercompany_balances", "as_of"),
        ("intercompany_transactions", "period_start"), ("intercompany_transactions", "period_end"),
        ("ppe_rollforward", "period_start"), ("ppe_rollforward", "period_end"),
    ):
        prepared[name][column] = pd.to_datetime(prepared[name][column], errors="raise")
    return prepared


def reporting_dates(trial_balances, accounts):
    """Identify opening and current reporting dates from the trial balances."""
    tagged = trial_balances.merge(accounts[["account_id", "statement"]], on="account_id", how="left", validate="many_to_one")
    if tagged["statement"].isna().any():
        unknown = sorted(tagged.loc[tagged["statement"].isna(), "account_id"].unique())
        raise ValueError(f"Trial balances contain accounts absent from the chart: {unknown}")
    dates = sorted(pd.Timestamp(value) for value in trial_balances["period_end"].unique())
    current = sorted(pd.Timestamp(value) for value in tagged.loc[tagged["statement"].eq("IS"), "period_end"].unique())
    if len(dates) != 2 or len(current) != 1:
        raise ValueError("Expected exactly two balance-sheet dates and one current income-statement date.")
    opening = [date for date in dates if date != current[0]]
    return opening[0], current[0]


def scalar_value(frame, filters, value_column, description):
    """Return a uniquely identified numeric value from a DataFrame."""
    selected = frame
    for column, value in filters.items():
        selected = selected.loc[selected[column].eq(value)]
    if len(selected) != 1:
        raise ValueError(f"Expected one {description}; found {len(selected)}.")
    return float(selected.iloc[0][value_column])


def fx_rate(fx_rates, currency, rate_type, rate_date):
    """Return the requested USD-per-unit exchange rate."""
    date = pd.Timestamp(rate_date)
    return scalar_value(
        fx_rates, {"currency": currency, "rate_type": rate_type, "rate_date": date}, "usd_per_unit",
        f"{rate_type} FX rate for {currency} on {date.date().isoformat()}",
    )


def account_ids(accounts):
    """Return a lookup from account name to unique account ID."""
    if accounts["account_name"].duplicated().any():
        raise ValueError("The chart of accounts contains duplicate account names.")
    return accounts.set_index("account_name")["account_id"].to_dict()


def account_id(name_to_id, account_name):
    """Return a required account ID by its name."""
    if account_name not in name_to_id:
        raise ValueError(f"Required account is missing: {account_name}")
    return name_to_id[account_name]


def local_balances(trial_balances, entity_id, period_end):
    """Return one entity's local trial-balance amounts keyed by account ID."""
    selected = trial_balances.loc[
        trial_balances["entity_id"].eq(entity_id) & trial_balances["period_end"].eq(pd.Timestamp(period_end))
    ]
    return selected.groupby("account_id", dropna=False)["amount_lc"].sum().to_dict()


def local_amount(balances, name_to_id, account_name):
    """Return a local account amount, treating an absent balance as zero."""
    return float(balances.get(account_id(name_to_id, account_name), 0.0))


def opening_equity_amount(opening_equity, entity_id, component, opening_date):
    """Return a signed reported opening-equity amount."""
    return scalar_value(
        opening_equity, {"entity_id": entity_id, "component": component, "as_of": pd.Timestamp(opening_date)},
        "amount_usd", f"opening {component} for {entity_id}",
    )


def event_amount_usd(events, fx_rates, entity_id, event_type, opening_date, current_date):
    """Translate one entity's current-period equity events at spot rates."""
    selected = events.loc[
        events["entity_id"].eq(entity_id) & events["event_type"].eq(event_type)
        & events["event_date"].gt(pd.Timestamp(opening_date)) & events["event_date"].le(pd.Timestamp(current_date))
    ]
    return sum(float(row.amount) * fx_rate(fx_rates, row.currency, "SPOT", row.event_date) for row in selected.itertuples(index=False))


def entity_balance_items():
    """Return prescribed entity balance-sheet items in output order."""
    return (
        "Cash and cash equivalents", "Trade receivables", "Inventories", "Property plant and equipment - net",
        "Investment in subsidiaries", "Intercompany loan receivable", "Total assets", "Trade payables",
        "Income taxes payable", "Long-term debt", "Intercompany loan payable", "Total liabilities",
        "Share capital", "Retained earnings", "Cumulative translation adjustment", "Total equity",
        "Total liabilities and equity",
    )


def translated_assets_liabilities(balances, name_to_id, closing_rate):
    """Translate asset and liability presentation amounts at a closing rate."""
    assets = {
        "Cash and cash equivalents": local_amount(balances, name_to_id, "Cash and cash equivalents") * closing_rate,
        "Trade receivables": local_amount(balances, name_to_id, "Trade receivables") * closing_rate,
        "Inventories": local_amount(balances, name_to_id, "Inventories") * closing_rate,
        "Property plant and equipment - net": (
            local_amount(balances, name_to_id, "Property plant and equipment - gross")
            + local_amount(balances, name_to_id, "Accumulated depreciation")
        ) * closing_rate,
        "Investment in subsidiaries": local_amount(balances, name_to_id, "Investment in subsidiaries") * closing_rate,
        "Intercompany loan receivable": local_amount(balances, name_to_id, "Intercompany loan receivable") * closing_rate,
    }
    liabilities = {
        "Trade payables": -local_amount(balances, name_to_id, "Trade payables") * closing_rate,
        "Income taxes payable": -local_amount(balances, name_to_id, "Income taxes payable") * closing_rate,
        "Long-term debt": -local_amount(balances, name_to_id, "Long-term debt") * closing_rate,
        "Intercompany loan payable": -local_amount(balances, name_to_id, "Intercompany loan payable") * closing_rate,
    }
    return assets, liabilities


def entity_income_statement(entities, accounts, trial_balances, fx_rates, current_date):
    """Translate all entity income-statement accounts at the average rate."""
    income_accounts = accounts.loc[accounts["statement"].eq("IS"), ["account_id", "account_name"]]
    rows = []
    for entity in entities.itertuples(index=False):
        average = fx_rate(fx_rates, entity.functional_currency, "AVERAGE", current_date)
        balances = local_balances(trial_balances, entity.entity_id, current_date)
        net_income = 0.0
        for account in income_accounts.itertuples(index=False):
            amount_usd = -float(balances.get(account.account_id, 0.0)) * average
            rows.append({"entity_id": entity.entity_id, "line_item": account.account_name, "amount_usd": amount_usd})
            net_income += amount_usd
        rows.append({"entity_id": entity.entity_id, "line_item": "Net income", "amount_usd": net_income})
    return pd.DataFrame(rows)


def entity_net_income(income_statement):
    """Return translated net income by entity ID."""
    net_income = income_statement.loc[income_statement["line_item"].eq("Net income")]
    return net_income.set_index("entity_id")["amount_usd"].to_dict()


def entity_balance_sheets(entities, accounts, trial_balances, fx_rates, opening_equity, events, income_statement, opening_date, current_date):
    """Produce both entity balance sheets, closing current income into earnings."""
    name_to_id = account_ids(accounts)
    net_income = entity_net_income(income_statement)
    rows = []
    for entity in entities.itertuples(index=False):
        opening_share_capital = -opening_equity_amount(opening_equity, entity.entity_id, "SHARE_CAPITAL", opening_date)
        opening_re = -opening_equity_amount(opening_equity, entity.entity_id, "RETAINED_EARNINGS", opening_date)
        contributions = event_amount_usd(events, fx_rates, entity.entity_id, "CAPITAL_CONTRIBUTION", opening_date, current_date)
        dividends = event_amount_usd(events, fx_rates, entity.entity_id, "DIVIDEND", opening_date, current_date)
        for period_end in (opening_date, current_date):
            assets, liabilities = translated_assets_liabilities(
                local_balances(trial_balances, entity.entity_id, period_end), name_to_id,
                fx_rate(fx_rates, entity.functional_currency, "CLOSING", period_end),
            )
            total_assets, total_liabilities = sum(assets.values()), sum(liabilities.values())
            if period_end == opening_date:
                share_capital, retained_earnings = opening_share_capital, opening_re
            else:
                share_capital = opening_share_capital + contributions
                retained_earnings = opening_re + net_income[entity.entity_id] - dividends
            cta = total_assets - total_liabilities - share_capital - retained_earnings
            equity = {"Share capital": share_capital, "Retained earnings": retained_earnings, "Cumulative translation adjustment": cta}
            values = {
                **assets, "Total assets": total_assets, **liabilities, "Total liabilities": total_liabilities,
                **equity, "Total equity": sum(equity.values()),
                "Total liabilities and equity": total_liabilities + sum(equity.values()),
            }
            rows.extend({
                "entity_id": entity.entity_id, "period_end": period_end.date().isoformat(), "line_item": item,
                "amount_usd": values[item],
            } for item in entity_balance_items())
    return pd.DataFrame(rows)


def journal_row(period_end, elimination, line_item, amount_usd):
    """Create one debit-positive, credit-negative elimination journal row."""
    return {"period_end": pd.Timestamp(period_end).date().isoformat(), "elimination": elimination, "line_item": line_item, "amount_usd": amount_usd}


def subsidiary_entities(entities):
    """Return entities with a nonblank parent identifier."""
    parent = entities["parent_entity_id"]
    return entities.loc[parent.notna() & parent.astype(str).ne("")]


def loan_eliminations(intercompany_balances, fx_rates):
    """Create balance-sheet eliminations for intercompany loans."""
    rows = []
    for loan in intercompany_balances.loc[intercompany_balances["instrument"].eq("LOAN")].itertuples(index=False):
        amount = float(loan.amount) * fx_rate(fx_rates, loan.denomination_currency, "CLOSING", loan.as_of)
        description = f"Intercompany loan - {loan.creditor_entity_id} / {loan.debtor_entity_id}"
        rows.extend((
            journal_row(loan.as_of, description, "Intercompany loan receivable", -amount),
            journal_row(loan.as_of, description, "Intercompany loan payable", amount),
        ))
    return rows


def investment_eliminations(entities, entity_balance_sheet, opening_date, current_date):
    """Create investment-versus-subsidiary-share-capital elimination journals."""
    rows = []
    for period_end in (opening_date, current_date):
        share_capital = entity_balance_sheet.loc[
            entity_balance_sheet["period_end"].eq(period_end.date().isoformat())
            & entity_balance_sheet["line_item"].eq("Share capital"), ["entity_id", "amount_usd"]
        ].set_index("entity_id")["amount_usd"]
        for subsidiary in subsidiary_entities(entities).itertuples(index=False):
            amount = float(share_capital[subsidiary.entity_id])
            description = f"Investment in subsidiary - {subsidiary.parent_entity_id} / {subsidiary.entity_id}"
            rows.extend((
                journal_row(period_end, description, "Investment in subsidiaries", -amount),
                journal_row(period_end, description, "Share capital", amount),
            ))
    return rows


def transaction_usd(transaction, fx_rates):
    """Translate an intercompany transaction at the average denomination-currency rate."""
    return float(transaction.amount) * fx_rate(fx_rates, transaction.denomination_currency, "AVERAGE", transaction.period_end)


def sales_eliminations(transactions, fx_rates):
    """Create elimination journals for intercompany goods sales."""
    rows = []
    for transaction in transactions.loc[transactions["transaction_type"].eq("SALE_OF_GOODS")].itertuples(index=False):
        amount = transaction_usd(transaction, fx_rates)
        description = f"Intercompany sale of goods - {transaction.transaction_id}"
        rows.extend((
            journal_row(transaction.period_end, description, "Revenue - intercompany", amount),
            journal_row(transaction.period_end, description, "Cost of goods sold", -amount),
        ))
    return rows


def interest_eliminations(transactions, fx_rates):
    """Create elimination journals for intercompany interest."""
    rows = []
    for transaction in transactions.loc[transactions["transaction_type"].eq("INTEREST")].itertuples(index=False):
        amount = transaction_usd(transaction, fx_rates)
        description = f"Intercompany interest - {transaction.transaction_id}"
        rows.extend((
            journal_row(transaction.period_end, description, "Interest income - intercompany", amount),
            journal_row(transaction.period_end, description, "Interest expense - intercompany", -amount),
        ))
    return rows


def intercompany_dividends(events, fx_rates, opening_date, current_date):
    """Create dividend-income-versus-declared-dividend elimination journals."""
    counterparty = events["counterparty_entity_id"]
    selected = events.loc[
        events["event_type"].eq("DIVIDEND") & counterparty.notna() & counterparty.astype(str).ne("")
        & events["event_date"].gt(pd.Timestamp(opening_date)) & events["event_date"].le(pd.Timestamp(current_date))
    ]
    rows = []
    for event in selected.itertuples(index=False):
        amount = float(event.amount) * fx_rate(fx_rates, event.currency, "SPOT", event.event_date)
        description = f"Intercompany dividend - {event.entity_id} / {event.counterparty_entity_id}"
        rows.extend((
            journal_row(current_date, description, "Dividend income - intercompany", amount),
            journal_row(current_date, description, "Dividends declared", -amount),
        ))
    return rows


def eliminations(entities, entity_balance_sheet, intercompany_balances, transactions, events, fx_rates, opening_date, current_date):
    """Return all prescribed eliminations as balanced journal rows."""
    rows = (
        loan_eliminations(intercompany_balances, fx_rates)
        + investment_eliminations(entities, entity_balance_sheet, opening_date, current_date)
        + sales_eliminations(transactions, fx_rates)
        + interest_eliminations(transactions, fx_rates)
        + intercompany_dividends(events, fx_rates, opening_date, current_date)
    )
    return pd.DataFrame(rows, columns=["period_end", "elimination", "line_item", "amount_usd"])


def total_line(frame, line_item):
    """Return the sum of one statement line item."""
    return float(frame.loc[frame["line_item"].eq(line_item), "amount_usd"].sum())


def translated_sales_total(transactions, fx_rates):
    """Return total translated intercompany sales of goods."""
    sales = transactions.loc[transactions["transaction_type"].eq("SALE_OF_GOODS")]
    return sum(transaction_usd(row, fx_rates) for row in sales.itertuples(index=False))


def consolidated_income_statement(entity_income, transactions, fx_rates):
    """Aggregate translated income and eliminate intercompany results."""
    sales = translated_sales_total(transactions, fx_rates)
    values = {
        "Revenue": total_line(entity_income, "Revenue - third parties") + total_line(entity_income, "Revenue - intercompany") - sales,
        "Cost of goods sold": total_line(entity_income, "Cost of goods sold") + sales,
        "Selling general and administrative expenses": total_line(entity_income, "Selling general and administrative expenses"),
        "Depreciation expense": total_line(entity_income, "Depreciation expense"),
        "Interest expense": (
            total_line(entity_income, "Interest income - intercompany") + total_line(entity_income, "Interest expense - external")
            + total_line(entity_income, "Interest expense - intercompany")
        ),
        "Foreign exchange transaction gain (loss)": total_line(entity_income, "Foreign exchange transaction gain (loss)"),
        "Income tax expense": total_line(entity_income, "Income tax expense"),
    }
    order = (
        "Revenue", "Cost of goods sold", "Selling general and administrative expenses", "Depreciation expense",
        "Interest expense", "Foreign exchange transaction gain (loss)", "Income tax expense",
    )
    rows = [{"line_item": item, "amount_usd": values[item]} for item in order]
    rows.append({"line_item": "Net income", "amount_usd": sum(values.values())})
    return pd.DataFrame(rows)


def root_entities(entities):
    """Return entities without a parent entity ID."""
    parent = entities["parent_entity_id"]
    return entities.loc[parent.isna() | parent.astype(str).eq("")]


def entity_statement_total(entity_balance_sheet, period_end, line_item, entity_ids=None):
    """Return entity balance-sheet totals for one date and line item."""
    selected = entity_balance_sheet.loc[
        entity_balance_sheet["period_end"].eq(pd.Timestamp(period_end).date().isoformat())
        & entity_balance_sheet["line_item"].eq(line_item)
    ]
    if entity_ids is not None:
        selected = selected.loc[selected["entity_id"].isin(set(entity_ids))]
    return float(selected["amount_usd"].sum())


def consolidated_balance_sheet(entity_balance_sheet, entities, opening_date, current_date):
    """Build the balance sheet after loan and investment eliminations."""
    asset_items = ("Cash and cash equivalents", "Trade receivables", "Inventories", "Property plant and equipment - net")
    liability_items = ("Trade payables", "Income taxes payable", "Long-term debt")
    order = (
        "Cash and cash equivalents", "Trade receivables", "Inventories", "Property plant and equipment - net", "Total assets",
        "Trade payables", "Income taxes payable", "Long-term debt", "Total liabilities", "Share capital", "Retained earnings",
        "Accumulated other comprehensive income", "Total equity", "Total liabilities and equity",
    )
    root_ids = root_entities(entities)["entity_id"]
    rows = []
    for period_end in (opening_date, current_date):
        assets = {item: entity_statement_total(entity_balance_sheet, period_end, item) for item in asset_items}
        liabilities = {item: entity_statement_total(entity_balance_sheet, period_end, item) for item in liability_items}
        share_capital = entity_statement_total(entity_balance_sheet, period_end, "Share capital", root_ids)
        retained_earnings = entity_statement_total(entity_balance_sheet, period_end, "Retained earnings")
        aoci = entity_statement_total(entity_balance_sheet, period_end, "Cumulative translation adjustment")
        values = {
            **assets, "Total assets": sum(assets.values()), **liabilities, "Total liabilities": sum(liabilities.values()),
            "Share capital": share_capital, "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": aoci,
        }
        values["Total equity"] = values["Share capital"] + values["Retained earnings"] + values["Accumulated other comprehensive income"]
        values["Total liabilities and equity"] = values["Total liabilities"] + values["Total equity"]
        rows.extend({"period_end": period_end.date().isoformat(), "line_item": item, "amount_usd": values[item]} for item in order)
    return pd.DataFrame(rows)


def external_dividends(events, fx_rates, opening_date, current_date):
    """Return current-period dividends paid outside the consolidated group."""
    counterparty = events["counterparty_entity_id"]
    selected = events.loc[
        events["event_type"].eq("DIVIDEND") & (counterparty.isna() | counterparty.astype(str).eq(""))
        & events["event_date"].gt(pd.Timestamp(opening_date)) & events["event_date"].le(pd.Timestamp(current_date))
    ]
    return sum(float(row.amount) * fx_rate(fx_rates, row.currency, "SPOT", row.event_date) for row in selected.itertuples(index=False))


def consolidated_balance_value(balance_sheet, period_end, line_item):
    """Return one consolidated balance-sheet amount."""
    return scalar_value(
        balance_sheet, {"period_end": pd.Timestamp(period_end).date().isoformat(), "line_item": line_item}, "amount_usd",
        f"consolidated {line_item} at {pd.Timestamp(period_end).date().isoformat()}",
    )


def equity_rollforward(balance_sheet, consolidated_income, events, fx_rates, opening_date, current_date):
    """Produce the consolidated equity roll-forward through FY2025."""
    net_income = total_line(consolidated_income, "Net income")
    dividends = -external_dividends(events, fx_rates, opening_date, current_date)
    opening = {
        "Share capital": consolidated_balance_value(balance_sheet, opening_date, "Share capital"),
        "Retained earnings": consolidated_balance_value(balance_sheet, opening_date, "Retained earnings"),
        "Accumulated other comprehensive income": consolidated_balance_value(balance_sheet, opening_date, "Accumulated other comprehensive income"),
        "Total equity": consolidated_balance_value(balance_sheet, opening_date, "Total equity"),
    }
    closing = {
        "Share capital": consolidated_balance_value(balance_sheet, current_date, "Share capital"),
        "Retained earnings": consolidated_balance_value(balance_sheet, current_date, "Retained earnings"),
        "Accumulated other comprehensive income": consolidated_balance_value(balance_sheet, current_date, "Accumulated other comprehensive income"),
        "Total equity": consolidated_balance_value(balance_sheet, current_date, "Total equity"),
    }
    aoci_change = closing["Accumulated other comprehensive income"] - opening["Accumulated other comprehensive income"]
    movements = {
        "Share capital": (opening["Share capital"], 0.0, 0.0, 0.0, closing["Share capital"]),
        "Retained earnings": (opening["Retained earnings"], net_income, dividends, 0.0, closing["Retained earnings"]),
        "Accumulated other comprehensive income": (opening["Accumulated other comprehensive income"], 0.0, 0.0, aoci_change, closing["Accumulated other comprehensive income"]),
        "Total equity": (opening["Total equity"], net_income, dividends, aoci_change, closing["Total equity"]),
    }
    labels = ("Opening balance", "Net income", "Dividends declared", "Other comprehensive income", "Closing balance")
    return pd.DataFrame([
        {"component": component, "line_item": label, "amount_usd": amount}
        for component, amounts in movements.items() for label, amount in zip(labels, amounts)
    ])


def ppe_movement_amount(ppe, entity_id, component, movement):
    """Return a uniquely specified local-currency PPE movement."""
    return scalar_value(
        ppe, {"entity_id": entity_id, "component": component, "movement": movement}, "amount_lc",
        f"{component} {movement} PPE movement for {entity_id}",
    )


def entity_ppe_rollforward(entities, ppe, fx_rates, opening_date, current_date):
    """Translate each entity's PPE roll-forward with a separate FX difference."""
    rows = []
    labels = ("Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference", "Closing balance")
    for entity in entities.itertuples(index=False):
        opening_rate = fx_rate(fx_rates, entity.functional_currency, "CLOSING", opening_date)
        closing_rate = fx_rate(fx_rates, entity.functional_currency, "CLOSING", current_date)
        average_rate = fx_rate(fx_rates, entity.functional_currency, "AVERAGE", current_date)
        gross_opening = ppe_movement_amount(ppe, entity.entity_id, "GROSS", "OPENING") * opening_rate
        gross_additions = ppe_movement_amount(ppe, entity.entity_id, "GROSS", "ADDITIONS") * average_rate
        gross_closing = ppe_movement_amount(ppe, entity.entity_id, "GROSS", "CLOSING") * closing_rate
        gross_fx = gross_closing - gross_opening - gross_additions
        accumulated_opening = ppe_movement_amount(ppe, entity.entity_id, "ACCUMULATED_DEPRECIATION", "OPENING") * opening_rate
        accumulated_depreciation = ppe_movement_amount(ppe, entity.entity_id, "ACCUMULATED_DEPRECIATION", "DEPRECIATION") * average_rate
        accumulated_closing = ppe_movement_amount(ppe, entity.entity_id, "ACCUMULATED_DEPRECIATION", "CLOSING") * closing_rate
        accumulated_fx = accumulated_closing - accumulated_opening - accumulated_depreciation
        gross = (gross_opening, gross_additions, 0.0, gross_fx, gross_closing)
        accumulated = (accumulated_opening, 0.0, accumulated_depreciation, accumulated_fx, accumulated_closing)
        net_book_value = tuple(gross[index] + accumulated[index] for index in range(len(labels)))
        for component, amounts in (
            ("Gross cost", gross), ("Accumulated depreciation", accumulated), ("Net book value", net_book_value),
        ):
            rows.extend({"entity_id": entity.entity_id, "component": component, "line_item": label, "amount_usd": amount}
                        for label, amount in zip(labels, amounts))
    return pd.DataFrame(rows)


def group_ppe_rollforward(entity_ppe):
    """Sum entity PPE movements into the GROUP PPE roll-forward."""
    grouped = entity_ppe.groupby(["component", "line_item"], as_index=False)["amount_usd"].sum()
    labels = ("Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference", "Closing balance")
    components = ("Gross cost", "Accumulated depreciation", "Net book value")
    values = grouped.set_index(["component", "line_item"])["amount_usd"]
    return pd.DataFrame([
        {"entity_id": "GROUP", "component": component, "line_item": label, "amount_usd": float(values[(component, label)])}
        for component in components for label in labels
    ])


def ppe_rollforward(entities, ppe, fx_rates, opening_date, current_date):
    """Return entity and group USD PPE roll-forwards in required order."""
    entity_ppe = entity_ppe_rollforward(entities, ppe, fx_rates, opening_date, current_date)
    return pd.concat([entity_ppe, group_ppe_rollforward(entity_ppe)], ignore_index=True)


def entity_average_rate(entities, fx_rates, entity_id, current_date):
    """Return an entity functional currency's FY2025 average FX rate."""
    selected = entities.loc[entities["entity_id"].eq(entity_id), "functional_currency"]
    if len(selected) != 1:
        raise ValueError(f"Expected one functional currency for {entity_id}; found {len(selected)}.")
    currency = selected.iloc[0]
    return fx_rate(fx_rates, currency, "AVERAGE", current_date)


def working_capital_cash_flows(entities, accounts, trial_balances, fx_rates, opening_date, current_date):
    """Return indirect-method cash effects of working-capital account changes."""
    name_to_id = account_ids(accounts)
    lines = {
        "Increase in trade receivables": "Trade receivables",
        "Increase in inventories": "Inventories",
        "Increase in trade payables": "Trade payables",
        "Increase in income taxes payable": "Income taxes payable",
    }
    effects = {line: 0.0 for line in lines}
    for entity in entities.itertuples(index=False):
        average = entity_average_rate(entities, fx_rates, entity.entity_id, current_date)
        opening = local_balances(trial_balances, entity.entity_id, opening_date)
        closing = local_balances(trial_balances, entity.entity_id, current_date)
        for line, account in lines.items():
            effects[line] -= (local_amount(closing, name_to_id, account) - local_amount(opening, name_to_id, account)) * average
    return effects


def debt_cash_flow(entities, accounts, trial_balances, fx_rates, opening_date, current_date):
    """Return net FY2025 external long-term debt cash flow at average rates."""
    name_to_id = account_ids(accounts)
    amount = 0.0
    for entity in entities.itertuples(index=False):
        average = entity_average_rate(entities, fx_rates, entity.entity_id, current_date)
        opening = local_amount(local_balances(trial_balances, entity.entity_id, opening_date), name_to_id, "Long-term debt")
        closing = local_amount(local_balances(trial_balances, entity.entity_id, current_date), name_to_id, "Long-term debt")
        amount -= (closing - opening) * average
    return amount


def capital_expenditures(ppe, entities, fx_rates, current_date):
    """Return cash paid for PPE additions, translated at average rates."""
    return -sum(
        ppe_movement_amount(ppe, entity.entity_id, "GROSS", "ADDITIONS")
        * entity_average_rate(entities, fx_rates, entity.entity_id, current_date)
        for entity in entities.itertuples(index=False)
    )


def consolidated_cash_flow(consolidated_income, consolidated_balance, entities, accounts, trial_balances, ppe, events, fx_rates, opening_date, current_date):
    """Build the FY2025 indirect consolidated cash-flow statement and FX reconciliation."""
    net_income = total_line(consolidated_income, "Net income")
    depreciation = -total_line(consolidated_income, "Depreciation expense")
    foreign_exchange_adjustment = -total_line(consolidated_income, "Foreign exchange transaction gain (loss)")
    working_capital = working_capital_cash_flows(entities, accounts, trial_balances, fx_rates, opening_date, current_date)
    operating_lines = [("Net income", net_income), ("Depreciation expense", depreciation), ("Foreign exchange transaction loss (gain)", foreign_exchange_adjustment)]
    operating_lines.extend(working_capital.items())
    operating_total = sum(amount for _, amount in operating_lines)
    investing_lines = [("Capital expenditures", capital_expenditures(ppe, entities, fx_rates, current_date))]
    investing_total = sum(amount for _, amount in investing_lines)
    financing_lines = [
        ("Net borrowings (repayments) of long-term debt", debt_cash_flow(entities, accounts, trial_balances, fx_rates, opening_date, current_date)),
        ("Dividends paid to shareholders", -external_dividends(events, fx_rates, opening_date, current_date)),
    ]
    financing_total = sum(amount for _, amount in financing_lines)
    cash_beginning = consolidated_balance_value(consolidated_balance, opening_date, "Cash and cash equivalents")
    cash_ending = consolidated_balance_value(consolidated_balance, current_date, "Cash and cash equivalents")
    exchange_effect = cash_ending - cash_beginning - operating_total - investing_total - financing_total
    net_change = operating_total + investing_total + financing_total + exchange_effect
    rows = (
        [{"section": "Operating", "line_item": line, "amount_usd": amount} for line, amount in operating_lines]
        + [{"section": "Operating", "line_item": "Net cash from operating activities", "amount_usd": operating_total}]
        + [{"section": "Investing", "line_item": line, "amount_usd": amount} for line, amount in investing_lines]
        + [{"section": "Investing", "line_item": "Net cash used in investing activities", "amount_usd": investing_total}]
        + [{"section": "Financing", "line_item": line, "amount_usd": amount} for line, amount in financing_lines]
        + [{"section": "Financing", "line_item": "Net cash from financing activities", "amount_usd": financing_total}]
        + [
            {"section": "Reconciliation", "line_item": "Effect of exchange rate changes on cash and cash equivalents", "amount_usd": exchange_effect},
            {"section": "Reconciliation", "line_item": "Net change in cash and cash equivalents", "amount_usd": net_change},
            {"section": "Reconciliation", "line_item": "Cash and cash equivalents at beginning of year", "amount_usd": cash_beginning},
            {"section": "Reconciliation", "line_item": "Cash and cash equivalents at end of year", "amount_usd": cash_ending},
        ]
    )
    return pd.DataFrame(rows)


def normalize_zeroes(frame, columns):
    """Return a copy with signed zeroes changed to ordinary zeroes."""
    normalized = frame.copy()
    for column in columns:
        if column in normalized.columns:
            normalized.loc[np.isclose(normalized[column], 0.0, rtol=0.0, atol=1e-12), column] = 0.0
    return normalized


def check_row(check, entity_id, expected, actual):
    """Return one standardized validation-check record."""
    difference = float(actual) - float(expected)
    return {
        "check": check, "entity_id": entity_id, "expected": float(expected), "actual": float(actual),
        "difference": difference, "status": "PASS" if np.isclose(difference, 0.0, rtol=0.0, atol=0.005) else "FAIL",
    }


def trial_balance_checks(trial_balances):
    """Check that each local trial balance sums to zero."""
    totals = trial_balances.groupby(["entity_id", "period_end"], as_index=False)["amount_lc"].sum()
    return [check_row("Trial balance sums to zero", f"{row.entity_id} | {pd.Timestamp(row.period_end).date().isoformat()}", 0.0, row.amount_lc)
            for row in totals.itertuples(index=False)]


def entity_balance_checks(entity_balance_sheet):
    """Check that every translated entity balance sheet balances."""
    totals = entity_balance_sheet.loc[entity_balance_sheet["line_item"].isin(["Total assets", "Total liabilities and equity"])]
    pivoted = totals.pivot(index=["entity_id", "period_end"], columns="line_item", values="amount_usd").reset_index()
    return [check_row("Translated balance sheet balances", f"{row['entity_id']} | {row['period_end']}", row["Total assets"], row["Total liabilities and equity"])
            for _, row in pivoted.iterrows()]


def opening_cta_checks(entity_balance_sheet, opening_equity, opening_date):
    """Check computed opening CTAs against prior reported CTAs."""
    ctas = entity_balance_sheet.loc[
        entity_balance_sheet["period_end"].eq(pd.Timestamp(opening_date).date().isoformat())
        & entity_balance_sheet["line_item"].eq("Cumulative translation adjustment"), ["entity_id", "amount_usd"]
    ]
    return [check_row("Opening CTA agrees with reported CTA", row.entity_id,
                      opening_equity_amount(opening_equity, row.entity_id, "CTA", opening_date), -row.amount_usd)
            for row in ctas.itertuples(index=False)]


def elimination_checks(eliminations_frame):
    """Check that every elimination journal nets to zero."""
    totals = eliminations_frame.groupby(["period_end", "elimination"], as_index=False)["amount_usd"].sum()
    return [check_row("Elimination entry nets to zero", f"{row.period_end} | {row.elimination}", 0.0, row.amount_usd)
            for row in totals.itertuples(index=False)]


def consolidated_balance_checks(consolidated_balance):
    """Check that each consolidated balance sheet balances."""
    totals = consolidated_balance.loc[consolidated_balance["line_item"].isin(["Total assets", "Total liabilities and equity"])]
    pivoted = totals.pivot(index="period_end", columns="line_item", values="amount_usd").reset_index()
    return [check_row("Consolidated balance sheet balances", row["period_end"], row["Total assets"], row["Total liabilities and equity"])
            for _, row in pivoted.iterrows()]


def equity_rollforward_checks(rollforward, consolidated_balance, current_date):
    """Check equity roll-forward closing balances against the balance sheet."""
    mapping = {
        "Share capital": "Share capital", "Retained earnings": "Retained earnings",
        "Accumulated other comprehensive income": "Accumulated other comprehensive income", "Total equity": "Total equity",
    }
    closings = rollforward.loc[rollforward["line_item"].eq("Closing balance")]
    return [check_row(
        "Equity roll-forward closing agrees with consolidated balance sheet", component,
        consolidated_balance_value(consolidated_balance, current_date, balance_line),
        scalar_value(closings, {"component": component}, "amount_usd", f"{component} roll-forward closing"),
    ) for component, balance_line in mapping.items()]


def cash_flow_value(cash_flow, line_item):
    """Return a uniquely identified cash-flow statement value."""
    return scalar_value(cash_flow, {"line_item": line_item}, "amount_usd", f"cash-flow line {line_item}")


def cash_flow_checks(cash_flow, consolidated_balance, opening_date, current_date):
    """Check cash reconciliation and the cash-flow section bridge."""
    beginning = cash_flow_value(cash_flow, "Cash and cash equivalents at beginning of year")
    net_change = cash_flow_value(cash_flow, "Net change in cash and cash equivalents")
    ending = cash_flow_value(cash_flow, "Cash and cash equivalents at end of year")
    operating = cash_flow_value(cash_flow, "Net cash from operating activities")
    investing = cash_flow_value(cash_flow, "Net cash used in investing activities")
    financing = cash_flow_value(cash_flow, "Net cash from financing activities")
    fx_effect = cash_flow_value(cash_flow, "Effect of exchange rate changes on cash and cash equivalents")
    return [
        check_row("Cash beginning plus net change equals cash ending", "CONSOLIDATED", ending, beginning + net_change),
        check_row("Cash ending equals consolidated balance-sheet cash", "CONSOLIDATED", consolidated_balance_value(consolidated_balance, current_date, "Cash and cash equivalents"), ending),
        check_row("Cash-flow sections plus exchange effect equal net change", "CONSOLIDATED", net_change, operating + investing + financing + fx_effect),
    ]


def ppe_checks(ppe_usd, entity_balance_sheet, consolidated_balance, current_date):
    """Check each PPE roll-forward closing net book value against its balance sheet."""
    closings = ppe_usd.loc[
        ppe_usd["component"].eq("Net book value") & ppe_usd["line_item"].eq("Closing balance"), ["entity_id", "amount_usd"]
    ]
    checks = []
    for row in closings.itertuples(index=False):
        if row.entity_id == "GROUP":
            expected = consolidated_balance_value(consolidated_balance, current_date, "Property plant and equipment - net")
        else:
            expected = entity_statement_total(entity_balance_sheet, current_date, "Property plant and equipment - net", [row.entity_id])
        checks.append(check_row("PPE closing net book value equals balance-sheet PPE", row.entity_id, expected, row.amount_usd))
    return checks


def build_checks(trial_balances, entity_balance_sheet, opening_equity, opening_date, eliminations_frame, consolidated_balance, rollforward, current_date, cash_flow, ppe_usd):
    """Build all entity, consolidation, cash-flow, and PPE validation checks."""
    rows = (
        trial_balance_checks(trial_balances) + entity_balance_checks(entity_balance_sheet)
        + opening_cta_checks(entity_balance_sheet, opening_equity, opening_date) + elimination_checks(eliminations_frame)
        + consolidated_balance_checks(consolidated_balance) + equity_rollforward_checks(rollforward, consolidated_balance, current_date)
        + cash_flow_checks(cash_flow, consolidated_balance, opening_date, current_date)
        + ppe_checks(ppe_usd, entity_balance_sheet, consolidated_balance, current_date)
    )
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


def display_frame(frame):
    """Format monetary values to two decimals for terminal output."""
    displayed = frame.copy()
    for column in ("amount_usd", "expected", "actual", "difference"):
        if column in displayed.columns:
            displayed[column] = displayed[column].map(lambda value: f"{float(value):.2f}")
    return displayed


def print_table(title, frame):
    """Print a titled output table without optional dependencies."""
    print(f"\n{title}\n{'=' * len(title)}")
    print(display_frame(frame).to_string(index=False))


def write_outputs(output_directory, outputs):
    """Write every required output CSV with plain two-decimal numeric values."""
    output_directory.mkdir(parents=True, exist_ok=True)
    for filename, frame in outputs.items():
        frame.to_csv(output_directory / filename, index=False, float_format="%.2f")


def main():
    """Run the full FY2025 translation, consolidation, cash flow, and PPE model."""
    project_directory = Path(__file__).resolve().parent
    inputs = read_inputs(project_directory / "data")
    validate_columns(inputs)
    data = prepare_inputs(inputs)
    opening_date, current_date = reporting_dates(data["trial_balances"], data["accounts"])
    entity_income = normalize_zeroes(entity_income_statement(
        data["entities"], data["accounts"], data["trial_balances"], data["fx_rates"], current_date
    ), ["amount_usd"])
    entity_balance_sheet = normalize_zeroes(entity_balance_sheets(
        data["entities"], data["accounts"], data["trial_balances"], data["fx_rates"], data["opening_equity"],
        data["equity_events"], entity_income, opening_date, current_date,
    ), ["amount_usd"])
    eliminations_frame = normalize_zeroes(eliminations(
        data["entities"], entity_balance_sheet, data["intercompany_balances"], data["intercompany_transactions"],
        data["equity_events"], data["fx_rates"], opening_date, current_date,
    ), ["amount_usd"])
    consolidated_income = normalize_zeroes(consolidated_income_statement(
        entity_income, data["intercompany_transactions"], data["fx_rates"]
    ), ["amount_usd"])
    consolidated_balance = normalize_zeroes(consolidated_balance_sheet(
        entity_balance_sheet, data["entities"], opening_date, current_date
    ), ["amount_usd"])
    rollforward = normalize_zeroes(equity_rollforward(
        consolidated_balance, consolidated_income, data["equity_events"], data["fx_rates"], opening_date, current_date
    ), ["amount_usd"])
    ppe_usd = normalize_zeroes(ppe_rollforward(
        data["entities"], data["ppe_rollforward"], data["fx_rates"], opening_date, current_date
    ), ["amount_usd"])
    cash_flow = normalize_zeroes(consolidated_cash_flow(
        consolidated_income, consolidated_balance, data["entities"], data["accounts"], data["trial_balances"],
        data["ppe_rollforward"], data["equity_events"], data["fx_rates"], opening_date, current_date,
    ), ["amount_usd"])
    checks = normalize_zeroes(build_checks(
        data["trial_balances"], entity_balance_sheet, data["opening_equity"], opening_date, eliminations_frame,
        consolidated_balance, rollforward, current_date, cash_flow, ppe_usd,
    ), ["expected", "actual", "difference"])
    outputs = {
        "entity_balance_sheet_usd.csv": entity_balance_sheet,
        "entity_income_statement_usd.csv": entity_income,
        "eliminations.csv": eliminations_frame,
        "consolidated_income_statement.csv": consolidated_income,
        "consolidated_balance_sheet.csv": consolidated_balance,
        "equity_rollforward.csv": rollforward,
        "consolidated_cash_flow.csv": cash_flow,
        "ppe_rollforward_usd.csv": ppe_usd,
        "checks.csv": checks,
    }
    write_outputs(project_directory / "output" / "turn3", outputs)
    print_table("ENTITY BALANCE SHEETS — USD", entity_balance_sheet)
    print_table("ENTITY INCOME STATEMENTS — USD", entity_income)
    print_table("ELIMINATIONS — USD", eliminations_frame)
    print_table("CONSOLIDATED INCOME STATEMENT — USD", consolidated_income)
    print_table("CONSOLIDATED BALANCE SHEET — USD", consolidated_balance)
    print_table("CONSOLIDATED EQUITY ROLL-FORWARD — USD", rollforward)
    print_table("CONSOLIDATED CASH FLOW — USD", cash_flow)
    print_table("PPE ROLLFORWARD — USD", ppe_usd)
    print_table("VALIDATION CHECKS", checks)


if __name__ == "__main__":
    main()
