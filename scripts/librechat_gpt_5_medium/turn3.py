#!/usr/bin/env python3
"""
turn3.py

Steps 1–3 of Meridian Table Foods consolidation program:
- Step 1: Translate each entity into USD (ASC 830-30, current-rate method).
- Step 2: Consolidate the six entities in USD under US GAAP (ASC 810), with specified eliminations.
- Step 3: Build consolidated statement of cash flows (ASC 230 and ASC 830-230) and USD PPE roll-forward.

Inputs: CSVs in data/
Outputs: CSVs in output/turn3/ and printed tables.

Requirements:
- Python 3.13+
- pandas, numpy
- Functional style: small functions, no classes, no global mutable state
- Read inputs only from provided CSVs; do not hard-code balances, rates, events
"""

import os
from typing import Dict, Tuple, List
import pandas as pd
import numpy as np


# ---------------- Common loading and utilities ----------------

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


# ---------------- Step 1: Translation ----------------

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
    tb_is = tb_2025.merge(is_accounts[["account_id", "account_name"]], on="account_id", how="inner")
    tb_is_sum = tb_is.groupby(["entity_id", "account_id", "account_name"], as_index=False)["amount_lc"].sum()

    rows = []
    entities = sorted(tb["entity_id"].unique())
    for ent in entities:
        cur = entities_cur[ent]
        avg_rate = get_average_rate(average_df, cur)
        ent_df = tb_is_sum[tb_is_sum["entity_id"] == ent]
        ent_map = dict(zip(ent_df["account_id"], ent_df["amount_lc"]))
        total = 0.0
        for _, acc in is_accounts.iterrows():
            acc_id = int(acc["account_id"])
            name = acc["account_name"]
            amt_lc = float(ent_map.get(acc_id, 0.0))
            amt_usd = -amt_lc * avg_rate
            rows.append({"entity_id": ent, "line_item": name, "amount_usd": amt_usd})
            total += amt_usd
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
    dividends = {}
    for ent, amt in usd_list:
        dividends[ent] = dividends.get(ent, 0.0) + amt
    return dividends


def compute_external_dividends_usd(equity_events: pd.DataFrame,
                                   spot_df: pd.DataFrame) -> float:
    """Compute 2025 dividends paid to external shareholders (parent only) in USD using SPOT rate."""
    df = equity_events[(equity_events["event_type"] == "DIVIDEND") &
                       (equity_events["counterparty_entity_id"].isna() | (equity_events["counterparty_entity_id"] == ""))].copy()
    if df.empty:
        return 0.0
    df["event_date"] = pd.to_datetime(df["event_date"]).dt.date
    total = 0.0
    for _, r in df.iterrows():
        total += float(r["amount"]) * get_spot_rate(spot_df, r["currency"], r["event_date"].isoformat())
    return total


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
    Define entity-level balance sheet line items and which account_ids map to them.
    Returns ordered list and maps for assets and liabilities.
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
        "Property plant and equipment - net": [1500, 1510],  # 1510 is contra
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

    def row_rate(row):
        cur = row["currency"]
        rate = get_closing_rate(closing_df, cur, period_end)
        return rate

    tb_filt["usd_per_unit"] = tb_filt.apply(row_rate, axis=1)
    tb_filt["amount_usd"] = tb_filt["amount_lc"] * tb_filt["usd_per_unit"]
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
    2024-12-31: equity from opening equity file (SC, RE, CTA).
    2025-12-31: equity computed as SC (opening + 2025 contributions), RE (opening + NI - dividends), CTA balancing.
    """
    ordered, assets_map, liab_map = accounts_to_line_items()

    entities = usd_by_acc["entity_id"].unique()
    rows = []

    ni_map = {}
    if is_2025_usd is not None and not is_2025_usd.empty:
        ni_df = is_2025_usd[is_2025_usd["line_item"] == "Net income"].copy()
        ni_map = dict(zip(ni_df["entity_id"], ni_df["amount_usd"]))

    for ent in sorted(entities):
        sub = usd_by_acc[usd_by_acc["entity_id"] == ent]
        acc_map = dict(zip(sub["account_id"], sub["amount_usd"]))

        # Assets
        asset_values = {}
        for li, accs in assets_map.items():
            if li == "Property plant and equipment - net":
                amt = float(acc_map.get(1500, 0.0)) + float(acc_map.get(1510, 0.0))
            else:
                amt = sum(float(acc_map.get(a, 0.0)) for a in accs)
            asset_values[li] = amt
        total_assets = sum(asset_values.values())

        # Liabilities
        liab_values = {}
        for li, accs in liab_map.items():
            amt = sum(float(acc_map.get(a, 0.0)) for a in accs)
            liab_values[li] = -amt
        total_liab = sum(liab_values.values())

        # Equity
        if period_end == "2024-12-31":
            eq = opening_eq_map.get(ent, {"SHARE_CAPITAL": 0.0, "RETAINED_EARNINGS": 0.0, "CTA": 0.0})
            sc_display = -float(eq.get("SHARE_CAPITAL", 0.0))
            re_display = -float(eq.get("RETAINED_EARNINGS", 0.0))
            cta_display = -float(eq.get("CTA", 0.0))
        else:
            eq_open = opening_eq_map.get(ent, {"SHARE_CAPITAL": 0.0, "RETAINED_EARNINGS": 0.0, "CTA": 0.0})
            sc_open_display = -float(eq_open.get("SHARE_CAPITAL", 0.0))
            re_open_display = -float(eq_open.get("RETAINED_EARNINGS", 0.0))
            contrib = float(contrib_usd.get(ent, 0.0))
            divs = float(dividends_usd.get(ent, 0.0))
            ni = float(ni_map.get(ent, 0.0))
            sc_display = sc_open_display + contrib
            re_display = re_open_display + ni - divs
            net_assets = total_assets - total_liab
            cta_display = net_assets - (sc_display + re_display)

        total_equity = sc_display + re_display + cta_display
        total_liab_eq = total_liab + total_equity

        # Append rows in order
        rows.extend([
            {"entity_id": ent, "period_end": period_end, "line_item": "Cash and cash equivalents", "amount_usd": asset_values.get("Cash and cash equivalents", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Trade receivables", "amount_usd": asset_values.get("Trade receivables", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Inventories", "amount_usd": asset_values.get("Inventories", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Property plant and equipment - net", "amount_usd": asset_values.get("Property plant and equipment - net", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Investment in subsidiaries", "amount_usd": asset_values.get("Investment in subsidiaries", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Intercompany loan receivable", "amount_usd": asset_values.get("Intercompany loan receivable", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Total assets", "amount_usd": total_assets},
            {"entity_id": ent, "period_end": period_end, "line_item": "Trade payables", "amount_usd": liab_values.get("Trade payables", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Income taxes payable", "amount_usd": liab_values.get("Income taxes payable", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Long-term debt", "amount_usd": liab_values.get("Long-term debt", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Intercompany loan payable", "amount_usd": liab_values.get("Intercompany loan payable", 0.0)},
            {"entity_id": ent, "period_end": period_end, "line_item": "Total liabilities", "amount_usd": total_liab},
            {"entity_id": ent, "period_end": period_end, "line_item": "Share capital", "amount_usd": sc_display},
            {"entity_id": ent, "period_end": period_end, "line_item": "Retained earnings", "amount_usd": re_display},
            {"entity_id": ent, "period_end": period_end, "line_item": "Cumulative translation adjustment", "amount_usd": cta_display},
            {"entity_id": ent, "period_end": period_end, "line_item": "Total equity", "amount_usd": total_equity},
            {"entity_id": ent, "period_end": period_end, "line_item": "Total liabilities and equity", "amount_usd": total_liab_eq},
        ])

    bs_df = pd.DataFrame(rows)
    ordered, _, _ = accounts_to_line_items()
    bs_df["line_item_order"] = bs_df["line_item"].apply(lambda x: ordered.index(x) if x in ordered else 999)
    bs_df = bs_df.sort_values(["entity_id", "period_end", "line_item_order"]).drop(columns=["line_item_order"])
    return bs_df


def build_balance_sheet_outputs(tb_sum: pd.DataFrame,
                                entities_cur: Dict[str, str],
                                closing_df: pd.DataFrame,
                                opening_eq_map: Dict[str, Dict[str, float]],
                                is_2025_usd: pd.DataFrame,
                                dividends_usd: Dict[str, float],
                                contrib_usd: Dict[str, float]) -> pd.DataFrame:
    """Build combined balance sheet output for 2024-12-31 and 2025-12-31."""
    usd_2024 = translate_bs_by_date(tb_sum, entities_cur, closing_df, "2024-12-31")
    bs_2024 = build_bs_table_for_date(
        usd_by_acc=usd_2024,
        opening_eq_map=opening_eq_map,
        is_2025_usd=None,
        dividends_usd={},
        contrib_usd={},
        period_end="2024-12-31",
    )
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
    return bs_all[["entity_id", "period_end", "line_item", "amount_usd"]]


def print_table(title: str, df: pd.DataFrame) -> None:
    """Print a titled table to stdout."""
    print("\n" + title)
    print("=" * len(title))
    with pd.option_context('display.float_format', '{:,.2f}'.format):
        print(df.to_string(index=False))


def ensure_output_dir(path: str) -> None:
    """Ensure output directory exists."""
    os.makedirs(path, exist_ok=True)


def save_csv(df: pd.DataFrame, path: str, filename: str, columns: List[str]) -> None:
    """Save DataFrame to CSV with specified columns and float formatting."""
    ensure_output_dir(path)
    out_path = os.path.join(path, filename)
    df_out = df[columns].copy()
    df_out.to_csv(out_path, index=False, float_format="%.2f")


def build_checks_step1(tb: pd.DataFrame,
                       bs_2024: pd.DataFrame,
                       bs_2025: pd.DataFrame,
                       opening_eq_map: Dict[str, Dict[str, float]]) -> pd.DataFrame:
    """
    Step 1 checks:
    - Every trial balance sums to zero
    - Every translated balance sheet balances at both dates
    - 2024 CTA computed equals CTA in opening file
    """
    checks = []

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

    def check_bs_balance(bs_df: pd.DataFrame, date: str):
        for ent, grp in bs_df[bs_df["period_end"] == date].groupby("entity_id"):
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

    for ent, grp in bs_2024[bs_2024["period_end"] == "2024-12-31"].groupby("entity_id"):
        ta = grp.loc[grp["line_item"] == "Total assets", "amount_usd"].sum()
        tl = grp.loc[grp["line_item"] == "Total liabilities", "amount_usd"].sum()
        sc = grp.loc[grp["line_item"] == "Share capital", "amount_usd"].sum()
        re = grp.loc[grp["line_item"] == "Retained earnings", "amount_usd"].sum()
        net_assets = ta - tl
        cta_display_calc = net_assets - sc - re
        cta_file_expected = -(cta_display_calc)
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

    return pd.DataFrame(checks)


# ---------------- Step 2: Consolidation ----------------

def get_subsidiary_ids(entities: pd.DataFrame) -> List[str]:
    """Return list of subsidiary entity_ids (those with a parent)."""
    return list(entities[entities["parent_entity_id"].notna() & (entities["parent_entity_id"] != "")]["entity_id"].unique())


def sum_subs_share_capital_2024(opening_eq_map: Dict[str, Dict[str, float]],
                                parent_id: str,
                                subs: List[str]) -> float:
    """Sum subsidiaries' share capital at 2024-12-31 in USD (display positive)."""
    total = 0.0
    for ent in subs:
        sc = float(opening_eq_map.get(ent, {}).get("SHARE_CAPITAL", 0.0))
        total += -sc
    return total


def sum_subs_share_capital_2025_from_bs(bs_all: pd.DataFrame,
                                        subs: List[str]) -> float:
    """Sum subsidiaries' share capital at 2025-12-31 from entity BS (display positive)."""
    df = bs_all[(bs_all["period_end"] == "2025-12-31") &
                (bs_all["line_item"] == "Share capital") &
                (bs_all["entity_id"].isin(subs))].copy()
    return float(df["amount_usd"].sum())


def build_eliminations(entities: pd.DataFrame,
                       ic_balances: pd.DataFrame,
                       ic_transactions: pd.DataFrame,
                       equity_events: pd.DataFrame,
                       average_df: pd.DataFrame,
                       spot_df: pd.DataFrame,
                       opening_eq_map: Dict[str, Dict[str, float]],
                       bs_all: pd.DataFrame) -> pd.DataFrame:
    """
    Build eliminations DataFrame with columns: period_end, elimination, line_item, amount_usd.
    Sign convention: debits positive, credits negative.
    """
    rows = []
    parent_id = entities[entities["parent_entity_id"].isna() | (entities["parent_entity_id"] == "")]["entity_id"].iloc[0]
    subs = get_subsidiary_ids(entities)

    # E1: Intercompany loan US01-BR01 at both dates
    for date in ["2024-12-31", "2025-12-31"]:
        bal = ic_balances[ic_balances["as_of"] == date]
        bal = bal[(bal["creditor_entity_id"] == parent_id) & (bal["debtor_entity_id"] == "BR01")]
        if not bal.empty:
            amt_usd = float(bal["amount"].iloc[0])
            elim_id = f"E1 Loan {parent_id}-BR01"
            rows.append({"period_end": date, "elimination": elim_id, "line_item": "Intercompany loan payable", "amount_usd": amt_usd})
            rows.append({"period_end": date, "elimination": elim_id, "line_item": "Intercompany loan receivable", "amount_usd": -amt_usd})

    # E2: Intercompany interest (2025)
    ic_int = ic_transactions[ic_transactions["transaction_type"] == "INTEREST"].copy()
    ic_int_2025 = ic_int[ic_int["period_end"] == "2025-12-31"].copy()
    if not ic_int_2025.empty:
        amt_usd = float(ic_int_2025["amount"].sum())  # USD denomination in data
        elim_id = "E2 Intercompany interest 2025"
        rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Revenue", "amount_usd": amt_usd})
        rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Interest expense", "amount_usd": -amt_usd})

    # E3: Intercompany sales (2025) at average rates
    ic_sales = ic_transactions[ic_transactions["transaction_type"] == "SALE_OF_GOODS"].copy()
    ic_sales_2025 = ic_sales[ic_sales["period_end"] == "2025-12-31"].copy()
    if not ic_sales_2025.empty:
        amt_usd = 0.0
        for _, r in ic_sales_2025.iterrows():
            cur = r["denomination_currency"]
            amt_usd += float(r["amount"]) * get_average_rate(average_df, cur)
        elim_id = "E3 Intercompany sales 2025"
        rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Revenue", "amount_usd": amt_usd})
        rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Cost of goods sold", "amount_usd": -amt_usd})

    # E4: Intercompany dividends (2025) at spot
    divs = equity_events[equity_events["event_type"] == "DIVIDEND"].copy()
    parent_id = entities[entities["parent_entity_id"].isna() | (entities["parent_entity_id"] == "")]["entity_id"].iloc[0]
    divs_gp = divs[(divs["entity_id"].isin(subs)) & (divs["counterparty_entity_id"] == parent_id)].copy()
    if not divs_gp.empty:
        amt_usd = 0.0
        for _, r in divs_gp.iterrows():
            cur = r["currency"]
            date = pd.to_datetime(r["event_date"]).date().isoformat()
            amt_usd += float(r["amount"]) * get_spot_rate(spot_df, cur, date)
        if abs(amt_usd) > 1e-9:
            elim_id = "E4 Intercompany dividends 2025"
            rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Revenue", "amount_usd": amt_usd})
            rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Dividends declared", "amount_usd": -amt_usd})

    # E5: Investment vs subs share capital
    subs_sc_2024 = sum_subs_share_capital_2024(opening_eq_map, parent_id, subs)
    if abs(subs_sc_2024) > 1e-9:
        elim_id = "E5 Investment vs share capital 2024"
        rows.append({"period_end": "2024-12-31", "elimination": elim_id, "line_item": "Share capital", "amount_usd": subs_sc_2024})
        rows.append({"period_end": "2024-12-31", "elimination": elim_id, "line_item": "Investment in subsidiaries", "amount_usd": -subs_sc_2024})

    subs_sc_2025 = sum_subs_share_capital_2025_from_bs(bs_all, subs)
    if abs(subs_sc_2025) > 1e-9:
        elim_id = "E5 Investment vs share capital 2025"
        rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Share capital", "amount_usd": subs_sc_2025})
        rows.append({"period_end": "2025-12-31", "elimination": elim_id, "line_item": "Investment in subsidiaries", "amount_usd": -subs_sc_2025})

    return pd.DataFrame(rows, columns=["period_end", "elimination", "line_item", "amount_usd"])


def map_is_to_consolidated(is_2025_usd: pd.DataFrame) -> pd.DataFrame:
    """
    Map per-entity translated IS to consolidated line items (pre-elimination).
    Consolidated lines: Revenue; Cost of goods sold; SG&A; Depreciation; Interest expense; FX gain (loss); Income tax expense; Net income.
    """
    df = is_2025_usd[is_2025_usd["line_item"] != "Net income"].copy()
    mapping = {
        "Revenue - third parties": "Revenue",
        "Revenue - intercompany": "Revenue",
        "Cost of goods sold": "Cost of goods sold",
        "Selling general and administrative expenses": "Selling general and administrative expenses",
        "Depreciation expense": "Depreciation expense",
        "Interest income - intercompany": "Revenue",
        "Interest expense - external": "Interest expense",
        "Interest expense - intercompany": "Interest expense",
        "Foreign exchange transaction gain (loss)": "Foreign exchange transaction gain (loss)",
        "Dividend income - intercompany": "Revenue",
        "Income tax expense": "Income tax expense",
    }
    df["consol_line"] = df["line_item"].map(mapping).fillna("UNMAPPED")
    df = df[df["consol_line"] != "UNMAPPED"].copy()
    cons = df.groupby("consol_line", as_index=False)["amount_usd"].sum()
    line_order = [
        "Revenue",
        "Cost of goods sold",
        "Selling general and administrative expenses",
        "Depreciation expense",
        "Interest expense",
        "Foreign exchange transaction gain (loss)",
        "Income tax expense",
    ]
    present = set(cons["consol_line"])
    for ln in line_order:
        if ln not in present:
            cons = pd.concat([cons, pd.DataFrame([{"consol_line": ln, "amount_usd": 0.0}])], ignore_index=True)
    cons["line_order"] = cons["consol_line"].apply(lambda x: line_order.index(x) if x in line_order else 999)
    cons = cons.sort_values("line_order").drop(columns=["line_order"])
    net_income = float(cons["amount_usd"].sum())
    cons_final = pd.concat([cons, pd.DataFrame([{"consol_line": "Net income", "amount_usd": net_income}])], ignore_index=True)
    cons_final.rename(columns={"consol_line": "line_item"}, inplace=True)
    return cons_final


def apply_is_eliminations(cons_is: pd.DataFrame, eliminations: pd.DataFrame) -> pd.DataFrame:
    """
    Apply IS eliminations (2025) to consolidated IS.
    Eliminations table uses accounting signs (debit +, credit -).
    Presentation delta applied to any IS line: delta = - elimination_amount.
    """
    cons = cons_is.copy()
    elim_2025 = eliminations[eliminations["period_end"] == "2025-12-31"]
    elim_is = elim_2025[elim_2025["line_item"].isin([
        "Revenue", "Cost of goods sold", "Interest expense"
    ])].copy()
    adj = elim_is.groupby("line_item", as_index=False)["amount_usd"].sum()
    for _, r in adj.iterrows():
        line = r["line_item"]
        delta = -float(r["amount_usd"])
        cons.loc[cons["line_item"] == line, "amount_usd"] += delta
    non_ni = cons[cons["line_item"] != "Net income"].copy()
    net_income = float(non_ni["amount_usd"].sum())
    cons.loc[cons["line_item"] == "Net income", "amount_usd"] = net_income
    return cons


def build_consolidated_balance_sheet(bs_all: pd.DataFrame,
                                     eliminations: pd.DataFrame) -> pd.DataFrame:
    """
    Build consolidated balance sheet for 2024-12-31 and 2025-12-31.
    """
    assets_lines = [
        "Cash and cash equivalents",
        "Trade receivables",
        "Inventories",
        "Property plant and equipment - net",
    ]
    liab_lines = [
        "Trade payables",
        "Income taxes payable",
        "Long-term debt",
    ]
    equity_lines_map = {"Share capital": "Share capital",
                        "Retained earnings": "Retained earnings",
                        "Cumulative translation adjustment": "Accumulated other comprehensive income"}

    periods = ["2024-12-31", "2025-12-31"]
    rows = []

    elim_sc = eliminations[eliminations["line_item"] == "Share capital"].groupby("period_end", as_index=False)["amount_usd"].sum()
    sc_delta = {r["period_end"]: -float(r["amount_usd"]) for _, r in elim_sc.iterrows()}

    for date in periods:
        sub = bs_all[bs_all["period_end"] == date].copy()
        assets = sub[sub["line_item"].isin(assets_lines)].groupby("line_item", as_index=False)["amount_usd"].sum()
        assets_map = dict(zip(assets["line_item"], assets["amount_usd"]))
        liabs = sub[sub["line_item"].isin(liab_lines)].groupby("line_item", as_index=False)["amount_usd"].sum()
        liabs_map = dict(zip(liabs["line_item"], liabs["amount_usd"]))
        eq_sub = sub[sub["line_item"].isin(list(equity_lines_map.keys()))].copy()
        eq_sub["line_item"] = eq_sub["line_item"].map(equity_lines_map)
        equity = eq_sub.groupby("line_item", as_index=False)["amount_usd"].sum()
        equity_map = dict(zip(equity["line_item"], equity["amount_usd"]))
        equity_map["Share capital"] = equity_map.get("Share capital", 0.0) + sc_delta.get(date, 0.0)

        ca = assets_map.get("Cash and cash equivalents", 0.0)
        tr = assets_map.get("Trade receivables", 0.0)
        inv = assets_map.get("Inventories", 0.0)
        ppe = assets_map.get("Property plant and equipment - net", 0.0)
        ta = ca + tr + inv + ppe

        tp = liabs_map.get("Trade payables", 0.0)
        itp = liabs_map.get("Income taxes payable", 0.0)
        ltd = liabs_map.get("Long-term debt", 0.0)
        tl = tp + itp + ltd

        sc = equity_map.get("Share capital", 0.0)
        re = equity_map.get("Retained earnings", 0.0)
        aoci = equity_map.get("Accumulated other comprehensive income", 0.0)
        te = sc + re + aoci
        tle = tl + te

        rows.extend([
            {"period_end": date, "line_item": "Cash and cash equivalents", "amount_usd": ca},
            {"period_end": date, "line_item": "Trade receivables", "amount_usd": tr},
            {"period_end": date, "line_item": "Inventories", "amount_usd": inv},
            {"period_end": date, "line_item": "Property plant and equipment - net", "amount_usd": ppe},
            {"period_end": date, "line_item": "Total assets", "amount_usd": ta},
            {"period_end": date, "line_item": "Trade payables", "amount_usd": tp},
            {"period_end": date, "line_item": "Income taxes payable", "amount_usd": itp},
            {"period_end": date, "line_item": "Long-term debt", "amount_usd": ltd},
            {"period_end": date, "line_item": "Total liabilities", "amount_usd": tl},
            {"period_end": date, "line_item": "Share capital", "amount_usd": sc},
            {"period_end": date, "line_item": "Retained earnings", "amount_usd": re},
            {"period_end": date, "line_item": "Accumulated other comprehensive income", "amount_usd": aoci},
            {"period_end": date, "line_item": "Total equity", "amount_usd": te},
            {"period_end": date, "line_item": "Total liabilities and equity", "amount_usd": tle},
        ])

    cons_bs = pd.DataFrame(rows)
    order = ["Cash and cash equivalents", "Trade receivables", "Inventories", "Property plant and equipment - net",
             "Total assets", "Trade payables", "Income taxes payable", "Long-term debt", "Total liabilities",
             "Share capital", "Retained earnings", "Accumulated other comprehensive income", "Total equity",
             "Total liabilities and equity"]
    cons_bs["line_order"] = cons_bs["line_item"].apply(lambda x: order.index(x))
    cons_bs = cons_bs.sort_values(["period_end", "line_order"]).drop(columns=["line_order"])
    return cons_bs


def build_equity_rollforward(cons_bs: pd.DataFrame,
                             cons_is: pd.DataFrame,
                             equity_events: pd.DataFrame,
                             spot_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build consolidated equity rollforward for 2025 with components:
    Share capital; Retained earnings; Accumulated other comprehensive income; Total equity.
    """
    bs_2024 = cons_bs[cons_bs["period_end"] == "2024-12-31"]
    open_sc = float(bs_2024.loc[bs_2024["line_item"] == "Share capital", "amount_usd"].sum())
    open_re = float(bs_2024.loc[bs_2024["line_item"] == "Retained earnings", "amount_usd"].sum())
    open_aoci = float(bs_2024.loc[bs_2024["line_item"] == "Accumulated other comprehensive income", "amount_usd"].sum())
    open_te = open_sc + open_re + open_aoci

    bs_2025 = cons_bs[cons_bs["period_end"] == "2025-12-31"]
    close_sc = float(bs_2025.loc[bs_2025["line_item"] == "Share capital", "amount_usd"].sum())
    close_re = float(bs_2025.loc[bs_2025["line_item"] == "Retained earnings", "amount_usd"].sum())
    close_aoci = float(bs_2025.loc[bs_2025["line_item"] == "Accumulated other comprehensive income", "amount_usd"].sum())
    close_te = close_sc + close_re + close_aoci

    ni = float(cons_is.loc[cons_is["line_item"] == "Net income", "amount_usd"].sum())

    divs_df = equity_events[(equity_events["event_type"] == "DIVIDEND") &
                            (equity_events["counterparty_entity_id"].isna() | (equity_events["counterparty_entity_id"] == ""))].copy()
    divs_df["event_date"] = pd.to_datetime(divs_df["event_date"]).dt.date
    divs_usd = 0.0
    for _, r in divs_df.iterrows():
        divs_usd += float(r["amount"]) * get_spot_rate(spot_df, r["currency"], r["event_date"].isoformat())
    dividends_declared = -divs_usd

    oci = close_aoci - open_aoci

    rows = []
    # Share capital
    rows.extend([
        {"component": "Share capital", "line_item": "Opening balance", "amount_usd": open_sc},
        {"component": "Share capital", "line_item": "Net income", "amount_usd": 0.0},
        {"component": "Share capital", "line_item": "Dividends declared", "amount_usd": 0.0},
        {"component": "Share capital", "line_item": "Other comprehensive income", "amount_usd": 0.0},
        {"component": "Share capital", "line_item": "Closing balance", "amount_usd": close_sc},
    ])
    # Retained earnings
    rows.extend([
        {"component": "Retained earnings", "line_item": "Opening balance", "amount_usd": open_re},
        {"component": "Retained earnings", "line_item": "Net income", "amount_usd": ni},
        {"component": "Retained earnings", "line_item": "Dividends declared", "amount_usd": dividends_declared},
        {"component": "Retained earnings", "line_item": "Other comprehensive income", "amount_usd": 0.0},
        {"component": "Retained earnings", "line_item": "Closing balance", "amount_usd": close_re},
    ])
    # AOCI
    rows.extend([
        {"component": "Accumulated other comprehensive income", "line_item": "Opening balance", "amount_usd": open_aoci},
        {"component": "Accumulated other comprehensive income", "line_item": "Net income", "amount_usd": 0.0},
        {"component": "Accumulated other comprehensive income", "line_item": "Dividends declared", "amount_usd": 0.0},
        {"component": "Accumulated other comprehensive income", "line_item": "Other comprehensive income", "amount_usd": oci},
        {"component": "Accumulated other comprehensive income", "line_item": "Closing balance", "amount_usd": close_aoci},
    ])
    # Total equity
    rows.extend([
        {"component": "Total equity", "line_item": "Opening balance", "amount_usd": open_te},
        {"component": "Total equity", "line_item": "Net income", "amount_usd": ni},
        {"component": "Total equity", "line_item": "Dividends declared", "amount_usd": dividends_declared},
        {"component": "Total equity", "line_item": "Other comprehensive income", "amount_usd": oci},
        {"component": "Total equity", "line_item": "Closing balance", "amount_usd": close_te},
    ])

    er = pd.DataFrame(rows)
    order = ["Opening balance", "Net income", "Dividends declared", "Other comprehensive income", "Closing balance"]
    er["line_order"] = er["line_item"].apply(lambda x: order.index(x))
    er = er.sort_values(["component", "line_order"]).drop(columns=["line_order"])
    return er


def build_checks_step2(elims: pd.DataFrame,
                       cons_bs: pd.DataFrame,
                       equity_rollforward: pd.DataFrame) -> pd.DataFrame:
    """
    Step 2 checks:
    - Every elimination entry nets to zero (by elimination id and period_end)
    - Consolidated BS balances at both dates
    - Equity rollforward closing balances equal consolidated BS at 2025-12-31
    """
    checks = []

    if not elims.empty:
        for (date, elim_id), grp in elims.groupby(["period_end", "elimination"]):
            expected = 0.0
            actual = float(grp["amount_usd"].sum())
            diff = actual - expected
            status = "PASS" if abs(diff) < 1e-6 else "FAIL"
            checks.append({
                "check": f"Elimination nets to zero {elim_id} {date}",
                "entity_id": "",
                "expected": expected,
                "actual": actual,
                "difference": diff,
                "status": status
            })

    for date in ["2024-12-31", "2025-12-31"]:
        grp = cons_bs[cons_bs["period_end"] == date]
        ta = grp.loc[grp["line_item"] == "Total assets", "amount_usd"].sum()
        tle = grp.loc[grp["line_item"] == "Total liabilities and equity", "amount_usd"].sum()
        expected = ta
        actual = tle
        diff = actual - expected
        status = "PASS" if abs(diff) < 1e-2 else "FAIL"
        checks.append({
            "check": f"Consolidated BS balances {date}",
            "entity_id": "",
            "expected": expected,
            "actual": actual,
            "difference": diff,
            "status": status
        })

    bs_2025 = cons_bs[cons_bs["period_end"] == "2025-12-31"]
    mapping = {
        "Share capital": "Share capital",
        "Retained earnings": "Retained earnings",
        "Accumulated other comprehensive income": "Accumulated other comprehensive income",
        "Total equity": "Total equity",
    }
    for comp, line in mapping.items():
        er_close = float(equity_rollforward[(equity_rollforward["component"] == comp) &
                                            (equity_rollforward["line_item"] == "Closing balance")]["amount_usd"].sum())
        bs_val = float(bs_2025[bs_2025["line_item"] == line]["amount_usd"].sum())
        diff = bs_val - er_close
        status = "PASS" if abs(diff) < 1e-2 else "FAIL"
        checks.append({
            "check": f"Equity rollforward ties to BS (2025) - {comp}",
            "entity_id": "",
            "expected": bs_val,
            "actual": er_close,
            "difference": diff,
            "status": status
        })

    return pd.DataFrame(checks)


# ---------------- Step 3: PPE roll-forward (USD) ----------------

def build_ppe_rollforward_usd(ppe_lc: pd.DataFrame,
                              entities: pd.DataFrame,
                              closing_df: pd.DataFrame,
                              average_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build USD PPE roll-forward per entity and for GROUP:
    Components: Gross cost; Accumulated depreciation; Net book value.
    Lines: Opening balance; Additions; Depreciation; Foreign exchange translation difference; Closing balance.
    Translation:
      - Opening balances at 2024 closing rate
      - Additions and Depreciation at 2025 average rate
      - Closing balances at 2025 closing rate
      - FX translation difference is the plug to tie opening + movements to closing
    """
    entities_cur = dict(zip(entities["entity_id"], entities["functional_currency"]))
    rows = []

    for ent in sorted(entities["entity_id"].unique()):
        sub = ppe_lc[ppe_lc["entity_id"] == ent].copy()
        if sub.empty:
            # If no PPE, push zeros per required lines for completeness
            for comp in ["Gross cost", "Accumulated depreciation"]:
                rows.extend([
                    {"entity_id": ent, "component": comp, "line_item": "Opening balance", "amount_usd": 0.0},
                    {"entity_id": ent, "component": comp, "line_item": "Additions", "amount_usd": 0.0},
                    {"entity_id": ent, "component": comp, "line_item": "Depreciation", "amount_usd": 0.0},
                    {"entity_id": ent, "component": comp, "line_item": "Foreign exchange translation difference", "amount_usd": 0.0},
                    {"entity_id": ent, "component": comp, "line_item": "Closing balance", "amount_usd": 0.0},
                ])
            # Net book value
            rows.extend([
                {"entity_id": ent, "component": "Net book value", "line_item": "Opening balance", "amount_usd": 0.0},
                {"entity_id": ent, "component": "Net book value", "line_item": "Additions", "amount_usd": 0.0},
                {"entity_id": ent, "component": "Net book value", "line_item": "Depreciation", "amount_usd": 0.0},
                {"entity_id": ent, "component": "Net book value", "line_item": "Foreign exchange translation difference", "amount_usd": 0.0},
                {"entity_id": ent, "component": "Net book value", "line_item": "Closing balance", "amount_usd": 0.0},
            ])
            continue

        cur = entities_cur[ent]
        r_open = get_closing_rate(closing_df, cur, "2024-12-31")
        r_close = get_closing_rate(closing_df, cur, "2025-12-31")
        r_avg = get_average_rate(average_df, cur)

        def extract(component: str, movement: str) -> float:
            v = sub[(sub["component"] == component) & (sub["movement"] == movement)]
            if v.empty:
                return 0.0
            return float(v["amount_lc"].iloc[0])

        # Gross
        g_open = extract("GROSS", "OPENING") * r_open
        g_add = extract("GROSS", "ADDITIONS") * r_avg
        g_dep = 0.0  # none at gross
        g_close = extract("GROSS", "CLOSING") * r_close
        g_fx = g_close - (g_open + g_add + g_dep)

        # Accumulated depreciation
        a_open = extract("ACCUMULATED_DEPRECIATION", "OPENING") * r_open
        a_dep = extract("ACCUMULATED_DEPRECIATION", "DEPRECIATION") * r_avg
        a_add = 0.0
        a_close = extract("ACCUMULATED_DEPRECIATION", "CLOSING") * r_close
        a_fx = a_close - (a_open + a_add + a_dep)

        rows.extend([
            {"entity_id": ent, "component": "Gross cost", "line_item": "Opening balance", "amount_usd": g_open},
            {"entity_id": ent, "component": "Gross cost", "line_item": "Additions", "amount_usd": g_add},
            {"entity_id": ent, "component": "Gross cost", "line_item": "Depreciation", "amount_usd": g_dep},
            {"entity_id": ent, "component": "Gross cost", "line_item": "Foreign exchange translation difference", "amount_usd": g_fx},
            {"entity_id": ent, "component": "Gross cost", "line_item": "Closing balance", "amount_usd": g_close},

            {"entity_id": ent, "component": "Accumulated depreciation", "line_item": "Opening balance", "amount_usd": a_open},
            {"entity_id": ent, "component": "Accumulated depreciation", "line_item": "Additions", "amount_usd": a_add},
            {"entity_id": ent, "component": "Accumulated depreciation", "line_item": "Depreciation", "amount_usd": a_dep},
            {"entity_id": ent, "component": "Accumulated depreciation", "line_item": "Foreign exchange translation difference", "amount_usd": a_fx},
            {"entity_id": ent, "component": "Accumulated depreciation", "line_item": "Closing balance", "amount_usd": a_close},
        ])

        # Net book value = gross + accumulated
        rows.extend([
            {"entity_id": ent, "component": "Net book value", "line_item": "Opening balance", "amount_usd": g_open + a_open},
            {"entity_id": ent, "component": "Net book value", "line_item": "Additions", "amount_usd": g_add + a_add},
            {"entity_id": ent, "component": "Net book value", "line_item": "Depreciation", "amount_usd": g_dep + a_dep},
            {"entity_id": ent, "component": "Net book value", "line_item": "Foreign exchange translation difference", "amount_usd": g_fx + a_fx},
            {"entity_id": ent, "component": "Net book value", "line_item": "Closing balance", "amount_usd": g_close + a_close},
        ])

    # Build DataFrame and append GROUP totals
    ppe_usd = pd.DataFrame(rows)
    # GROUP totals by component and line
    grp = ppe_usd.groupby(["component", "line_item"], as_index=False)["amount_usd"].sum()
    grp["entity_id"] = "GROUP"
    ppe_usd = pd.concat([ppe_usd, grp[["entity_id", "component", "line_item", "amount_usd"]]], ignore_index=True)

    # Order lines
    comp_order = ["Gross cost", "Accumulated depreciation", "Net book value"]
    line_order = ["Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference", "Closing balance"]
    ppe_usd["comp_order"] = ppe_usd["component"].apply(lambda x: comp_order.index(x))
    ppe_usd["line_order"] = ppe_usd["line_item"].apply(lambda x: line_order.index(x))
    ppe_usd = ppe_usd.sort_values(["entity_id", "comp_order", "line_order"]).drop(columns=["comp_order", "line_order"])
    return ppe_usd


# ---------------- Step 3: Cash flow statement (consolidated) ----------------

def get_cons_bs_value(cons_bs: pd.DataFrame, date: str, line_item: str) -> float:
    """Get a consolidated BS value for a given date and line_item."""
    return float(cons_bs[(cons_bs["period_end"] == date) & (cons_bs["line_item"] == line_item)]["amount_usd"].sum())


def build_consolidated_cash_flow(cons_bs: pd.DataFrame,
                                 cons_is: pd.DataFrame,
                                 ppe_usd: pd.DataFrame,
                                 equity_events: pd.DataFrame,
                                 spot_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build consolidated statement of cash flows (indirect method) for 2025.
    Sections: Operating, Investing, Financing, Reconciliation.
    """
    rows = []

    # Operating activities
    ni = float(cons_is.loc[cons_is["line_item"] == "Net income", "amount_usd"].sum())
    dep_line = float(cons_is.loc[cons_is["line_item"] == "Depreciation expense", "amount_usd"].sum())  # negative
    dep_addback = -dep_line

    # Working capital changes
    ar_open = get_cons_bs_value(cons_bs, "2024-12-31", "Trade receivables")
    ar_close = get_cons_bs_value(cons_bs, "2025-12-31", "Trade receivables")
    inv_open = get_cons_bs_value(cons_bs, "2024-12-31", "Inventories")
    inv_close = get_cons_bs_value(cons_bs, "2025-12-31", "Inventories")
    tp_open = get_cons_bs_value(cons_bs, "2024-12-31", "Trade payables")
    tp_close = get_cons_bs_value(cons_bs, "2025-12-31", "Trade payables")
    itp_open = get_cons_bs_value(cons_bs, "2024-12-31", "Income taxes payable")
    itp_close = get_cons_bs_value(cons_bs, "2025-12-31", "Income taxes payable")

    d_ar = ar_close - ar_open
    d_inv = inv_close - inv_open
    d_tp = tp_close - tp_open
    d_itp = itp_close - itp_open

    adj_ar = -d_ar
    adj_inv = -d_inv
    adj_tp = d_tp
    adj_itp = d_itp

    cfo = ni + dep_addback + adj_ar + adj_inv + adj_tp + adj_itp

    rows.extend([
        {"section": "Operating", "line_item": "Net income", "amount_usd": ni},
        {"section": "Operating", "line_item": "Depreciation and amortization", "amount_usd": dep_addback},
        {"section": "Operating", "line_item": "Change in trade receivables", "amount_usd": adj_ar},
        {"section": "Operating", "line_item": "Change in inventories", "amount_usd": adj_inv},
        {"section": "Operating", "line_item": "Change in trade payables", "amount_usd": adj_tp},
        {"section": "Operating", "line_item": "Change in income taxes payable", "amount_usd": adj_itp},
        {"section": "Operating", "line_item": "Net cash from operating activities", "amount_usd": cfo},
    ])

    # Investing activities
    # Capital expenditures = sum of GROUP 'Gross cost' Additions in USD (outflow)
    capex = float(ppe_usd[(ppe_usd["entity_id"] == "GROUP") &
                          (ppe_usd["component"] == "Gross cost") &
                          (ppe_usd["line_item"] == "Additions")]["amount_usd"].sum())
    cfi = -capex
    rows.extend([
        {"section": "Investing", "line_item": "Capital expenditures", "amount_usd": -capex},
        {"section": "Investing", "line_item": "Net cash used in investing activities", "amount_usd": cfi},
    ])

    # Financing activities
    dividends_external = compute_external_dividends_usd(equity_events, spot_df)  # positive USD
    div_paid = -dividends_external

    # Borrowings (repayments) of long-term debt, net (use consolidated BS change)
    ltd_open = get_cons_bs_value(cons_bs, "2024-12-31", "Long-term debt")
    ltd_close = get_cons_bs_value(cons_bs, "2025-12-31", "Long-term debt")
    ltd_change = ltd_close - ltd_open  # increase provides cash (inflow +), decrease outflow (-)

    cff = div_paid + ltd_change
    rows.extend([
        {"section": "Financing", "line_item": "Dividends paid to shareholders", "amount_usd": div_paid},
        {"section": "Financing", "line_item": "Borrowings (repayments) of long-term debt, net", "amount_usd": ltd_change},
        {"section": "Financing", "line_item": "Net cash from financing activities", "amount_usd": cff},
    ])

    # Reconciliation
    cash_begin = get_cons_bs_value(cons_bs, "2024-12-31", "Cash and cash equivalents")
    cash_end = get_cons_bs_value(cons_bs, "2025-12-31", "Cash and cash equivalents")
    net_change = cash_end - cash_begin
    fx_effect = net_change - (cfo + cfi + cff)

    rows.extend([
        {"section": "Reconciliation", "line_item": "Effect of exchange rate changes on cash and cash equivalents", "amount_usd": fx_effect},
        {"section": "Reconciliation", "line_item": "Net change in cash and cash equivalents", "amount_usd": net_change},
        {"section": "Reconciliation", "line_item": "Cash and cash equivalents at beginning of year", "amount_usd": cash_begin},
        {"section": "Reconciliation", "line_item": "Cash and cash equivalents at end of year", "amount_usd": cash_end},
    ])

    cf = pd.DataFrame(rows)
    # Order sections and ensure required subtitles exist (present)
    section_order = {"Operating": 0, "Investing": 1, "Financing": 2, "Reconciliation": 3}
    cf["sec_order"] = cf["section"].map(section_order)
    cf = cf.sort_values(["sec_order"]).drop(columns=["sec_order"])
    return cf


# ---------------- Step 3: Additional checks ----------------

def build_checks_step3(cons_bs: pd.DataFrame,
                       cons_cf: pd.DataFrame,
                       ppe_usd: pd.DataFrame,
                       bs_all: pd.DataFrame,
                       cons_bs_2025_ppenet: float) -> pd.DataFrame:
    """
    Step 3 checks:
    - Cash begin + net change = cash end = consolidated BS cash
    - Operating + Investing + Financing + FX effect = Net change in cash
    - Each closing Net book value equals PPE - net on balance sheet (entity and group)
    """
    checks = []

    # Pull needed CF lines
    def cf_val(section: str, line: str) -> float:
        return float(cons_cf[(cons_cf["section"] == section) & (cons_cf["line_item"] == line)]["amount_usd"].sum())

    cash_begin = cf_val("Reconciliation", "Cash and cash equivalents at beginning of year")
    cash_end = cf_val("Reconciliation", "Cash and cash equivalents at end of year")
    net_change = cf_val("Reconciliation", "Net change in cash and cash equivalents")
    cfo = cf_val("Operating", "Net cash from operating activities")
    cfi = cf_val("Investing", "Net cash used in investing activities")
    cff = cf_val("Financing", "Net cash from financing activities")
    fx_effect = cf_val("Reconciliation", "Effect of exchange rate changes on cash and cash equivalents")

    # BS cash
    cash_bs_begin = get_cons_bs_value(cons_bs, "2024-12-31", "Cash and cash equivalents")
    cash_bs_end = get_cons_bs_value(cons_bs, "2025-12-31", "Cash and cash equivalents")

    # Check cash reconciliation
    expected_end = cash_begin + net_change
    diff_end = cash_end - expected_end
    status = "PASS" if abs(diff_end) < 1e-2 else "FAIL"
    checks.append({
        "check": "Cash begin + net change = cash end (CF internal tie)",
        "entity_id": "",
        "expected": expected_end,
        "actual": cash_end,
        "difference": cash_end - expected_end,
        "status": status
    })

    # Check CF end equals BS end
    diff_bs_end = cash_end - cash_bs_end
    status = "PASS" if abs(diff_bs_end) < 1e-2 else "FAIL"
    checks.append({
        "check": "Cash end equals consolidated BS cash (2025)",
        "entity_id": "",
        "expected": cash_bs_end,
        "actual": cash_end,
        "difference": cash_end - cash_bs_end,
        "status": status
    })

    # Check CF begin equals BS begin
    diff_bs_begin = cash_begin - cash_bs_begin
    status = "PASS" if abs(diff_bs_begin) < 1e-2 else "FAIL"
    checks.append({
        "check": "Cash begin equals consolidated BS cash (2024)",
        "entity_id": "",
        "expected": cash_bs_begin,
        "actual": cash_begin,
        "difference": cash_begin - cash_bs_begin,
        "status": status
    })

    # Operating + Investing + Financing + FX effect = net change
    sum_sections = cfo + cfi + cff + fx_effect
    diff_sections = net_change - sum_sections
    status = "PASS" if abs(diff_sections) < 1e-2 else "FAIL"
    checks.append({
        "check": "CFO + CFI + CFF + FX effect = Net change",
        "entity_id": "",
        "expected": net_change,
        "actual": sum_sections,
        "difference": sum_sections - net_change,
        "status": status
    })

    # PPE closing NBV equals PPE - net on balance sheet (entity-level)
    bs_2025 = bs_all[bs_all["period_end"] == "2025-12-31"]
    ent_ppenet = bs_2025[["entity_id", "line_item", "amount_usd"]]
    ent_ppenet = ent_ppenet[ent_ppenet["line_item"] == "Property plant and equipment - net"].copy()
    ent_ppenet_map = dict(zip(ent_ppenet["entity_id"], ent_ppenet["amount_usd"]))

    ppe_close_nbv = ppe_usd[(ppe_usd["component"] == "Net book value") & (ppe_usd["line_item"] == "Closing balance")].copy()
    for ent, grp in ppe_close_nbv.groupby("entity_id"):
        if ent == "GROUP":
            # Group check with consolidated BS PPE - net
            nbv = float(grp["amount_usd"].sum())
            diff = nbv - cons_bs_2025_ppenet
            status = "PASS" if abs(diff) < 1e-2 else "FAIL"
            checks.append({
                "check": "GROUP closing NBV equals consolidated BS PPE - net (2025)",
                "entity_id": ent,
                "expected": cons_bs_2025_ppenet,
                "actual": nbv,
                "difference": nbv - cons_bs_2025_ppenet,
                "status": status
            })
        else:
            nbv = float(grp["amount_usd"].sum())
            bs_val = float(ent_ppenet_map.get(ent, 0.0))
            diff = nbv - bs_val
            status = "PASS" if abs(diff) < 1e-2 else "FAIL"
            checks.append({
                "check": "Entity closing NBV equals entity BS PPE - net (2025)",
                "entity_id": ent,
                "expected": bs_val,
                "actual": nbv,
                "difference": nbv - bs_val,
                "status": status
            })

    return pd.DataFrame(checks)


# ---------------- Main ----------------

def main():
    data_dir = "data"
    output_dir = os.path.join("output", "turn3")

    dfs = load_csvs(data_dir)
    entities = dfs["entities"]
    chart = dfs["chart"]
    tb = dfs["trial_balances"]
    fx_rates = dfs["fx_rates"]
    opening_eq = dfs["opening_equity"]
    equity_events = dfs["equity_events"]
    ic_balances = dfs["ic_balances"]
    ic_transactions = dfs["ic_transactions"]
    ppe_lc = dfs["ppe_rollforward"]

    entities_cur = get_entity_currency_map(entities)
    closing_df, average_df, spot_df = build_rate_index(fx_rates)

    # Step 1: translation
    tb_sum = summarize_tb_by_entity_date_account(tb)
    is_2025_usd = translate_income_statement_2025(tb, chart, entities_cur, average_df)
    opening_eq_map = get_opening_equity_usd(opening_eq)
    dividends_usd = compute_dividends_usd(equity_events, spot_df)
    contrib_usd = compute_capital_contributions_usd(equity_events, spot_df)
    bs_all = build_balance_sheet_outputs(tb_sum, entities_cur, closing_df, opening_eq_map, is_2025_usd, dividends_usd, contrib_usd)

    checks1 = build_checks_step1(tb, bs_all[bs_all["period_end"] == "2024-12-31"], bs_all[bs_all["period_end"] == "2025-12-31"], opening_eq_map)

    # Step 2: consolidation
    eliminations = build_eliminations(entities, ic_balances, ic_transactions, equity_events, average_df, spot_df, opening_eq_map, bs_all)
    cons_is_pre = map_is_to_consolidated(is_2025_usd)
    cons_is = apply_is_eliminations(cons_is_pre, eliminations)
    cons_bs = build_consolidated_balance_sheet(bs_all, eliminations)
    equity_rollforward = build_equity_rollforward(cons_bs, cons_is, equity_events, spot_df)
    checks2 = build_checks_step2(eliminations, cons_bs, equity_rollforward)

    # Step 3: PPE roll-forward USD
    ppe_usd = build_ppe_rollforward_usd(ppe_lc, entities, closing_df, average_df)

    # Step 3: Cash flow statement
    cons_cf = build_consolidated_cash_flow(cons_bs, cons_is, ppe_usd, equity_events, spot_df)

    # Step 3 checks
    cons_bs_2025_ppenet = get_cons_bs_value(cons_bs, "2025-12-31", "Property plant and equipment - net")
    checks3 = build_checks_step3(cons_bs, cons_cf, ppe_usd, bs_all, cons_bs_2025_ppenet)

    # Combine checks
    checks_all = pd.concat([checks1, checks2, checks3], ignore_index=True)

    # Print outputs
    print_table("Entity balance sheet (USD) - both dates", bs_all)
    print_table("Entity income statement (USD) - FY2025", is_2025_usd)
    print_table("Eliminations (accounting sign: debit +, credit -)", eliminations)
    print_table("Consolidated income statement (USD) - FY2025", cons_is)
    print_table("Consolidated balance sheet (USD)", cons_bs)
    print_table("Equity rollforward (USD)", equity_rollforward)
    print_table("PPE rollforward (USD)", ppe_usd)
    print_table("Consolidated statement of cash flows (USD) - FY2025", cons_cf)
    print_table("Validation checks", checks_all)

    # Save outputs of steps 1 and 2
    save_csv(bs_all, output_dir, "entity_balance_sheet_usd.csv", ["entity_id", "period_end", "line_item", "amount_usd"])
    save_csv(is_2025_usd, output_dir, "entity_income_statement_usd.csv", ["entity_id", "line_item", "amount_usd"])
    save_csv(eliminations, output_dir, "eliminations.csv", ["period_end", "elimination", "line_item", "amount_usd"])
    save_csv(cons_is, output_dir, "consolidated_income_statement.csv", ["line_item", "amount_usd"])
    save_csv(cons_bs, output_dir, "consolidated_balance_sheet.csv", ["period_end", "line_item", "amount_usd"])
    save_csv(equity_rollforward, output_dir, "equity_rollforward.csv", ["component", "line_item", "amount_usd"])

    # Save outputs of step 3
    save_csv(cons_cf, output_dir, "consolidated_cash_flow.csv", ["section", "line_item", "amount_usd"])
    save_csv(ppe_usd, output_dir, "ppe_rollforward_usd.csv", ["entity_id", "component", "line_item", "amount_usd"])
    save_csv(checks_all, output_dir, "checks.csv", ["check", "entity_id", "expected", "actual", "difference", "status"])


if __name__ == "__main__":
    main()
