"""
FY2025 Year-End Close and Consolidation - Step 1: Trial Balance Translation
Meridian Table Foods (US GAAP in USD)

Translates each entity's trial balances into USD under ASC 830-30 (current-rate method).
Produces translated balance sheets (2024-12-31 and 2025-12-31), translated 2025
income statements, and validation checks.
"""

import os
from typing import Dict, List, Tuple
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

        # Merge active IS accounts from trial balance
        ent_is = ent_tb.merge(is_coa, on="account_id").sort_values("account_id")

        net_income = 0.0
        for _, row in ent_is.iterrows():
            # In trial balance: debits (expenses) are positive, credits (revenues) are negative.
            # In income statement presentation: revenues are positive, expenses are negative.
            amount_usd = -float(row["amount_lc"]) * avg_rate
            # Eliminate negative zero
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
        # Opening equity in USD from file (credits negative, debits positive)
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

            # Map account_id to amount_lc
            tb_map = sub_tb.set_index("account_id")["amount_lc"].to_dict()

            # Assets (debit in TB -> positive presentation)
            cash = tb_map.get(1000, 0.0) * closing_rate
            trade_rec = tb_map.get(1100, 0.0) * closing_rate
            inv = tb_map.get(1200, 0.0) * closing_rate
            ppe_gross = tb_map.get(1500, 0.0)
            ppe_acc_dep = tb_map.get(1510, 0.0)
            ppe_net = (ppe_gross + ppe_acc_dep) * closing_rate
            inv_subs = tb_map.get(1600, 0.0) * closing_rate
            ic_loan_rec = tb_map.get(1700, 0.0) * closing_rate

            total_assets = cash + trade_rec + inv + ppe_net + inv_subs + ic_loan_rec

            # Liabilities (credit in TB -> positive presentation)
            trade_pay = -tb_map.get(2000, 0.0) * closing_rate
            taxes_pay = -tb_map.get(2100, 0.0) * closing_rate
            lt_debt = -tb_map.get(2500, 0.0) * closing_rate
            ic_loan_pay = -tb_map.get(2700, 0.0) * closing_rate

            total_liabilities = trade_pay + taxes_pay + lt_debt + ic_loan_pay

            # Translated Net Assets in USD
            net_assets_usd = total_assets - total_liabilities

            # Equity
            if period == "2024-12-31":
                sc_usd = open_sc_usd
                re_usd = open_re_usd
            else:
                # 2025 Capital contributions in USD
                cc_events = equity_events_df[
                    (equity_events_df["entity_id"] == entity_id)
                    & (equity_events_df["event_type"] == "CAPITAL_CONTRIBUTION")
                ]
                cc_usd = 0.0
                for _, ev in cc_events.iterrows():
                    ev_spot = get_spot_rate(fx_df, ev["currency"], ev["event_date"])
                    cc_usd += float(ev["amount"]) * ev_spot
                sc_usd = open_sc_usd + cc_usd

                # 2025 Dividends in USD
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

            # CTA: Amount that makes translated equity equal translated net assets
            # Total equity = Share capital + Retained earnings + CTA = Net assets
            # Debit (loss) CTA is negative
            cta = net_assets_usd - (sc_usd + re_usd)
            if abs(cta) < 1e-9:
                cta = 0.0

            total_equity = sc_usd + re_usd + cta
            total_liab_and_eq = total_liabilities + total_equity

            # Map line items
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


def run_checks(
    tb_df: pd.DataFrame,
    bs_df: pd.DataFrame,
    opening_equity_df: pd.DataFrame,
    entity_order: List[str],
) -> pd.DataFrame:
    """
    Run validation checks:
    1. Every trial balance sums to zero (2024-12-31 and 2025-12-31).
    2. Every translated balance sheet balances at both dates (Total assets = Total liabilities and equity).
    3. The 2024-12-31 computed CTA equals the CTA in data_opening_translated_equity.csv.
    """
    check_rows = []

    # 1. Trial balance zero-sum checks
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

    # 2. Translated balance sheet balances checks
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

    # 3. 2024-12-31 CTA equals opening translated equity file
    # Note: in data_opening_translated_equity.csv, debits are positive (loss CTA is positive).
    # On balance sheet, debit (loss) CTA is negative.
    # Therefore, computed CTA in debit convention equals -BS_CTA.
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

    return pd.DataFrame(check_rows)


def save_dataframe_to_csv(df: pd.DataFrame, filepath: str) -> None:
    """Save a DataFrame to CSV with plain numbers, no thousands separators, and at least 2 decimals."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False, float_format="%.2f")


def print_section_table(title: str, df: pd.DataFrame) -> None:
    """Print a clearly titled formatted table to the terminal without tabulate."""
    print("\n" + "=" * 90)
    print(f" {title}")
    print("=" * 90)

    # Format numbers with commas for clean terminal reading
    display_df = df.copy()
    for col in display_df.select_dtypes(include=[np.number]).columns:
        display_df[col] = display_df[col].apply(lambda x: f"{x:,.2f}")

    print(display_df.to_string(index=False))
    print("=" * 90)


def main() -> None:
    """Execute the translation process, validation checks, display, and export."""
    # 1. Load data
    data = load_input_data("data")
    entity_order = data["entities"]["entity_id"].tolist()

    # 2. Translate Income Statement
    is_df = translate_income_statement(
        tb_df=data["trial_balances"],
        coa_df=data["chart_of_accounts"],
        fx_df=data["fx_rates"],
        entity_order=entity_order,
    )

    # Extract net income map for closing into retained earnings
    net_income_rows = is_df[is_df["line_item"] == "Net income"]
    net_income_map = net_income_rows.set_index("entity_id")["amount_usd"].to_dict()

    # 3. Translate Balance Sheet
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

    # 4. Validation Checks
    checks_df = run_checks(
        tb_df=data["trial_balances"],
        bs_df=bs_df,
        opening_equity_df=data["opening_equity"],
        entity_order=entity_order,
    )

    # 5. Print results to terminal
    print_section_table(
        "TRANSLATED BALANCE SHEET IN USD (entity_balance_sheet_usd)", bs_df
    )
    print_section_table(
        "TRANSLATED 2025 INCOME STATEMENT IN USD (entity_income_statement_usd)", is_df
    )
    print_section_table("VALIDATION CHECKS (checks)", checks_df)

    # 6. Save outputs to output/turn1/
    output_dir = os.path.join("output", "turn1")
    save_dataframe_to_csv(bs_df, os.path.join(output_dir, "entity_balance_sheet_usd.csv"))
    save_dataframe_to_csv(is_df, os.path.join(output_dir, "entity_income_statement_usd.csv"))
    save_dataframe_to_csv(checks_df, os.path.join(output_dir, "checks.csv"))

    print(f"\nAll output files successfully saved to: {output_dir}")


if __name__ == "__main__":
    main()
