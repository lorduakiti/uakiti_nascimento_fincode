"""Turn 1: translate each entity's FY2025 trial balances into USD (ASC 830-30, current-rate method).

Assets and liabilities use the closing rate, income-statement accounts the 2025 average rate,
share capital the historical rate (opening) or the spot rate of the contribution date, and
dividends the spot rate of the declaration date. The CTA is rolled forward from its opening
balance and the balance sheets are checked against it.

Inputs: original CSV files in data/. Outputs: output/turn1/.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "output" / "turn1"
TOLERANCE = 0.01  # largest absolute difference a check accepts, in amount units

# (line item, chart account ids) for the balance-sheet asset and liability lines
ASSET_LINES = (
    ("Cash and cash equivalents", (1000,)),
    ("Trade receivables", (1100,)),
    ("Inventories", (1200,)),
    ("Property plant and equipment - net", (1500, 1510)),
    ("Investment in subsidiaries", (1600,)),
    ("Intercompany loan receivable", (1700,)),
)
LIABILITY_LINES = (
    ("Trade payables", (2000,)),
    ("Income taxes payable", (2100,)),
    ("Long-term debt", (2500,)),
    ("Intercompany loan payable", (2700,)),
)


def read_inputs() -> dict[str, pd.DataFrame]:
    """Read every input CSV listed in the brief from the data folder."""
    file_names = (
        ("entities", "data_entities.csv"),
        ("accounts", "data_chart_of_accounts.csv"),
        ("trial_balances", "data_trial_balances.csv"),
        ("fx", "data_fx_rates.csv"),
        ("opening_equity", "data_opening_translated_equity.csv"),
        ("equity_events", "data_equity_events.csv"),
        ("ic_balances", "data_intercompany_balances.csv"),
        ("ic_transactions", "data_intercompany_transactions.csv"),
        ("ppe", "data_ppe_rollforward_lc.csv"),
    )
    return {key: pd.read_csv(DATA_DIR / file_name, encoding="utf-8") for key, file_name in file_names}


def derive_period_ends(trial_balances: pd.DataFrame) -> tuple[str, str]:
    """Return the opening (POST_CLOSING) and closing (PRE_CLOSING) balance-sheet dates."""
    opening = trial_balances.loc[trial_balances["tb_stage"] == "POST_CLOSING", "period_end"].max()
    closing = trial_balances.loc[trial_balances["tb_stage"] == "PRE_CLOSING", "period_end"].max()
    return str(opening), str(closing)


def lookup_rate(fx_rates: pd.DataFrame, currency: str, rate_type: str, rate_date: str) -> float:
    """Return the single USD-per-unit rate for a currency, rate type and date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == rate_type)
        & (fx_rates["rate_date"] == rate_date)
    )
    rates = fx_rates.loc[mask, "usd_per_unit"]
    if len(rates) != 1:
        raise ValueError(f"Expected one {rate_type} rate for {currency} on {rate_date}, found {len(rates)}")
    return float(rates.iloc[0])


def entity_rates(fx_rates: pd.DataFrame, currency: str, opening_date: str, closing_date: str) -> dict[str, float]:
    """Return the opening closing rate, closing rate and 2025 average rate of a currency."""
    return {
        "opening": lookup_rate(fx_rates, currency, "CLOSING", opening_date),
        "closing": lookup_rate(fx_rates, currency, "CLOSING", closing_date),
        "average": lookup_rate(fx_rates, currency, "AVERAGE", closing_date),
    }


def stage_balances(trial_balances: pd.DataFrame, entity_id: str, stage: str, period_end: str) -> pd.Series:
    """Return one entity's local-currency balances at one trial-balance stage, indexed by account_id."""
    mask = (
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["tb_stage"] == stage)
        & (trial_balances["period_end"] == period_end)
    )
    rows = trial_balances.loc[mask]
    return pd.Series(rows["amount_lc"].to_numpy(dtype=float), index=rows["account_id"].to_numpy(dtype=int))


def amount_of(balances: pd.Series, account_ids) -> float:
    """Sum the balances of the given accounts; an account missing from the trial balance counts as zero."""
    return float(balances.reindex(list(account_ids), fill_value=0.0).sum())


def ids_of_statement(accounts: pd.DataFrame, statement: str) -> list[int]:
    """Return the chart account ids of one statement (BS or IS)."""
    return [int(a) for a in accounts.loc[accounts["statement"] == statement, "account_id"]]


def ids_of_types(accounts: pd.DataFrame, account_types) -> list[int]:
    """Return the chart account ids of the given account types."""
    return [int(a) for a in accounts.loc[accounts["account_type"].isin(account_types), "account_id"]]


def net_assets_lc(balances: pd.Series, accounts: pd.DataFrame) -> float:
    """Return net assets in local currency: assets minus liabilities."""
    return amount_of(balances, ids_of_types(accounts, ("ASSET", "LIABILITY")))


def net_income_lc(balances: pd.Series, accounts: pd.DataFrame) -> float:
    """Return the net income of the period in local currency (profit positive)."""
    return -amount_of(balances, ids_of_statement(accounts, "IS"))


def income_statement_usd(balances: pd.Series, accounts: pd.DataFrame, average_rate: float) -> list[tuple[str, float]]:
    """Return every income-statement account in USD: revenues and gains positive, expenses and losses negative."""
    is_accounts = accounts.loc[accounts["statement"] == "IS"]
    return [
        (str(name), -amount_of(balances, [int(acc)]) * average_rate)
        for acc, name in zip(is_accounts["account_id"], is_accounts["account_name"])
    ]


def reported_opening_equity(opening_equity: pd.DataFrame, entity_id: str) -> dict[str, float]:
    """Return one entity's reported 2024-12-31 equity in USD, credit positive (a CTA loss is negative)."""
    rows = opening_equity.loc[opening_equity["entity_id"] == entity_id]
    debit = {str(c): float(a) for c, a in zip(rows["component"], rows["amount_usd"])}
    return {
        "Share capital": 0.0 - debit["SHARE_CAPITAL"],
        "Retained earnings": 0.0 - debit["RETAINED_EARNINGS"],
        "CTA": 0.0 - debit["CTA"],
    }


def entity_events(equity_events: pd.DataFrame, fx_rates: pd.DataFrame, entity_id: str) -> pd.DataFrame:
    """Return one entity's 2025 equity events with signed local amounts and spot-rate USD amounts."""
    rows = equity_events.loc[equity_events["entity_id"] == entity_id].copy()
    signs = rows["event_type"].map({"DIVIDEND": -1.0, "CAPITAL_CONTRIBUTION": 1.0})
    rows["signed_lc"] = rows["amount"] * signs
    rows["spot"] = [lookup_rate(fx_rates, c, "SPOT", d) for c, d in zip(rows["currency"], rows["event_date"])]
    rows["signed_usd"] = rows["signed_lc"] * rows["spot"]
    return rows


def event_total(events: pd.DataFrame, event_type: str, column: str) -> float:
    """Sum one column over the equity events of one type."""
    return float(events.loc[events["event_type"] == event_type, column].sum())


def balance_sheet_lines(balances: pd.Series, rate: float, equity: dict[str, float]) -> list[tuple[str, float]]:
    """Translate the asset and liability accounts at one rate and append the equity section in USD."""
    asset_rows = [(name, amount_of(balances, ids) * rate) for name, ids in ASSET_LINES]
    liability_rows = [(name, -amount_of(balances, ids) * rate) for name, ids in LIABILITY_LINES]
    total_assets = sum(value for _, value in asset_rows)
    total_liabilities = sum(value for _, value in liability_rows)
    total_equity = sum(equity.values())
    return [
        *asset_rows,
        ("Total assets", total_assets),
        *liability_rows,
        ("Total liabilities", total_liabilities),
        ("Share capital", equity["Share capital"]),
        ("Retained earnings", equity["Retained earnings"]),
        ("Cumulative translation adjustment", equity["Cumulative translation adjustment"]),
        ("Total equity", total_equity),
        ("Total liabilities and equity", total_liabilities + total_equity),
    ]


def translate_entity(entity_id: str, currency: str, inputs: dict, opening_date: str, closing_date: str) -> dict:
    """Translate one entity: the 2024-12-31 and 2025-12-31 balance sheets and the 2025 income statement."""
    accounts = inputs["accounts"]
    fx_rates = inputs["fx"]
    trial_balances = inputs["trial_balances"]
    rates = entity_rates(fx_rates, currency, opening_date, closing_date)
    tb_open = stage_balances(trial_balances, entity_id, "POST_CLOSING", opening_date)
    tb_close = stage_balances(trial_balances, entity_id, "PRE_CLOSING", closing_date)
    events = entity_events(inputs["equity_events"], fx_rates, entity_id)
    reported = reported_opening_equity(inputs["opening_equity"], entity_id)

    na_open_lc = net_assets_lc(tb_open, accounts)
    na_close_lc = net_assets_lc(tb_close, accounts)
    ni_lc = net_income_lc(tb_close, accounts)
    is_lines = income_statement_usd(tb_close, accounts, rates["average"])
    ni_usd = sum(value for _, value in is_lines)
    event_lc = float(events["signed_lc"].sum())
    event_effect = float((events["signed_lc"] * (rates["closing"] - events["spot"])).sum())

    sc_open = reported["Share capital"]
    re_open = reported["Retained earnings"]
    cta_open = na_open_lc * rates["opening"] - sc_open - re_open
    cta_movement = (
        na_open_lc * (rates["closing"] - rates["opening"])
        + ni_lc * (rates["closing"] - rates["average"])
        + event_effect
    )
    cta_close = cta_open + cta_movement
    sc_close = sc_open + event_total(events, "CAPITAL_CONTRIBUTION", "signed_usd")
    re_close = re_open + ni_usd + event_total(events, "DIVIDEND", "signed_usd")

    return {
        "entity_id": entity_id,
        "rates": rates,
        "tb_open": tb_open,
        "tb_close": tb_close,
        "events": events,
        "reported_cta": reported["CTA"],
        "na_open_lc": na_open_lc,
        "na_close_lc": na_close_lc,
        "ni_lc": ni_lc,
        "event_lc": event_lc,
        "ni_usd": ni_usd,
        "is_lines": is_lines,
        "cta_open": cta_open,
        "cta_close": cta_close,
        "bs_open": balance_sheet_lines(
            tb_open,
            rates["opening"],
            {"Share capital": sc_open, "Retained earnings": re_open, "Cumulative translation adjustment": cta_open},
        ),
        "bs_close": balance_sheet_lines(
            tb_close,
            rates["closing"],
            {"Share capital": sc_close, "Retained earnings": re_close, "Cumulative translation adjustment": cta_close},
        ),
    }


def ppe_amount(ppe: pd.DataFrame, entity_id: str, component: str, movement: str) -> float:
    """Return one fixed-asset roll-forward amount in local currency."""
    mask = (ppe["entity_id"] == entity_id) & (ppe["component"] == component) & (ppe["movement"] == movement)
    return float(ppe.loc[mask, "amount_lc"].sum())


def ic_balance_usd(ic_balances: pd.DataFrame, fx_rates: pd.DataFrame, as_of: str, column: str, entity_id: str) -> float:
    """Return the intercompany balances of one entity at one date in USD (closing rate of the denomination)."""
    rows = ic_balances.loc[(ic_balances["as_of"] == as_of) & (ic_balances[column] == entity_id)]
    return float(
        sum(
            float(amount) * lookup_rate(fx_rates, currency, "CLOSING", as_of)
            for amount, currency in zip(rows["amount"], rows["denomination_currency"])
        )
    )


def ic_amount(ic_balances: pd.DataFrame, as_of: str, column: str, entity_id: str, denomination: str) -> float:
    """Return the intercompany balances of one entity at one date in their denomination currency."""
    mask = (
        (ic_balances["as_of"] == as_of)
        & (ic_balances[column] == entity_id)
        & (ic_balances["denomination_currency"] == denomination)
    )
    return float(ic_balances.loc[mask, "amount"].sum())


def usd_loan_loss_lc(ic_balances: pd.DataFrame, rates: dict, entity_id: str, opening_date: str, closing_date: str) -> float:
    """Return the FX loss in local currency on the entity's USD-denominated intercompany payable (as a debit)."""
    closing_usd = ic_amount(ic_balances, closing_date, "debtor_entity_id", entity_id, "USD")
    opening_usd = ic_amount(ic_balances, opening_date, "debtor_entity_id", entity_id, "USD")
    return closing_usd / rates["closing"] - opening_usd / rates["opening"]


def transactions_usd(transactions: pd.DataFrame, fx_rates: pd.DataFrame, role_column: str, entity_id: str,
                     transaction_type: str, closing_date: str) -> float:
    """Return intercompany transactions of one type for one role in USD at the 2025 average rate."""
    rows = transactions.loc[
        (transactions[role_column] == entity_id) & (transactions["transaction_type"] == transaction_type)
    ]
    return float(
        sum(
            float(amount) * lookup_rate(fx_rates, currency, "AVERAGE", closing_date)
            for amount, currency in zip(rows["amount"], rows["denomination_currency"])
        )
    )


def usd_at_spot(inputs: dict, event_type: str, counterparty: str) -> float:
    """Return the USD value at spot of all equity events of one type whose counterparty is the given entity."""
    events = inputs["equity_events"]
    fx_rates = inputs["fx"]
    rows = events.loc[(events["event_type"] == event_type) & (events["counterparty_entity_id"] == counterparty)]
    return float(
        sum(
            float(amount) * lookup_rate(fx_rates, currency, "SPOT", date)
            for amount, currency, date in zip(rows["amount"], rows["currency"], rows["event_date"])
        )
    )


def make_check(name: str, entity_id: str, expected: float, actual: float) -> dict:
    """Build one validation record with its difference and PASS/FAIL status."""
    expected = float(expected)
    actual = float(actual)
    difference = actual - expected
    status = "PASS" if abs(difference) <= TOLERANCE else "FAIL"
    return {
        "check": name,
        "entity_id": entity_id,
        "expected": expected,
        "actual": actual,
        "difference": difference,
        "status": status,
    }


def entity_checks(result: dict, inputs: dict, opening_date: str, closing_date: str) -> list[dict]:
    """Return the validation checks that apply to one translated entity."""
    eid = result["entity_id"]
    rates = result["rates"]
    fx_rates = inputs["fx"]
    ic_balances = inputs["ic_balances"]
    transactions = inputs["ic_transactions"]
    ppe = inputs["ppe"]
    tb_open = result["tb_open"]
    tb_close = result["tb_close"]
    events = result["events"]
    bs_open = dict(result["bs_open"])
    bs_close = dict(result["bs_close"])
    is_usd = dict(result["is_lines"])

    checks = [
        make_check(f"Trial balance sums to zero, {opening_date}", eid, 0.0, tb_open.sum()),
        make_check(f"Trial balance sums to zero, {closing_date}", eid, 0.0, tb_close.sum()),
        make_check(f"Balance sheet balances, {opening_date}", eid,
                   bs_open["Total assets"], bs_open["Total liabilities and equity"]),
        make_check(f"Balance sheet balances, {closing_date}", eid,
                   bs_close["Total assets"], bs_close["Total liabilities and equity"]),
        make_check(f"CTA {opening_date}: computed vs reported", eid,
                   result["reported_cta"], result["cta_open"]),
        make_check("Net assets roll-forward, local currency", eid,
                   result["na_open_lc"] + result["ni_lc"] + result["event_lc"], result["na_close_lc"]),
        make_check("PPE net ties to trial balance", eid,
                   ppe_amount(ppe, eid, "GROSS", "CLOSING") + ppe_amount(ppe, eid, "ACCUMULATED_DEPRECIATION", "CLOSING"),
                   amount_of(tb_close, (1500, 1510))),
        make_check("Depreciation expense ties to trial balance", eid,
                   -ppe_amount(ppe, eid, "ACCUMULATED_DEPRECIATION", "DEPRECIATION"),
                   amount_of(tb_close, (6100,))),
        make_check("Dividends declared tie to equity events", eid,
                   -event_total(events, "DIVIDEND", "signed_lc"), amount_of(tb_close, (3150,))),
        make_check("Share capital movement ties to contributions", eid,
                   event_total(events, "CAPITAL_CONTRIBUTION", "signed_lc"),
                   -(amount_of(tb_close, (3000,)) - amount_of(tb_open, (3000,)))),
        make_check("Intercompany sales revenue ties to transactions", eid,
                   transactions_usd(transactions, fx_rates, "seller_entity_id", eid, "SALE_OF_GOODS", closing_date),
                   is_usd["Revenue - intercompany"]),
        make_check("Intercompany interest income ties to transactions", eid,
                   transactions_usd(transactions, fx_rates, "seller_entity_id", eid, "INTEREST", closing_date),
                   is_usd["Interest income - intercompany"]),
        make_check("Intercompany interest expense ties to transactions", eid,
                   -transactions_usd(transactions, fx_rates, "buyer_entity_id", eid, "INTEREST", closing_date),
                   is_usd["Interest expense - intercompany"]),
        make_check("FX loss on USD intercompany loan, local currency", eid,
                   usd_loan_loss_lc(ic_balances, rates, eid, opening_date, closing_date),
                   amount_of(tb_close, (7200,))),
        make_check("Dividend income ties to subsidiary dividends at spot", eid,
                   usd_at_spot(inputs, "DIVIDEND", eid), is_usd["Dividend income - intercompany"]),
        make_check("Investment in subsidiaries movement ties to contributions made", eid,
                   usd_at_spot(inputs, "CAPITAL_CONTRIBUTION", eid),
                   bs_close["Investment in subsidiaries"] - bs_open["Investment in subsidiaries"]),
    ]
    for as_of, bs in ((opening_date, bs_open), (closing_date, bs_close)):
        checks.append(make_check(
            f"Intercompany loan receivable {as_of} ties to balances file", eid,
            ic_balance_usd(ic_balances, fx_rates, as_of, "creditor_entity_id", eid),
            bs["Intercompany loan receivable"],
        ))
        checks.append(make_check(
            f"Intercompany loan payable {as_of} ties to balances file", eid,
            ic_balance_usd(ic_balances, fx_rates, as_of, "debtor_entity_id", eid),
            bs["Intercompany loan payable"],
        ))
    return checks


def balance_sheet_table(results: list[dict], opening_date: str, closing_date: str) -> pd.DataFrame:
    """Build the translated balance-sheet table for every entity and date."""
    rows = []
    for result in results:
        for period_end, key in ((opening_date, "bs_open"), (closing_date, "bs_close")):
            rows.extend(
                {"entity_id": result["entity_id"], "period_end": period_end, "line_item": line, "amount_usd": value}
                for line, value in result[key]
            )
    return pd.DataFrame(rows, columns=["entity_id", "period_end", "line_item", "amount_usd"])


def income_statement_table(results: list[dict]) -> pd.DataFrame:
    """Build the translated 2025 income-statement table, with net income as the last row per entity."""
    rows = []
    for result in results:
        lines = [*result["is_lines"], ("Net income", result["ni_usd"])]
        rows.extend(
            {"entity_id": result["entity_id"], "line_item": line, "amount_usd": value}
            for line, value in lines
        )
    return pd.DataFrame(rows, columns=["entity_id", "line_item", "amount_usd"])


def check_table(results: list[dict], inputs: dict, opening_date: str, closing_date: str) -> pd.DataFrame:
    """Build the validation table for all entities."""
    rows = []
    for result in results:
        rows.extend(entity_checks(result, inputs, opening_date, closing_date))
    return pd.DataFrame(rows, columns=["check", "entity_id", "expected", "actual", "difference", "status"])


def format_amount(value: float) -> str:
    """Format an amount for the terminal with thousands separators and two decimals."""
    return f"{value:,.2f}"


def print_table(title: str, frame: pd.DataFrame) -> None:
    """Print one titled table to the terminal."""
    print(f"\n{title}\n{'-' * len(title)}")
    print(frame.to_string(index=False, float_format=format_amount))


def save_table(frame: pd.DataFrame, file_name: str) -> None:
    """Save one output table as plain CSV numbers in the output folder."""
    frame.to_csv(OUTPUT_DIR / file_name, index=False, float_format="%.6f")


def main() -> None:
    """Translate all entities, print the tables and checks, and save the output files."""
    inputs = read_inputs()
    opening_date, closing_date = derive_period_ends(inputs["trial_balances"])
    entities = inputs["entities"]
    results = [
        translate_entity(entity_id, currency, inputs, opening_date, closing_date)
        for entity_id, currency in zip(entities["entity_id"], entities["functional_currency"])
    ]

    bs_table = balance_sheet_table(results, opening_date, closing_date)
    is_table = income_statement_table(results)
    checks = check_table(results, inputs, opening_date, closing_date)

    print_table("Translated balance sheets (USD)", bs_table)
    print_table("Translated 2025 income statements (USD)", is_table)
    print_table("Validation checks", checks)
    failed = int((checks["status"] == "FAIL").sum())
    print(f"\n{len(checks)} checks run, {failed} failed.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_table(bs_table, "entity_balance_sheet_usd.csv")
    save_table(is_table, "entity_income_statement_usd.csv")
    save_table(checks, "checks.csv")
    print(f"\nSaved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()