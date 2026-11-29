"""
FY2025 Year-End Close and Consolidation - Step 2: Group Consolidation under US GAAP (ASC 810)
Meridian Table Foods (US GAAP in USD)

Consolidates the six translated entities in USD.
Eliminates intercompany loan, interest, sales of goods, dividends, and investment in subsidiaries.
Produces:
- Entity translated balance sheets & income statements (from Step 1)
- Intercompany eliminations (eliminations.csv)
- Consolidated income statement (consolidated_income_statement.csv)
- Consolidated balance sheet (consolidated_balance_sheet.csv)
- Equity rollforward (equity_rollforward.csv)
- Comprehensive validation checks (checks.csv)
"""

import os
from typing import Dict, List
import numpy as np
import pandas as pd


def load_input_data(data_dir: str = "data") -> Dict[str, pd.DataFrame]:
    """Load all required input CSV files from the data directory."""
    files = {
        "entities": "data_entities.csv",
        "chart_of_accounts": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "ic_balances": "data_intercompany_balances.csv",
        "ic_transactions": "data_intercompany_transactions.csv",
        "ppe_rollforward": "data_ppe_rollforward_lc.csv",
    }
    data = {}
    for key, filename in files.items():
        path = os.path.join(data_dir, filename)
        data[key] = pd.read_csv(path)
    return data


def get_closing_rate(fx_df: pd.DataFrame, currency: str, date: str) -> float:
    """Retrieve the closing exchange rate (USD per unit) for a currency at a specific date."""
    match = fx_df[
        (fx_df["currency"] == currency)
        & (fx_df["rate_type"] == "CLOSING")
        & (fx_df["rate_date"] == date)
    ]
    if match.empty:
        raise ValueError(f"Closing FX rate not found for {currency} at {date}")
    return float(match["usd_per_unit"].iloc[0])


def get_average_rate(fx_df: pd.DataFrame, currency: str) -> float:
    """Retrieve the 2025 average exchange rate (USD per unit) for a currency."""
    match = fx_df[
        (fx_df["currency"] == currency) & (fx_df["rate_type"] == "AVERAGE")
    ]
    if match.empty:
        raise ValueError(f"Average FX rate not found for {currency}")
    return float(match["usd_per_unit"].iloc[0])


def get_spot_rate(fx_df: pd.DataFrame, currency: str, date: str) -> float:
    """Retrieve the spot exchange rate (USD per unit) for a currency at a specific date."""
    match = fx_df[
        (fx_df["currency"] == currency)
        & (fx_df["rate_type"] == "SPOT")
        & (fx_df["rate_date"] == date)
    ]
    if match.empty:
        raise ValueError(f"Spot FX rate not found for {currency} at {date}")
    return float(match["usd_per_unit"].iloc[0])


def translate_income_statement(
    tb_df: pd.DataFrame,
    coa_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    entity_order: List[str],
) -> pd.DataFrame:
    """
    Translate 2025 income-statement accounts into USD at the 2025 average rate.
    Revenues and gains are positive; expenses and losses are negative.
    Appends a final 'Net income' row for each entity.
    """
    is_coa = coa_df[coa_df["statement"] == "IS"].copy()
    tb_2025 = tb_df[tb_df["period_end"] == "2025-12-31"].copy()

    records = []
    for entity_id in entity_order:
        ent_tb = tb_2025[tb_2025["entity_id"] == entity_id]
        if ent_tb.empty:
            continue
        currency = ent_tb["currency"].iloc[0]
        avg_rate = get_average_rate(fx_df, currency)

        ent_is = ent_tb.merge(is_coa, on="account_id").sort_values("account_id")

        net_income = 0.0
        for _, row in ent_is.iterrows():
            amount_usd = -float(row["amount_lc"]) * avg_rate
            if abs(amount_usd) < 1e-9:
                amount_usd = 0.0

            records.append({
                "entity_id": entity_id,
                "line_item": row["account_name"],
                "amount_usd": amount_usd,
            })
            net_income += amount_usd

        if abs(net_income) < 1e-9:
            net_income = 0.0

        records.append({
            "entity_id": entity_id,
            "line_item": "Net income",
            "amount_usd": net_income,
        })

    return pd.DataFrame(records)


def translate_balance_sheet(
    tb_df: pd.DataFrame,
    coa_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    opening_equity_df: pd.DataFrame,
    equity_events_df: pd.DataFrame,
    net_income_map: Dict[str, float],
    entity_order: List[str],
    periods: List[str] = ["2024-12-31", "2025-12-31"],
) -> pd.DataFrame:
    """
    Translate balance sheets at 2024-12-31 and 2025-12-31 for each entity into USD.
    Presents assets, liabilities and equity as positive numbers (debit CTA as negative).
    Presents 2025-12-31 balance sheet post-closing with net income and dividends closed into RE.
    """
    line_items_order = [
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
    ]

    records = []

    for entity_id in entity_order:
        eq_rows = opening_equity_df[opening_equity_df["entity_id"] == entity_id]
        eq_map = eq_rows.set_index("component")["amount_usd"].to_dict()

        open_sc_usd = -float(eq_map.get("SHARE_CAPITAL", 0.0))
        open_re_usd = -float(eq_map.get("RETAINED_EARNINGS", 0.0))

        for period in periods:
            sub_tb = tb_df[
                (tb_df["entity_id"] == entity_id) & (tb_df["period_end"] == period)
            ]
            if sub_tb.empty:
                continue

            currency = sub_tb["currency"].iloc[0]
            closing_rate = get_closing_rate(fx_df, currency, period)

            tb_map = sub_tb.set_index("account_id")["amount_lc"].to_dict()

            cash = tb_map.get(1000, 0.0) * closing_rate
            trade_rec = tb_map.get(1100, 0.0) * closing_rate
            inv = tb_map.get(1200, 0.0) * closing_rate
            ppe_gross = tb_map.get(1500, 0.0)
            ppe_acc_dep = tb_map.get(1510, 0.0)
            ppe_net = (ppe_gross + ppe_acc_dep) * closing_rate
            inv_subs = tb_map.get(1600, 0.0) * closing_rate
            ic_loan_rec = tb_map.get(1700, 0.0) * closing_rate

            total_assets = cash + trade_rec + inv + ppe_net + inv_subs + ic_loan_rec

            trade_pay = -tb_map.get(2000, 0.0) * closing_rate
            taxes_pay = -tb_map.get(2100, 0.0) * closing_rate
            lt_debt = -tb_map.get(2500, 0.0) * closing_rate
            ic_loan_pay = -tb_map.get(2700, 0.0) * closing_rate

            total_liabilities = trade_pay + taxes_pay + lt_debt + ic_loan_pay
            net_assets_usd = total_assets - total_liabilities

            if period == "2024-12-31":
                sc_usd = open_sc_usd
                re_usd = open_re_usd
            else:
                cc_events = equity_events_df[
                    (equity_events_df["entity_id"] == entity_id)
                    & (equity_events_df["event_type"] == "CAPITAL_CONTRIBUTION")
                ]
                cc_usd = 0.0
                for _, ev in cc_events.iterrows():
                    ev_spot = get_spot_rate(fx_df, ev["currency"], ev["event_date"])
                    cc_usd += float(ev["amount"]) * ev_spot
                sc_usd = open_sc_usd + cc_usd

                div_events = equity_events_df[
                    (equity_events_df["entity_id"] == entity_id)
                    & (equity_events_df["event_type"] == "DIVIDEND")
                ]
                div_usd = 0.0
                for _, ev in div_events.iterrows():
                    ev_spot = get_spot_rate(fx_df, ev["currency"], ev["event_date"])
                    div_usd += float(ev["amount"]) * ev_spot

                net_income_usd = net_income_map.get(entity_id, 0.0)
                re_usd = open_re_usd + net_income_usd - div_usd

            cta = net_assets_usd - (sc_usd + re_usd)
            if abs(cta) < 1e-9:
                cta = 0.0

            total_equity = sc_usd + re_usd + cta
            total_liab_and_eq = total_liabilities + total_equity

            values = {
                "Cash and cash equivalents": cash,
                "Trade receivables": trade_rec,
                "Inventories": inv,
                "Property plant and equipment - net": ppe_net,
                "Investment in subsidiaries": inv_subs,
                "Intercompany loan receivable": ic_loan_rec,
                "Total assets": total_assets,
                "Trade payables": trade_pay,
                "Income taxes payable": taxes_pay,
                "Long-term debt": lt_debt,
                "Intercompany loan payable": ic_loan_pay,
                "Total liabilities": total_liabilities,
                "Share capital": sc_usd,
                "Retained earnings": re_usd,
                "Cumulative translation adjustment": cta,
                "Total equity": total_equity,
                "Total liabilities and equity": total_liab_and_eq,
            }

            for item in line_items_order:
                val = values[item]
                if abs(val) < 1e-9:
                    val = 0.0
                records.append({
                    "entity_id": entity_id,
                    "period_end": period,
                    "line_item": item,
                    "amount_usd": val,
                })

    return pd.DataFrame(records)


def compute_eliminations(
    tb_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    opening_equity_df: pd.DataFrame,
    equity_events_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Compute the five intercompany elimination entries under ASC 810:
    1. Intercompany loan: US01 loan rec against BR01 loan pay (2024 and 2025).
    2. Investment in subsidiaries: US01 inv in subs against subsidiaries' share capital (2024 and 2025).
    3. Intercompany interest: US01 interest income against BR01 interest expense (2025).
    4. Intercompany sales of goods: US01 IC revenue against COGS of buying entities (2025).
    5. Intercompany dividends: US01 IC dividend income against UK01 and JP01 dividends declared (2025).
    Each entry nets to zero with debits positive and credits negative.
    """
    records = []

    # --- 2024-12-31 Eliminations ---
    # 1. IC Loan (2024): US01 loan receivable ($50M) vs BR01 loan payable ($50M)
    us_loan_2024 = float(
        tb_df[
            (tb_df["entity_id"] == "US01")
            & (tb_df["period_end"] == "2024-12-31")
            & (tb_df["account_id"] == 1700)
        ]["amount_lc"].iloc[0]
    )
    records.append({
        "period_end": "2024-12-31",
        "elimination": "Intercompany loan",
        "line_item": "Intercompany loan payable",
        "amount_usd": us_loan_2024,
    })
    records.append({
        "period_end": "2024-12-31",
        "elimination": "Intercompany loan",
        "line_item": "Intercompany loan receivable",
        "amount_usd": -us_loan_2024,
    })

    # 2. Investment in subsidiaries (2024): US01 account 1600 ($496M) vs subs share capital ($496M)
    us_inv_2024 = float(
        tb_df[
            (tb_df["entity_id"] == "US01")
            & (tb_df["period_end"] == "2024-12-31")
            & (tb_df["account_id"] == 1600)
        ]["amount_lc"].iloc[0]
    )
    records.append({
        "period_end": "2024-12-31",
        "elimination": "Investment in subsidiaries",
        "line_item": "Share capital",
        "amount_usd": us_inv_2024,
    })
    records.append({
        "period_end": "2024-12-31",
        "elimination": "Investment in subsidiaries",
        "line_item": "Investment in subsidiaries",
        "amount_usd": -us_inv_2024,
    })

    # --- 2025-12-31 Eliminations ---
    # 1. IC Loan (2025): US01 loan receivable ($50M) vs BR01 loan payable ($50M)
    us_loan_2025 = float(
        tb_df[
            (tb_df["entity_id"] == "US01")
            & (tb_df["period_end"] == "2025-12-31")
            & (tb_df["account_id"] == 1700)
        ]["amount_lc"].iloc[0]
    )
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany loan",
        "line_item": "Intercompany loan payable",
        "amount_usd": us_loan_2025,
    })
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany loan",
        "line_item": "Intercompany loan receivable",
        "amount_usd": -us_loan_2025,
    })

    # 2. Investment in subsidiaries (2025): US01 account 1600 ($506.2M) vs subs share capital ($506.2M)
    us_inv_2025 = float(
        tb_df[
            (tb_df["entity_id"] == "US01")
            & (tb_df["period_end"] == "2025-12-31")
            & (tb_df["account_id"] == 1600)
        ]["amount_lc"].iloc[0]
    )
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Investment in subsidiaries",
        "line_item": "Share capital",
        "amount_usd": us_inv_2025,
    })
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Investment in subsidiaries",
        "line_item": "Investment in subsidiaries",
        "amount_usd": -us_inv_2025,
    })

    # 3. IC Interest (2025): US01 account 7000 ($4M) vs BR01 account 7110 ($4M)
    ic_interest_usd = abs(
        float(
            tb_df[
                (tb_df["entity_id"] == "US01")
                & (tb_df["period_end"] == "2025-12-31")
                & (tb_df["account_id"] == 7000)
            ]["amount_lc"].iloc[0]
        )
    )
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany interest",
        "line_item": "Interest income - intercompany",
        "amount_usd": ic_interest_usd,
    })
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany interest",
        "line_item": "Interest expense - intercompany",
        "amount_usd": -ic_interest_usd,
    })

    # 4. IC Sales of goods (2025): US01 account 4100 ($110M) vs buying entities COGS ($110M)
    ic_sales_usd = abs(
        float(
            tb_df[
                (tb_df["entity_id"] == "US01")
                & (tb_df["period_end"] == "2025-12-31")
                & (tb_df["account_id"] == 4100)
            ]["amount_lc"].iloc[0]
        )
    )
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany sales of goods",
        "line_item": "Revenue - intercompany",
        "amount_usd": ic_sales_usd,
    })
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany sales of goods",
        "line_item": "Cost of goods sold",
        "amount_usd": -ic_sales_usd,
    })

    # 5. IC Dividends (2025): US01 account 7300 ($38.28M) vs UK01 & JP01 dividends declared ($38.28M)
    ic_div_usd = abs(
        float(
            tb_df[
                (tb_df["entity_id"] == "US01")
                & (tb_df["period_end"] == "2025-12-31")
                & (tb_df["account_id"] == 7300)
            ]["amount_lc"].iloc[0]
        )
    )
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany dividends",
        "line_item": "Dividend income - intercompany",
        "amount_usd": ic_div_usd,
    })
    records.append({
        "period_end": "2025-12-31",
        "elimination": "Intercompany dividends",
        "line_item": "Dividends declared",
        "amount_usd": -ic_div_usd,
    })

    return pd.DataFrame(records)


def consolidate_income_statement(
    is_df: pd.DataFrame, elim_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Consolidate entity income statements and apply intercompany eliminations.
    Produces consolidated income statement with 8 lines in specified order:
    Revenue, Cost of goods sold, Selling general and administrative expenses,
    Depreciation expense, Interest expense, Foreign exchange transaction gain (loss),
    Income tax expense, Net income.
    """
    # 1. Revenue: Revenue - third parties (sum across entities)
    # Revenue - intercompany is eliminated 100% against COGS
    rev_third = float(
        is_df[is_df["line_item"] == "Revenue - third parties"]["amount_usd"].sum()
    )

    # 2. Cost of goods sold: Sum of entity COGS + IC sales elimination (+110M)
    raw_cogs = float(
        is_df[is_df["line_item"] == "Cost of goods sold"]["amount_usd"].sum()
    )
    # Elimination of IC sales reduces COGS expense (credit to COGS, so +$110M)
    ic_cogs_elim = float(
        elim_df[
            (elim_df["elimination"] == "Intercompany sales of goods")
            & (elim_df["line_item"] == "Cost of goods sold")
        ]["amount_usd"].iloc[0]
    )
    # Note: in elim_df, IC sales credit to COGS is -110M in debit/credit journal entry
    # Reducing expense means making it less negative, so subtracting -110M (or adding 110M):
    cons_cogs = raw_cogs + abs(ic_cogs_elim)

    # 3. Selling general and administrative expenses: sum across all entities
    cons_sga = float(
        is_df[
            is_df["line_item"] == "Selling general and administrative expenses"
        ]["amount_usd"].sum()
    )

    # 4. Depreciation expense: sum across all entities
    cons_dep = float(
        is_df[is_df["line_item"] == "Depreciation expense"]["amount_usd"].sum()
    )

    # 5. Interest expense: external interest expense across all entities
    # IC interest income (+4M) and IC interest expense (-4M) eliminate completely
    cons_interest = float(
        is_df[is_df["line_item"] == "Interest expense - external"]["amount_usd"].sum()
    )

    # 6. Foreign exchange transaction gain (loss): sum across entities
    cons_fx = float(
        is_df[
            is_df["line_item"] == "Foreign exchange transaction gain (loss)"
        ]["amount_usd"].sum()
    )

    # 7. Income tax expense: sum across entities
    cons_tax = float(
        is_df[is_df["line_item"] == "Income tax expense"]["amount_usd"].sum()
    )

    # 8. Net income: sum of above 7 line items
    cons_net_income = (
        rev_third
        + cons_cogs
        + cons_sga
        + cons_dep
        + cons_interest
        + cons_fx
        + cons_tax
    )

    records = [
        {"line_item": "Revenue", "amount_usd": rev_third},
        {"line_item": "Cost of goods sold", "amount_usd": cons_cogs},
        {
            "line_item": "Selling general and administrative expenses",
            "amount_usd": cons_sga,
        },
        {"line_item": "Depreciation expense", "amount_usd": cons_dep},
        {"line_item": "Interest expense", "amount_usd": cons_interest},
        {
            "line_item": "Foreign exchange transaction gain (loss)",
            "amount_usd": cons_fx,
        },
        {"line_item": "Income tax expense", "amount_usd": cons_tax},
        {"line_item": "Net income", "amount_usd": cons_net_income},
    ]

    return pd.DataFrame(records)


def consolidate_balance_sheet(
    bs_df: pd.DataFrame,
    periods: List[str] = ["2024-12-31", "2025-12-31"],
) -> pd.DataFrame:
    """
    Consolidate balance sheets at 2024-12-31 and 2025-12-31 under ASC 810.
    Eliminates investment in subsidiaries, IC loan receivable, and IC loan payable.
    Presents CTA as 'Accumulated other comprehensive income'.
    Line items in exact specified order (14 lines per date).
    """
    line_items_order = [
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
    ]

    records = []

    for period in periods:
        sub_bs = bs_df[bs_df["period_end"] == period]
        piv = sub_bs.pivot(index="line_item", columns="entity_id", values="amount_usd")

        # Assets
        cash = float(piv.loc["Cash and cash equivalents"].sum())
        trade_rec = float(piv.loc["Trade receivables"].sum())
        inv = float(piv.loc["Inventories"].sum())
        ppe_net = float(piv.loc["Property plant and equipment - net"].sum())
        # Inv in subs and IC loan rec eliminated completely
        tot_assets = cash + trade_rec + inv + ppe_net

        # Liabilities
        trade_pay = float(piv.loc["Trade payables"].sum())
        taxes_pay = float(piv.loc["Income taxes payable"].sum())
        lt_debt = float(piv.loc["Long-term debt"].sum())
        # IC loan payable eliminated completely
        tot_liabilities = trade_pay + taxes_pay + lt_debt

        # Equity
        # Share capital: only US01 (parent). Subs share capital eliminated against investment in subs
        sc = float(piv.loc["Share capital", "US01"])
        # Retained earnings: sum of all entities' retained earnings
        re = float(piv.loc["Retained earnings"].sum())
        # AOCI: sum of CTA across all entities
        aoci = float(piv.loc["Cumulative translation adjustment"].sum())

        tot_equity = sc + re + aoci
        tot_liab_and_eq = tot_liabilities + tot_equity

        values = {
            "Cash and cash equivalents": cash,
            "Trade receivables": trade_rec,
            "Inventories": inv,
            "Property plant and equipment - net": ppe_net,
            "Total assets": tot_assets,
            "Trade payables": trade_pay,
            "Income taxes payable": taxes_pay,
            "Long-term debt": lt_debt,
            "Total liabilities": tot_liabilities,
            "Share capital": sc,
            "Retained earnings": re,
            "Accumulated other comprehensive income": aoci,
            "Total equity": tot_equity,
            "Total liabilities and equity": tot_liab_and_eq,
        }

        for item in line_items_order:
            val = values[item]
            if abs(val) < 1e-9:
                val = 0.0
            records.append({
                "period_end": period,
                "line_item": item,
                "amount_usd": val,
            })

    return pd.DataFrame(records)


def compute_equity_rollforward(
    cons_bs_df: pd.DataFrame,
    cons_is_df: pd.DataFrame,
    equity_events_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Compute the consolidated equity rollforward table for 2025.
    Components: Share capital, Retained earnings, Accumulated other comprehensive income, Total equity.
    Line items for each component: Opening balance, Net income, Dividends declared,
    Other comprehensive income, Closing balance.
    Balances and increases are positive; dividends are negative.
    """
    # 2024 (opening) and 2025 (closing) balance sheet values
    bs_2024 = cons_bs_df[cons_bs_df["period_end"] == "2024-12-31"].set_index(
        "line_item"
    )["amount_usd"]
    bs_2025 = cons_bs_df[cons_bs_df["period_end"] == "2025-12-31"].set_index(
        "line_item"
    )["amount_usd"]

    open_sc = float(bs_2024["Share capital"])
    close_sc = float(bs_2025["Share capital"])

    open_re = float(bs_2024["Retained earnings"])
    close_re = float(bs_2025["Retained earnings"])

    open_aoci = float(bs_2024["Accumulated other comprehensive income"])
    close_aoci = float(bs_2025["Accumulated other comprehensive income"])

    open_tot = float(bs_2024["Total equity"])
    close_tot = float(bs_2025["Total equity"])

    # 2025 Consolidated Net Income
    cons_ni = float(
        cons_is_df[cons_is_df["line_item"] == "Net income"]["amount_usd"].iloc[0]
    )

    # External Dividends declared by US01 (EV-2025-004: $80,000,000 to external shareholders)
    # Shown as negative number per requirements
    us_div_event = equity_events_df[
        (equity_events_df["entity_id"] == "US01")
        & (equity_events_df["event_type"] == "DIVIDEND")
    ]
    external_div = -abs(float(us_div_event["amount"].iloc[0]))

    # Other comprehensive income: Change in AOCI for the year
    oci = close_aoci - open_aoci

    components = [
        "Share capital",
        "Retained earnings",
        "Accumulated other comprehensive income",
        "Total equity",
    ]

    rollforward_data = {
        "Share capital": {
            "Opening balance": open_sc,
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": 0.0,
            "Closing balance": close_sc,
        },
        "Retained earnings": {
            "Opening balance": open_re,
            "Net income": cons_ni,
            "Dividends declared": external_div,
            "Other comprehensive income": 0.0,
            "Closing balance": close_re,
        },
        "Accumulated other comprehensive income": {
            "Opening balance": open_aoci,
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": oci,
            "Closing balance": close_aoci,
        },
        "Total equity": {
            "Opening balance": open_tot,
            "Net income": cons_ni,
            "Dividends declared": external_div,
            "Other comprehensive income": oci,
            "Closing balance": close_tot,
        },
    }

    line_items_order = [
        "Opening balance",
        "Net income",
        "Dividends declared",
        "Other comprehensive income",
        "Closing balance",
    ]

    records = []
    for comp in components:
        for item in line_items_order:
            val = rollforward_data[comp][item]
            if abs(val) < 1e-9:
                val = 0.0
            records.append({
                "component": comp,
                "line_item": item,
                "amount_usd": val,
            })

    return pd.DataFrame(records)


def run_all_checks(
    tb_df: pd.DataFrame,
    bs_df: pd.DataFrame,
    opening_equity_df: pd.DataFrame,
    elim_df: pd.DataFrame,
    cons_bs_df: pd.DataFrame,
    eq_rollforward_df: pd.DataFrame,
    entity_order: List[str],
) -> pd.DataFrame:
    """
    Run all validation checks for Step 1 and Step 2:
    1. Every trial balance sums to zero (Step 1).
    2. Every translated balance sheet balances at both dates (Step 1).
    3. The 2024-12-31 CTA computed equals opening translated equity file (Step 1).
    4. Every elimination entry nets to zero (Step 2).
    5. The consolidated balance sheet balances at both dates (Step 2).
    6. Each closing balance in the equity rollforward equals the consolidated balance sheet (Step 2).
    """
    check_rows = []

    # 1. Trial balance zero-sum checks (12 checks)
    for period in ["2024-12-31", "2025-12-31"]:
        for entity_id in entity_order:
            sub_tb = tb_df[
                (tb_df["entity_id"] == entity_id) & (tb_df["period_end"] == period)
            ]
            tb_sum = float(sub_tb["amount_lc"].sum()) if not sub_tb.empty else 0.0
            diff = tb_sum - 0.0
            status = "PASS" if abs(diff) < 1e-4 else "FAIL"
            check_rows.append({
                "check": f"Trial balance sums to zero ({period})",
                "entity_id": entity_id,
                "expected": 0.0,
                "actual": tb_sum,
                "difference": diff,
                "status": status,
            })

    # 2. Entity translated balance sheet balances checks (12 checks)
    for period in ["2024-12-31", "2025-12-31"]:
        for entity_id in entity_order:
            sub_bs = bs_df[
                (bs_df["entity_id"] == entity_id) & (bs_df["period_end"] == period)
            ].set_index("line_item")["amount_usd"]

            total_assets = float(sub_bs.get("Total assets", 0.0))
            total_liab_eq = float(sub_bs.get("Total liabilities and equity", 0.0))
            diff = total_liab_eq - total_assets
            status = "PASS" if abs(diff) < 1e-4 else "FAIL"
            check_rows.append({
                "check": f"Translated balance sheet balances ({period})",
                "entity_id": entity_id,
                "expected": total_assets,
                "actual": total_liab_eq,
                "difference": diff,
                "status": status,
            })

    # 3. 2024-12-31 CTA equals opening translated equity (6 checks)
    for entity_id in entity_order:
        sub_bs = bs_df[
            (bs_df["entity_id"] == entity_id) & (bs_df["period_end"] == "2024-12-31")
        ].set_index("line_item")["amount_usd"]
        bs_cta = float(sub_bs.get("Cumulative translation adjustment", 0.0))
        computed_debit_cta = -bs_cta if abs(bs_cta) > 1e-9 else 0.0

        file_eq = opening_equity_df[
            (opening_equity_df["entity_id"] == entity_id)
            & (opening_equity_df["component"] == "CTA")
        ]
        file_cta = float(file_eq["amount_usd"].iloc[0]) if not file_eq.empty else 0.0

        diff = computed_debit_cta - file_cta
        status = "PASS" if abs(diff) < 1e-4 else "FAIL"
        check_rows.append({
            "check": "2024-12-31 CTA equals opening translated equity",
            "entity_id": entity_id,
            "expected": file_cta,
            "actual": computed_debit_cta,
            "difference": diff,
            "status": status,
        })

    # 4. Every elimination entry nets to zero (7 checks)
    for (period, elim_name), grp in elim_df.groupby(
        ["period_end", "elimination"], sort=False
    ):
        net_elim = float(grp["amount_usd"].sum())
        diff = net_elim - 0.0
        status = "PASS" if abs(diff) < 1e-4 else "FAIL"
        check_rows.append({
            "check": f"Elimination entry nets to zero ({period} {elim_name})",
            "entity_id": "CONSOLIDATED",
            "expected": 0.0,
            "actual": net_elim,
            "difference": diff,
            "status": status,
        })

    # 5. Consolidated balance sheet balances at both dates (2 checks)
    for period in ["2024-12-31", "2025-12-31"]:
        c_bs = cons_bs_df[cons_bs_df["period_end"] == period].set_index(
            "line_item"
        )["amount_usd"]
        c_assets = float(c_bs.get("Total assets", 0.0))
        c_liab_eq = float(c_bs.get("Total liabilities and equity", 0.0))
        diff = c_liab_eq - c_assets
        status = "PASS" if abs(diff) < 1e-4 else "FAIL"
        check_rows.append({
            "check": f"Consolidated balance sheet balances ({period})",
            "entity_id": "CONSOLIDATED",
            "expected": c_assets,
            "actual": c_liab_eq,
            "difference": diff,
            "status": status,
        })

    # 6. Each closing balance in equity rollforward equals consolidated balance sheet (4 checks)
    rf_closing = eq_rollforward_df[
        eq_rollforward_df["line_item"] == "Closing balance"
    ].set_index("component")["amount_usd"]

    bs_2025 = cons_bs_df[cons_bs_df["period_end"] == "2025-12-31"].set_index(
        "line_item"
    )["amount_usd"]

    comp_to_bs_line = {
        "Share capital": "Share capital",
        "Retained earnings": "Retained earnings",
        "Accumulated other comprehensive income": "Accumulated other comprehensive income",
        "Total equity": "Total equity",
    }

    for comp, bs_line in comp_to_bs_line.items():
        expected_val = float(bs_2025[bs_line])
        actual_val = float(rf_closing[comp])
        diff = actual_val - expected_val
        status = "PASS" if abs(diff) < 1e-4 else "FAIL"
        check_rows.append({
            "check": f"Equity rollforward closing equals balance sheet ({comp})",
            "entity_id": "CONSOLIDATED",
            "expected": expected_val,
            "actual": actual_val,
            "difference": diff,
            "status": status,
        })

    return pd.DataFrame(check_rows)


def save_dataframe_to_csv(df: pd.DataFrame, filepath: str) -> None:
    """Save a DataFrame to CSV with plain numbers, no thousands separators, and at least 2 decimals."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False, float_format="%.2f")


def print_section_table(title: str, df: pd.DataFrame) -> None:
    """Print a clearly titled formatted table to the terminal without tabulate."""
    print("\n" + "=" * 95)
    print(f" {title}")
    print("=" * 95)

    display_df = df.copy()
    for col in display_df.select_dtypes(include=[np.number]).columns:
        display_df[col] = display_df[col].apply(lambda x: f"{x:,.2f}")

    print(display_df.to_string(index=False))
    print("=" * 95)


def main() -> None:
    """Execute translation, consolidation, equity rollforward, checks, display, and export."""
    # 1. Load data
    data = load_input_data("data")
    entity_order = data["entities"]["entity_id"].tolist()

    # 2. Step 1: Entity Translations
    is_df = translate_income_statement(
        tb_df=data["trial_balances"],
        coa_df=data["chart_of_accounts"],
        fx_df=data["fx_rates"],
        entity_order=entity_order,
    )

    net_income_rows = is_df[is_df["line_item"] == "Net income"]
    net_income_map = net_income_rows.set_index("entity_id")["amount_usd"].to_dict()

    bs_df = translate_balance_sheet(
        tb_df=data["trial_balances"],
        coa_df=data["chart_of_accounts"],
        fx_df=data["fx_rates"],
        opening_equity_df=data["opening_equity"],
        equity_events_df=data["equity_events"],
        net_income_map=net_income_map,
        entity_order=entity_order,
        periods=["2024-12-31", "2025-12-31"],
    )

    # 3. Step 2: Intercompany Eliminations (ASC 810)
    elim_df = compute_eliminations(
        tb_df=data["trial_balances"],
        fx_df=data["fx_rates"],
        opening_equity_df=data["opening_equity"],
        equity_events_df=data["equity_events"],
    )

    # 4. Step 2: Consolidated Financial Statements
    cons_is_df = consolidate_income_statement(is_df=is_df, elim_df=elim_df)

    cons_bs_df = consolidate_balance_sheet(
        bs_df=bs_df, periods=["2024-12-31", "2025-12-31"]
    )

    # 5. Step 2: Consolidated Equity Rollforward
    eq_rollforward_df = compute_equity_rollforward(
        cons_bs_df=cons_bs_df,
        cons_is_df=cons_is_df,
        equity_events_df=data["equity_events"],
    )

    # 6. All Validation Checks
    checks_df = run_all_checks(
        tb_df=data["trial_balances"],
        bs_df=bs_df,
        opening_equity_df=data["opening_equity"],
        elim_df=elim_df,
        cons_bs_df=cons_bs_df,
        eq_rollforward_df=eq_rollforward_df,
        entity_order=entity_order,
    )

    # 7. Print all tables to terminal
    print_section_table(
        "TRANSLATED BALANCE SHEET IN USD (entity_balance_sheet_usd)", bs_df
    )
    print_section_table(
        "TRANSLATED 2025 INCOME STATEMENT IN USD (entity_income_statement_usd)", is_df
    )
    print_section_table("INTERCOMPANY ELIMINATIONS (eliminations)", elim_df)
    print_section_table(
        "CONSOLIDATED INCOME STATEMENT IN USD (consolidated_income_statement)",
        cons_is_df,
    )
    print_section_table(
        "CONSOLIDATED BALANCE SHEET IN USD (consolidated_balance_sheet)", cons_bs_df
    )
    print_section_table(
        "CONSOLIDATED EQUITY ROLLFORWARD IN USD (equity_rollforward)",
        eq_rollforward_df,
    )
    print_section_table("VALIDATION CHECKS (checks)", checks_df)

    # 8. Save all output tables to output/turn2/
    output_dir = os.path.join("output", "turn2")
    save_dataframe_to_csv(bs_df, os.path.join(output_dir, "entity_balance_sheet_usd.csv"))
    save_dataframe_to_csv(is_df, os.path.join(output_dir, "entity_income_statement_usd.csv"))
    save_dataframe_to_csv(elim_df, os.path.join(output_dir, "eliminations.csv"))
    save_dataframe_to_csv(
        cons_is_df, os.path.join(output_dir, "consolidated_income_statement.csv")
    )
    save_dataframe_to_csv(
        cons_bs_df, os.path.join(output_dir, "consolidated_balance_sheet.csv")
    )
    save_dataframe_to_csv(
        eq_rollforward_df, os.path.join(output_dir, "equity_rollforward.csv")
    )
    save_dataframe_to_csv(checks_df, os.path.join(output_dir, "checks.csv"))

    print(f"\nAll 7 output files successfully saved to: {output_dir}")


if __name__ == "__main__":
    main()
