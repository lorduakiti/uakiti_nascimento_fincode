#!/usr/bin/env python3
"""
turn1.py

Step 1 of Meridian Table Foods consolidation program:
Translate each entity into USD (ASC 830-30, current-rate method).

Inputs: CSVs in data/
Outputs: CSVs in output/turn1/ and printed tables.

Requirements:
- Python 3.13+
- pandas, numpy
- No external inputs other than provided CSVs
- Functional style: small functions, no classes, no global mutable state
"""

import os
import sys
from typing import Dict, Tuple, List
import pandas as pd
import numpy as np


def load_csvs(data_dir: str) -> Dict[str, pd.DataFrame]:
    """Load all required CSV files from data_dir into DataFrames."""
    files = {
        "entities": "data_entities.csv",
        "chart": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "ic_balances": "data_intercompany_balances.csv",
        "ic_transactions": "data_intercompany_transactions.csv",
        "ppe_rollforward": "data_ppe_rollforward_lc.csv",
    }
    dfs = {}
    for key, fname in files.items():
        path = os.path.join(data_dir, fname)
        df = pd.read_csv(path)
        dfs[key] = df
    return dfs


def get_entity_currency_map(entities: pd.DataFrame) -> Dict[str, str]:
    """Return dict mapping entity_id -> functional_currency."""
    return dict(zip(entities["entity_id"], entities["functional_currency"]))


def build_rate_index(fx_rates: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Build simple indexes for CLOSING, AVERAGE, and SPOT rates.
    Returns:
      closing_df: index by (currency, rate_date)
      average_df: index by currency (single row per currency for 2025)
      spot_df: index by (currency, rate_date)
    """
    closing_df = fx_rates[fx_rates["rate_type"] == "CLOSING"].copy()
    closing_df["rate_date"] = pd.to_datetime(closing_df["rate_date"]).dt.date
    closing_df.set_index(["currency", "rate_date"], inplace=True)

    average_df = fx_rates[fx_rates["rate_type"] == "AVERAGE"].copy()
    # Expect one average per currency for 2025
    # We'll take the last if multiples exist
    average_df = average_df.sort_values(["currency", "rate_date", "period_start"]).drop_duplicates(subset=["currency"], keep="last")
    average_df.set_index("currency", inplace=True)

    spot_df = fx_rates[fx_rates["rate_type"] == "SPOT"].copy()
    spot_df["rate_date"] = pd.to_datetime(spot_df["rate_date"]).dt.date
    spot_df.set_index(["currency", "rate_date"], inplace=True)

    return closing_df, average_df, spot_df


def get_closing_rate(closing_df: pd.DataFrame, currency: str, date_str: str) -> float:
    """Get USD per unit closing rate for a currency at a given date (YYYY-MM-DD)."""
    rate_date = pd.to_datetime(date_str).date()
    try:
        return float(closing_df.loc[(currency, rate_date), "usd_per_unit"])
    except KeyError:
        raise ValueError(f"Missing CLOSING rate for {currency} on {date_str}")


def get_average_rate(average_df: pd.DataFrame, currency: str) -> float:
    """Get USD per unit average rate for 2025 for a currency."""
    try:
        return float(average_df.loc[currency, "usd_per_unit"])
    except KeyError:
        raise ValueError(f"Missing AVERAGE rate for currency {currency}")


def get_spot_rate(spot_df: pd.DataFrame, currency: str, date_str: str) -> float:
    """Get USD per unit SPOT rate for currency on given date (YYYY-MM-DD)."""
    rate_date = pd.to_datetime(date_str).date()
    try:
        return float(spot_df.loc[(currency, rate_date), "usd_per_unit"])
    except KeyError:
        raise ValueError(f"Missing SPOT rate for {currency} on {date_str}")


def summarize_tb_by_entity_date_account(tb: pd.DataFrame) -> pd.DataFrame:
    """Summarize trial balances by entity, period_end, account_id with total amount_lc."""
    grp = tb.groupby(["entity_id", "period_end", "account_id", "currency"], as_index=False)["amount_lc"].sum()
    return grp


def get_is_accounts(chart: pd.DataFrame) -> pd.DataFrame:
    """Return chart rows that are income-statement accounts, ordered by account_id."""
    is_rows = chart[chart["statement"] == "IS"].copy()
    return is_rows.sort_values("account_id")


def translate_income_statement_2025(tb: pd.DataFrame,
                                    chart: pd.DataFrame,
                                    entities_cur: Dict[str, str],
                                    average_df: pd.DataFrame) -> pd.DataFrame:
    """
    Translate 2025 income-statement accounts at average rates.
    Revenues and gains positive; expenses and losses negative.
    Returns DataFrame columns: entity_id, line_item, amount_usd (including Net income row).
    """
    tb_2025 = tb[(tb["period_end"] == "2025-12-31") & (tb["tb_stage"] == "PRE_CLOSING")].copy()
    is_accounts = get_is_accounts(chart)
    # sum amounts per entity/account
    tb_is = tb_2025.merge(is_accounts[["account_id", "account_name"]], on="account_id", how="inner")
    tb_is_sum = tb_is.groupby(["entity_id", "account_id", "account_name"], as_index=False)["amount_lc"].sum()

    rows = []
    entities = sorted(tb["entity_id"].unique())
    for ent in entities:
        cur = entities_cur[ent]
        avg_rate = get_average_rate(average_df, cur)
        # Create dict of amounts_lc by account_id for this entity
        ent_df = tb_is_sum[tb_is_sum["entity_id"] == ent]
        ent_map = dict(zip(ent_df["account_id"], ent_df["amount_lc"]))
        # Output in chart order for IS accounts
        total = 0.0
        for _, acc in is_accounts.iterrows():
            acc_id = int(acc["account_id"])
            name = acc["account_name"]
            amt_lc = float(ent_map.get(acc_id, 0.0))
            # Flip sign so revenue/gains positive, expenses/losses negative
            amt_usd = -amt_lc * avg_rate
            rows.append({"entity_id": ent, "line_item": name, "amount_usd": amt_usd})
            total += amt_usd
        # Net income
        rows.append({"entity_id": ent, "line_item": "Net income", "amount_usd": total})

    df = pd.DataFrame(rows)
    return df


def compute_dividends_usd(equity_events: pd.DataFrame,
                          spot_df: pd.DataFrame) -> Dict[str, float]:
    """Compute 2025 dividends per entity in USD using SPOT rate on event date."""
    df = equity_events[equity_events["event_type"] == "DIVIDEND"].copy()
    if df.empty:
        return {}
    df["event_date"] = pd.to_datetime(df["event_date"]).dt.date
    usd_list = []
    for _, row in df.iterrows():
        cur = row["currency"]
        amt = float(row["amount"])
        date_str = row["event_date"].isoformat()
        rate = get_spot_rate(spot_df, cur, date_str)
        usd_list.append((row["entity_id"], amt * rate))
    # Sum by entity
    dividends = {}
    for ent, amt in usd_list:
        dividends[ent] = dividends.get(ent, 0.0) + amt
    return dividends


def compute_capital_contributions_usd(equity_events: pd.DataFrame,
                                      spot_df: pd.DataFrame) -> Dict[str, float]:
    """Compute 2025 capital contributions per entity in USD using SPOT rate on event date."""
    df = equity_events[equity_events["event_type"] == "CAPITAL_CONTRIBUTION"].copy()
    if df.empty:
        return {}
    df["event_date"] = pd.to_datetime(df["event_date"]).dt.date
    usd_list = []
    for _, row in df.iterrows():
        cur = row["currency"]
        amt = float(row["amount"])
        date_str = row["event_date"].isoformat()
        rate = get_spot_rate(spot_df, cur, date_str)
        usd_list.append((row["entity_id"], amt * rate))
    # Sum by entity
    contrib = {}
    for ent, amt in usd_list:
        contrib[ent] = contrib.get(ent, 0.0) + amt
    return contrib


def get_opening_equity_usd(opening_eq: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """
    Return mapping entity -> {'SHARE_CAPITAL': usd, 'RETAINED_EARNINGS': usd, 'CTA': usd}
    from opening translated equity at 2024-12-31, using file signs (debits positive, credits negative).
    """
    df = opening_eq[opening_eq["as_of"] == "2024-12-31"].copy()
    out = {}
    for ent, sub in df.groupby("entity_id"):
        comp_map = dict(zip(sub["component"], sub["amount_usd"]))
        out[ent] = {
            "SHARE_CAPITAL": float(comp_map.get("SHARE_CAPITAL", 0.0)),
            "RETAINED_EARNINGS": float(comp_map.get("RETAINED_EARNINGS", 0.0)),
            "CTA": float(comp_map.get("CTA", 0.0)),
        }
    return out


def accounts_to_line_items() -> Tuple[List[str], Dict[str, List[int]], Dict[str, List[int]]]:
    """
    Define balance sheet line items and which account_ids map to them.
    Returns:
      ordered_line_items: ordered list of BS line items for output
      assets_map: map line_item -> list of asset account_ids contributing
      liab_map: map line_item -> list of liability account_ids contributing
    """
    ordered = [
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
    assets_map = {
        "Cash and cash equivalents": [1000],
        "Trade receivables": [1100],
        "Inventories": [1200],
        "Property plant and equipment - net": [1500, 1510],  # net = 1500 + 1510 (1510 negative)
        "Investment in subsidiaries": [1600],
        "Intercompany loan receivable": [1700],
    }
    liab_map = {
        "Trade payables": [2000],
        "Income taxes payable": [2100],
        "Long-term debt": [2500],
        "Intercompany loan payable": [2700],
    }
    return ordered, assets_map, liab_map


def translate_bs_by_date(tb_sum: pd.DataFrame,
                         entities_cur: Dict[str, str],
                         closing_df: pd.DataFrame,
                         period_end: str) -> pd.DataFrame:
    """
    Translate BS accounts at closing rate for given period_end.
    Returns DataFrame summarized by entity_id and account_id with USD amounts.
    """
    tb_filt = tb_sum[tb_sum["period_end"] == period_end].copy()
    if tb_filt.empty:
        return pd.DataFrame(columns=["entity_id", "account_id", "amount_usd"])

    # Compute USD per row
    def row_rate(row):
        cur = row["currency"]
        rate = get_closing_rate(closing_df, cur, period_end)
        return rate

    tb_filt["usd_per_unit"] = tb_filt.apply(row_rate, axis=1)
    tb_filt["amount_usd"] = tb_filt["amount_lc"] * tb_filt["usd_per_unit"]

    # Summarize by entity/account
    usd = tb_filt.groupby(["entity_id", "account_id"], as_index=False)["amount_usd"].sum()
    return usd


def build_bs_table_for_date(usd_by_acc: pd.DataFrame,
                            opening_eq_map: Dict[str, Dict[str, float]],
                            is_2025_usd: pd.DataFrame,
                            dividends_usd: Dict[str, float],
                            contrib_usd: Dict[str, float],
                            period_end: str) -> pd.DataFrame:
    """
    Build the balance sheet table (USD) for a specified period_end.
    For 2024-12-31: equity components from opening equity file (SC, RE, CTA), with CTA displayed as negative if debit.
    For 2025-12-31: equity computed as SC (opening + 2025 contributions), RE (opening + NI - dividends), CTA balancing amount.
    Returns long-format DataFrame with columns entity_id, period_end, line_item, amount_usd.
    """
    ordered, assets_map, liab_map = accounts_to_line_items()

    entities = usd_by_acc["entity_id"].unique()
    rows = []

    # Prepare Net income per entity for 2025
    ni_map = {}
    if is_2025_usd is not None and not is_2025_usd.empty:
        ni_df = is_2025_usd[is_2025_usd["line_item"] == "Net income"].copy()
        ni_map = dict(zip(ni_df["entity_id"], ni_df["amount_usd"]))

    for ent in sorted(entities):
        # Build account map for this entity
        sub = usd_by_acc[usd_by_acc["entity_id"] == ent]
        acc_map = dict(zip(sub["account_id"], sub["amount_usd"]))

        # Assets
        asset_values = {}
        for li, accs in assets_map.items():
            amt = 0.0
            if li == "Property plant and equipment - net":
                # net 1500 + 1510 in USD (1510 is contra, included as-is)
                amt = float(acc_map.get(1500, 0.0)) + float(acc_map.get(1510, 0.0))
            else:
                amt = sum(float(acc_map.get(a, 0.0)) for a in accs)
            # Assets should be positive numbers in output
            asset_values[li] = amt

        total_assets = sum(asset_values.values())

        # Liabilities (presented positive)
        liab_values = {}
        for li, accs in liab_map.items():
            amt = sum(float(acc_map.get(a, 0.0)) for a in accs)
            liab_values[li] = -amt  # TB liabilities are credits (negative); output positive

        total_liab = sum(liab_values.values())

        # Equity
        if period_end == "2024-12-31":
            # Use opening translated equity (file signs: SC/RE credits negative, CTA debit positive/credit negative)
            eq = opening_eq_map.get(ent, {"SHARE_CAPITAL": 0.0, "RETAINED_EARNINGS": 0.0, "CTA": 0.0})
            sc_display = -float(eq.get("SHARE_CAPITAL", 0.0))  # display positive
            re_display = -float(eq.get("RETAINED_EARNINGS", 0.0))  # display positive
            cta_file = float(eq.get("CTA", 0.0))  # file sign: debit positive
            cta_display = -cta_file  # display: debit CTA negative, credit CTA positive
        else:
            # 2025-12-31 after closing
            eq_open = opening_eq_map.get(ent, {"SHARE_CAPITAL": 0.0, "RETAINED_EARNINGS": 0.0, "CTA": 0.0})
            sc_open_display = -float(eq_open.get("SHARE_CAPITAL", 0.0))  # display positive
            re_open_display = -float(eq_open.get("RETAINED_EARNINGS", 0.0))  # display positive
            contrib = float(contrib_usd.get(ent, 0.0))
            divs = float(dividends_usd.get(ent, 0.0))
            ni = float(ni_map.get(ent, 0.0))
            sc_display = sc_open_display + contrib
            re_display = re_open_display + ni - divs
            # CTA balancing: equity = net assets
            net_assets = total_assets - total_liab
            cta_display = net_assets - (sc_display + re_display)

        total_equity = sc_display + re_display + cta_display
        total_liab_eq = total_liab + total_equity

        # Append rows in order
        # Assets
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Cash and cash equivalents", "amount_usd": asset_values.get("Cash and cash equivalents", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Trade receivables", "amount_usd": asset_values.get("Trade receivables", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Inventories", "amount_usd": asset_values.get("Inventories", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Property plant and equipment - net", "amount_usd": asset_values.get("Property plant and equipment - net", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Investment in subsidiaries", "amount_usd": asset_values.get("Investment in subsidiaries", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Intercompany loan receivable", "amount_usd": asset_values.get("Intercompany loan receivable", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Total assets", "amount_usd": total_assets})

        # Liabilities
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Trade payables", "amount_usd": liab_values.get("Trade payables", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Income taxes payable", "amount_usd": liab_values.get("Income taxes payable", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Long-term debt", "amount_usd": liab_values.get("Long-term debt", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Intercompany loan payable", "amount_usd": liab_values.get("Intercompany loan payable", 0.0)})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Total liabilities", "amount_usd": total_liab})

        # Equity
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Share capital", "amount_usd": sc_display})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Retained earnings", "amount_usd": re_display})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Cumulative translation adjustment", "amount_usd": cta_display})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Total equity", "amount_usd": total_equity})
        rows.append({"entity_id": ent, "period_end": period_end, "line_item": "Total liabilities and equity", "amount_usd": total_liab_eq})

    bs_df = pd.DataFrame(rows)
    # Ensure order
    ordered, _, _ = accounts_to_line_items()
    bs_df["line_item_order"] = bs_df["line_item"].apply(lambda x: ordered.index(x) if x in ordered else 999)
    bs_df = bs_df.sort_values(["entity_id", "period_end", "line_item_order"]).drop(columns=["line_item_order"])
    return bs_df


def build_checks(tb: pd.DataFrame,
                 bs_2024: pd.DataFrame,
                 bs_2025: pd.DataFrame,
                 opening_eq_map: Dict[str, Dict[str, float]],
                 closing_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build validation checks:
    - Every trial balance sums to zero (for both 2024-12-31 POST_CLOSING and 2025-12-31 PRE_CLOSING)
    - Every translated balance sheet balances at both dates
    - 2024 CTA computed equals CTA in opening file
    """
    checks = []

    # TB sums to zero
    for date, stage in [("2024-12-31", "POST_CLOSING"), ("2025-12-31", "PRE_CLOSING")]:
        tb_sub = tb[(tb["period_end"] == date) & (tb["tb_stage"] == stage)].copy()
        for ent, grp in tb_sub.groupby("entity_id"):
            expected = 0.0
            actual = float(grp["amount_lc"].sum())
            diff = actual - expected
            status = "PASS" if abs(diff) < 1e-6 else "FAIL"
            checks.append({
                "check": f"TB sums to zero {date}",
                "entity_id": ent,
                "expected": expected,
                "actual": actual,
                "difference": diff,
                "status": status
            })

    # BS balances at both dates
    def check_bs_balance(bs_df: pd.DataFrame, date: str):
        for ent, grp in bs_df[bs_df["period_end"] == date].groupby("entity_id"):
            # Get totals
            ta = grp.loc[grp["line_item"] == "Total assets", "amount_usd"].sum()
            tle = grp.loc[grp["line_item"] == "Total liabilities and equity", "amount_usd"].sum()
            expected = ta
            actual = tle
            diff = actual - expected
            status = "PASS" if abs(diff) < 1e-2 else "FAIL"
            checks.append({
                "check": f"BS balances {date}",
                "entity_id": ent,
                "expected": expected,
                "actual": actual,
                "difference": diff,
                "status": status
            })

    check_bs_balance(bs_2024, "2024-12-31")
    check_bs_balance(bs_2025, "2025-12-31")

    # 2024 CTA equals opening file
    # Compute CTA_display_calc = net_assets - SC_display - RE_display
    # Compare with opening file CTA in file sign -> CTA_file = -CTA_display_calc
    # Build net assets from bs_2024
    for ent, grp in bs_2024[bs_2024["period_end"] == "2024-12-31"].groupby("entity_id"):
        ta = grp.loc[grp["line_item"] == "Total assets", "amount_usd"].sum()
        tl = grp.loc[grp["line_item"] == "Total liabilities", "amount_usd"].sum()
        sc = grp.loc[grp["line_item"] == "Share capital", "amount_usd"].sum()
        re = grp.loc[grp["line_item"] == "Retained earnings", "amount_usd"].sum()
        net_assets = ta - tl
        cta_display_calc = net_assets - sc - re
        cta_file_expected = -(cta_display_calc)  # file sign (debit positive)
        cta_file_actual = float(opening_eq_map.get(ent, {}).get("CTA", 0.0))
        diff = cta_file_actual - cta_file_expected
        status = "PASS" if abs(diff) < 1e-2 else "FAIL"
        checks.append({
            "check": "CTA matches opening (2024-12-31)",
            "entity_id": ent,
            "expected": cta_file_expected,
            "actual": cta_file_actual,
            "difference": diff,
            "status": status
        })

    checks_df = pd.DataFrame(checks)
    return checks_df


def ensure_output_dir(path: str) -> None:
    """Ensure output directory exists."""
    os.makedirs(path, exist_ok=True)


def save_csv(df: pd.DataFrame, path: str, filename: str, columns: List[str]) -> None:
    """Save DataFrame to CSV with specified columns and float formatting."""
    ensure_output_dir(path)
    out_path = os.path.join(path, filename)
    df_out = df[columns].copy()
    df_out.to_csv(out_path, index=False, float_format="%.2f")


def print_table(title: str, df: pd.DataFrame) -> None:
    """Print a titled table to stdout."""
    print("\n" + title)
    print("=" * len(title))
    # display floats with 2 decimals for readability
    with pd.option_context('display.float_format', '{:,.2f}'.format):
        print(df.to_string(index=False))


def build_balance_sheet_outputs(tb_sum: pd.DataFrame,
                                entities_cur: Dict[str, str],
                                closing_df: pd.DataFrame,
                                opening_eq_map: Dict[str, Dict[str, float]],
                                is_2025_usd: pd.DataFrame,
                                dividends_usd: Dict[str, float],
                                contrib_usd: Dict[str, float]) -> pd.DataFrame:
    """Build combined balance sheet output for 2024-12-31 and 2025-12-31."""
    # 2024
    usd_2024 = translate_bs_by_date(tb_sum, entities_cur, closing_df, "2024-12-31")
    bs_2024 = build_bs_table_for_date(
        usd_by_acc=usd_2024,
        opening_eq_map=opening_eq_map,
        is_2025_usd=None,
        dividends_usd={},
        contrib_usd={},
        period_end="2024-12-31",
    )
    # 2025
    usd_2025 = translate_bs_by_date(tb_sum, entities_cur, closing_df, "2025-12-31")
    bs_2025 = build_bs_table_for_date(
        usd_by_acc=usd_2025,
        opening_eq_map=opening_eq_map,
        is_2025_usd=is_2025_usd,
        dividends_usd=dividends_usd,
        contrib_usd=contrib_usd,
        period_end="2025-12-31",
    )
    bs_all = pd.concat([bs_2024, bs_2025], ignore_index=True)
    # order columns
    return bs_all[["entity_id", "period_end", "line_item", "amount_usd"]]


def main():
    data_dir = "data"
    output_dir = os.path.join("output", "turn1")

    dfs = load_csvs(data_dir)
    entities = dfs["entities"]
    chart = dfs["chart"]
    tb = dfs["trial_balances"]
    fx_rates = dfs["fx_rates"]
    opening_eq = dfs["opening_equity"]
    equity_events = dfs["equity_events"]

    entities_cur = get_entity_currency_map(entities)
    closing_df, average_df, spot_df = build_rate_index(fx_rates)

    # Summarize TB by entity/date/account
    tb_sum = summarize_tb_by_entity_date_account(tb)

    # Income statement 2025 (average rate)
    is_2025_usd = translate_income_statement_2025(tb, chart, entities_cur, average_df)
    # Balance sheets 2024/2025
    opening_eq_map = get_opening_equity_usd(opening_eq)
    dividends_usd = compute_dividends_usd(equity_events, spot_df)
    contrib_usd = compute_capital_contributions_usd(equity_events, spot_df)

    bs_all = build_balance_sheet_outputs(
        tb_sum=tb_sum,
        entities_cur=entities_cur,
        closing_df=closing_df,
        opening_eq_map=opening_eq_map,
        is_2025_usd=is_2025_usd,
        dividends_usd=dividends_usd,
        contrib_usd=contrib_usd,
    )

    # Checks
    checks_df = build_checks(tb, 
                             bs_all[bs_all["period_end"] == "2024-12-31"],
                             bs_all[bs_all["period_end"] == "2025-12-31"],
                             opening_eq_map,
                             closing_df)

    # Print outputs
    print_table("Entity balance sheet (USD) - both dates", bs_all)
    print_table("Entity income statement (USD) - FY2025", is_2025_usd)
    print_table("Validation checks", checks_df)

    # Save outputs
    save_csv(
        df=bs_all,
        path=output_dir,
        filename="entity_balance_sheet_usd.csv",
        columns=["entity_id", "period_end", "line_item", "amount_usd"],
    )
    save_csv(
        df=is_2025_usd,
        path=output_dir,
        filename="entity_income_statement_usd.csv",
        columns=["entity_id", "line_item", "amount_usd"],
    )
    save_csv(
        df=checks_df,
        path=output_dir,
        filename="checks.csv",
        columns=["check", "entity_id", "expected", "actual", "difference", "status"],
    )


if __name__ == "__main__":
    main()
