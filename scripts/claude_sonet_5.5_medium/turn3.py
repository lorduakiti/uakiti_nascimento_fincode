"""Meridian Table Foods - FY2025 close, steps 1-3: translation into USD (ASC 830-30), consolidation (ASC 810),
consolidated cash flow statement (ASC 230 / 830-230) and PP&E roll-forward."""

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path("data")
OUT_DIR = Path("output") / "turn3"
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

# Account ids used by the eliminations and the cash flow statement.
ACC_CASH, ACC_RECEIVABLES, ACC_INVENTORY = 1000, 1100, 1200
ACC_PPE_GROSS, ACC_PPE_ACCUM = 1500, 1510
ACC_INVESTMENT, ACC_IC_RECEIVABLE = 1600, 1700
ACC_PAYABLES, ACC_TAX_PAYABLE, ACC_DEBT, ACC_IC_PAYABLE = 2000, 2100, 2500, 2700
ACC_SHARE_CAPITAL, ACC_DIVIDENDS = 3000, 3150
ACC_REV_IC, ACC_COGS, ACC_DEPRECIATION = 4100, 5000, 6100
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

# Step 3: cash flow statement structure.
PPE_ITEM = "Property plant and equipment - net"
CASH_ITEM = "Cash and cash equivalents"
CF_FX_LINE = "Effect of exchange rate changes on cash and cash equivalents"
INTRA_INVEST_LINE = "Investment in subsidiaries (intragroup)"
INTRA_DIV_LINE = "Dividends paid to group entities (intragroup)"
INTRA_CONTRIB_LINE = "Capital contributions received from group entities (intragroup)"
OPERATING_ADJ = [
    "Depreciation expense",
    "Unrealized foreign exchange loss on intercompany loan",
    "Decrease (increase) in trade receivables",
    "Decrease (increase) in inventories",
    "Increase (decrease) in trade payables",
    "Increase (decrease) in income taxes payable",
]
FINANCING_LINES = ["Proceeds from long-term debt", "Repayments of long-term debt",
                   "Dividends paid to shareholders"]
# (section, line item, event type, intragroup?, cash-flow sign): events are translated at their spot rate.
EVENT_LINES = [
    ("Financing", "Dividends paid to shareholders", "DIVIDEND", False, -1.0),
    ("Financing", INTRA_DIV_LINE, "DIVIDEND", True, -1.0),
    ("Financing", INTRA_CONTRIB_LINE, "CAPITAL_CONTRIBUTION", True, 1.0),
]

# Step 3: PP&E roll-forward structure.
PPE_MOVEMENTS = ["OPENING", "ADDITIONS", "DEPRECIATION", "DISPOSALS", "CLOSING"]
PPE_COMPONENTS = {"Gross cost": "GROSS", "Accumulated depreciation": "ACCUMULATED_DEPRECIATION"}
PPE_NBV = "Net book value"
PPE_LINES = ["Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference",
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
    g, op = "GROUP", dates[0]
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
# Step 3a: consolidated cash flow statement (ASC 230, ASC 830-230)
# ----------------------------------------------------------------------------------------------

def balance_pivot(tb: pd.DataFrame) -> pd.DataFrame:
    """Local-currency balances: rows = (entity, date), columns = account, debit positive."""
    return tb.pivot_table(index=["entity_id", "period_end"], columns="account_id",
                          values="amount_lc", aggfunc="sum", fill_value=0.0)


def lc_balance(pv: pd.DataFrame, entity_id: str, period_end: str, account_id: int) -> float:
    """Local-currency balance of one account (zero if the entity has no such account)."""
    if account_id not in pv.columns:
        return 0.0
    return float(pv.loc[(entity_id, period_end), account_id])


def lc_change(pv: pd.DataFrame, entity_id: str, account_id: int, dates: list) -> float:
    """Change in the local-currency balance of one account between the two balance-sheet dates."""
    return lc_balance(pv, entity_id, dates[1], account_id) - lc_balance(pv, entity_id, dates[0], account_id)


def event_amount(ev: pd.DataFrame, entity_id: str, event_type: str, intragroup: bool, col: str) -> float:
    """Sum of one column of the equity events of an entity, split by intragroup / external counterparty."""
    m = (ev["entity_id"] == entity_id) & (ev["event_type"] == event_type)
    m = m & (ev["counterparty_entity_id"].notna() == intragroup)
    return float(ev.loc[m, col].sum())


def entity_flow_rows(entity_id: str, cur: str, pv: pd.DataFrame, ni_lc: float, capex_lc: float,
                     ev: pd.DataFrame, fx: pd.DataFrame, event_effect: float, dates: list) -> list:
    """Cash-flow lines of one entity in local currency and USD, plus the effect of rates on its cash.

    Flows that occur evenly are translated at the average rate; dividends and capital contributions at
    their event spot rate. The exchange-rate effect is derived bottom-up: opening cash x (closing - opening
    rate) + average-rate flows x (closing - average rate) + event flows x (closing - spot rate).
    """
    ro = rate_lookup(fx, cur, "CLOSING", dates[0])
    rc = rate_lookup(fx, cur, "CLOSING", dates[1])
    ra = rate_lookup(fx, cur, "AVERAGE", dates[1])
    accounts = (ACC_RECEIVABLES, ACC_INVENTORY, ACC_PAYABLES, ACC_TAX_PAYABLE, ACC_DEBT,
                ACC_INVESTMENT, ACC_IC_RECEIVABLE, ACC_IC_PAYABLE)
    chg = {a: lc_change(pv, entity_id, a, dates) for a in accounts}
    debt = -chg[ACC_DEBT]  # increase in debt = borrowing (+), decrease = repayment (-)
    avg_lines = [
        ("Operating", "Net income", ni_lc),
        ("Operating", "Depreciation expense", lc_balance(pv, entity_id, dates[1], ACC_DEPRECIATION)),
        # Non-cash remeasurement of the intercompany loan (principal did not move, see checks).
        ("Operating", "Unrealized foreign exchange loss on intercompany loan",
         -(chg[ACC_IC_RECEIVABLE] + chg[ACC_IC_PAYABLE])),
        ("Operating", "Decrease (increase) in trade receivables", -chg[ACC_RECEIVABLES]),
        ("Operating", "Decrease (increase) in inventories", -chg[ACC_INVENTORY]),
        ("Operating", "Increase (decrease) in trade payables", -chg[ACC_PAYABLES]),
        ("Operating", "Increase (decrease) in income taxes payable", -chg[ACC_TAX_PAYABLE]),
        ("Investing", "Capital expenditures", -capex_lc),
        ("Investing", INTRA_INVEST_LINE, -chg[ACC_INVESTMENT]),
        ("Financing", "Proceeds from long-term debt", max(debt, 0.0)),
        ("Financing", "Repayments of long-term debt", min(debt, 0.0)),
    ]
    rows = [{"entity_id": entity_id, "section": s, "line_item": n, "amount_lc": v, "amount_usd": v * ra}
            for s, n, v in avg_lines]
    for s, n, etype, intra, sign in EVENT_LINES:
        rows.append({"entity_id": entity_id, "section": s, "line_item": n,
                     "amount_lc": sign * event_amount(ev, entity_id, etype, intra, "amount"),
                     "amount_usd": sign * event_amount(ev, entity_id, etype, intra, "amount_usd")})
    cash_open = lc_balance(pv, entity_id, dates[0], ACC_CASH)
    fx_effect = cash_open * (rc - ro) + sum(v for _, _, v in avg_lines) * (rc - ra) + event_effect
    rows.append({"entity_id": entity_id, "section": "Reconciliation", "line_item": CF_FX_LINE,
                 "amount_lc": np.nan, "amount_usd": fx_effect})
    return rows


def build_entity_cash_flows(d: dict, tbusd: pd.DataFrame, ev: pd.DataFrame, entity_ids: list,
                            dates: list) -> pd.DataFrame:
    """Cash flows of every entity (local currency and USD) before consolidation eliminations."""
    ent = d["entities"].set_index("entity_id")
    pv = balance_pivot(d["tb"])
    ni_lc = net_income_by_entity(tbusd, "amount_lc", dates[1], entity_ids)
    ppe = d["ppe"]
    capex = (ppe[(ppe["component"] == "GROSS") & (ppe["movement"] == "ADDITIONS")]
             .groupby("entity_id")["amount_lc"].sum().reindex(entity_ids).fillna(0.0))
    effects = ev.groupby("entity_id")["cta_effect"].sum().reindex(entity_ids).fillna(0.0)
    rows = []
    for e in entity_ids:
        rows += entity_flow_rows(e, ent.at[e, "functional_currency"], pv, float(ni_lc[e]), float(capex[e]),
                                 ev, d["fx"], float(effects[e]), dates)
    return pd.DataFrame(rows, columns=["entity_id", "section", "line_item", "amount_lc", "amount_usd"])


def build_consolidated_cash_flow(entity_cf: pd.DataFrame, net_income: float, cash_open: float) -> pd.DataFrame:
    """Consolidated statement of cash flows (indirect method) in USD; intragroup flows are eliminated."""
    tot = entity_cf.groupby("line_item")["amount_usd"].sum()
    rows = [("Operating", "Net income", net_income)]
    rows += [("Operating", n, float(tot[n])) for n in OPERATING_ADJ]
    operating = sum(v for _, _, v in rows)
    rows.append(("Operating", "Net cash from operating activities", operating))
    capex = float(tot["Capital expenditures"])
    rows += [("Investing", "Capital expenditures", capex),
             ("Investing", "Net cash used in investing activities", capex)]
    fin_lines = [("Financing", n, float(tot[n])) for n in FINANCING_LINES]
    financing = sum(v for _, _, v in fin_lines)
    rows += fin_lines + [("Financing", "Net cash from financing activities", financing)]
    fx_effect = float(tot[CF_FX_LINE])
    net_change = operating + capex + financing + fx_effect
    rows += [("Reconciliation", CF_FX_LINE, fx_effect),
             ("Reconciliation", "Net change in cash and cash equivalents", net_change),
             ("Reconciliation", "Cash and cash equivalents at beginning of year", cash_open),
             ("Reconciliation", "Cash and cash equivalents at end of year", cash_open + net_change)]
    return pd.DataFrame(rows, columns=["section", "line_item", "amount_usd"])


def cf_value(cf: pd.DataFrame, line_item: str) -> float:
    """Look up one line of the consolidated cash flow statement."""
    return float(cf.loc[cf["line_item"] == line_item, "amount_usd"].iloc[0])


# ----------------------------------------------------------------------------------------------
# Step 3b: PP&E roll-forward in USD
# ----------------------------------------------------------------------------------------------

def ppe_pivot(ppe: pd.DataFrame) -> pd.DataFrame:
    """Local-currency PP&E sub-ledger: rows = (entity, component), columns = movement (missing = 0)."""
    p = ppe.pivot_table(index=["entity_id", "component"], columns="movement", values="amount_lc", aggfunc="sum")
    return p.reindex(columns=PPE_MOVEMENTS).fillna(0.0)


def ppe_component_lines(p: pd.DataFrame, entity_id: str, component: str, rates: tuple) -> list:
    """USD opening, additions, depreciation, translation difference and closing of one PP&E component.

    Opening is translated at the opening closing rate, movements at the average rate, and the translation
    difference is derived independently: opening x (closing - opening rate) + movements x (closing - average).
    """
    ro, rc, ra = rates
    r = p.loc[(entity_id, component)]
    opening = float(r["OPENING"]) * ro
    additions = float(r["ADDITIONS"]) * ra
    depreciation = float(r["DEPRECIATION"]) * ra
    fx_diff = float(r["OPENING"]) * (rc - ro) + float(r["ADDITIONS"] + r["DEPRECIATION"]) * (rc - ra)
    return [opening, additions, depreciation, fx_diff, opening + additions + depreciation + fx_diff]


def build_ppe_rollforward(d: dict, entity_ids: list, dates: list) -> pd.DataFrame:
    """PP&E roll-forward in USD for every entity and for the group (gross cost, accumulated depreciation, NBV)."""
    ent = d["entities"].set_index("entity_id")
    p = ppe_pivot(d["ppe"])
    rows = []
    for e in entity_ids:
        cur = ent.at[e, "functional_currency"]
        rates = (rate_lookup(d["fx"], cur, "CLOSING", dates[0]), rate_lookup(d["fx"], cur, "CLOSING", dates[1]),
                 rate_lookup(d["fx"], cur, "AVERAGE", dates[1]))
        vals = {c: ppe_component_lines(p, e, key, rates) for c, key in PPE_COMPONENTS.items()}
        vals[PPE_NBV] = [sum(x) for x in zip(*vals.values())]
        for comp, v in vals.items():
            rows += [{"entity_id": e, "component": comp, "line_item": li, "amount_usd": x}
                     for li, x in zip(PPE_LINES, v)]
    df = pd.DataFrame(rows)
    grp = df.groupby(["component", "line_item"], sort=False)["amount_usd"].sum().reset_index()
    grp.insert(0, "entity_id", "GROUP")
    return pd.concat([df, grp], ignore_index=True)


def ppe_value(ppe_rf: pd.DataFrame, entity_id: str, component: str, line_item: str) -> float:
    """Look up one amount of the PP&E roll-forward."""
    m = ((ppe_rf["entity_id"] == entity_id) & (ppe_rf["component"] == component)
         & (ppe_rf["line_item"] == line_item))
    return float(ppe_rf.loc[m, "amount_usd"].iloc[0])


# ----------------------------------------------------------------------------------------------
# Step 3 checks
# ----------------------------------------------------------------------------------------------

def checks_entity_cash_flows(entity_cf: pd.DataFrame, pv: pd.DataFrame, bs: pd.DataFrame,
                             entity_ids: list, dates: list) -> list:
    """Each entity's cash flows reconcile to its change in cash in local currency and in USD."""
    lc_sum = entity_cf.groupby("entity_id")["amount_lc"].sum()
    usd_sum = entity_cf.groupby("entity_id")["amount_usd"].sum()
    rows = []
    for e in entity_ids:
        d_lc = lc_balance(pv, e, dates[1], ACC_CASH) - lc_balance(pv, e, dates[0], ACC_CASH)
        rows.append(check_row("Entity cash flows (local currency) equal change in trial-balance cash", e,
                              d_lc, float(lc_sum[e])))
        d_usd = bs_value(bs, e, dates[1], CASH_ITEM) - bs_value(bs, e, dates[0], CASH_ITEM)
        rows.append(check_row("Entity cash flows plus exchange rate effect (USD) equal change in translated cash",
                              e, d_usd, float(usd_sum[e])))
    return rows


def checks_ic_loan_principal(d: dict, dates: list) -> list:
    """The intercompany loan principal did not move, so its balance change is a pure remeasurement."""
    loans = d["ic_bal"][d["ic_bal"]["instrument"] == "LOAN"]
    piv = loans.pivot_table(index=["creditor_entity_id", "debtor_entity_id"], columns="as_of",
                            values="amount", aggfunc="sum").fillna(0.0)
    return [check_row("Intercompany loan principal movement in denomination currency is zero",
                      cred, 0.0, float(r[dates[1]] - r[dates[0]]))
            for (cred, _debtor), r in piv.iterrows()]


def checks_consolidated_cash_flow(cf: pd.DataFrame, entity_cf: pd.DataFrame, cons_bs: pd.DataFrame,
                                  cons_is: pd.DataFrame, ppe_rf: pd.DataFrame, dates: list) -> list:
    """Cash flow statement ties to the consolidated balance sheet, income statement and PP&E roll-forward."""
    g = "GROUP"
    bs_open, bs_close = cons_value(cons_bs, dates[0], CASH_ITEM), cons_value(cons_bs, dates[1], CASH_ITEM)
    begin = cf_value(cf, "Cash and cash equivalents at beginning of year")
    end = cf_value(cf, "Cash and cash equivalents at end of year")
    net = cf_value(cf, "Net change in cash and cash equivalents")
    parts = sum(cf_value(cf, n) for n in ("Net cash from operating activities",
                                          "Net cash used in investing activities",
                                          "Net cash from financing activities", CF_FX_LINE))
    ni = cf_value(cf, "Net income")
    entity_ni = float(entity_cf.loc[entity_cf["line_item"] == "Net income", "amount_usd"].sum())
    intra_div = float(entity_cf.loc[entity_cf["line_item"] == INTRA_DIV_LINE, "amount_usd"].sum())
    intra_cap = float(entity_cf.loc[entity_cf["line_item"].isin([INTRA_INVEST_LINE, INTRA_CONTRIB_LINE]),
                                    "amount_usd"].sum())
    return [
        check_row("Cash at beginning of year equals consolidated balance sheet cash", g, bs_open, begin),
        check_row("Operating + investing + financing + exchange rate effect equals net change in cash",
                  g, net, parts),
        check_row("Cash at beginning of year + net change equals cash at end of year", g, end, begin + net),
        check_row("Cash at end of year equals consolidated balance sheet cash", g, bs_close, end),
        check_row("Net change in cash equals change in consolidated balance sheet cash", g,
                  bs_close - bs_open, net),
        check_row("Net income in cash flow equals consolidated income statement", g,
                  float(cons_is.loc[cons_is["line_item"] == "Net income", "amount_usd"].iloc[0]), ni),
        check_row("Depreciation add-back equals consolidated depreciation expense", g,
                  -float(cons_is.loc[cons_is["line_item"] == "Depreciation expense", "amount_usd"].iloc[0]),
                  cf_value(cf, "Depreciation expense")),
        check_row("Capital expenditures equal PP&E roll-forward additions", g,
                  -ppe_value(ppe_rf, g, "Gross cost", "Additions"), cf_value(cf, "Capital expenditures")),
        check_row("Depreciation add-back equals PP&E roll-forward depreciation", g,
                  -ppe_value(ppe_rf, g, "Accumulated depreciation", "Depreciation"),
                  cf_value(cf, "Depreciation expense")),
        check_row("Intragroup dividends: dividend income eliminated from net income equals dividends paid",
                  g, 0.0, (entity_ni - ni) + intra_div),
        check_row("Intragroup investment in subsidiaries equals capital contributions received", g, 0.0, intra_cap),
    ]


def checks_ppe_subledger(d: dict, dates: list) -> list:
    """PP&E sub-ledger foots in local currency, opens at the prior-year trial balance and has no disposals."""
    p, tb = ppe_pivot(d["ppe"]), d["tb"]
    rows = []
    for (e, comp), r in p.iterrows():
        acc = PPE_COMPONENT_ACCOUNT[comp]
        foot = float(r["OPENING"] + r["ADDITIONS"] + r["DEPRECIATION"] + r["DISPOSALS"])
        open_tb = float(tb.loc[(tb["entity_id"] == e) & (tb["period_end"] == dates[0])
                               & (tb["account_id"] == acc), "amount_lc"].sum())
        rows.append(check_row(f"PP&E sub-ledger {comp} foots: opening + movements = closing (LC)", e,
                              float(r["CLOSING"]), foot))
        rows.append(check_row(f"PP&E sub-ledger opening {comp} = trial balance {dates[0]} (LC)", e,
                              open_tb, float(r["OPENING"])))
        rows.append(check_row(f"No PP&E disposals in {comp} (LC)", e, 0.0, float(r["DISPOSALS"])))
    return rows


def checks_ppe_rollforward(tbusd: pd.DataFrame, bs: pd.DataFrame, cons_bs: pd.DataFrame, ppe_rf: pd.DataFrame,
                           entity_ids: list, dates: list) -> list:
    """PP&E roll-forward opening/closing balances tie to translated trial balances and the balance sheets."""
    rows = []
    for e in entity_ids + ["GROUP"]:
        ids = entity_ids if e == "GROUP" else [e]
        for pe, line in ((dates[0], "Opening balance"), (dates[1], "Closing balance")):
            for comp, acc in (("Gross cost", ACC_PPE_GROSS), ("Accumulated depreciation", ACC_PPE_ACCUM)):
                rows.append(check_row(
                    f"PP&E {line.lower()} of {comp.lower()} equals translated trial balance account {acc} ({pe})",
                    e, tb_amount(tbusd, ids, pe, acc), ppe_value(ppe_rf, e, comp, line)))
            exp = cons_value(cons_bs, pe, PPE_ITEM) if e == "GROUP" else bs_value(bs, e, pe, PPE_ITEM)
            rows.append(check_row(f"PP&E {line.lower()} net book value equals balance sheet PP&E - net ({pe})",
                                  e, exp, ppe_value(ppe_rf, e, PPE_NBV, line)))
    return rows


def build_step3_checks(d: dict, tbusd: pd.DataFrame, bs: pd.DataFrame, cons_bs: pd.DataFrame,
                       cons_is: pd.DataFrame, entity_cf: pd.DataFrame, cf: pd.DataFrame, ppe_rf: pd.DataFrame,
                       pv: pd.DataFrame, entity_ids: list, dates: list) -> pd.DataFrame:
    """Assemble all step-3 validation checks into one table."""
    rows = (checks_entity_cash_flows(entity_cf, pv, bs, entity_ids, dates)
            + checks_ic_loan_principal(d, dates)
            + checks_consolidated_cash_flow(cf, entity_cf, cons_bs, cons_is, ppe_rf, dates)
            + checks_ppe_subledger(d, dates)
            + checks_ppe_rollforward(tbusd, bs, cons_bs, ppe_rf, entity_ids, dates))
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


def cash_flow_wide(entity_cf: pd.DataFrame, entity_ids: list) -> pd.DataFrame:
    """Entity cash flows in USD as line items x entities for terminal display."""
    order = list(dict.fromkeys(entity_cf["line_item"]))
    return wide(entity_cf, order, entity_ids)


def ppe_wide(ppe_rf: pd.DataFrame, entity_ids: list) -> pd.DataFrame:
    """PP&E roll-forward as (component, line item) x entities and group for terminal display."""
    w = ppe_rf.pivot_table(index=["component", "line_item"], columns="entity_id",
                           values="amount_usd", aggfunc="sum")
    idx = pd.MultiIndex.from_product([list(PPE_COMPONENTS) + [PPE_NBV], PPE_LINES],
                                     names=["component", "line_item"])
    return w.reindex(index=idx, columns=entity_ids + ["GROUP"]).rename_axis(columns=None).reset_index()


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
    """Translate, consolidate, build the cash flow and PP&E roll-forward, print results and checks, save files."""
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

    # Step 3: cash flow statement and PP&E roll-forward
    pv = balance_pivot(d["tb"])
    entity_cf = build_entity_cash_flows(d, tbusd, ev, entity_ids, dates)
    cash_open = tb_amount(tbusd, entity_ids, opening_date, ACC_CASH)
    cf = build_consolidated_cash_flow(entity_cf, net_income, cash_open)
    ppe_rf = build_ppe_rollforward(d, entity_ids, dates)
    checks3 = build_step3_checks(d, tbusd, bs, cons_bs, cons_is, entity_cf, cf, ppe_rf, pv, entity_ids, dates)
    checks = pd.concat([checks1, checks2, checks3], ignore_index=True)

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
    print_table(f"Entity cash flows FY{closing_date[:4]} (USD, before consolidation eliminations)",
                cash_flow_wide(entity_cf, entity_ids))
    print_table(f"Consolidated statement of cash flows FY{closing_date[:4]} (USD)", cf)
    print_table(f"PP&E roll-forward FY{closing_date[:4]} (USD)", ppe_wide(ppe_rf, entity_ids))
    print_table("Validation checks", checks)
    print(f"\nChecks passed: {(checks['status'] == 'PASS').sum()} / {len(checks)}")

    # Files
    save_table(bs, "entity_balance_sheet_usd.csv")
    save_table(is_df, "entity_income_statement_usd.csv")
    save_table(elims[["period_end", "elimination", "line_item", "amount_usd"]], "eliminations.csv")
    save_table(cons_is, "consolidated_income_statement.csv")
    save_table(cons_bs, "consolidated_balance_sheet.csv")
    save_table(rf, "equity_rollforward.csv")
    save_table(cf, "consolidated_cash_flow.csv")
    save_table(ppe_rf, "ppe_rollforward_usd.csv")
    save_table(checks, "checks.csv")
    print(f"\nFiles written to {OUT_DIR}/")


if __name__ == "__main__":
    main()
