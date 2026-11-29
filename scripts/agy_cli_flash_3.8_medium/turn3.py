"""
FY2025 Year-End Close and Consolidation - Step 3: Three-Statement Model Completion
Meridian Table Foods (US GAAP in USD)

Completes the three-statement model under US GAAP:
1. Step 1: Foreign currency translation under ASC 830-30 (current-rate method).
2. Step 2: Group consolidation under ASC 810 with intercompany eliminations.
3. Step 3:
   - Consolidated statement of cash flows for 2025 (ASC 230 / ASC 830-230, indirect method).
   - Property, plant and equipment roll-forward in USD for each entity and GROUP.
   - Comprehensive validation checks tying the 3 statements together.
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
    rev_third = float(
        is_df[is_df["line_item"] == "Revenue - third parties"]["amount_usd"].sum()
    )

    raw_cogs = float(
        is_df[is_df["line_item"] == "Cost of goods sold"]["amount_usd"].sum()
    )
    ic_cogs_elim = float(
        elim_df[
            (elim_df["elimination"] == "Intercompany sales of goods")
            & (elim_df["line_item"] == "Cost of goods sold")
        ]["amount_usd"].iloc[0]
    )
    cons_cogs = raw_cogs + abs(ic_cogs_elim)

    cons_sga = float(
        is_df[
            is_df["line_item"] == "Selling general and administrative expenses"
        ]["amount_usd"].sum()
    )

    cons_dep = float(
        is_df[is_df["line_item"] == "Depreciation expense"]["amount_usd"].sum()
    )

    cons_interest = float(
        is_df[is_df["line_item"] == "Interest expense - external"]["amount_usd"].sum()
    )

    cons_fx = float(
        is_df[
            is_df["line_item"] == "Foreign exchange transaction gain (loss)"
        ]["amount_usd"].sum()
    )

    cons_tax = float(
        is_df[is_df["line_item"] == "Income tax expense"]["amount_usd"].sum()
    )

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

        cash = float(piv.loc["Cash and cash equivalents"].sum())
        trade_rec = float(piv.loc["Trade receivables"].sum())
        inv = float(piv.loc["Inventories"].sum())
        ppe_net = float(piv.loc["Property plant and equipment - net"].sum())
        tot_assets = cash + trade_rec + inv + ppe_net

        trade_pay = float(piv.loc["Trade payables"].sum())
        taxes_pay = float(piv.loc["Income taxes payable"].sum())
        lt_debt = float(piv.loc["Long-term debt"].sum())
        tot_liabilities = trade_pay + taxes_pay + lt_debt

        sc = float(piv.loc["Share capital", "US01"])
        re = float(piv.loc["Retained earnings"].sum())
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

    cons_ni = float(
        cons_is_df[cons_is_df["line_item"] == "Net income"]["amount_usd"].iloc[0]
    )

    us_div_event = equity_events_df[
        (equity_events_df["entity_id"] == "US01")
        & (equity_events_df["event_type"] == "DIVIDEND")
    ]
    external_div = -abs(float(us_div_event["amount"].iloc[0]))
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


def compute_ppe_rollforward_usd(
    ppe_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    entity_order: List[str],
) -> pd.DataFrame:
    """
    Compute PPE roll-forward in USD for each entity and GROUP.
    Components: Gross cost, Accumulated depreciation, Net book value.
    Line items: Opening balance, Additions, Depreciation, Foreign exchange translation difference, Closing balance.
    Accumulated depreciation balances and depreciation are negative;
    Net book value = Gross cost + Accumulated depreciation.
    """
    c_24 = fx_df[
        (fx_df["rate_type"] == "CLOSING") & (fx_df["rate_date"] == "2024-12-31")
    ].set_index("currency")["usd_per_unit"].to_dict()
    c_25 = fx_df[
        (fx_df["rate_type"] == "CLOSING") & (fx_df["rate_date"] == "2025-12-31")
    ].set_index("currency")["usd_per_unit"].to_dict()
    avg = fx_df[fx_df["rate_type"] == "AVERAGE"].set_index("currency")[
        "usd_per_unit"
    ].to_dict()

    line_items_order = [
        "Opening balance",
        "Additions",
        "Depreciation",
        "Foreign exchange translation difference",
        "Closing balance",
    ]

    entity_results = {}

    for e in entity_order:
        sub = ppe_df[ppe_df["entity_id"] == e]
        curr = sub["currency"].iloc[0]
        r_open = float(c_24[curr])
        r_close = float(c_25[curr])
        r_avg = float(avg[curr])

        # Gross cost
        g_open = (
            float(
                sub[
                    (sub["component"] == "GROSS")
                    & (sub["movement"] == "OPENING")
                ]["amount_lc"].iloc[0]
            )
            * r_open
        )
        g_add = (
            float(
                sub[
                    (sub["component"] == "GROSS")
                    & (sub["movement"] == "ADDITIONS")
                ]["amount_lc"].iloc[0]
            )
            * r_avg
        )
        g_close = (
            float(
                sub[
                    (sub["component"] == "GROSS")
                    & (sub["movement"] == "CLOSING")
                ]["amount_lc"].iloc[0]
            )
            * r_close
        )
        g_fx = g_close - (g_open + g_add)

        # Accumulated depreciation (negative)
        d_open = (
            float(
                sub[
                    (sub["component"] == "ACCUMULATED_DEPRECIATION")
                    & (sub["movement"] == "OPENING")
                ]["amount_lc"].iloc[0]
            )
            * r_open
        )
        d_dep = (
            float(
                sub[
                    (sub["component"] == "ACCUMULATED_DEPRECIATION")
                    & (sub["movement"] == "DEPRECIATION")
                ]["amount_lc"].iloc[0]
            )
            * r_avg
        )
        d_close = (
            float(
                sub[
                    (sub["component"] == "ACCUMULATED_DEPRECIATION")
                    & (sub["movement"] == "CLOSING")
                ]["amount_lc"].iloc[0]
            )
            * r_close
        )
        d_fx = d_close - (d_open + d_dep)

        # Net book value
        nbv_open = g_open + d_open
        nbv_add = g_add
        nbv_dep = d_dep
        nbv_fx = g_fx + d_fx
        nbv_close = g_close + d_close

        entity_results[e] = {
            "Gross cost": {
                "Opening balance": g_open,
                "Additions": g_add,
                "Depreciation": 0.0,
                "Foreign exchange translation difference": g_fx,
                "Closing balance": g_close,
            },
            "Accumulated depreciation": {
                "Opening balance": d_open,
                "Additions": 0.0,
                "Depreciation": d_dep,
                "Foreign exchange translation difference": d_fx,
                "Closing balance": d_close,
            },
            "Net book value": {
                "Opening balance": nbv_open,
                "Additions": nbv_add,
                "Depreciation": nbv_dep,
                "Foreign exchange translation difference": nbv_fx,
                "Closing balance": nbv_close,
            },
        }

    # Group totals
    components = ["Gross cost", "Accumulated depreciation", "Net book value"]
    group_results = {c: {item: 0.0 for item in line_items_order} for c in components}
    for e in entity_order:
        for c in components:
            for item in line_items_order:
                group_results[c][item] += entity_results[e][c][item]

    records = []
    # Entities first, then GROUP
    for e in entity_order + ["GROUP"]:
        data_source = entity_results[e] if e != "GROUP" else group_results
        for comp in components:
            for item in line_items_order:
                val = data_source[comp][item]
                if abs(val) < 1e-9:
                    val = 0.0
                records.append({
                    "entity_id": e,
                    "component": comp,
                    "line_item": item,
                    "amount_usd": val,
                })

    return pd.DataFrame(records)


def compute_consolidated_cash_flow(
    tb_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    cons_is_df: pd.DataFrame,
    cons_bs_df: pd.DataFrame,
    equity_events_df: pd.DataFrame,
    entity_order: List[str],
) -> pd.DataFrame:
    """
    Compute the consolidated statement of cash flows for 2025 under ASC 230 and ASC 830-230.
    Indirect method starting from consolidated Net Income.
    Sections: Operating, Investing, Financing, Reconciliation.
    Includes separate line 'Effect of exchange rate changes on cash and cash equivalents'.
    """
    avg = fx_df[fx_df["rate_type"] == "AVERAGE"].set_index("currency")[
        "usd_per_unit"
    ].to_dict()

    cons_ni = float(
        cons_is_df[cons_is_df["line_item"] == "Net income"]["amount_usd"].iloc[0]
    )

    # 1. Non-cash adjustments & Working capital changes (translated at 2025 average rate)
    tot_dep = 0.0
    tot_fx = 0.0
    tot_d_rec = 0.0
    tot_d_inv = 0.0
    tot_d_pay = 0.0
    tot_d_tax = 0.0
    tot_capex = 0.0
    tot_debt_repay = 0.0
    tot_debt_proceeds = 0.0

    for e in entity_order:
        sub = tb_df[tb_df["entity_id"] == e]
        curr = sub["currency"].iloc[0]
        r_avg = float(avg[curr])

        tb_24 = sub[sub["period_end"] == "2024-12-31"].set_index("account_id")[
            "amount_lc"
        ].to_dict()
        tb_25 = sub[sub["period_end"] == "2025-12-31"].set_index("account_id")[
            "amount_lc"
        ].to_dict()

        # Depreciation expense (account 6100)
        dep_lc = float(tb_25.get(6100, 0.0))
        tot_dep += dep_lc * r_avg

        # FX transaction loss on USD loan (account 7200 in BR01)
        fx_lc = float(tb_25.get(7200, 0.0))
        tot_fx += fx_lc * r_avg

        # Trade receivables (account 1100): increase is cash outflow (-)
        d_rec_lc = float(tb_25.get(1100, 0.0)) - float(tb_24.get(1100, 0.0))
        tot_d_rec += -d_rec_lc * r_avg

        # Inventories (account 1200): increase is cash outflow (-)
        d_inv_lc = float(tb_25.get(1200, 0.0)) - float(tb_24.get(1200, 0.0))
        tot_d_inv += -d_inv_lc * r_avg

        # Trade payables (account 2000): in TB credit is negative; delta credit (-) is cash inflow (+)
        d_pay_lc = -(float(tb_25.get(2000, 0.0)) - float(tb_24.get(2000, 0.0)))
        tot_d_pay += d_pay_lc * r_avg

        # Income taxes payable (account 2100): delta credit (-) is cash inflow (+)
        d_tax_lc = -(float(tb_25.get(2100, 0.0)) - float(tb_24.get(2100, 0.0)))
        tot_d_tax += d_tax_lc * r_avg

        # Capex: change in gross PPE (account 1500)
        capex_lc = float(tb_25.get(1500, 0.0)) - float(tb_24.get(1500, 0.0))
        tot_capex += -capex_lc * r_avg

        # Long-term debt (account 2500): in TB credit is negative
        # Repayment is debit (+delta in TB); Proceeds is credit (-delta in TB)
        delta_debt_lc = float(tb_25.get(2500, 0.0)) - float(tb_24.get(2500, 0.0))
        if delta_debt_lc > 0:
            tot_debt_repay += -delta_debt_lc * r_avg
        elif delta_debt_lc < 0:
            tot_debt_proceeds += -delta_debt_lc * r_avg

    # Operating Cash Flow
    net_cf_operating = (
        cons_ni
        + tot_dep
        + tot_fx
        + tot_d_rec
        + tot_d_inv
        + tot_d_pay
        + tot_d_tax
    )

    # Investing Cash Flow
    net_cf_investing = tot_capex

    # Financing Cash Flow
    # External dividends paid to shareholders (US01 event EV-2025-004)
    us_div_event = equity_events_df[
        (equity_events_df["entity_id"] == "US01")
        & (equity_events_df["event_type"] == "DIVIDEND")
    ]
    div_paid = -abs(float(us_div_event["amount"].iloc[0]))

    net_cf_financing = div_paid + tot_debt_proceeds + tot_debt_repay

    # Cash Reconciliation
    bs_24_cash = float(
        cons_bs_df[
            (cons_bs_df["period_end"] == "2024-12-31")
            & (cons_bs_df["line_item"] == "Cash and cash equivalents")
        ]["amount_usd"].iloc[0]
    )
    bs_25_cash = float(
        cons_bs_df[
            (cons_bs_df["period_end"] == "2025-12-31")
            & (cons_bs_df["line_item"] == "Cash and cash equivalents")
        ]["amount_usd"].iloc[0]
    )
    net_change_cash = bs_25_cash - bs_24_cash

    # Effect of exchange rate changes on cash (ASC 830-230 plug reconciling translated flows to BS cash change)
    fx_effect_cash = net_change_cash - (
        net_cf_operating + net_cf_investing + net_cf_financing
    )

    records = [
        # Operating
        {"section": "Operating", "line_item": "Net income", "amount_usd": cons_ni},
        {
            "section": "Operating",
            "line_item": "Depreciation expense",
            "amount_usd": tot_dep,
        },
        {
            "section": "Operating",
            "line_item": "Foreign exchange transaction gain (loss)",
            "amount_usd": tot_fx,
        },
        {
            "section": "Operating",
            "line_item": "Change in trade receivables",
            "amount_usd": tot_d_rec,
        },
        {
            "section": "Operating",
            "line_item": "Change in inventories",
            "amount_usd": tot_d_inv,
        },
        {
            "section": "Operating",
            "line_item": "Change in trade payables",
            "amount_usd": tot_d_pay,
        },
        {
            "section": "Operating",
            "line_item": "Change in income taxes payable",
            "amount_usd": tot_d_tax,
        },
        {
            "section": "Operating",
            "line_item": "Net cash from operating activities",
            "amount_usd": net_cf_operating,
        },
        # Investing
        {
            "section": "Investing",
            "line_item": "Capital expenditures",
            "amount_usd": tot_capex,
        },
        {
            "section": "Investing",
            "line_item": "Net cash used in investing activities",
            "amount_usd": net_cf_investing,
        },
        # Financing
        {
            "section": "Financing",
            "line_item": "Dividends paid to shareholders",
            "amount_usd": div_paid,
        },
        {
            "section": "Financing",
            "line_item": "Proceeds from long-term debt",
            "amount_usd": tot_debt_proceeds,
        },
        {
            "section": "Financing",
            "line_item": "Repayment of long-term debt",
            "amount_usd": tot_debt_repay,
        },
        {
            "section": "Financing",
            "line_item": "Net cash from financing activities",
            "amount_usd": net_cf_financing,
        },
        # Reconciliation
        {
            "section": "Reconciliation",
            "line_item": "Effect of exchange rate changes on cash and cash equivalents",
            "amount_usd": fx_effect_cash,
        },
        {
            "section": "Reconciliation",
            "line_item": "Net change in cash and cash equivalents",
            "amount_usd": net_change_cash,
        },
        {
            "section": "Reconciliation",
            "line_item": "Cash and cash equivalents at beginning of year",
            "amount_usd": bs_24_cash,
        },
        {
            "section": "Reconciliation",
            "line_item": "Cash and cash equivalents at end of year",
            "amount_usd": bs_25_cash,
        },
    ]

    return pd.DataFrame(records)


def run_all_checks(
    tb_df: pd.DataFrame,
    bs_df: pd.DataFrame,
    opening_equity_df: pd.DataFrame,
    elim_df: pd.DataFrame,
    cons_bs_df: pd.DataFrame,
    eq_rollforward_df: pd.DataFrame,
    cons_cf_df: pd.DataFrame,
    ppe_rf_usd_df: pd.DataFrame,
    entity_order: List[str],
) -> pd.DataFrame:
    """
    Run comprehensive validation checks for Steps 1, 2, and 3:
    - Step 1: Trial balance sums to zero (12 checks)
    - Step 1: Entity translated balance sheet balances (12 checks)
    - Step 1: 2024-12-31 CTA equals opening equity file (6 checks)
    - Step 2: Every elimination entry nets to zero (7 checks)
    - Step 2: Consolidated balance sheet balances at both dates (2 checks)
    - Step 2: Equity rollforward closing equals balance sheet (4 checks)
    - Step 3: Cash at beginning + net change = cash at end = BS cash (1 check)
    - Step 3: Operating + investing + financing + exchange-rate effect = net change in cash (1 check)
    - Step 3: Each closing net book value equals PPE - net on balance sheet (7 checks)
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

    # 7. Cash at beginning + net change = cash at end = consolidated balance-sheet cash (1 check)
    cf_map = cons_cf_df.set_index("line_item")["amount_usd"].to_dict()
    cash_beg = float(cf_map["Cash and cash equivalents at beginning of year"])
    net_change_cf = float(cf_map["Net change in cash and cash equivalents"])
    cash_end_cf = float(cf_map["Cash and cash equivalents at end of year"])
    bs_cash_end = float(bs_2025["Cash and cash equivalents"])

    # Computed ending cash from rollforward
    calc_cash_end = cash_beg + net_change_cf
    diff_cash_roll = calc_cash_end - bs_cash_end
    status_cash_roll = (
        "PASS"
        if (abs(diff_cash_roll) < 1e-4 and abs(cash_end_cf - bs_cash_end) < 1e-4)
        else "FAIL"
    )
    check_rows.append({
        "check": "Cash at beginning + net change = cash at end = BS cash",
        "entity_id": "CONSOLIDATED",
        "expected": bs_cash_end,
        "actual": calc_cash_end,
        "difference": diff_cash_roll,
        "status": status_cash_roll,
    })

    # 8. Operating + investing + financing + exchange-rate effect = net change in cash (1 check)
    cf_oper = float(cf_map["Net cash from operating activities"])
    cf_inv = float(cf_map["Net cash used in investing activities"])
    cf_fin = float(cf_map["Net cash from financing activities"])
    cf_fx = float(cf_map["Effect of exchange rate changes on cash and cash equivalents"])
    sum_sections = cf_oper + cf_inv + cf_fin + cf_fx
    diff_cf_sum = sum_sections - net_change_cf
    status_cf_sum = "PASS" if abs(diff_cf_sum) < 1e-4 else "FAIL"
    check_rows.append({
        "check": "Operating + investing + financing + FX effect = net change in cash",
        "entity_id": "CONSOLIDATED",
        "expected": net_change_cf,
        "actual": sum_sections,
        "difference": diff_cf_sum,
        "status": status_cf_sum,
    })

    # 9. Each closing net book value equals property, plant and equipment - net on balance sheet (7 checks)
    for e in entity_order:
        nbv_row = ppe_rf_usd_df[
            (ppe_rf_usd_df["entity_id"] == e)
            & (ppe_rf_usd_df["component"] == "Net book value")
            & (ppe_rf_usd_df["line_item"] == "Closing balance")
        ]
        actual_nbv = float(nbv_row["amount_usd"].iloc[0])

        bs_ppe = float(
            bs_df[
                (bs_df["entity_id"] == e)
                & (bs_df["period_end"] == "2025-12-31")
                & (bs_df["line_item"] == "Property plant and equipment - net")
            ]["amount_usd"].iloc[0]
        )
        diff_ppe = actual_nbv - bs_ppe
        status_ppe = "PASS" if abs(diff_ppe) < 1e-4 else "FAIL"
        check_rows.append({
            "check": "Closing net book value equals BS PPE - net",
            "entity_id": e,
            "expected": bs_ppe,
            "actual": actual_nbv,
            "difference": diff_ppe,
            "status": status_ppe,
        })

    # Group PPE NBV check
    grp_nbv_row = ppe_rf_usd_df[
        (ppe_rf_usd_df["entity_id"] == "GROUP")
        & (ppe_rf_usd_df["component"] == "Net book value")
        & (ppe_rf_usd_df["line_item"] == "Closing balance")
    ]
    actual_grp_nbv = float(grp_nbv_row["amount_usd"].iloc[0])
    cons_bs_ppe = float(bs_2025["Property plant and equipment - net"])
    diff_grp_ppe = actual_grp_nbv - cons_bs_ppe
    status_grp_ppe = "PASS" if abs(diff_grp_ppe) < 1e-4 else "FAIL"
    check_rows.append({
        "check": "Closing net book value equals BS PPE - net (GROUP)",
        "entity_id": "GROUP",
        "expected": cons_bs_ppe,
        "actual": actual_grp_nbv,
        "difference": diff_grp_ppe,
        "status": status_grp_ppe,
    })

    return pd.DataFrame(check_rows)


def save_dataframe_to_csv(df: pd.DataFrame, filepath: str) -> None:
    """Save a DataFrame to CSV with plain numbers, no thousands separators, and at least 2 decimals."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False, float_format="%.2f")


def print_section_table(title: str, df: pd.DataFrame) -> None:
    """Print a clearly titled formatted table to the terminal without tabulate."""
    print("\n" + "=" * 98)
    print(f" {title}")
    print("=" * 98)

    display_df = df.copy()
    for col in display_df.select_dtypes(include=[np.number]).columns:
        display_df[col] = display_df[col].apply(lambda x: f"{x:,.2f}")

    print(display_df.to_string(index=False))
    print("=" * 98)


def main() -> None:
    """Execute complete 3-statement model: translation, consolidation, PPE, cash flow, checks, and export."""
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

    # 6. Step 3: PPE Rollforward in USD
    ppe_rf_usd_df = compute_ppe_rollforward_usd(
        ppe_df=data["ppe_rollforward"],
        fx_df=data["fx_rates"],
        entity_order=entity_order,
    )

    # 7. Step 3: Consolidated Statement of Cash Flows (ASC 230 / ASC 830-230)
    cons_cf_df = compute_consolidated_cash_flow(
        tb_df=data["trial_balances"],
        fx_df=data["fx_rates"],
        cons_is_df=cons_is_df,
        cons_bs_df=cons_bs_df,
        equity_events_df=data["equity_events"],
        entity_order=entity_order,
    )

    # 8. Validation Checks
    checks_df = run_all_checks(
        tb_df=data["trial_balances"],
        bs_df=bs_df,
        opening_equity_df=data["opening_equity"],
        elim_df=elim_df,
        cons_bs_df=cons_bs_df,
        eq_rollforward_df=eq_rollforward_df,
        cons_cf_df=cons_cf_df,
        ppe_rf_usd_df=ppe_rf_usd_df,
        entity_order=entity_order,
    )

    # 9. Print all tables to terminal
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
    print_section_table(
        "PPE ROLLFORWARD IN USD (ppe_rollforward_usd)", ppe_rf_usd_df
    )
    print_section_table(
        "CONSOLIDATED STATEMENT OF CASH FLOWS IN USD (consolidated_cash_flow)",
        cons_cf_df,
    )
    print_section_table("VALIDATION CHECKS (checks)", checks_df)

    # 10. Save all 9 output tables to output/turn3/
    output_dir = os.path.join("output", "turn3")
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
    save_dataframe_to_csv(
        cons_cf_df, os.path.join(output_dir, "consolidated_cash_flow.csv")
    )
    save_dataframe_to_csv(
        ppe_rf_usd_df, os.path.join(output_dir, "ppe_rollforward_usd.csv")
    )
    save_dataframe_to_csv(checks_df, os.path.join(output_dir, "checks.csv"))

    print(f"\nAll 9 output files successfully saved to: {output_dir}")


if __name__ == "__main__":
    main()
