"""FY2025 Year-End Close and Consolidation - Steps 1 & 2: Entity Translation & Group Consolidation (ASC 830-30 & ASC 810)."""

from pathlib import Path
import numpy as np
import pandas as pd

BALANCE_SHEET_LINE_ITEMS: tuple[str, ...] = (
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

CONSOLIDATED_BS_LINE_ITEMS: tuple[str, ...] = (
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

CONSOLIDATED_IS_LINE_ITEMS: tuple[str, ...] = (
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
)

EQUITY_ROLLFORWARD_COMPONENTS: tuple[str, ...] = (
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
)

EQUITY_ROLLFORWARD_LINE_ITEMS: tuple[str, ...] = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
)

ACCOUNT_TO_BS_LINE: tuple[tuple[int, str], ...] = (
    (1000, "Cash and cash equivalents"),
    (1100, "Trade receivables"),
    (1200, "Inventories"),
    (1500, "Property plant and equipment - net"),
    (1510, "Property plant and equipment - net"),
    (1600, "Investment in subsidiaries"),
    (1700, "Intercompany loan receivable"),
    (2000, "Trade payables"),
    (2100, "Income taxes payable"),
    (2500, "Long-term debt"),
    (2700, "Intercompany loan payable"),
)


def clean_zero(value: float, decimals: int = 2) -> float:
    """Round a numeric value and normalize negative zero to positive zero."""
    rounded = round(float(value), decimals)
    return 0.0 if rounded == 0.0 else rounded


def load_source_tables(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all required original CSV files from the input data directory."""
    file_names = (
        "data_entities.csv",
        "data_chart_of_accounts.csv",
        "data_trial_balances.csv",
        "data_fx_rates.csv",
        "data_opening_translated_equity.csv",
        "data_equity_events.csv",
        "data_intercompany_balances.csv",
        "data_intercompany_transactions.csv",
    )
    return {name.removesuffix(".csv"): pd.read_csv(data_dir / name) for name in file_names}


def get_closing_rate(fx_rates: pd.DataFrame, currency: str, period_end: str) -> float:
    """Return the closing USD per unit FX rate for a currency and balance-sheet date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == "CLOSING")
        & (fx_rates["rate_date"] == period_end)
    )
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if matches.empty:
        raise ValueError(f"Missing CLOSING rate for {currency} on {period_end}")
    return float(matches.iloc[0])


def get_average_rate(
    fx_rates: pd.DataFrame, currency: str, period_start: str, period_end: str
) -> float:
    """Return the average USD per unit FX rate for a currency over a reporting period."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == "AVERAGE")
        & (fx_rates["period_start"] == period_start)
        & (fx_rates["rate_date"] == period_end)
    )
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if matches.empty:
        raise ValueError(
            f"Missing AVERAGE rate for {currency} ({period_start} to {period_end})"
        )
    return float(matches.iloc[0])


def get_spot_rate(fx_rates: pd.DataFrame, currency: str, event_date: str) -> float:
    """Return the spot USD per unit FX rate for a currency on a specific event date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == "SPOT")
        & (fx_rates["rate_date"] == event_date)
    )
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if matches.empty:
        raise ValueError(f"Missing SPOT rate for {currency} on {event_date}")
    return float(matches.iloc[0])


def translate_entity_income_statement(
    entity_id: str,
    currency: str,
    trial_balances: pd.DataFrame,
    chart_of_accounts: pd.DataFrame,
    fx_rates: pd.DataFrame,
    period_start: str = "2025-01-01",
    period_end: str = "2025-12-31",
) -> pd.DataFrame:
    """Translate a single entity's 2025 income statement into USD at the average rate."""
    avg_rate = get_average_rate(fx_rates, currency, period_start, period_end)
    is_accounts = chart_of_accounts.loc[
        chart_of_accounts["statement"] == "IS"
    ].sort_values("account_id")

    entity_tb = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ].set_index("account_id")["amount_lc"]

    rows: list[dict[str, object]] = []
    net_income_usd = 0.0

    for _, acct in is_accounts.iterrows():
        account_id = int(acct["account_id"])
        line_item = str(acct["account_name"])
        amount_lc = float(entity_tb.get(account_id, 0.0))
        amount_usd = clean_zero(-amount_lc * avg_rate)
        net_income_usd = clean_zero(net_income_usd + amount_usd)
        rows.append(
            {
                "entity_id": entity_id,
                "line_item": line_item,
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
    return pd.DataFrame(rows)


def build_all_income_statements(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Translate 2025 income statements into USD for all group entities."""
    entities = tables["data_entities"]
    frames = [
        translate_entity_income_statement(
            entity_id=str(row["entity_id"]),
            currency=str(row["functional_currency"]),
            trial_balances=tables["data_trial_balances"],
            chart_of_accounts=tables["data_chart_of_accounts"],
            fx_rates=tables["data_fx_rates"],
        )
        for _, row in entities.iterrows()
    ]
    return pd.concat(frames, ignore_index=True)


def translate_bs_assets_and_liabilities(
    entity_id: str,
    currency: str,
    period_end: str,
    trial_balances: pd.DataFrame,
    chart_of_accounts: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> dict[str, float]:
    """Translate an entity's assets and liabilities at period_end using the closing rate."""
    closing_rate = get_closing_rate(fx_rates, currency, period_end)
    account_types = chart_of_accounts.set_index("account_id")["account_type"].to_dict()
    entity_tb = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ].set_index("account_id")["amount_lc"]

    values: dict[str, float] = {item: 0.0 for item in BALANCE_SHEET_LINE_ITEMS}
    for account_id, line_item in ACCOUNT_TO_BS_LINE:
        amount_lc = float(entity_tb.get(account_id, 0.0))
        translated = amount_lc * closing_rate
        if account_types[account_id] == "LIABILITY":
            translated = -translated
        values[line_item] = clean_zero(values[line_item] + translated)

    values["Total assets"] = clean_zero(
        values["Cash and cash equivalents"]
        + values["Trade receivables"]
        + values["Inventories"]
        + values["Property plant and equipment - net"]
        + values["Investment in subsidiaries"]
        + values["Intercompany loan receivable"]
    )
    values["Total liabilities"] = clean_zero(
        values["Trade payables"]
        + values["Income taxes payable"]
        + values["Long-term debt"]
        + values["Intercompany loan payable"]
    )
    return values


def compute_equity_events_usd(
    entity_id: str,
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> tuple[float, float]:
    """Return 2025 (capital_contributions_usd, dividends_usd) translated at event spot rates."""
    entity_events = equity_events.loc[equity_events["entity_id"] == entity_id]
    contributions_usd = 0.0
    dividends_usd = 0.0

    for _, event in entity_events.iterrows():
        spot_rate = get_spot_rate(
            fx_rates, str(event["currency"]), str(event["event_date"])
        )
        usd_amount = clean_zero(float(event["amount"]) * spot_rate)
        event_type = str(event["event_type"])
        if event_type == "CAPITAL_CONTRIBUTION":
            contributions_usd = clean_zero(contributions_usd + usd_amount)
        elif event_type == "DIVIDEND":
            dividends_usd = clean_zero(dividends_usd + usd_amount)

    return contributions_usd, dividends_usd


def translate_entity_balance_sheet(
    entity_id: str,
    currency: str,
    period_end: str,
    tables: dict[str, pd.DataFrame],
    net_income_2025_usd: float,
) -> pd.DataFrame:
    """Build the post-closing translated USD balance sheet for one entity and date."""
    values = translate_bs_assets_and_liabilities(
        entity_id=entity_id,
        currency=currency,
        period_end=period_end,
        trial_balances=tables["data_trial_balances"],
        chart_of_accounts=tables["data_chart_of_accounts"],
        fx_rates=tables["data_fx_rates"],
    )

    opening_eq = tables["data_opening_translated_equity"]
    entity_open = opening_eq.loc[
        (opening_eq["entity_id"] == entity_id) & (opening_eq["as_of"] == "2024-12-31")
    ].set_index("component")["amount_usd"]

    open_share_capital = clean_zero(-float(entity_open["SHARE_CAPITAL"]))
    open_retained_earnings = clean_zero(-float(entity_open["RETAINED_EARNINGS"]))

    if period_end == "2024-12-31":
        share_capital = open_share_capital
        retained_earnings = open_retained_earnings
    elif period_end == "2025-12-31":
        contributions_usd, dividends_usd = compute_equity_events_usd(
            entity_id=entity_id,
            equity_events=tables["data_equity_events"],
            fx_rates=tables["data_fx_rates"],
        )
        share_capital = clean_zero(open_share_capital + contributions_usd)
        retained_earnings = clean_zero(
            open_retained_earnings + net_income_2025_usd - dividends_usd
        )
    else:
        raise ValueError(f"Unsupported period_end: {period_end}")

    net_assets = clean_zero(values["Total assets"] - values["Total liabilities"])
    cta = clean_zero(net_assets - (share_capital + retained_earnings))
    total_equity = clean_zero(share_capital + retained_earnings + cta)
    total_liabilities_and_equity = clean_zero(
        values["Total liabilities"] + total_equity
    )

    values["Share capital"] = share_capital
    values["Retained earnings"] = retained_earnings
    values["Cumulative translation adjustment"] = cta
    values["Total equity"] = total_equity
    values["Total liabilities and equity"] = total_liabilities_and_equity

    rows = [
        {
            "entity_id": entity_id,
            "period_end": period_end,
            "line_item": item,
            "amount_usd": values[item],
        }
        for item in BALANCE_SHEET_LINE_ITEMS
    ]
    return pd.DataFrame(rows)


def build_all_balance_sheets(
    tables: dict[str, pd.DataFrame], income_statements: pd.DataFrame
) -> pd.DataFrame:
    """Translate 2024-12-31 and 2025-12-31 balance sheets into USD for all entities."""
    entities = tables["data_entities"]
    net_income_map = (
        income_statements.loc[income_statements["line_item"] == "Net income"]
        .set_index("entity_id")["amount_usd"]
        .to_dict()
    )

    frames: list[pd.DataFrame] = []
    for period_end in ("2024-12-31", "2025-12-31"):
        for _, row in entities.iterrows():
            entity_id = str(row["entity_id"])
            frames.append(
                translate_entity_balance_sheet(
                    entity_id=entity_id,
                    currency=str(row["functional_currency"]),
                    period_end=period_end,
                    tables=tables,
                    net_income_2025_usd=float(net_income_map[entity_id]),
                )
            )
    return pd.concat(frames, ignore_index=True)


def build_eliminations(
    tables: dict[str, pd.DataFrame], entity_balance_sheets: pd.DataFrame
) -> pd.DataFrame:
    """Construct all consolidation elimination entries (debit positive, credit negative)."""
    fx_rates = tables["data_fx_rates"]
    ic_balances = tables["data_intercompany_balances"]
    ic_transactions = tables["data_intercompany_transactions"]
    equity_events = tables["data_equity_events"]
    entities = tables["data_entities"]

    subsidiary_ids = (
        entities.loc[entities["parent_entity_id"].notna(), "entity_id"]
        .astype(str)
        .tolist()
    )

    rows: list[dict[str, object]] = []

    def add_entry(
        period_end: str,
        elimination: str,
        debit_line_item: str,
        credit_line_item: str,
        amount_usd: float,
    ) -> None:
        """Append debit (+) and credit (-) rows for a double-entry elimination."""
        amt = clean_zero(amount_usd)
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": debit_line_item,
                "amount_usd": amt,
            }
        )
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": credit_line_item,
                "amount_usd": clean_zero(-amt),
            }
        )

    for period_end in ("2024-12-31", "2025-12-31"):
        # 1. Intercompany loan elimination at each balance-sheet date
        loans = ic_balances.loc[
            (ic_balances["as_of"] == period_end) & (ic_balances["instrument"] == "LOAN")
        ]
        loan_usd = 0.0
        for _, loan in loans.iterrows():
            rate = get_closing_rate(
                fx_rates, str(loan["denomination_currency"]), period_end
            )
            loan_usd = clean_zero(loan_usd + float(loan["amount"]) * rate)
        add_entry(
            period_end=period_end,
            elimination="Intercompany loan",
            debit_line_item="Intercompany loan payable",
            credit_line_item="Intercompany loan receivable",
            amount_usd=loan_usd,
        )

        if period_end == "2025-12-31":
            # 2. Intercompany interest elimination
            interest_tx = ic_transactions.loc[
                (ic_transactions["period_end"] == period_end)
                & (ic_transactions["transaction_type"] == "INTEREST")
            ]
            interest_usd = 0.0
            for _, tx in interest_tx.iterrows():
                rate = get_average_rate(
                    fx_rates,
                    str(tx["denomination_currency"]),
                    str(tx["period_start"]),
                    str(tx["period_end"]),
                )
                interest_usd = clean_zero(interest_usd + float(tx["amount"]) * rate)
            add_entry(
                period_end=period_end,
                elimination="Intercompany interest",
                debit_line_item="Interest income - intercompany",
                credit_line_item="Interest expense - intercompany",
                amount_usd=interest_usd,
            )

            # 3. Intercompany sales of goods elimination
            sales_tx = ic_transactions.loc[
                (ic_transactions["period_end"] == period_end)
                & (ic_transactions["transaction_type"] == "SALE_OF_GOODS")
            ]
            sales_usd = 0.0
            for _, tx in sales_tx.iterrows():
                rate = get_average_rate(
                    fx_rates,
                    str(tx["denomination_currency"]),
                    str(tx["period_start"]),
                    str(tx["period_end"]),
                )
                sales_usd = clean_zero(sales_usd + float(tx["amount"]) * rate)
            add_entry(
                period_end=period_end,
                elimination="Intercompany sales of goods",
                debit_line_item="Revenue - intercompany",
                credit_line_item="Cost of goods sold",
                amount_usd=sales_usd,
            )

            # 4. Intercompany dividends elimination
            ic_divs = equity_events.loc[
                (equity_events["event_type"] == "DIVIDEND")
                & (equity_events["counterparty_entity_id"].notna())
            ]
            ic_div_usd = 0.0
            for _, ev in ic_divs.iterrows():
                rate = get_spot_rate(
                    fx_rates, str(ev["currency"]), str(ev["event_date"])
                )
                ic_div_usd = clean_zero(ic_div_usd + float(ev["amount"]) * rate)
            add_entry(
                period_end=period_end,
                elimination="Intercompany dividends",
                debit_line_item="Dividend income - intercompany",
                credit_line_item="Dividends declared",
                amount_usd=ic_div_usd,
            )

        # 5. Investment in subsidiaries vs subsidiaries' historical USD share capital
        sub_share_capital = float(
            entity_balance_sheets.loc[
                (entity_balance_sheets["period_end"] == period_end)
                & (entity_balance_sheets["entity_id"].isin(subsidiary_ids))
                & (entity_balance_sheets["line_item"] == "Share capital"),
                "amount_usd",
            ].sum()
        )
        add_entry(
            period_end=period_end,
            elimination="Investment in subsidiaries",
            debit_line_item="Share capital",
            credit_line_item="Investment in subsidiaries",
            amount_usd=sub_share_capital,
        )

    return pd.DataFrame(rows)


def build_consolidated_income_statement(
    entity_income_statements: pd.DataFrame, eliminations: pd.DataFrame
) -> pd.DataFrame:
    """Aggregate entity income statements and apply 2025 consolidation eliminations."""
    summed = entity_income_statements.groupby("line_item", sort=False)[
        "amount_usd"
    ].sum()
    elims_2025 = (
        eliminations.loc[eliminations["period_end"] == "2025-12-31"]
        .groupby("line_item")["amount_usd"]
        .sum()
    )

    def net_is_item(line_item: str) -> float:
        """Apply debit/credit elimination to an income statement presentation line."""
        base = float(summed.get(line_item, 0.0))
        elim_drcr = float(elims_2025.get(line_item, 0.0))
        return clean_zero(base - elim_drcr)

    revenue = clean_zero(
        net_is_item("Revenue - third parties") + net_is_item("Revenue - intercompany")
    )
    cogs = net_is_item("Cost of goods sold")
    sga = net_is_item("Selling general and administrative expenses")
    depreciation = net_is_item("Depreciation expense")
    interest_expense = clean_zero(
        net_is_item("Interest income - intercompany")
        + net_is_item("Interest expense - external")
        + net_is_item("Interest expense - intercompany")
    )
    fx_gain_loss = net_is_item("Foreign exchange transaction gain (loss)")
    income_tax = net_is_item("Income tax expense")
    dividend_income = net_is_item("Dividend income - intercompany")

    net_income = clean_zero(
        revenue
        + cogs
        + sga
        + depreciation
        + interest_expense
        + fx_gain_loss
        + dividend_income
        + income_tax
    )

    values = {
        "Revenue": revenue,
        "Cost of goods sold": cogs,
        "Selling general and administrative expenses": sga,
        "Depreciation expense": depreciation,
        "Interest expense": interest_expense,
        "Foreign exchange transaction gain (loss)": fx_gain_loss,
        "Income tax expense": income_tax,
        "Net income": net_income,
    }
    return pd.DataFrame(
        [{"line_item": item, "amount_usd": values[item]} for item in CONSOLIDATED_IS_LINE_ITEMS]
    )


def build_consolidated_balance_sheet(
    entity_balance_sheets: pd.DataFrame, eliminations: pd.DataFrame
) -> pd.DataFrame:
    """Aggregate entity balance sheets and apply consolidation eliminations at both dates."""
    frames: list[pd.DataFrame] = []

    for period_end in ("2024-12-31", "2025-12-31"):
        summed = (
            entity_balance_sheets.loc[
                entity_balance_sheets["period_end"] == period_end
            ]
            .groupby("line_item", sort=False)["amount_usd"]
            .sum()
        )
        elims = (
            eliminations.loc[eliminations["period_end"] == period_end]
            .groupby("line_item")["amount_usd"]
            .sum()
        )

        def net_asset(line_item: str) -> float:
            """Apply debit/credit elimination to a positive-presented asset line."""
            return clean_zero(
                float(summed.get(line_item, 0.0)) + float(elims.get(line_item, 0.0))
            )

        def net_credit_item(line_item: str) -> float:
            """Apply debit/credit elimination to a positive-presented liability/equity line."""
            return clean_zero(
                float(summed.get(line_item, 0.0)) - float(elims.get(line_item, 0.0))
            )

        cash = net_asset("Cash and cash equivalents")
        receivables = net_asset("Trade receivables")
        inventories = net_asset("Inventories")
        ppe_net = net_asset("Property plant and equipment - net")
        inv_subs = net_asset("Investment in subsidiaries")
        ic_loan_rec = net_asset("Intercompany loan receivable")
        total_assets = clean_zero(
            cash + receivables + inventories + ppe_net + inv_subs + ic_loan_rec
        )

        payables = net_credit_item("Trade payables")
        taxes_payable = net_credit_item("Income taxes payable")
        lt_debt = net_credit_item("Long-term debt")
        ic_loan_pay = net_credit_item("Intercompany loan payable")
        total_liabilities = clean_zero(
            payables + taxes_payable + lt_debt + ic_loan_pay
        )

        share_capital = net_credit_item("Share capital")
        retained_earnings = net_credit_item("Retained earnings")
        aoci = net_credit_item("Cumulative translation adjustment")
        total_equity = clean_zero(share_capital + retained_earnings + aoci)
        total_liabilities_and_equity = clean_zero(total_liabilities + total_equity)

        values = {
            "Cash and cash equivalents": cash,
            "Trade receivables": receivables,
            "Inventories": inventories,
            "Property plant and equipment - net": ppe_net,
            "Total assets": total_assets,
            "Trade payables": payables,
            "Income taxes payable": taxes_payable,
            "Long-term debt": lt_debt,
            "Total liabilities": total_liabilities,
            "Share capital": share_capital,
            "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": aoci,
            "Total equity": total_equity,
            "Total liabilities and equity": total_liabilities_and_equity,
        }
        frames.append(
            pd.DataFrame(
                [
                    {
                        "period_end": period_end,
                        "line_item": item,
                        "amount_usd": values[item],
                    }
                    for item in CONSOLIDATED_BS_LINE_ITEMS
                ]
            )
        )

    return pd.concat(frames, ignore_index=True)


def build_equity_rollforward(
    tables: dict[str, pd.DataFrame],
    consolidated_bs: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    eliminations: pd.DataFrame,
) -> pd.DataFrame:
    """Build the 2025 consolidated statement of changes in equity roll-forward."""
    bs_idx = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    is_idx = consolidated_is.set_index("line_item")["amount_usd"]

    open_sc = float(bs_idx.loc[("2024-12-31", "Share capital")])
    open_re = float(bs_idx.loc[("2024-12-31", "Retained earnings")])
    open_aoci = float(
        bs_idx.loc[("2024-12-31", "Accumulated other comprehensive income")]
    )

    close_aoci_bs = float(
        bs_idx.loc[("2025-12-31", "Accumulated other comprehensive income")]
    )
    oci_2025 = clean_zero(close_aoci_bs - open_aoci)
    net_income_2025 = float(is_idx.loc["Net income"])

    total_entity_divs_usd = 0.0
    for _, ev in tables["data_equity_events"].iterrows():
        if str(ev["event_type"]) == "DIVIDEND":
            spot_rate = get_spot_rate(
                tables["data_fx_rates"], str(ev["currency"]), str(ev["event_date"])
            )
            total_entity_divs_usd = clean_zero(
                total_entity_divs_usd + float(ev["amount"]) * spot_rate
            )

    div_elim_cr = float(
        eliminations.loc[
            (eliminations["period_end"] == "2025-12-31")
            & (eliminations["line_item"] == "Dividends declared"),
            "amount_usd",
        ].sum()
    )
    consolidated_dividends = clean_zero(-total_entity_divs_usd - div_elim_cr)

    component_movements: dict[str, dict[str, float]] = {
        "Share capital": {
            "Opening balance": clean_zero(open_sc),
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": 0.0,
        },
        "Retained earnings": {
            "Opening balance": clean_zero(open_re),
            "Net income": clean_zero(net_income_2025),
            "Dividends declared": consolidated_dividends,
            "Other comprehensive income": 0.0,
        },
        "Accumulated other comprehensive income": {
            "Opening balance": clean_zero(open_aoci),
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": oci_2025,
        },
    }

    for comp in ("Share capital", "Retained earnings", "Accumulated other comprehensive income"):
        moves = component_movements[comp]
        moves["Closing balance"] = clean_zero(
            moves["Opening balance"]
            + moves["Net income"]
            + moves["Dividends declared"]
            + moves["Other comprehensive income"]
        )

    component_movements["Total equity"] = {
        line: clean_zero(
            component_movements["Share capital"][line]
            + component_movements["Retained earnings"][line]
            + component_movements["Accumulated other comprehensive income"][line]
        )
        for line in EQUITY_ROLLFORWARD_LINE_ITEMS
    }

    rows: list[dict[str, object]] = []
    for comp in EQUITY_ROLLFORWARD_COMPONENTS:
        for line in EQUITY_ROLLFORWARD_LINE_ITEMS:
            rows.append(
                {
                    "component": comp,
                    "line_item": line,
                    "amount_usd": component_movements[comp][line],
                }
            )
    return pd.DataFrame(rows)


def make_check_row(
    check: str,
    entity_id: str,
    expected: float,
    actual: float,
    tolerance: float = 1e-2,
) -> dict[str, object]:
    """Create a standardized validation check dictionary with PASS/FAIL status."""
    exp_clean = clean_zero(expected)
    act_clean = clean_zero(actual)
    diff = clean_zero(act_clean - exp_clean)
    status = "PASS" if bool(np.isclose(act_clean, exp_clean, atol=tolerance, rtol=0.0)) else "FAIL"
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": exp_clean,
        "actual": act_clean,
        "difference": diff,
        "status": status,
    }


def run_validation_checks(
    tables: dict[str, pd.DataFrame],
    entity_balance_sheets: pd.DataFrame,
    entity_income_statements: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
) -> pd.DataFrame:
    """Run all Step 1 entity checks and Step 2 consolidation validation checks."""
    entities = tables["data_entities"]
    entity_ids = entities["entity_id"].astype(str).tolist()
    subsidiary_ids = (
        entities.loc[entities["parent_entity_id"].notna(), "entity_id"]
        .astype(str)
        .tolist()
    )
    trial_balances = tables["data_trial_balances"]
    opening_equity = tables["data_opening_translated_equity"]
    equity_events = tables["data_equity_events"]
    check_rows: list[dict[str, object]] = []

    # 1. Every trial balance sums to zero
    for period_end in ("2024-12-31", "2025-12-31"):
        for entity_id in entity_ids:
            tb_sum = float(
                trial_balances.loc[
                    (trial_balances["entity_id"] == entity_id)
                    & (trial_balances["period_end"] == period_end),
                    "amount_lc",
                ].sum()
            )
            check_rows.append(
                make_check_row(
                    check=f"Trial balance sums to zero ({period_end})",
                    entity_id=entity_id,
                    expected=0.0,
                    actual=tb_sum,
                    tolerance=1e-6,
                )
            )

    # 2. Every entity translated balance sheet balances at both dates
    bs_idx = entity_balance_sheets.set_index(["entity_id", "period_end", "line_item"])[
        "amount_usd"
    ]
    for period_end in ("2024-12-31", "2025-12-31"):
        for entity_id in entity_ids:
            total_assets = float(bs_idx.loc[(entity_id, period_end, "Total assets")])
            total_l_and_e = float(
                bs_idx.loc[(entity_id, period_end, "Total liabilities and equity")]
            )
            check_rows.append(
                make_check_row(
                    check=f"Translated balance sheet balances ({period_end})",
                    entity_id=entity_id,
                    expected=total_assets,
                    actual=total_l_and_e,
                )
            )

    # 3. Computed 2024-12-31 CTA matches opening translated equity CTA
    open_cta_map = (
        opening_equity.loc[
            (opening_equity["as_of"] == "2024-12-31")
            & (opening_equity["component"] == "CTA")
        ]
        .set_index("entity_id")["amount_usd"]
        .to_dict()
    )
    for entity_id in entity_ids:
        expected_cta = -float(open_cta_map[entity_id])
        actual_cta = float(
            bs_idx.loc[(entity_id, "2024-12-31", "Cumulative translation adjustment")]
        )
        check_rows.append(
            make_check_row(
                check="2024-12-31 CTA matches opening translated equity",
                entity_id=entity_id,
                expected=expected_cta,
                actual=actual_cta,
            )
        )

    # 4. 2025 dividends declared in TB match equity events (LC)
    for entity_id in entity_ids:
        tb_div = trial_balances.loc[
            (trial_balances["entity_id"] == entity_id)
            & (trial_balances["period_end"] == "2025-12-31")
            & (trial_balances["account_id"] == 3150),
            "amount_lc",
        ]
        actual_div_lc = float(tb_div.iloc[0]) if not tb_div.empty else 0.0
        expected_div_lc = float(
            equity_events.loc[
                (equity_events["entity_id"] == entity_id)
                & (equity_events["event_type"] == "DIVIDEND"),
                "amount",
            ].sum()
        )
        check_rows.append(
            make_check_row(
                check="2025 dividends in TB match equity events (LC)",
                entity_id=entity_id,
                expected=expected_div_lc,
                actual=actual_div_lc,
                tolerance=1e-6,
            )
        )

    # 5. Every elimination entry nets to zero
    for (period_end, elim_name), grp in eliminations.groupby(
        ["period_end", "elimination"], sort=False
    ):
        check_rows.append(
            make_check_row(
                check=f"Elimination nets to zero: {elim_name} ({period_end})",
                entity_id="GROUP",
                expected=0.0,
                actual=float(grp["amount_usd"].sum()),
            )
        )

    # 6. Intercompany reciprocal accounts reconcile before elimination
    is_idx = entity_income_statements.set_index(["entity_id", "line_item"])["amount_usd"]
    for period_end in ("2024-12-31", "2025-12-31"):
        us_loan = float(bs_idx.loc[("US01", period_end, "Intercompany loan receivable")])
        br_loan = float(bs_idx.loc[("BR01", period_end, "Intercompany loan payable")])
        check_rows.append(
            make_check_row(
                check=f"IC loan receivable equals payable ({period_end})",
                entity_id="GROUP",
                expected=us_loan,
                actual=br_loan,
            )
        )

        us_inv = float(bs_idx.loc[("US01", period_end, "Investment in subsidiaries")])
        subs_sc = float(
            entity_balance_sheets.loc[
                (entity_balance_sheets["period_end"] == period_end)
                & (entity_balance_sheets["entity_id"].isin(subsidiary_ids))
                & (entity_balance_sheets["line_item"] == "Share capital"),
                "amount_usd",
            ].sum()
        )
        check_rows.append(
            make_check_row(
                check=f"Investment in subsidiaries equals sub share capital ({period_end})",
                entity_id="GROUP",
                expected=us_inv,
                actual=subs_sc,
            )
        )

    us_ic_int = float(is_idx.loc[("US01", "Interest income - intercompany")])
    br_ic_int = -float(is_idx.loc[("BR01", "Interest expense - intercompany")])
    check_rows.append(
        make_check_row(
            check="IC interest income equals IC interest expense (2025)",
            entity_id="GROUP",
            expected=us_ic_int,
            actual=br_ic_int,
        )
    )

    us_ic_rev = float(is_idx.loc[("US01", "Revenue - intercompany")])
    sales_elim_cr = -float(
        eliminations.loc[
            (eliminations["period_end"] == "2025-12-31")
            & (eliminations["elimination"] == "Intercompany sales of goods")
            & (eliminations["line_item"] == "Cost of goods sold"),
            "amount_usd",
        ].sum()
    )
    check_rows.append(
        make_check_row(
            check="IC revenue equals IC purchases in COGS (2025)",
            entity_id="GROUP",
            expected=us_ic_rev,
            actual=sales_elim_cr,
        )
    )

    us_ic_div = float(is_idx.loc[("US01", "Dividend income - intercompany")])
    div_elim_cr = -float(
        eliminations.loc[
            (eliminations["period_end"] == "2025-12-31")
            & (eliminations["elimination"] == "Intercompany dividends")
            & (eliminations["line_item"] == "Dividends declared"),
            "amount_usd",
        ].sum()
    )
    check_rows.append(
        make_check_row(
            check="IC dividend income equals sub dividends to parent (2025)",
            entity_id="GROUP",
            expected=us_ic_div,
            actual=div_elim_cr,
        )
    )

    # 7. Consolidated balance sheet balances at both dates
    cons_bs_idx = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    for period_end in ("2024-12-31", "2025-12-31"):
        cons_assets = float(cons_bs_idx.loc[(period_end, "Total assets")])
        cons_l_and_e = float(
            cons_bs_idx.loc[(period_end, "Total liabilities and equity")]
        )
        check_rows.append(
            make_check_row(
                check=f"Consolidated balance sheet balances ({period_end})",
                entity_id="GROUP",
                expected=cons_assets,
                actual=cons_l_and_e,
            )
        )

    # 8. Each closing balance in equity roll-forward equals 2025-12-31 consolidated balance sheet
    rf_closing = (
        equity_rollforward.loc[equity_rollforward["line_item"] == "Closing balance"]
        .set_index("component")["amount_usd"]
        .to_dict()
    )
    for comp in EQUITY_ROLLFORWARD_COMPONENTS:
        bs_val = float(cons_bs_idx.loc[("2025-12-31", comp)])
        rf_val = float(rf_closing[comp])
        check_rows.append(
            make_check_row(
                check=f"Equity roll-forward closing matches BS: {comp}",
                entity_id="GROUP",
                expected=bs_val,
                actual=rf_val,
            )
        )

    return pd.DataFrame(check_rows)


def format_numeric_column(series: pd.Series) -> pd.Series:
    """Format numeric series with two decimal places and no thousands separators."""
    return series.map(lambda x: f"{clean_zero(float(x)):.2f}")


def render_plain_table(df: pd.DataFrame, right_align_cols: set[str]) -> str:
    """Render a DataFrame as an aligned plain-text table without external dependencies."""
    formatted = df.copy()
    for col in formatted.columns:
        if pd.api.types.is_numeric_dtype(formatted[col]):
            formatted[col] = format_numeric_column(formatted[col])
        else:
            formatted[col] = formatted[col].astype(str)

    widths = {
        col: max(len(str(col)), int(formatted[col].map(len).max()))
        for col in formatted.columns
    }

    def format_row(values: list[str]) -> str:
        """Format a single table row with per-column alignment."""
        cells = []
        for col, val in zip(formatted.columns, values):
            if col in right_align_cols:
                cells.append(val.rjust(widths[col]))
            else:
                cells.append(val.ljust(widths[col]))
        return " | ".join(cells)

    header = format_row([str(c) for c in formatted.columns])
    separator = "-+-".join("-" * widths[c] for c in formatted.columns)
    body = [format_row(list(row)) for row in formatted.itertuples(index=False, name=None)]
    return "\n".join([header, separator, *body])


def print_results(
    entities: pd.DataFrame,
    entity_balance_sheets: pd.DataFrame,
    entity_income_statements: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Print clearly titled entity tables, consolidation tables, and validation checks."""
    entity_order = entities["entity_id"].astype(str).tolist()

    for period_end in ("2024-12-31", "2025-12-31"):
        sub = entity_balance_sheets.loc[
            entity_balance_sheets["period_end"] == period_end
        ]
        pivoted = (
            sub.pivot(index="line_item", columns="entity_id", values="amount_usd")
            .reindex(index=list(BALANCE_SHEET_LINE_ITEMS), columns=entity_order)
            .reset_index()
        )
        print(f"=== Entity Translated Balance Sheet at {period_end} (USD) ===")
        print(render_plain_table(pivoted, set(entity_order)))
        print()

    is_line_order = entity_income_statements["line_item"].drop_duplicates().tolist()
    pivoted_is = (
        entity_income_statements.pivot(
            index="line_item", columns="entity_id", values="amount_usd"
        )
        .reindex(index=is_line_order, columns=entity_order)
        .reset_index()
    )
    print("=== Entity Translated 2025 Income Statement (USD) ===")
    print(render_plain_table(pivoted_is, set(entity_order)))
    print()

    print("=== Consolidation Eliminations (USD; Debit +, Credit -) ===")
    print(render_plain_table(eliminations, {"amount_usd"}))
    print()

    print("=== Consolidated 2025 Income Statement (USD) ===")
    print(render_plain_table(consolidated_is, {"amount_usd"}))
    print()

    pivoted_cons_bs = (
        consolidated_bs.pivot(
            index="line_item", columns="period_end", values="amount_usd"
        )
        .reindex(
            index=list(CONSOLIDATED_BS_LINE_ITEMS),
            columns=["2024-12-31", "2025-12-31"],
        )
        .reset_index()
    )
    print("=== Consolidated Balance Sheet (USD) ===")
    print(render_plain_table(pivoted_cons_bs, {"2024-12-31", "2025-12-31"}))
    print()

    pivoted_rf = (
        equity_rollforward.pivot(
            index="line_item", columns="component", values="amount_usd"
        )
        .reindex(
            index=list(EQUITY_ROLLFORWARD_LINE_ITEMS),
            columns=list(EQUITY_ROLLFORWARD_COMPONENTS),
        )
        .reset_index()
    )
    print("=== Consolidated 2025 Equity Roll-Forward (USD) ===")
    print(render_plain_table(pivoted_rf, set(EQUITY_ROLLFORWARD_COMPONENTS)))
    print()

    print("=== Validation Checks ===")
    print(render_plain_table(checks, {"expected", "actual", "difference"}))
    print()


def save_outputs(
    output_dir: Path,
    entity_balance_sheets: pd.DataFrame,
    entity_income_statements: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Save all Step 1 and Step 2 output tables to CSV files with 2-decimal precision."""
    output_dir.mkdir(parents=True, exist_ok=True)

    single_amount_tables: tuple[tuple[str, pd.DataFrame], ...] = (
        ("entity_balance_sheet_usd.csv", entity_balance_sheets),
        ("entity_income_statement_usd.csv", entity_income_statements),
        ("eliminations.csv", eliminations),
        ("consolidated_income_statement.csv", consolidated_is),
        ("consolidated_balance_sheet.csv", consolidated_bs),
        ("equity_rollforward.csv", equity_rollforward),
    )

    for file_name, df in single_amount_tables:
        out_df = df.copy()
        out_df["amount_usd"] = format_numeric_column(out_df["amount_usd"])
        out_df.to_csv(output_dir / file_name, index=False)

    checks_out = checks.copy()
    for col in ("expected", "actual", "difference"):
        checks_out[col] = format_numeric_column(checks_out[col])
    checks_out.to_csv(output_dir / "checks.csv", index=False)


def main() -> None:
    """Execute Steps 1 & 2 entity translation and US GAAP group consolidation."""
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output" / "turn2"

    tables = load_source_tables(data_dir)
    entity_income_statements = build_all_income_statements(tables)
    entity_balance_sheets = build_all_balance_sheets(tables, entity_income_statements)

    eliminations = build_eliminations(tables, entity_balance_sheets)
    consolidated_is = build_consolidated_income_statement(
        entity_income_statements, eliminations
    )
    consolidated_bs = build_consolidated_balance_sheet(
        entity_balance_sheets, eliminations
    )
    equity_rollforward = build_equity_rollforward(
        tables, consolidated_bs, consolidated_is, eliminations
    )

    checks = run_validation_checks(
        tables=tables,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
    )

    print_results(
        entities=tables["data_entities"],
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
        checks=checks,
    )
    save_outputs(
        output_dir=output_dir,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
        checks=checks,
    )


if __name__ == "__main__":
    main()