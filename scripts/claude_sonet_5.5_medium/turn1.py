"""Meridian Table Foods - FY2025 close, step 1: translation into USD (ASC 830-30, current-rate method)."""

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path("data")
OUT_DIR = Path("output") / "turn1"
TOL = 0.01  # USD tolerance for PASS/FAIL

# Mapping of balance-sheet line items to chart-of-accounts ids (structure, not input data).
ASSET_LINES = [
    ("Cash and cash equivalents", (1000,)),
    ("Trade receivables", (1100,)),
    ("Inventories", (1200,)),
    ("Property plant and equipment - net", (1500, 1510)),
    ("Investment in subsidiaries", (1600,)),
    ("Intercompany loan receivable", (1700,)),
]
LIABILITY_LINES = [
    ("Trade payables", (2000,)),
    ("Income taxes payable", (2100,)),
    ("Long-term debt", (2500,)),
    ("Intercompany loan payable", (2700,)),
]
LINE_ORDER = (
    [n for n, _ in ASSET_LINES]
    + ["Total assets"]
    + [n for n, _ in LIABILITY_LINES]
    + ["Total liabilities", "Share capital", "Retained earnings",
       "Cumulative translation adjustment", "Total equity", "Total liabilities and equity"]
)
PPE_COMPONENT_ACCOUNT = {"GROSS": 1500, "ACCUMULATED_DEPRECIATION": 1510}
EVENT_SIGN = {"CAPITAL_CONTRIBUTION": 1.0, "DIVIDEND": -1.0}


def load_inputs(data_dir: Path) -> dict:
    """Read all original CSV input files from the data folder."""
    names = {
        "entities": "data_entities.csv",
        "coa": "data_chart_of_accounts.csv",
        "tb": "data_trial_balances.csv",
        "fx": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "events": "data_equity_events.csv",
        "ic_bal": "data_intercompany_balances.csv",
        "ic_tx": "data_intercompany_transactions.csv",
        "ppe": "data_ppe_rollforward_lc.csv",
    }
    return {k: pd.read_csv(data_dir / v, encoding="utf-8") for k, v in names.items()}


def rate_lookup(fx: pd.DataFrame, currency: str, rate_type: str, rate_date: str) -> float:
    """Return the USD-per-unit rate for a currency, rate type and date (exactly one match required)."""
    m = fx[(fx["currency"] == currency) & (fx["rate_type"] == rate_type) & (fx["rate_date"] == rate_date)]
    if len(m) != 1:
        raise ValueError(f"Expected exactly one {rate_type} rate for {currency} on {rate_date}, found {len(m)}")
    return float(m["usd_per_unit"].iloc[0])


def translate_trial_balances(tb: pd.DataFrame, coa: pd.DataFrame, fx: pd.DataFrame) -> pd.DataFrame:
    """Translate every trial balance line: BS at closing rate, IS at the average rate."""
    df = tb.merge(coa[["account_id", "account_type", "statement"]], on="account_id",
                  how="left", validate="many_to_one")
    if df["statement"].isna().any():
        raise ValueError("Trial balance contains accounts missing from the chart of accounts")
    df["rate_type"] = np.where(df["statement"] == "IS", "AVERAGE", "CLOSING")
    combos = df[["currency", "period_end", "rate_type"]].drop_duplicates().copy()
    combos["rate"] = [rate_lookup(fx, c, t, p)
                      for c, p, t in zip(combos["currency"], combos["period_end"], combos["rate_type"])]
    df = df.merge(combos, on=["currency", "period_end", "rate_type"], how="left")
    df["amount_usd"] = df["amount_lc"] * df["rate"]
    return df


def translate_events(events: pd.DataFrame, fx: pd.DataFrame, closing_date: str) -> pd.DataFrame:
    """Translate dividends and capital contributions at the spot rate of the event date."""
    ev = events.copy()
    unknown = set(ev["event_type"]) - set(EVENT_SIGN)
    if unknown:
        raise ValueError(f"Unknown event types: {unknown}")
    ev["spot"] = [rate_lookup(fx, c, "SPOT", d) for c, d in zip(ev["currency"], ev["event_date"])]
    ev["close"] = [rate_lookup(fx, c, "CLOSING", closing_date) for c in ev["currency"]]
    ev["amount_usd"] = ev["amount"] * ev["spot"]
    ev["sign"] = ev["event_type"].map(EVENT_SIGN)
    # Effect on CTA (credit positive) of translating the event at closing instead of spot rate.
    ev["cta_effect"] = ev["sign"] * ev["amount"] * (ev["close"] - ev["spot"])
    return ev


def sum_events(ev: pd.DataFrame, event_type: str, col: str, entity_ids: list) -> pd.Series:
    """Sum an event column by entity for one event type, with zero for entities without events."""
    s = ev[ev["event_type"] == event_type].groupby("entity_id")[col].sum()
    return s.reindex(entity_ids).fillna(0.0)


def net_income_by_entity(tbusd: pd.DataFrame, value_col: str, closing_date: str, entity_ids: list) -> pd.Series:
    """Net income (credit positive) per entity from the open income-statement accounts."""
    m = (tbusd["statement"] == "IS") & (tbusd["period_end"] == closing_date)
    return (-tbusd[m].groupby("entity_id")[value_col].sum()).reindex(entity_ids).fillna(0.0)


def build_equity(oe: pd.DataFrame, ev: pd.DataFrame, ni_usd: pd.Series,
                 opening_date: str, closing_date: str, entity_ids: list) -> pd.DataFrame:
    """Translated share capital and retained earnings (positive = credit) at both dates."""
    p = (oe[oe["as_of"] == opening_date]
         .pivot_table(index="entity_id", columns="component", values="amount_usd", aggfunc="sum")
         .reindex(entity_ids))
    sc_open, re_open = -p["SHARE_CAPITAL"], -p["RETAINED_EARNINGS"]
    contrib = sum_events(ev, "CAPITAL_CONTRIBUTION", "amount_usd", entity_ids)
    div = sum_events(ev, "DIVIDEND", "amount_usd", entity_ids)
    frames = []
    for date, sc, re_ in [(opening_date, sc_open, re_open),
                          (closing_date, sc_open + contrib, re_open + ni_usd - div)]:
        frames.append(pd.DataFrame({"entity_id": entity_ids, "period_end": date,
                                    "share_capital": sc.values, "retained_earnings": re_.values}))
    return pd.concat(frames, ignore_index=True)


def sum_accounts(row: pd.Series, ids: tuple) -> float:
    """Sum the translated debit-positive amounts of the given accounts (missing = 0)."""
    return float(sum(row.get(i, 0.0) for i in ids))


def balance_sheet_lines(row: pd.Series, share_capital: float, retained: float) -> list:
    """Build the ordered balance-sheet lines for one entity and date; CTA balances equity to net assets."""
    assets = [(n, sum_accounts(row, ids)) for n, ids in ASSET_LINES]
    liabs = [(n, -sum_accounts(row, ids)) for n, ids in LIABILITY_LINES]
    total_assets = sum(v for _, v in assets)
    total_liab = sum(v for _, v in liabs)
    cta = total_assets - total_liab - share_capital - retained
    total_equity = share_capital + retained + cta
    return (assets + [("Total assets", total_assets)] + liabs
            + [("Total liabilities", total_liab), ("Share capital", share_capital),
               ("Retained earnings", retained), ("Cumulative translation adjustment", cta),
               ("Total equity", total_equity), ("Total liabilities and equity", total_liab + total_equity)])


def build_balance_sheet(tbusd: pd.DataFrame, equity: pd.DataFrame, entity_ids: list,
                        dates: list) -> pd.DataFrame:
    """Translated balance sheets (after closing) for every entity and date."""
    bs_rows = tbusd[tbusd["account_type"].isin(["ASSET", "LIABILITY"])]
    pv = bs_rows.pivot_table(index=["entity_id", "period_end"], columns="account_id",
                             values="amount_usd", aggfunc="sum", fill_value=0.0)
    eq = equity.set_index(["entity_id", "period_end"])
    out = []
    for ent in entity_ids:
        for pe in dates:
            lines = balance_sheet_lines(pv.loc[(ent, pe)], float(eq.loc[(ent, pe), "share_capital"]),
                                        float(eq.loc[(ent, pe), "retained_earnings"]))
            out += [{"entity_id": ent, "period_end": pe, "line_item": n, "amount_usd": v} for n, v in lines]
    return pd.DataFrame(out)


def build_income_statement(tbusd: pd.DataFrame, coa: pd.DataFrame, closing_date: str,
                           entity_ids: list) -> pd.DataFrame:
    """Translated 2025 income statement: every IS account per entity plus Net income."""
    is_acc = coa[coa["statement"] == "IS"].sort_values("account_id")
    cur = tbusd[(tbusd["statement"] == "IS") & (tbusd["period_end"] == closing_date)]
    p = (cur.pivot_table(index="entity_id", columns="account_id", values="amount_usd", aggfunc="sum")
         .reindex(index=entity_ids, columns=is_acc["account_id"]).fillna(0.0))
    rows = []
    for ent in entity_ids:
        total = 0.0
        for acc in is_acc.itertuples():
            amt = -float(p.at[ent, acc.account_id])  # revenues/gains positive, expenses/losses negative
            total += amt
            rows.append({"entity_id": ent, "line_item": acc.account_name, "amount_usd": amt})
        rows.append({"entity_id": ent, "line_item": "Net income", "amount_usd": total})
    return pd.DataFrame(rows)


def check_row(check: str, entity_id: str, expected: float, actual: float) -> dict:
    """Create one validation-check record."""
    diff = float(actual) - float(expected)
    return {"check": check, "entity_id": entity_id, "expected": float(expected), "actual": float(actual),
            "difference": diff, "status": "PASS" if abs(diff) <= TOL else "FAIL"}


def bs_value(bs: pd.DataFrame, entity_id: str, period_end: str, item: str) -> float:
    """Look up one translated balance-sheet amount."""
    m = bs[(bs["entity_id"] == entity_id) & (bs["period_end"] == period_end) & (bs["line_item"] == item)]
    return float(m["amount_usd"].iloc[0])


def checks_trial_balances(d: dict) -> list:
    """Trial balances sum to zero; TB currency equals functional currency."""
    rows = []
    sums = d["tb"].groupby(["entity_id", "period_end"])["amount_lc"].sum()
    for (ent, pe), v in sums.items():
        rows.append(check_row(f"Trial balance sums to zero ({pe})", ent, 0.0, float(v)))
    m = d["tb"].merge(d["entities"][["entity_id", "functional_currency"]], on="entity_id")
    bad = (m["currency"] != m["functional_currency"]).groupby(m["entity_id"]).sum()
    for ent, v in bad.items():
        rows.append(check_row("Trial balance lines not in functional currency (count)", ent, 0.0, float(v)))
    return rows


def checks_balance_sheet(d: dict, bs: pd.DataFrame, entity_ids: list, dates: list) -> list:
    """Balance-sheet balancing and CTA reconciliation to last year's reported CTA."""
    rows = []
    for ent in entity_ids:
        for pe in dates:
            rows.append(check_row(f"Translated balance sheet balances ({pe})", ent,
                                  bs_value(bs, ent, pe, "Total liabilities and equity"),
                                  bs_value(bs, ent, pe, "Total assets")))
    oe = d["opening_equity"]
    cta_file = -oe[oe["component"] == "CTA"].set_index("entity_id")["amount_usd"]
    for ent in entity_ids:
        rows.append(check_row(f"CTA {dates[0]} equals CTA in opening translated equity file", ent,
                              cta_file[ent], bs_value(bs, ent, dates[0], "Cumulative translation adjustment")))
    for ent in d["entities"].loc[d["entities"]["functional_currency"] == "USD", "entity_id"]:
        rows.append(check_row(f"CTA of USD-functional entity is zero ({dates[1]})", ent, 0.0,
                              bs_value(bs, ent, dates[1], "Cumulative translation adjustment")))
    return rows


def checks_cta_rollforward(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, bs: pd.DataFrame,
                           entity_ids: list, dates: list) -> list:
    """Independent CTA roll-forward: opening NA x rate change + NI x (closing-avg) + event effects."""
    fx, ent_df = d["fx"], d["entities"].set_index("entity_id")
    oe = d["opening_equity"]
    cta_open = -oe[oe["component"] == "CTA"].set_index("entity_id")["amount_usd"]
    na = (tbusd[tbusd["account_type"].isin(["ASSET", "LIABILITY"])]
          .groupby(["entity_id", "period_end"])["amount_lc"].sum())
    ni_lc = net_income_by_entity(tbusd, "amount_lc", dates[1], entity_ids)
    effects = ev.groupby("entity_id")["cta_effect"].sum().reindex(entity_ids).fillna(0.0)
    rows = []
    for ent in entity_ids:
        cur = ent_df.at[ent, "functional_currency"]
        ro = rate_lookup(fx, cur, "CLOSING", dates[0])
        rc = rate_lookup(fx, cur, "CLOSING", dates[1])
        ra = rate_lookup(fx, cur, "AVERAGE", dates[1])
        expected = (cta_open[ent] + na[(ent, dates[0])] * (rc - ro) + ni_lc[ent] * (rc - ra) + effects[ent])
        rows.append(check_row(f"CTA {dates[1]} equals independent roll-forward", ent, expected,
                              bs_value(bs, ent, dates[1], "Cumulative translation adjustment")))
    return rows


def checks_equity_events(d: dict, ev: pd.DataFrame, entity_ids: list, dates: list) -> list:
    """Equity events in local currency agree with trial-balance accounts 3150 and 3000."""
    tb = d["tb"]
    rows = []
    div_tb = (tb[(tb["account_id"] == 3150) & (tb["period_end"] == dates[1])]
              .groupby("entity_id")["amount_lc"].sum().reindex(entity_ids).fillna(0.0))
    div_ev = sum_events(ev, "DIVIDEND", "amount", entity_ids)
    sc = tb[tb["account_id"] == 3000].pivot_table(index="entity_id", columns="period_end",
                                                  values="amount_lc", aggfunc="sum").reindex(entity_ids)
    contrib_tb = -(sc[dates[1]] - sc[dates[0]])
    contrib_ev = sum_events(ev, "CAPITAL_CONTRIBUTION", "amount", entity_ids)
    for ent in entity_ids:
        rows.append(check_row("Dividends in events file = TB account 3150 (LC)", ent, div_ev[ent], div_tb[ent]))
        rows.append(check_row("Capital contributions in events file = change in TB account 3000 (LC)",
                              ent, contrib_ev[ent], contrib_tb[ent]))
    return rows


def checks_ppe_and_intercompany(d: dict, bs: pd.DataFrame) -> list:
    """PP&E sub-ledger closing balances vs TB, and intercompany loan balances vs translated balance sheets."""
    rows = []
    pc = d["ppe"][d["ppe"]["movement"] == "CLOSING"].copy()
    pc["account_id"] = pc["component"].map(PPE_COMPONENT_ACCOUNT)
    m = pc.merge(d["tb"][["entity_id", "period_end", "account_id", "amount_lc"]],
                 on=["entity_id", "period_end", "account_id"], how="left", suffixes=("_ppe", "_tb"))
    for r in m.itertuples():
        actual = 0.0 if pd.isna(r.amount_lc_tb) else r.amount_lc_tb
        rows.append(check_row(f"PP&E sub-ledger closing {r.component} = TB account {r.account_id} (LC)",
                              r.entity_id, r.amount_lc_ppe, actual))
    for r in d["ic_bal"].itertuples():
        exp = r.amount * rate_lookup(d["fx"], r.denomination_currency, "CLOSING", r.as_of)
        rows.append(check_row(f"IC loan {r.as_of}: creditor receivable in USD = loan amount",
                              r.creditor_entity_id, exp,
                              bs_value(bs, r.creditor_entity_id, r.as_of, "Intercompany loan receivable")))
        rows.append(check_row(f"IC loan {r.as_of}: debtor payable in USD = loan amount",
                              r.debtor_entity_id, exp,
                              bs_value(bs, r.debtor_entity_id, r.as_of, "Intercompany loan payable")))
    return rows


def build_checks(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, bs: pd.DataFrame,
                 entity_ids: list, dates: list) -> pd.DataFrame:
    """Assemble all validation checks into one table."""
    rows = (checks_trial_balances(d)
            + checks_balance_sheet(d, bs, entity_ids, dates)
            + checks_cta_rollforward(d, tbusd, ev, bs, entity_ids, dates)
            + checks_equity_events(d, ev, entity_ids, dates)
            + checks_ppe_and_intercompany(d, bs))
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


def fmt_num(v: float) -> str:
    """Format a number for terminal display."""
    return f"{v:,.2f}"


def print_table(title: str, df: pd.DataFrame) -> None:
    """Print a clearly titled table."""
    print(f"\n{title}\n{'-' * len(title)}")
    print(df.to_string(index=False, float_format=fmt_num))


def wide(df: pd.DataFrame, order: list, entity_ids: list) -> pd.DataFrame:
    """Pivot a long entity table to line items x entities for terminal display."""
    w = df.pivot(index="line_item", columns="entity_id", values="amount_usd")
    return w.reindex(index=order, columns=entity_ids).rename_axis(columns=None).reset_index()


def clean_numbers(df: pd.DataFrame) -> pd.DataFrame:
    """Round numeric columns to 6 decimals and remove negative zeros."""
    out = df.copy()
    for c in out.select_dtypes(include="number").columns:
        out[c] = np.round(out[c].astype(float), 6) + 0.0
    return out


def save_table(df: pd.DataFrame, name: str) -> None:
    """Save a table as CSV in the output folder (plain numbers, no separators)."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean_numbers(df).to_csv(OUT_DIR / name, index=False, float_format="%.6f", encoding="utf-8")


def main() -> None:
    """Run the translation, print results and checks, and save the output files."""
    d = load_inputs(DATA_DIR)
    entity_ids = list(d["entities"]["entity_id"])
    opening_date, closing_date = d["tb"]["period_end"].min(), d["tb"]["period_end"].max()
    dates = [opening_date, closing_date]

    tbusd = translate_trial_balances(d["tb"], d["coa"], d["fx"])
    ev = translate_events(d["events"], d["fx"], closing_date)
    ni_usd = net_income_by_entity(tbusd, "amount_usd", closing_date, entity_ids)
    equity = build_equity(d["opening_equity"], ev, ni_usd, opening_date, closing_date, entity_ids)

    bs = build_balance_sheet(tbusd, equity, entity_ids, dates)
    is_df = build_income_statement(tbusd, d["coa"], closing_date, entity_ids)
    checks = build_checks(d, tbusd, ev, bs, entity_ids, dates)

    for pe in dates:
        suffix = "post-closing" if pe == opening_date else "after closing of net income and dividends"
        print_table(f"Translated balance sheet (USD) at {pe} - {suffix}",
                    wide(bs[bs["period_end"] == pe], LINE_ORDER, entity_ids))
    is_order = list(dict.fromkeys(is_df["line_item"]))
    print_table(f"Translated income statement FY{closing_date[:4]} (USD)", wide(is_df, is_order, entity_ids))
    print_table("Validation checks", checks)
    print(f"\nChecks passed: {(checks['status'] == 'PASS').sum()} / {len(checks)}")

    save_table(bs, "entity_balance_sheet_usd.csv")
    save_table(is_df, "entity_income_statement_usd.csv")
    save_table(checks, "checks.csv")
    print(f"\nFiles written to {OUT_DIR}/")


if __name__ == "__main__":
    main()
