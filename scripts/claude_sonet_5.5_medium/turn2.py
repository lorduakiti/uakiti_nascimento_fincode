"""Meridian Table Foods - FY2025 close, steps 1-2: translation into USD (ASC 830-30) and consolidation (ASC 810)."""

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path("data")
OUT_DIR = Path("output") / "turn2"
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

# Account ids used by the eliminations.
ACC_INVESTMENT, ACC_IC_RECEIVABLE, ACC_IC_PAYABLE = 1600, 1700, 2700
ACC_SHARE_CAPITAL, ACC_DIVIDENDS = 3000, 3150
ACC_REV_IC, ACC_COGS = 4100, 5000
ACC_INT_INC_IC, ACC_INT_EXP_IC, ACC_DIV_INC_IC = 7000, 7110, 7300

ELIM_LOAN = "1. Intercompany loan"
ELIM_INTEREST = "2. Intercompany interest"
ELIM_SALES = "3. Intercompany sales of goods"
ELIM_DIVIDENDS = "4. Intercompany dividends"
ELIM_INVESTMENT = "5. Investment in subsidiaries"

# Consolidated income statement: line item -> income-statement accounts.
CONS_IS_LINES = [
    ("Revenue", (4000, 4100)),
    ("Cost of goods sold", (5000,)),
    ("Selling general and administrative expenses", (6000,)),
    ("Depreciation expense", (6100,)),
    ("Interest expense", (7000, 7100, 7110)),
    ("Foreign exchange transaction gain (loss)", (7200,)),
    ("Income tax expense", (8000,)),
]
CONS_BS_ITEMS = [
    "Cash and cash equivalents", "Trade receivables", "Inventories", "Property plant and equipment - net",
    "Total assets", "Trade payables", "Income taxes payable", "Long-term debt", "Total liabilities",
    "Share capital", "Retained earnings", "Accumulated other comprehensive income", "Total equity",
    "Total liabilities and equity",
]
EQUITY_COMPONENTS = ["Share capital", "Retained earnings", "Accumulated other comprehensive income",
                     "Total equity"]
ROLL_LINES = ["Opening balance", "Net income", "Dividends declared", "Other comprehensive income",
              "Closing balance"]


# ----------------------------------------------------------------------------------------------
# Step 1: translation into USD
# ----------------------------------------------------------------------------------------------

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
    m = (bs["entity_id"] == entity_id) & (bs["period_end"] == period_end) & (bs["line_item"] == item)
    return float(bs.loc[m, "amount_usd"].iloc[0])


def opening_cta(d: dict, entity_ids: list) -> pd.Series:
    """Opening CTA per entity from last year's translated equity (credit positive, debit negative)."""
    oe = d["opening_equity"]
    return (-oe[oe["component"] == "CTA"].set_index("entity_id")["amount_usd"]).reindex(entity_ids)


def expected_cta_close(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, entity_ids: list,
                       dates: list) -> pd.Series:
    """Independent CTA roll-forward: opening CTA + NA x rate change + NI x (closing-avg) + event effects."""
    fx, ent_df = d["fx"], d["entities"].set_index("entity_id")
    cta_open = opening_cta(d, entity_ids)
    na = (tbusd[tbusd["account_type"].isin(["ASSET", "LIABILITY"])]
          .groupby(["entity_id", "period_end"])["amount_lc"].sum())
    ni_lc = net_income_by_entity(tbusd, "amount_lc", dates[1], entity_ids)
    effects = ev.groupby("entity_id")["cta_effect"].sum().reindex(entity_ids).fillna(0.0)
    vals = {}
    for ent in entity_ids:
        cur = ent_df.at[ent, "functional_currency"]
        ro = rate_lookup(fx, cur, "CLOSING", dates[0])
        rc = rate_lookup(fx, cur, "CLOSING", dates[1])
        ra = rate_lookup(fx, cur, "AVERAGE", dates[1])
        vals[ent] = cta_open[ent] + na[(ent, dates[0])] * (rc - ro) + ni_lc[ent] * (rc - ra) + effects[ent]
    return pd.Series(vals)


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
    cta_file = opening_cta(d, entity_ids)
    for ent in entity_ids:
        rows.append(check_row(f"CTA {dates[0]} equals CTA in opening translated equity file", ent,
                              cta_file[ent], bs_value(bs, ent, dates[0], "Cumulative translation adjustment")))
    for ent in d["entities"].loc[d["entities"]["functional_currency"] == "USD", "entity_id"]:
        rows.append(check_row(f"CTA of USD-functional entity is zero ({dates[1]})", ent, 0.0,
                              bs_value(bs, ent, dates[1], "Cumulative translation adjustment")))
    return rows


def checks_cta_rollforward(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, bs: pd.DataFrame,
                           entity_ids: list, dates: list) -> list:
    """Closing CTA of the translation equals the independent CTA roll-forward."""
    expected = expected_cta_close(d, tbusd, ev, entity_ids, dates)
    return [check_row(f"CTA {dates[1]} equals independent roll-forward", ent, expected[ent],
                      bs_value(bs, ent, dates[1], "Cumulative translation adjustment")) for ent in entity_ids]


def checks_equity_events(d: dict, ev: pd.DataFrame, entity_ids: list, dates: list) -> list:
    """Equity events in local currency agree with trial-balance accounts 3150 and 3000."""
    tb = d["tb"]
    rows = []
    div_tb = (tb[(tb["account_id"] == ACC_DIVIDENDS) & (tb["period_end"] == dates[1])]
              .groupby("entity_id")["amount_lc"].sum().reindex(entity_ids).fillna(0.0))
    div_ev = sum_events(ev, "DIVIDEND", "amount", entity_ids)
    sc = tb[tb["account_id"] == ACC_SHARE_CAPITAL].pivot_table(
        index="entity_id", columns="period_end", values="amount_lc", aggfunc="sum").reindex(entity_ids)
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
    """Assemble all step-1 validation checks into one table."""
    rows = (checks_trial_balances(d)
            + checks_balance_sheet(d, bs, entity_ids, dates)
            + checks_cta_rollforward(d, tbusd, ev, bs, entity_ids, dates)
            + checks_equity_events(d, ev, entity_ids, dates)
            + checks_ppe_and_intercompany(d, bs))
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


# ----------------------------------------------------------------------------------------------
# Step 2: consolidation (ASC 810)
# ----------------------------------------------------------------------------------------------

def tb_amount(tbusd: pd.DataFrame, entity_ids: list, period_end: str, account_id: int) -> float:
    """Translated debit-positive amount of one account summed over the given entities."""
    m = (tbusd["entity_id"].isin(list(entity_ids)) & (tbusd["period_end"] == period_end)
         & (tbusd["account_id"] == account_id))
    return float(tbusd.loc[m, "amount_usd"].sum())


def entry(period_end: str, elimination: str, lines: list, names: dict) -> list:
    """Build elimination rows from (account_id, debit-positive amount) pairs."""
    return [{"period_end": period_end, "elimination": elimination, "account_id": int(a),
             "line_item": names[a], "amount_usd": float(v)} for a, v in lines]


def ic_tx_usd(d: dict, tx_type: str) -> float:
    """Intercompany transactions of one type, translated at the average rate of the invoice currency."""
    tx = d["ic_tx"][d["ic_tx"]["transaction_type"] == tx_type]
    rates = np.array([rate_lookup(d["fx"], c, "AVERAGE", pe)
                      for c, pe in zip(tx["denomination_currency"], tx["period_end"])], dtype=float)
    return float((tx["amount"].to_numpy(dtype=float) * rates).sum())


def intragroup_dividends(ev: pd.DataFrame) -> pd.DataFrame:
    """Dividend events paid to another group entity (non-empty counterparty)."""
    return ev[(ev["event_type"] == "DIVIDEND") & ev["counterparty_entity_id"].notna()]


def elim_loan(d: dict, tbusd: pd.DataFrame, names: dict, dates: list) -> list:
    """Elimination 1: intercompany loan receivable against loan payable at each balance-sheet date."""
    loans = d["ic_bal"][d["ic_bal"]["instrument"] == "LOAN"]
    rows = []
    for pe in dates:
        cur = loans[loans["as_of"] == pe]
        creditors, debtors = sorted(set(cur["creditor_entity_id"])), sorted(set(cur["debtor_entity_id"]))
        rows += entry(pe, ELIM_LOAN, [(ACC_IC_PAYABLE, -tb_amount(tbusd, debtors, pe, ACC_IC_PAYABLE)),
                                      (ACC_IC_RECEIVABLE, -tb_amount(tbusd, creditors, pe, ACC_IC_RECEIVABLE))],
                      names)
    return rows


def elim_interest(d: dict, tbusd: pd.DataFrame, names: dict, closing_date: str) -> list:
    """Elimination 2: intercompany interest income against intercompany interest expense."""
    tx = d["ic_tx"][d["ic_tx"]["transaction_type"] == "INTEREST"]
    sellers, buyers = sorted(set(tx["seller_entity_id"])), sorted(set(tx["buyer_entity_id"]))
    return entry(closing_date, ELIM_INTEREST,
                 [(ACC_INT_INC_IC, -tb_amount(tbusd, sellers, closing_date, ACC_INT_INC_IC)),
                  (ACC_INT_EXP_IC, -tb_amount(tbusd, buyers, closing_date, ACC_INT_EXP_IC))], names)


def elim_sales(d: dict, tbusd: pd.DataFrame, names: dict, closing_date: str) -> list:
    """Elimination 3: intercompany revenue against the buyers' cost of goods sold (no unrealized profit)."""
    tx = d["ic_tx"][d["ic_tx"]["transaction_type"] == "SALE_OF_GOODS"]
    sellers = sorted(set(tx["seller_entity_id"]))
    return entry(closing_date, ELIM_SALES,
                 [(ACC_REV_IC, -tb_amount(tbusd, sellers, closing_date, ACC_REV_IC)),
                  (ACC_COGS, -ic_tx_usd(d, "SALE_OF_GOODS"))], names)


def elim_dividends(tbusd: pd.DataFrame, ev: pd.DataFrame, names: dict, closing_date: str) -> list:
    """Elimination 4: intercompany dividend income against dividends declared by the subsidiaries."""
    ig = intragroup_dividends(ev)
    recipients = sorted(set(ig["counterparty_entity_id"]))
    return entry(closing_date, ELIM_DIVIDENDS,
                 [(ACC_DIV_INC_IC, -tb_amount(tbusd, recipients, closing_date, ACC_DIV_INC_IC)),
                  (ACC_DIVIDENDS, -float(ig["amount_usd"].sum()))], names)


def elim_investment(d: dict, tbusd: pd.DataFrame, equity: pd.DataFrame, names: dict, dates: list) -> list:
    """Elimination 5: investment in subsidiaries against subsidiaries' historical-USD share capital."""
    ent = d["entities"]
    subs = list(ent.loc[ent["parent_entity_id"].notna(), "entity_id"])
    parents = sorted(set(ent["parent_entity_id"].dropna()))
    rows = []
    for pe in dates:
        sc = float(equity[(equity["period_end"] == pe) & equity["entity_id"].isin(subs)]["share_capital"].sum())
        rows += entry(pe, ELIM_INVESTMENT, [(ACC_SHARE_CAPITAL, sc),
                                            (ACC_INVESTMENT, -tb_amount(tbusd, parents, pe, ACC_INVESTMENT))],
                      names)
    return rows


def build_eliminations(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, equity: pd.DataFrame,
                       names: dict, dates: list) -> pd.DataFrame:
    """All elimination entries (debit positive, credit negative), one row per side."""
    closing = dates[1]
    rows = (elim_loan(d, tbusd, names, dates) + elim_interest(d, tbusd, names, closing)
            + elim_sales(d, tbusd, names, closing) + elim_dividends(tbusd, ev, names, closing)
            + elim_investment(d, tbusd, equity, names, dates))
    return pd.DataFrame(rows, columns=["period_end", "elimination", "account_id", "line_item", "amount_usd"])


def elim_net(elims: pd.DataFrame, period_end: str, account_ids: tuple) -> float:
    """Net debit-positive elimination amount on the given accounts at one date."""
    m = (elims["period_end"] == period_end) & elims["account_id"].isin(list(account_ids))
    return float(elims.loc[m, "amount_usd"].sum())


def consolidated_balance_lines(bs: pd.DataFrame, elims: pd.DataFrame, is_ids: list, pe: str) -> dict:
    """Sum entity balance sheets at one date and apply the eliminations; returns line item -> USD."""
    tot = bs[bs["period_end"] == pe].groupby("line_item")["amount_usd"].sum()
    out = {}
    for name, ids in ASSET_LINES:
        out[name] = float(tot[name]) + elim_net(elims, pe, ids)
    for name, ids in LIABILITY_LINES:
        out[name] = float(tot[name]) - elim_net(elims, pe, ids)
    out["Share capital"] = float(tot["Share capital"]) - elim_net(elims, pe, (ACC_SHARE_CAPITAL,))
    out["Retained earnings"] = (float(tot["Retained earnings"])
                                - elim_net(elims, pe, tuple(is_ids) + (ACC_DIVIDENDS,)))
    out["Accumulated other comprehensive income"] = float(tot["Cumulative translation adjustment"])
    return out


def consolidated_bs_table(lines_by_date: dict, dates: list) -> pd.DataFrame:
    """Consolidated balance sheet in the requested line order (totals include any residual IC lines)."""
    rows = []
    for pe in dates:
        v = dict(lines_by_date[pe])
        total_assets = sum(v[n] for n, _ in ASSET_LINES)
        total_liab = sum(v[n] for n, _ in LIABILITY_LINES)
        total_equity = v["Share capital"] + v["Retained earnings"] + v["Accumulated other comprehensive income"]
        v.update({"Total assets": total_assets, "Total liabilities": total_liab,
                  "Total equity": total_equity, "Total liabilities and equity": total_liab + total_equity})
        rows += [{"period_end": pe, "line_item": item, "amount_usd": v[item]} for item in CONS_BS_ITEMS]
    return pd.DataFrame(rows)


def consolidated_income_statement(tbusd: pd.DataFrame, elims: pd.DataFrame, coa: pd.DataFrame,
                                  closing_date: str) -> tuple:
    """Consolidated income statement and the net debit-positive amount per IS account after eliminations."""
    is_ids = list(coa.loc[coa["statement"] == "IS", "account_id"])
    cur = tbusd[(tbusd["statement"] == "IS") & (tbusd["period_end"] == closing_date)]
    base = cur.groupby("account_id")["amount_usd"].sum().reindex(is_ids).fillna(0.0)
    el = elims[(elims["period_end"] == closing_date) & elims["account_id"].isin(is_ids)]
    adj = el.groupby("account_id")["amount_usd"].sum().reindex(is_ids).fillna(0.0)
    net_debit = base + adj
    rows = [{"line_item": n, "amount_usd": -float(net_debit.loc[list(ids)].sum())} for n, ids in CONS_IS_LINES]
    rows.append({"line_item": "Net income", "amount_usd": -float(net_debit.sum())})
    return pd.DataFrame(rows), net_debit


def build_equity_rollforward(l_open: dict, net_income: float, external_dividends: float,
                             oci: float) -> pd.DataFrame:
    """Consolidated equity roll-forward by component (dividends negative, closing = sum of movements)."""
    aoci = "Accumulated other comprehensive income"
    comps = {
        "Share capital": [l_open["Share capital"], 0.0, 0.0, 0.0],
        "Retained earnings": [l_open["Retained earnings"], net_income, -external_dividends, 0.0],
        aoci: [l_open[aoci], 0.0, 0.0, oci],
    }
    comps["Total equity"] = [sum(comps[c][i] for c in list(comps)) for i in range(4)]
    rows = []
    for comp in EQUITY_COMPONENTS:
        vals = comps[comp] + [sum(comps[comp])]
        rows += [{"component": comp, "line_item": li, "amount_usd": float(v)} for li, v in zip(ROLL_LINES, vals)]
    return pd.DataFrame(rows)


def cons_value(table: pd.DataFrame, period_end: str, item: str) -> float:
    """Look up one consolidated balance-sheet amount."""
    m = (table["period_end"] == period_end) & (table["line_item"] == item)
    return float(table.loc[m, "amount_usd"].iloc[0])


def checks_eliminations(d: dict, elims: pd.DataFrame, ev: pd.DataFrame, dates: list) -> list:
    """Elimination entries net to zero and tie to the intercompany source files."""
    g, closing = "GROUP", dates[1]
    rows = []
    for (pe, el), grp in elims.groupby(["period_end", "elimination"], sort=False):
        rows.append(check_row(f"Elimination entry nets to zero: {el} ({pe})", g, 0.0, grp["amount_usd"].sum()))
    for r in d["ic_bal"][d["ic_bal"]["instrument"] == "LOAN"].itertuples():
        exp = r.amount * rate_lookup(d["fx"], r.denomination_currency, "CLOSING", r.as_of)
        rows.append(check_row(f"Eliminated IC loan equals intercompany balances file ({r.as_of})", g, exp,
                              elim_net(elims, r.as_of, (ACC_IC_PAYABLE,))))
    rows.append(check_row("Eliminated IC interest equals intercompany transactions file", g,
                          ic_tx_usd(d, "INTEREST"), elim_net(elims, closing, (ACC_INT_INC_IC,))))
    rows.append(check_row("Eliminated IC sales equals intercompany transactions file", g,
                          ic_tx_usd(d, "SALE_OF_GOODS"), elim_net(elims, closing, (ACC_REV_IC,))))
    rows.append(check_row("Eliminated IC dividend income equals intragroup dividends in events file", g,
                          float(intragroup_dividends(ev)["amount_usd"].sum()),
                          elim_net(elims, closing, (ACC_DIV_INC_IC,))))
    return rows


def checks_consolidated_statements(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, lines_by_date: dict,
                                   cons_bs: pd.DataFrame, cons_is: pd.DataFrame, net_debit: pd.Series,
                                   is_df: pd.DataFrame, names: dict, dates: list) -> list:
    """Residual intercompany items, balance-sheet balance, net income and share capital/AOCI tie-outs."""
    g, op, cl = "GROUP", dates[0], dates[1]
    rows = []
    for pe in dates:
        for item in ("Investment in subsidiaries", "Intercompany loan receivable", "Intercompany loan payable"):
            rows.append(check_row(f"{item} fully eliminated on consolidation ({pe})", g, 0.0,
                                  lines_by_date[pe][item]))
        rows.append(check_row(f"Consolidated balance sheet balances ({pe})", g,
                              cons_value(cons_bs, pe, "Total liabilities and equity"),
                              cons_value(cons_bs, pe, "Total assets")))
    for acc in (ACC_REV_IC, ACC_INT_INC_IC, ACC_INT_EXP_IC, ACC_DIV_INC_IC):
        rows.append(check_row(f"{names[acc]} fully eliminated in consolidated income statement", g, 0.0,
                              float(net_debit[acc])))
    ni = float(cons_is.loc[cons_is["line_item"] == "Net income", "amount_usd"].iloc[0])
    lines_sum = float(cons_is.loc[cons_is["line_item"] != "Net income", "amount_usd"].sum())
    rows.append(check_row("Consolidated net income equals sum of income statement lines", g, lines_sum, ni))
    entity_ni = float(is_df.loc[is_df["line_item"] == "Net income", "amount_usd"].sum())
    rows.append(check_row("Consolidated net income = sum of entity net income less intragroup dividends", g,
                          entity_ni - float(intragroup_dividends(ev)["amount_usd"].sum()), ni))
    parents = sorted(set(d["entities"]["parent_entity_id"].dropna()))
    for pe in dates:
        rows.append(check_row(f"Consolidated share capital equals parent share capital ({pe})", g,
                              -tb_amount(tbusd, parents, pe, ACC_SHARE_CAPITAL),
                              cons_value(cons_bs, pe, "Share capital")))
    oe = d["opening_equity"]
    rows.append(check_row(f"Consolidated AOCI {op} equals opening CTA in opening translated equity file", g,
                          -float(oe.loc[oe["component"] == "CTA", "amount_usd"].sum()),
                          cons_value(cons_bs, op, "Accumulated other comprehensive income")))
    return rows


def checks_rollforward(rf: pd.DataFrame, cons_bs: pd.DataFrame, closing_date: str) -> list:
    """Each closing balance of the equity roll-forward equals the consolidated balance sheet."""
    rows = []
    for comp in EQUITY_COMPONENTS:
        m = (rf["component"] == comp) & (rf["line_item"] == "Closing balance")
        rows.append(check_row(f"Equity roll-forward closing balance equals consolidated balance sheet: {comp}",
                              "GROUP", cons_value(cons_bs, closing_date, comp), float(rf.loc[m, "amount_usd"].iloc[0])))
    return rows


def build_consolidation_checks(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, elims: pd.DataFrame,
                               lines_by_date: dict, cons_bs: pd.DataFrame, cons_is: pd.DataFrame,
                               net_debit: pd.Series, rf: pd.DataFrame, is_df: pd.DataFrame,
                               names: dict, dates: list) -> pd.DataFrame:
    """Assemble all step-2 validation checks into one table."""
    rows = (checks_eliminations(d, elims, ev, dates)
            + checks_consolidated_statements(d, tbusd, ev, lines_by_date, cons_bs, cons_is, net_debit,
                                             is_df, names, dates)
            + checks_rollforward(rf, cons_bs, dates[1]))
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


# ----------------------------------------------------------------------------------------------
# Output
# ----------------------------------------------------------------------------------------------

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


def pivot_print(df: pd.DataFrame, index: str, columns: str, order: list, col_order: list) -> pd.DataFrame:
    """Pivot a long table for terminal display with explicit row and column order."""
    w = df.pivot(index=index, columns=columns, values="amount_usd")
    return w.reindex(index=order, columns=col_order).rename_axis(columns=None).reset_index()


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
    """Translate the entities, consolidate the group, print results and checks, and save the output files."""
    d = load_inputs(DATA_DIR)
    entity_ids = list(d["entities"]["entity_id"])
    opening_date, closing_date = d["tb"]["period_end"].min(), d["tb"]["period_end"].max()
    dates = [opening_date, closing_date]
    names = dict(zip(d["coa"]["account_id"], d["coa"]["account_name"]))
    is_ids = list(d["coa"].loc[d["coa"]["statement"] == "IS", "account_id"])

    # Step 1: translation
    tbusd = translate_trial_balances(d["tb"], d["coa"], d["fx"])
    ev = translate_events(d["events"], d["fx"], closing_date)
    ni_usd = net_income_by_entity(tbusd, "amount_usd", closing_date, entity_ids)
    equity = build_equity(d["opening_equity"], ev, ni_usd, opening_date, closing_date, entity_ids)
    bs = build_balance_sheet(tbusd, equity, entity_ids, dates)
    is_df = build_income_statement(tbusd, d["coa"], closing_date, entity_ids)
    checks1 = build_checks(d, tbusd, ev, bs, entity_ids, dates)

    # Step 2: consolidation
    elims = build_eliminations(d, tbusd, ev, equity, names, dates)
    lines_by_date = {pe: consolidated_balance_lines(bs, elims, is_ids, pe) for pe in dates}
    cons_bs = consolidated_bs_table(lines_by_date, dates)
    cons_is, net_debit = consolidated_income_statement(tbusd, elims, d["coa"], closing_date)
    net_income = float(cons_is.loc[cons_is["line_item"] == "Net income", "amount_usd"].iloc[0])
    external_div = float(ev[(ev["event_type"] == "DIVIDEND") & ev["counterparty_entity_id"].isna()]["amount_usd"].sum())
    oci = float((expected_cta_close(d, tbusd, ev, entity_ids, dates) - opening_cta(d, entity_ids)).sum())
    rf = build_equity_rollforward(lines_by_date[opening_date], net_income, external_div, oci)
    checks2 = build_consolidation_checks(d, tbusd, ev, elims, lines_by_date, cons_bs, cons_is, net_debit,
                                         rf, is_df, names, dates)
    checks = pd.concat([checks1, checks2], ignore_index=True)

    # Terminal output
    for pe in dates:
        suffix = "post-closing" if pe == opening_date else "after closing of net income and dividends"
        print_table(f"Translated balance sheet (USD) at {pe} - {suffix}",
                    wide(bs[bs["period_end"] == pe], LINE_ORDER, entity_ids))
    is_order = list(dict.fromkeys(is_df["line_item"]))
    print_table(f"Translated income statement FY{closing_date[:4]} (USD)", wide(is_df, is_order, entity_ids))
    print_table("Elimination entries (USD; debit positive, credit negative)",
                elims[["period_end", "elimination", "line_item", "amount_usd"]])
    print_table(f"Consolidated income statement FY{closing_date[:4]} (USD)", cons_is)
    print_table("Consolidated balance sheet (USD)",
                pivot_print(cons_bs, "line_item", "period_end", CONS_BS_ITEMS, dates))
    print_table("Consolidated equity roll-forward (USD)",
                pivot_print(rf, "line_item", "component", ROLL_LINES, EQUITY_COMPONENTS))
    print_table("Validation checks", checks)
    print(f"\nChecks passed: {(checks['status'] == 'PASS').sum()} / {len(checks)}")

    # Files
    save_table(bs, "entity_balance_sheet_usd.csv")
    save_table(is_df, "entity_income_statement_usd.csv")
    save_table(elims[["period_end", "elimination", "line_item", "amount_usd"]], "eliminations.csv")
    save_table(cons_is, "consolidated_income_statement.csv")
    save_table(cons_bs, "consolidated_balance_sheet.csv")
    save_table(rf, "equity_rollforward.csv")
    save_table(checks, "checks.csv")
    print(f"\nFiles written to {OUT_DIR}/")


if __name__ == "__main__":
    main()
