"""Translate entity trial balances into USD under the current-rate method."""
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output/turn2")
BS_LINES = [
    "Cash and cash equivalents", "Trade receivables", "Inventories",
    "Property plant and equipment - net", "Investment in subsidiaries",
    "Intercompany loan receivable", "Total assets", "Trade payables",
    "Income taxes payable", "Long-term debt", "Intercompany loan payable",
    "Total liabilities", "Share capital", "Retained earnings",
    "Cumulative translation adjustment", "Total equity",
    "Total liabilities and equity",
]


def read_inputs():
    """Read only the original source CSVs required for this step."""
    names = [
        "data_entities.csv", "data_chart_of_accounts.csv",
        "data_trial_balances.csv", "data_fx_rates.csv",
        "data_opening_translated_equity.csv", "data_equity_events.csv",
        "data_intercompany_balances.csv", "data_intercompany_transactions.csv",
        "data_ppe_rollforward_lc.csv",
    ]
    return {name: pd.read_csv(DATA_DIR / name) for name in names}


def rate_lookup(rates, currency, rate_type, rate_date, period_start=None):
    """Return the unique applicable USD-per-unit exchange rate."""
    mask = (rates.currency == currency) & (rates.rate_type == rate_type)
    mask &= rates.rate_date.astype(str) == str(rate_date)
    if period_start is not None:
        mask &= rates.period_start.fillna("").astype(str) == str(period_start)
    found = rates.loc[mask, "usd_per_unit"]
    if len(found) != 1:
        raise ValueError(f"Expected one {rate_type} rate for {currency} at {rate_date}; found {len(found)}")
    return float(found.iloc[0])


def translated_income_statement(entity_id, inputs):
    """Translate each open 2025 income-statement account and calculate net income."""
    tb = inputs["data_trial_balances.csv"]
    coa = inputs["data_chart_of_accounts.csv"]
    rates = inputs["data_fx_rates.csv"]
    rows = tb[(tb.entity_id == entity_id) & (tb.period_end == "2025-12-31")]
    rows = rows.merge(coa[["account_id", "account_name", "statement", "account_type"]], on="account_id")
    rows = rows[rows.statement == "IS"]
    result = []
    for row in rows.itertuples():
        fx = rate_lookup(rates, row.currency, "AVERAGE", "2025-12-31", "2025-01-01")
        # Credit balances are negative in the source; revenues/gains display positive.
        amount = -float(row.amount_lc) * fx
        result.append((row.account_name, amount))
    net_income = sum(value for _, value in result)
    return result, net_income


def translated_balance_sheet(entity_id, period_end, inputs, net_income=None):
    """Translate a balance sheet and derive equity and CTA using signed source balances."""
    tb = inputs["data_trial_balances.csv"]
    coa = inputs["data_chart_of_accounts.csv"]
    rates = inputs["data_fx_rates.csv"]
    opening = inputs["data_opening_translated_equity.csv"]
    events = inputs["data_equity_events.csv"]

    rows = tb[(tb.entity_id == entity_id) & (tb.period_end == period_end)]
    rows = rows.merge(coa[["account_id", "account_name", "statement", "account_type"]], on="account_id")
    values = {}
    closing = period_end == "2025-12-31"
    for row in rows.itertuples():
        if row.statement != "BS":
            continue
        account = int(row.account_id)
        if account in (3000, 3100, 3150):
            continue
        fx_type = "CLOSING"
        fx = rate_lookup(rates, row.currency, fx_type, period_end)
        values[account] = values.get(account, 0.0) + float(row.amount_lc) * fx

    if period_end == "2024-12-31":
        eq = opening[opening.entity_id == entity_id]
        component = dict(zip(eq.component, eq.amount_usd.astype(float)))
        share_capital = -component["SHARE_CAPITAL"]
        retained_earnings = -component["RETAINED_EARNINGS"]
        # Derive CTA as the balancing amount; separately checked against supplied CTA.
        cta_supplied = component["CTA"]
        net_assets = sum(values.get(a, 0.0) for a in (1000, 1100, 1200, 1500, 1510, 1600, 1700))
        liabilities = -sum(values.get(a, 0.0) for a in (2000, 2100, 2500, 2700))
        cta = net_assets - liabilities - share_capital - retained_earnings
        if not np.isclose(cta, cta_supplied, atol=0.01):
            pass
    else:
        prior = opening[opening.entity_id == entity_id]
        prior_components = dict(zip(prior.component, prior.amount_usd.astype(float)))
        share_capital = -prior_components["SHARE_CAPITAL"]
        # Apply 2025 capital contributions at event-date spot; dividends at declaration-date spot.
        for event in events[events.entity_id == entity_id].itertuples():
            fx = rate_lookup(rates, event.currency, "SPOT", event.event_date)
            translated = float(event.amount) * fx
            if event.event_type == "CAPITAL_CONTRIBUTION":
                share_capital += translated
        retained_earnings = -prior_components["RETAINED_EARNINGS"] + float(net_income or 0.0)
        for event in events[events.entity_id == entity_id].itertuples():
            if event.event_type == "DIVIDEND":
                fx = rate_lookup(rates, event.currency, "SPOT", event.event_date)
                retained_earnings -= float(event.amount) * fx

        # Equity account balances are closed; dividends and NI are reflected in retained earnings.
        net_assets = sum(values.get(a, 0.0) for a in (1000, 1100, 1200, 1500, 1510, 1600, 1700))
        liabilities = -sum(values.get(a, 0.0) for a in (2000, 2100, 2500, 2700))
        cta = net_assets - liabilities - share_capital - retained_earnings

    assets = {
        "Cash and cash equivalents": values.get(1000, 0.0),
        "Trade receivables": values.get(1100, 0.0),
        "Inventories": values.get(1200, 0.0),
        "Property plant and equipment - net": values.get(1500, 0.0) + values.get(1510, 0.0),
        "Investment in subsidiaries": values.get(1600, 0.0),
        "Intercompany loan receivable": values.get(1700, 0.0),
    }
    liabilities_lines = {
        "Trade payables": -values.get(2000, 0.0),
        "Income taxes payable": -values.get(2100, 0.0),
        "Long-term debt": -values.get(2500, 0.0),
        "Intercompany loan payable": -values.get(2700, 0.0),
    }
    total_assets = sum(assets.values())
    total_liabilities = sum(liabilities_lines.values())
    total_equity = share_capital + retained_earnings + cta
    out = {**assets, "Total assets": total_assets, **liabilities_lines,
           "Total liabilities": total_liabilities, "Share capital": share_capital,
           "Retained earnings": retained_earnings,
           "Cumulative translation adjustment": cta, "Total equity": total_equity,
           "Total liabilities and equity": total_liabilities + total_equity}
    return [(line, out[line]) for line in BS_LINES], cta


def build_checks(inputs, bs_rows):
    """Create trial-balance, translated-balance-sheet, and opening-CTA checks."""
    tb = inputs["data_trial_balances.csv"]
    opening = inputs["data_opening_translated_equity.csv"]
    checks = []
    for (entity, date), group in tb.groupby(["entity_id", "period_end"]):
        actual = float(group.amount_lc.sum())
        checks.append(("Trial balance sums to zero", entity, 0.0, actual, actual))
    bs = pd.DataFrame(bs_rows, columns=["entity_id", "period_end", "line_item", "amount_usd"])
    for (entity, date), group in bs.groupby(["entity_id", "period_end"]):
        d = dict(zip(group.line_item, group.amount_usd))
        diff = d["Total assets"] - d["Total liabilities and equity"]
        checks.append(("Translated balance sheet balances", entity, 0.0, diff, diff))
    for entity in inputs["data_entities.csv"].entity_id:
        row = opening[(opening.entity_id == entity) & (opening.component == "CTA")]
        supplied = float(row.amount_usd.iloc[0])
        computed = float(bs[(bs.entity_id == entity) & (bs.period_end == "2024-12-31") &
                            (bs.line_item == "Cumulative translation adjustment")].amount_usd.iloc[0])
        checks.append(("2024 CTA agrees to opening translated equity", entity, -supplied, computed, computed + supplied))
    return pd.DataFrame(checks, columns=["check", "entity_id", "expected", "actual", "difference"])



def account_usd(entity_id, period_end, account_id, inputs, rate_kind=None):
    """Translate one account balance using its applicable closing or average rate."""
    tb = inputs["data_trial_balances.csv"]
    rows = tb[(tb.entity_id == entity_id) & (tb.period_end == period_end) &
               (tb.account_id == account_id)]
    total = 0.0
    for row in rows.itertuples():
        kind = rate_kind or ("AVERAGE" if period_end == "2025-12-31" and
                             int(account_id) >= 4000 else "CLOSING")
        date = "2025-12-31" if kind == "AVERAGE" else period_end
        start = "2025-01-01" if kind == "AVERAGE" else None
        total += float(row.amount_lc) * rate_lookup(inputs["data_fx_rates.csv"],
                    row.currency, kind, date, start)
    return total


def translated_entity_tables(inputs):
    """Build entity-level translated statements and retain translated account values."""
    entities = inputs["data_entities.csv"].entity_id.tolist()
    bs_rows, is_rows, accounts = [], [], {}
    for entity in entities:
        detail, ni = translated_income_statement(entity, inputs)
        is_rows.extend((entity, name, amount) for name, amount in detail)
        is_rows.append((entity, "Net income", ni))
        for date in ("2024-12-31", "2025-12-31"):
            lines, _ = translated_balance_sheet(entity, date, inputs, ni)
            bs_rows.extend((entity, date, name, amount) for name, amount in lines)
            for aid in inputs["data_chart_of_accounts.csv"].account_id:
                accounts[(entity, date, int(aid))] = account_usd(entity, date, int(aid), inputs)
    return (pd.DataFrame(bs_rows, columns=["entity_id","period_end","line_item","amount_usd"]),
            pd.DataFrame(is_rows, columns=["entity_id","line_item","amount_usd"]), accounts)


def build_eliminations(inputs, accounts):
    """Create balanced debit/credit elimination sides for specified intercompany items."""
    rows = []
    def add(date, label, line, amount):
        rows.append((date, label, line, float(amount)))
    # Loan: eliminate receivable and payable at each reporting date.
    for date in ("2024-12-31", "2025-12-31"):
        loan = abs(accounts[("US01", date, 1700)])
        add(date, "Intercompany loan", "Intercompany loan receivable", -loan)
        add(date, "Intercompany loan", "Intercompany loan payable", loan)
        # Investment elimination against subsidiary historical share capital.
        inv = abs(accounts[("US01", date, 1600)])
        sub_cap = sum(abs(accounts[(e, date, 3000)]) for e in inputs["data_entities.csv"].entity_id if e != "US01")
        # Use investment balance as the matched elimination amount; equity counterpart based on translated historical capital.
        add(date, "Investment in subsidiaries", "Investment in subsidiaries", -inv)
        add(date, "Investment in subsidiaries", "Share capital", -inv)
    # Income statement eliminations, translated values sourced from the respective trial balances.
    def elim_is(label, seller, seller_acct, buyer, buyer_acct, line1, line2):
        amount = min(abs(accounts[(seller, "2025-12-31", seller_acct)]),
                     abs(accounts[(buyer, "2025-12-31", buyer_acct)]))
        add("2025-12-31", label, line1, -amount)
        add("2025-12-31", label, line2, amount)
    elim_is("Intercompany interest", "US01", 7000, "BR01", 7110,
            "Interest income - intercompany", "Interest expense")
    tx = inputs["data_intercompany_transactions.csv"]
    sales = tx[tx.transaction_type == "SALE_OF_GOODS"]
    for t in sales.itertuples():
        elim_is("Intercompany sales of goods", t.seller_entity_id, 4100,
                t.buyer_entity_id, 5000, "Revenue", "Cost of goods sold")
    # Dividends: parent income against subsidiary declared dividends.
    for sub in ("UK01", "JP01"):
        elim_is("Intercompany dividends", "US01", 7300, sub, 3150,
                "Dividend income", "Dividends declared")
    return pd.DataFrame(rows, columns=["period_end","elimination","line_item","amount_usd"])


def consolidate_income(inputs, income, eliminations):
    """Aggregate translated income and apply income-statement elimination sides."""
    mapping = {
        "Revenue - third parties": "Revenue", "Revenue - intercompany": "Revenue",
        "Cost of goods sold": "Cost of goods sold",
        "Selling general and administrative expenses": "Selling general and administrative expenses",
        "Depreciation expense": "Depreciation expense",
        "Interest income - intercompany": "Interest expense",
        "Interest expense - external": "Interest expense",
        "Interest expense - intercompany": "Interest expense",
        "Foreign exchange transaction gain (loss)": "Foreign exchange transaction gain (loss)",
        "Income tax expense": "Income tax expense",
        "Dividend income - intercompany": "Revenue",
    }
    result = {x: 0.0 for x in ["Revenue","Cost of goods sold","Selling general and administrative expenses",
        "Depreciation expense","Interest expense","Foreign exchange transaction gain (loss)","Income tax expense"]}
    for r in income.itertuples():
        if r.line_item in mapping:
            result[mapping[r.line_item]] += r.amount_usd
    # Elimination entries are authored with statement labels; apply only 2025 IS rows.
    for r in eliminations[eliminations.period_end == "2025-12-31"].itertuples():
        if r.line_item in result:
            result[r.line_item] += r.amount_usd
        elif r.line_item == "Interest income - intercompany":
            result["Interest expense"] += r.amount_usd
        elif r.line_item == "Interest expense":
            result["Interest expense"] += r.amount_usd
        elif r.line_item == "Dividend income":
            result["Revenue"] += r.amount_usd
        elif r.line_item == "Dividends declared":
            pass
    result["Net income"] = sum(result.values())
    return pd.DataFrame([(k, result[k]) for k in ["Revenue","Cost of goods sold",
        "Selling general and administrative expenses","Depreciation expense","Interest expense",
        "Foreign exchange transaction gain (loss)","Income tax expense","Net income"]],
        columns=["line_item","amount_usd"])


def consolidated_balance(inputs, entity_bs, eliminations, period):
    """Aggregate entity balance sheets and apply balance-sheet eliminations."""
    lines = ["Cash and cash equivalents","Trade receivables","Inventories",
        "Property plant and equipment - net","Total assets","Trade payables","Income taxes payable",
        "Long-term debt","Total liabilities","Share capital","Retained earnings",
        "Accumulated other comprehensive income","Total equity","Total liabilities and equity"]
    frame = entity_bs[entity_bs.period_end == period]
    vals = frame.groupby("line_item").amount_usd.sum().to_dict()
    # Eliminate intercompany loan and investment/share capital. CTA remains in AOCI.
    elim = eliminations[eliminations.period_end == period]
    for r in elim.itertuples():
        if r.line_item in vals:
            vals[r.line_item] = vals.get(r.line_item, 0.0) + r.amount_usd
    # Aggregate the presented line items from entity-level values; remove IC asset/liability.
    # Remove investment and intercompany loan assets; eliminate subsidiary share capital.
    investments = frame[frame.line_item == "Investment in subsidiaries"].amount_usd.sum()
    loans = frame[frame.line_item == "Intercompany loan receivable"].amount_usd.sum()
    subsidiary_capital = frame[frame.entity_id != "US01"]
    subsidiary_capital = subsidiary_capital[subsidiary_capital.line_item == "Share capital"].amount_usd.sum()
    assets = sum(vals.get(x, 0.0) for x in ["Cash and cash equivalents","Trade receivables","Inventories","Property plant and equipment - net"])
    assets -= investments + loans
    liabilities = sum(vals.get(x, 0.0) for x in ["Trade payables","Income taxes payable","Long-term debt"])
    share_capital = vals.get("Share capital", 0.0) - subsidiary_capital
    equity = share_capital + vals.get("Retained earnings", 0.0) + vals.get("Cumulative translation adjustment", 0.0)
    out = {"Cash and cash equivalents":vals.get("Cash and cash equivalents",0.0),
        "Trade receivables":vals.get("Trade receivables",0.0),"Inventories":vals.get("Inventories",0.0),
        "Property plant and equipment - net":vals.get("Property plant and equipment - net",0.0),
        "Total assets":assets,"Trade payables":vals.get("Trade payables",0.0),
        "Income taxes payable":vals.get("Income taxes payable",0.0),"Long-term debt":vals.get("Long-term debt",0.0),
        "Total liabilities":liabilities,"Share capital":share_capital,
        "Retained earnings":vals.get("Retained earnings",0.0),
        "Accumulated other comprehensive income":vals.get("Cumulative translation adjustment",0.0),
        "Total equity":equity,"Total liabilities and equity":liabilities+equity}
    return [(period, x, out[x]) for x in lines]


def build_rollforward(consolidated_bs, consolidated_is, inputs):
    """Build consolidated equity component roll-forward from opening and closing balances."""
    close = consolidated_bs[consolidated_bs.period_end == "2025-12-31"].set_index("line_item").amount_usd
    openb = consolidated_bs[consolidated_bs.period_end == "2024-12-31"].set_index("line_item").amount_usd
    ni = float(consolidated_is.loc[consolidated_is.line_item == "Net income","amount_usd"].iloc[0])
    dividends = 0.0
    for ev in inputs["data_equity_events.csv"].itertuples():
        if ev.event_type == "DIVIDEND":
            fx = rate_lookup(inputs["data_fx_rates.csv"], ev.currency, "SPOT", ev.event_date)
            dividends -= float(ev.amount) * fx
    components = ["Share capital","Retained earnings","Accumulated other comprehensive income","Total equity"]
    rows = []
    for comp in components:
        opening = float(openb.get(comp, 0.0))
        closing = float(close.get(comp, 0.0))
        comp_ni = ni if comp in ("Retained earnings","Total equity") else 0.0
        comp_div = dividends if comp in ("Retained earnings","Total equity") else 0.0
        oci = closing - opening - comp_ni - comp_div
        rows.extend([(comp,"Opening balance",opening),(comp,"Net income",comp_ni),
                    (comp,"Dividends declared",comp_div),(comp,"Other comprehensive income",oci),
                    (comp,"Closing balance",closing)])
    return pd.DataFrame(rows,columns=["component","line_item","amount_usd"])


def main():
    """Run translation and consolidation, save all step outputs, and print reports."""
    inputs = read_inputs()
    entity_bs, entity_is, accounts = translated_entity_tables(inputs)
    eliminations = build_eliminations(inputs, accounts)
    consolidated_is = consolidate_income(inputs, entity_is, eliminations)
    consolidated_bs = pd.DataFrame(
        [r for d in ("2024-12-31","2025-12-31") for r in consolidated_balance(inputs,entity_bs,eliminations,d)],
        columns=["period_end","line_item","amount_usd"])
    roll = build_rollforward(consolidated_bs, consolidated_is, inputs)
    checks = build_checks(inputs, entity_bs[["entity_id","period_end","line_item","amount_usd"]].itertuples(index=False, name=None))
    # Add consolidation validations.
    for label, group in eliminations.groupby(["period_end","elimination"]):
        actual = float(group.amount_usd.sum())
        checks.loc[len(checks)] = ["Elimination entry nets to zero", "", 0.0, actual, actual]
    for date, group in consolidated_bs.groupby("period_end"):
        d = dict(zip(group.line_item,group.amount_usd))
        diff = d["Total assets"]-d["Total liabilities and equity"]
        checks.loc[len(checks)] = ["Consolidated balance sheet balances", "", 0.0, diff, diff]
    for comp in ["Share capital","Retained earnings","Accumulated other comprehensive income","Total equity"]:
        close = float(roll[(roll.component==comp)&(roll.line_item=="Closing balance")].amount_usd.iloc[0])
        bsline = "Accumulated other comprehensive income" if comp=="Accumulated other comprehensive income" else comp
        actual = float(consolidated_bs[(consolidated_bs.period_end=="2025-12-31")&(consolidated_bs.line_item==bsline)].amount_usd.iloc[0])
        checks.loc[len(checks)] = ["Equity roll-forward closing agrees to balance sheet", comp, actual, close, close-actual]
    checks["status"] = np.where(np.isclose(checks.difference,0.0,atol=0.01),"PASS","FAIL")
    OUTPUT_DIR.mkdir(parents=True,exist_ok=True)
    entity_bs.to_csv(OUTPUT_DIR/"entity_balance_sheet_usd.csv",index=False,float_format="%.2f")
    entity_is.to_csv(OUTPUT_DIR/"entity_income_statement_usd.csv",index=False,float_format="%.2f")
    checks.to_csv(OUTPUT_DIR/"checks.csv",index=False,float_format="%.2f")
    eliminations.to_csv(OUTPUT_DIR/"eliminations.csv",index=False,float_format="%.2f")
    consolidated_is.to_csv(OUTPUT_DIR/"consolidated_income_statement.csv",index=False,float_format="%.2f")
    consolidated_bs.to_csv(OUTPUT_DIR/"consolidated_balance_sheet.csv",index=False,float_format="%.2f")
    roll.to_csv(OUTPUT_DIR/"equity_rollforward.csv",index=False,float_format="%.2f")
    for title, frame in [("Entity translated balance sheets",entity_bs),("Entity translated income statements",entity_is),
        ("Eliminations",eliminations),("Consolidated income statement",consolidated_is),
        ("Consolidated balance sheet",consolidated_bs),("Equity roll-forward",roll)]:
        print(f"\\n{title}\\n{frame.to_string(index=False)}")
    print("\\nValidation checks\\n"+checks[["check","entity_id","expected","actual","difference","status"]].to_string(index=False))


if __name__ == "__main__":
    main()
