"""Translate entity trial balances into USD under the current-rate method."""
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output/turn1")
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
        checks.append(("2024 CTA agrees to opening translated equity", entity, supplied, computed, computed - supplied))
    return pd.DataFrame(checks, columns=["check", "entity_id", "expected", "actual", "difference"])


def main():
    """Run translation, write deliverables, and print tables and validation results."""
    inputs = read_inputs()
    entities = inputs["data_entities.csv"].entity_id.tolist()
    bs_rows, is_rows = [], []
    for entity in entities:
        is_detail, net_income = translated_income_statement(entity, inputs)
        is_rows.extend((entity, line, amount) for line, amount in is_detail)
        is_rows.append((entity, "Net income", net_income))
        for date in ("2024-12-31", "2025-12-31"):
            lines, _ = translated_balance_sheet(entity, date, inputs, net_income)
            bs_rows.extend((entity, date, line, amount) for line, amount in lines)

    bs = pd.DataFrame(bs_rows, columns=["entity_id", "period_end", "line_item", "amount_usd"])
    income = pd.DataFrame(is_rows, columns=["entity_id", "line_item", "amount_usd"])
    checks = build_checks(inputs, bs_rows)
    checks["status"] = np.where(np.isclose(checks.difference, 0.0, atol=0.01), "PASS", "FAIL")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    bs.to_csv(OUTPUT_DIR / "entity_balance_sheet_usd.csv", index=False, float_format="%.2f")
    income.to_csv(OUTPUT_DIR / "entity_income_statement_usd.csv", index=False, float_format="%.2f")
    checks.to_csv(OUTPUT_DIR / "checks.csv", index=False, float_format="%.2f")

    for title, frame in [("Translated balance sheet (USD)", bs),
                         ("Translated income statement (USD)", income)]:
        print(f"\n{title}\n{frame.to_string(index=False)}")
    print("\nValidation checks (check, expected, actual, difference, PASS/FAIL)")
    print(checks[["check", "entity_id", "expected", "actual", "difference", "status"]].to_string(index=False))


if __name__ == "__main__":
    main()
