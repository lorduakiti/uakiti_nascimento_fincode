"""Turn 3: translate (ASC 830-30), consolidate (ASC 810) and complete the three-statement model
(ASC 230 cash flow statement and PP&E roll-forward).

Step 1 translates each entity with the current-rate method. Step 2 eliminates the intercompany
loan, interest, sales, dividends and investment, then builds the consolidated income statement,
balance sheet and equity roll-forward. Step 3 builds the consolidated cash flow statement by
indirect method and an entity and group PP&E roll-forward in USD.

Eliminations are shown debit positive and credit negative so that each entry can be checked to net to zero.

Inputs: original CSV files in data/. Outputs: output/turn3/.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "output" / "turn3"
TOLERANCE = 0.01  # largest absolute difference a check accepts, in amount units
CHECK_COLUMNS = ("check", "entity_id", "expected", "actual", "difference", "status")
PPE_COLUMNS = ("entity_id", "component", "line_item", "amount_usd")
CASH_COLUMNS = ("section", "line_item", "amount_usd")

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

ASSET_NAMES = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - net",
    "Investment in subsidiaries",
    "Intercompany loan receivable",
)
LIABILITY_NAMES = ("Trade payables", "Income taxes payable", "Long-term debt", "Intercompany loan payable")

# consolidated income-statement lines: label -> chart account names that feed it
CONSOLIDATED_IS_LINES = (
    ("Revenue", ("Revenue - third parties", "Revenue - intercompany")),
    ("Cost of goods sold", ("Cost of goods sold",)),
    ("Selling general and administrative expenses", ("Selling general and administrative expenses",)),
    ("Depreciation expense", ("Depreciation expense",)),
    ("Interest expense", ("Interest expense - external", "Interest expense - intercompany")),
    ("Foreign exchange transaction gain (loss)", ("Foreign exchange transaction gain (loss)",)),
    ("Income tax expense", ("Income tax expense",)),
)

CONSOLIDATED_BS_ORDER = (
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
)

# transaction type -> (income-side account of seller, expense-side account of buyer)
TRANSACTION_ACCOUNTS = {
    "SALE_OF_GOODS": ("Revenue - intercompany", "Cost of goods sold"),
    "INTEREST": ("Interest income - intercompany", "Interest expense - intercompany"),
}
TRANSACTION_LABELS = {
    "SALE_OF_GOODS": "3. Intercompany sales of goods",
    "INTEREST": "2. Intercompany interest",
}

# cash flow statement layout (line names used by the consolidated cash flow)
OPERATING_LINES = (
    "Net income",
    "Depreciation expense",
    "Intercompany loan remeasurement (non-cash FX loss)",
    "Change in trade receivables",
    "Change in inventories",
    "Change in trade payables",
    "Change in income taxes payable",
)
INVESTING_LINES = ("Capital expenditures",)
FINANCING_LINES = (
    "Dividends paid to shareholders",
    "Borrowings of long-term debt",
    "Repayments of long-term debt",
)

PPE_COMPONENTS = ("Gross cost", "Accumulated depreciation", "Net book value")
PPE_LINES = ("Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference", "Closing balance")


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
    return pd.DataFrame(rows, columns=CHECK_COLUMNS)


def results_by_id(results: list[dict]) -> dict[str, dict]:
    """Index the translated entity results by entity_id."""
    return {result["entity_id"]: result for result in results}


def parent_and_subsidiaries(entities: pd.DataFrame) -> tuple[str, list[str]]:
    """Return the parent entity id (the entity without a parent) and the ids of its subsidiaries."""
    parent = str(entities.loc[entities["parent_entity_id"].isna(), "entity_id"].iloc[0])
    subs = [str(e) for e in entities.loc[entities["parent_entity_id"] == parent, "entity_id"]]
    return parent, subs


def income_statement_names(accounts: pd.DataFrame) -> list[str]:
    """Return the names of the income-statement accounts of the chart of accounts."""
    return [str(name) for name in accounts.loc[accounts["statement"] == "IS", "account_name"]]


def make_side(period_end: str, elimination: str, line_item: str, debit: float, target: str, kind: str) -> dict:
    """Build one side of an elimination entry; debit is positive, credit negative."""
    return {
        "period_end": period_end,
        "elimination": elimination,
        "line_item": line_item,
        "amount_usd": float(debit),
        "target": target,
        "kind": kind,
    }


def side_effect(side: dict) -> float:
    """Return the effect of one elimination side on its consolidated line, in presentation sign."""
    return side["amount_usd"] if side["kind"] == "asset" else -side["amount_usd"]


def loan_sides(results_map: dict, inputs: dict, dates: tuple) -> list[dict]:
    """Return the two sides of the intercompany loan elimination at each balance-sheet date."""
    balances = inputs["ic_balances"]
    label = "1. Intercompany loan"
    sides = []
    for period_end, key in dates:
        loans = balances.loc[(balances["as_of"] == period_end) & (balances["instrument"] == "LOAN")]
        for _, loan in loans.iterrows():
            creditor = str(loan["creditor_entity_id"])
            debtor = str(loan["debtor_entity_id"])
            receivable = dict(results_map[creditor][key])["Intercompany loan receivable"]
            payable = dict(results_map[debtor][key])["Intercompany loan payable"]
            sides.append(make_side(period_end, label, f"Intercompany loan payable - {debtor}",
                                   payable, "Intercompany loan payable", "other"))
            sides.append(make_side(period_end, label, f"Intercompany loan receivable - {creditor}",
                                   -receivable, "Intercompany loan receivable", "asset"))
    return sides


def investment_sides(results_map: dict, parent: str, subs: list[str], dates: tuple) -> list[dict]:
    """Return the two sides of the investment elimination (share capital in historical USD) at each date."""
    label = "5. Investment in subsidiaries"
    sides = []
    for period_end, key in dates:
        capital = sum(dict(results_map[sub][key])["Share capital"] for sub in subs)
        investment = dict(results_map[parent][key])["Investment in subsidiaries"]
        sides.append(make_side(period_end, label, "Share capital of subsidiaries",
                               capital, "Share capital", "other"))
        sides.append(make_side(period_end, label, f"Investment in subsidiaries - {parent}",
                               -investment, "Investment in subsidiaries", "asset"))
    return sides


def transaction_sides(inputs: dict, closing_date: str) -> list[dict]:
    """Return the two sides of each 2025 intercompany sale or interest transaction, at the average rate."""
    fx_rates = inputs["fx"]
    sides = []
    for _, tx in inputs["ic_transactions"].iterrows():
        kind_type = str(tx["transaction_type"])
        income_account, expense_account = TRANSACTION_ACCOUNTS[kind_type]
        seller = str(tx["seller_entity_id"])
        buyer = str(tx["buyer_entity_id"])
        usd = float(tx["amount"]) * lookup_rate(fx_rates, str(tx["denomination_currency"]), "AVERAGE", closing_date)
        label = f"{TRANSACTION_LABELS[kind_type]} ({tx['transaction_id']})"
        sides.append(make_side(closing_date, label, f"{income_account} - {seller}",
                               usd, income_account, "other"))
        sides.append(make_side(closing_date, label, f"{expense_account} - {buyer}",
                               -usd, expense_account, "other"))
    return sides


def dividend_sides(inputs: dict, closing_date: str) -> list[dict]:
    """Return the two sides of each intercompany dividend: the receiver's income and the payer's dividends."""
    events = inputs["equity_events"]
    fx_rates = inputs["fx"]
    sides = []
    for _, event in events.loc[events["event_type"] == "DIVIDEND"].iterrows():
        if not isinstance(event["counterparty_entity_id"], str):
            continue  # dividends to external shareholders are not eliminated
        payer = str(event["entity_id"])
        receiver = str(event["counterparty_entity_id"])
        usd = float(event["amount"]) * lookup_rate(fx_rates, str(event["currency"]), "SPOT", str(event["event_date"]))
        label = f"4. Intercompany dividends ({event['event_id']})"
        sides.append(make_side(closing_date, label, f"Dividend income - intercompany - {receiver}",
                               usd, "Dividend income - intercompany", "other"))
        sides.append(make_side(closing_date, label, f"Dividends declared - {payer}",
                               -usd, "Retained earnings", "other"))
    return sides


def dividends_usd(inputs: dict, intercompany: bool) -> float:
    """Return the USD value at spot of 2025 dividends, intercompany or to external shareholders."""
    events = inputs["equity_events"]
    fx_rates = inputs["fx"]
    total = 0.0
    for _, event in events.loc[events["event_type"] == "DIVIDEND"].iterrows():
        is_intercompany = isinstance(event["counterparty_entity_id"], str)
        if is_intercompany == intercompany:
            total += float(event["amount"]) * lookup_rate(fx_rates, str(event["currency"]), "SPOT", str(event["event_date"]))
    return total


def elimination_sides(results_map: dict, parent: str, subs: list[str], inputs: dict,
                      opening_date: str, closing_date: str) -> list[dict]:
    """Return every side of every intercompany elimination entry, for both years."""
    dates = ((opening_date, "bs_open"), (closing_date, "bs_close"))
    return [
        *loan_sides(results_map, inputs, dates),
        *investment_sides(results_map, parent, subs, dates),
        *transaction_sides(inputs, closing_date),
        *dividend_sides(inputs, closing_date),
    ]


def elimination_table(sides: list[dict]) -> pd.DataFrame:
    """Build the eliminations table: one row per side of each entry, debit positive and credit negative."""
    rows = [
        {"period_end": s["period_end"], "elimination": s["elimination"],
         "line_item": s["line_item"], "amount_usd": s["amount_usd"]}
        for s in sides
    ]
    return pd.DataFrame(rows, columns=["period_end", "elimination", "line_item", "amount_usd"])


def effects_by_target(sides: list[dict], period_end: str) -> dict[str, float]:
    """Return the total effect of the eliminations dated period_end on each target line."""
    effects: dict[str, float] = {}
    for side in sides:
        if side["period_end"] == period_end:
            effects[side["target"]] = effects.get(side["target"], 0.0) + side_effect(side)
    return effects


def sum_maps(maps: list[dict]) -> dict[str, float]:
    """Add several name-to-amount maps line by line."""
    total: dict[str, float] = {}
    for mapping in maps:
        for name, amount in mapping.items():
            total[name] = total.get(name, 0.0) + float(amount)
    return total


def consolidated_balance_sheet(results: list[dict], sides: list[dict], accounts: pd.DataFrame,
                               period_end: str, key: str) -> dict[str, float]:
    """Return the consolidated balance sheet at one date, including eliminated lines and totals."""
    aggregate = sum_maps([dict(r[key]) for r in results])
    effects = effects_by_target(sides, period_end)
    is_names = income_statement_names(accounts)
    income_effect = sum(value for target, value in effects.items() if target in is_names)

    def value(line: str) -> float:
        """Return the aggregated entity amount of a line plus its elimination effect."""
        return aggregate.get(line, 0.0) + effects.get(line, 0.0)

    bal = {name: value(name) for name in (*ASSET_NAMES, *LIABILITY_NAMES, "Share capital")}
    bal["Retained earnings"] = value("Retained earnings") + income_effect
    bal["Accumulated other comprehensive income"] = value("Cumulative translation adjustment")
    bal["Total assets"] = sum(bal[name] for name in ASSET_NAMES)
    bal["Total liabilities"] = sum(bal[name] for name in LIABILITY_NAMES)
    bal["Total equity"] = (bal["Share capital"] + bal["Retained earnings"]
                           + bal["Accumulated other comprehensive income"])
    bal["Total liabilities and equity"] = bal["Total liabilities"] + bal["Total equity"]
    return bal


def consolidated_income_accounts(results: list[dict], sides: list[dict], accounts: pd.DataFrame,
                                 period_end: str) -> dict[str, float]:
    """Return every consolidated income-statement account for a period, after eliminations."""
    aggregate = sum_maps([dict(r["is_lines"]) for r in results])
    effects = effects_by_target(sides, period_end)
    return {name: aggregate.get(name, 0.0) + effects.get(name, 0.0) for name in income_statement_names(accounts)}


def consolidated_income_lines(account_values: dict[str, float]) -> dict[str, float]:
    """Return the consolidated income-statement lines in the order of the brief, with net income last."""
    lines = {label: sum(account_values[name] for name in names) for label, names in CONSOLIDATED_IS_LINES}
    lines["Net income"] = sum(account_values.values())
    return lines


def equity_rollforward(results: list[dict], sides: list[dict], closing_date: str,
                       bal_open: dict[str, float], net_income: float) -> tuple[pd.DataFrame, dict]:
    """Build the equity roll-forward for share capital, retained earnings, AOCI and total equity."""
    effects = effects_by_target(sides, closing_date)
    dividends = (sum(float(r["events"].loc[r["events"]["event_type"] == "DIVIDEND", "signed_usd"].sum())
                     for r in results)
                 + effects.get("Retained earnings", 0.0))
    oci = sum(r["cta_close"] - r["cta_open"] for r in results)
    components = {
        "Share capital": (bal_open["Share capital"], 0.0, 0.0, 0.0),
        "Retained earnings": (bal_open["Retained earnings"], net_income, dividends, 0.0),
        "Accumulated other comprehensive income": (
            bal_open["Accumulated other comprehensive income"], 0.0, 0.0, oci),
    }
    total = tuple(sum(values[i] for values in components.values()) for i in range(4))
    components["Total equity"] = total

    rows = []
    blocks: dict[str, dict[str, float]] = {}
    for name, (opening, net, div, other) in components.items():
        closing = opening + net + div + other
        blocks[name] = {"opening": opening, "net_income": net, "dividends": div, "oci": other, "closing": closing}
        for line, amount in (("Opening balance", opening), ("Net income", net),
                             ("Dividends declared", div), ("Other comprehensive income", other),
                             ("Closing balance", closing)):
            rows.append({"component": name, "line_item": line, "amount_usd": amount})
    table = pd.DataFrame(rows, columns=["component", "line_item", "amount_usd"])
    return table, blocks


def consolidated_bs_table(bal_open: dict, bal_close: dict, opening_date: str, closing_date: str) -> pd.DataFrame:
    """Build the consolidated balance-sheet table for both dates in the order of the brief."""
    rows = []
    for period_end, bal in ((opening_date, bal_open), (closing_date, bal_close)):
        rows.extend(
            {"period_end": period_end, "line_item": line, "amount_usd": bal[line]}
            for line in CONSOLIDATED_BS_ORDER
        )
    return pd.DataFrame(rows, columns=["period_end", "line_item", "amount_usd"])


def consolidated_is_table(lines: dict[str, float]) -> pd.DataFrame:
    """Build the consolidated income-statement table."""
    rows = [{"line_item": name, "amount_usd": amount} for name, amount in lines.items()]
    return pd.DataFrame(rows, columns=["line_item", "amount_usd"])


def group_checks(results: list[dict], results_map: dict, sides: list[dict], inputs: dict,
                 parent: str, opening_date: str, closing_date: str, bal_open: dict, bal_close: dict,
                 is_accounts: dict, blocks: dict) -> list[dict]:
    """Return the group-level validation checks of the consolidation."""
    checks = []
    totals: dict[tuple[str, str], float] = {}
    for side in sides:
        key = (side["period_end"], side["elimination"])
        totals[key] = totals.get(key, 0.0) + side["amount_usd"]
    for (period_end, elimination), total in totals.items():
        checks.append(make_check(f"Elimination nets to zero: {elimination}, {period_end}", "GROUP", 0.0, total))

    for period_end, bal in ((opening_date, bal_open), (closing_date, bal_close)):
        checks.append(make_check(f"Consolidated balance sheet balances, {period_end}", "GROUP",
                                 bal["Total assets"], bal["Total liabilities and equity"]))
        for line in ("Intercompany loan receivable", "Intercompany loan payable", "Investment in subsidiaries"):
            checks.append(make_check(f"{line} eliminated to zero, {period_end}", "GROUP", 0.0, bal[line]))

    checks.append(make_check(
        f"Intercompany income eliminated to zero, {closing_date}", "GROUP", 0.0,
        is_accounts["Interest income - intercompany"] + is_accounts["Dividend income - intercompany"]))
    checks.append(make_check(
        f"Share capital equals parent share capital, {closing_date}", "GROUP",
        dict(results_map[parent]["bs_close"])["Share capital"], bal_close["Share capital"]))
    checks.append(make_check(
        f"Accumulated OCI equals sum of entity CTA, {closing_date}", "GROUP",
        sum(r["cta_close"] for r in results), bal_close["Accumulated other comprehensive income"]))
    checks.append(make_check(
        f"Revenue equals third-party revenue, {closing_date}", "GROUP",
        sum(dict(r["is_lines"])["Revenue - third parties"] for r in results),
        is_accounts["Revenue - third parties"] + is_accounts["Revenue - intercompany"]))
    checks.append(make_check(
        f"Net income equals entity net income less intercompany dividends, {closing_date}", "GROUP",
        sum(r["ni_usd"] for r in results) - dividends_usd(inputs, True),
        sum(is_accounts.values())))
    checks.append(make_check(
        f"Dividends declared equal external dividends, {closing_date}", "GROUP",
        -dividends_usd(inputs, False), blocks["Retained earnings"]["dividends"]))
    for component in ("Share capital", "Retained earnings",
                      "Accumulated other comprehensive income", "Total equity"):
        checks.append(make_check(
            f"Equity roll-forward closing equals balance sheet: {component}, {closing_date}", "GROUP",
            bal_close[component], blocks[component]["closing"]))
    return checks


# ---------------------------------------------------------------- step 3: cash flow and PP&E

def is_external_counterparty(counterparty) -> bool:
    """Return True when a dividend counterparty is an external shareholder (no entity id)."""
    return bool(pd.isna(counterparty))


def cash_item(entity_id: str, section: str, line: str, usd: float, scope: str) -> dict:
    """Build one entity cash-flow item in USD; scope says how the item is treated in consolidation."""
    return {"entity_id": entity_id, "section": section, "line_item": line,
            "amount_usd": float(usd), "scope": scope}


def entity_cash_items(result: dict, inputs: dict) -> list[dict]:
    """Return one entity's cash-flow items in USD, derived from its trial-balance movements.

    Operating, capex, working capital and debt flows use the 2025 average rate; dividends and
    capital contributions use the spot rate of their event date. Sum of all items plus the FX
    effect equals the change in the entity's cash.
    """
    eid = result["entity_id"]
    avg = result["rates"]["average"]
    tb_open = result["tb_open"]
    tb_close = result["tb_close"]
    events = result["events"]

    def delta(ids) -> float:
        """Return the change in local-currency balance of the given accounts between the two dates."""
        return amount_of(tb_close, ids) - amount_of(tb_open, ids)

    divs = events.loc[events["event_type"] == "DIVIDEND"]
    div_external = float(divs.loc[divs["counterparty_entity_id"].isna(), "signed_usd"].sum())
    div_intercompany = float(divs.loc[divs["counterparty_entity_id"].notna(), "signed_usd"].sum())
    debt = -delta((2500,)) * avg
    investment = -usd_at_spot(inputs, "CAPITAL_CONTRIBUTION", eid)
    contributions = event_total(events, "CAPITAL_CONTRIBUTION", "signed_usd")

    return [
        cash_item(eid, "Operating", "Net income", result["ni_usd"], "net_income"),
        cash_item(eid, "Operating", "Depreciation expense", -delta((1510,)) * avg, "consolidated"),
        cash_item(eid, "Operating", "Intercompany loan remeasurement (non-cash FX loss)",
                  -delta((1700, 2700)) * avg, "consolidated"),
        cash_item(eid, "Operating", "Change in trade receivables", -delta((1100,)) * avg, "consolidated"),
        cash_item(eid, "Operating", "Change in inventories", -delta((1200,)) * avg, "consolidated"),
        cash_item(eid, "Operating", "Change in trade payables", -delta((2000,)) * avg, "consolidated"),
        cash_item(eid, "Operating", "Change in income taxes payable", -delta((2100,)) * avg, "consolidated"),
        cash_item(eid, "Investing", "Capital expenditures", -delta((1500,)) * avg, "consolidated"),
        cash_item(eid, "Investing", "Investment in subsidiaries", investment, "eliminated"),
        cash_item(eid, "Financing", "Dividends paid to shareholders", div_external, "consolidated"),
        cash_item(eid, "Financing", "Intercompany dividends paid", div_intercompany, "eliminated"),
        cash_item(eid, "Financing", "Capital contributions received", contributions, "eliminated"),
        cash_item(eid, "Financing", "Borrowings of long-term debt", max(debt, 0.0), "consolidated"),
        cash_item(eid, "Financing", "Repayments of long-term debt", min(debt, 0.0), "consolidated"),
    ]


def cash_translation_effect(result: dict, items: list[dict]) -> float:
    """Return the effect of exchange rate changes on one entity's cash (ASC 830-230).

    Equal to closing cash at the closing rate, less opening cash at the opening rate, less the
    entity's cash flows at the rates used for them.
    """
    rates = result["rates"]
    cash_close = amount_of(result["tb_close"], (1000,))
    cash_open = amount_of(result["tb_open"], (1000,))
    flows = sum(item["amount_usd"] for item in items)
    return cash_close * rates["closing"] - cash_open * rates["opening"] - flows


def consolidated_cash_lines(items: list[dict], net_income_cons: float) -> dict[str, float]:
    """Return the consolidated amount of each operating, investing and financing line."""
    lines: dict[str, float] = {}
    for name in (*OPERATING_LINES, *INVESTING_LINES, *FINANCING_LINES):
        if name == "Net income":
            lines[name] = net_income_cons
        else:
            lines[name] = sum(i["amount_usd"] for i in items
                              if i["scope"] == "consolidated" and i["line_item"] == name)
    return lines


def cf_row(section: str, line: str, amount: float) -> dict:
    """Build one cash-flow statement row."""
    return {"section": section, "line_item": line, "amount_usd": float(amount)}


def cash_flow_table(lines: dict[str, float], fx_total: float, cash_open: float,
                    cash_close_expected: float) -> tuple[pd.DataFrame, dict]:
    """Build the consolidated cash flow statement and return its section totals."""
    operating = sum(lines[n] for n in OPERATING_LINES)
    investing = sum(lines[n] for n in INVESTING_LINES)
    financing = sum(lines[n] for n in FINANCING_LINES)
    net = operating + investing + financing + fx_total
    begin = cash_open
    end = begin + net

    rows = [cf_row("Operating", n, lines[n]) for n in OPERATING_LINES]
    rows.append(cf_row("Operating", "Net cash from operating activities", operating))
    rows += [cf_row("Investing", n, lines[n]) for n in INVESTING_LINES]
    rows.append(cf_row("Investing", "Net cash used in investing activities", investing))
    rows += [cf_row("Financing", n, lines[n]) for n in FINANCING_LINES]
    rows.append(cf_row("Financing", "Net cash from financing activities", financing))
    rows.append(cf_row("Reconciliation", "Effect of exchange rate changes on cash and cash equivalents", fx_total))
    rows.append(cf_row("Reconciliation", "Net change in cash and cash equivalents", net))
    rows.append(cf_row("Reconciliation", "Cash and cash equivalents at beginning of year", begin))
    rows.append(cf_row("Reconciliation", "Cash and cash equivalents at end of year", end))

    totals = {"operating": operating, "investing": investing, "financing": financing,
              "fx": fx_total, "net": net, "begin": begin, "end": end,
              "expected_end": cash_close_expected}
    return pd.DataFrame(rows, columns=CASH_COLUMNS), totals


def ppe_row(entity_id: str, component: str, line: str, usd: float) -> dict:
    """Build one PP&E roll-forward row in USD."""
    return {"entity_id": entity_id, "component": component, "line_item": line, "amount_usd": float(usd)}


def entity_ppe_rows(result: dict, ppe: pd.DataFrame) -> list[dict]:
    """Return one entity's PP&E roll-forward in USD: gross cost, accumulated depreciation and net book value.

    Opening balances use the opening rate, additions and depreciation the average rate, closing
    balances the closing rate; the translation difference is the balancing line.
    """
    eid = result["entity_id"]
    rates = result["rates"]
    gross_open = ppe_amount(ppe, eid, "GROSS", "OPENING") * rates["opening"]
    gross_add = ppe_amount(ppe, eid, "GROSS", "ADDITIONS") * rates["average"]
    gross_close = ppe_amount(ppe, eid, "GROSS", "CLOSING") * rates["closing"]
    gross_fx = gross_close - gross_open - gross_add
    acc_open = ppe_amount(ppe, eid, "ACCUMULATED_DEPRECIATION", "OPENING") * rates["opening"]
    acc_dep = ppe_amount(ppe, eid, "ACCUMULATED_DEPRECIATION", "DEPRECIATION") * rates["average"]
    acc_close = ppe_amount(ppe, eid, "ACCUMULATED_DEPRECIATION", "CLOSING") * rates["closing"]
    acc_fx = acc_close - acc_open - acc_dep

    gross = dict(zip(PPE_LINES, (gross_open, gross_add, 0.0, gross_fx, gross_close)))
    acc = dict(zip(PPE_LINES, (acc_open, 0.0, acc_dep, acc_fx, acc_close)))
    net = {line: gross[line] + acc[line] for line in PPE_LINES}

    rows = []
    for component, values in (("Gross cost", gross), ("Accumulated depreciation", acc), ("Net book value", net)):
        rows.extend(ppe_row(eid, component, line, values[line]) for line in PPE_LINES)
    return rows


def group_ppe_rows(rows: list[dict]) -> list[dict]:
    """Add the entity rows of the PP&E roll-forward line by line into the GROUP rows."""
    totals: dict[tuple[str, str], float] = {}
    order: list[tuple[str, str]] = []
    for row in rows:
        key = (row["component"], row["line_item"])
        if key not in totals:
            totals[key] = 0.0
            order.append(key)
        totals[key] += row["amount_usd"]
    return [ppe_row("GROUP", component, line, totals[(component, line)]) for component, line in order]


def row_value(rows: list[dict], entity_id: str, component: str, line: str) -> float:
    """Return one amount from the PP&E roll-forward rows."""
    for row in rows:
        if row["entity_id"] == entity_id and row["component"] == component and row["line_item"] == line:
            return float(row["amount_usd"])
    raise KeyError(f"No PP&E row for {entity_id}, {component}, {line}")


def ppe_checks(result: dict, inputs: dict, rows: list[dict], opening_date: str, closing_date: str) -> list[dict]:
    """Return the PP&E validation checks of one entity."""
    eid = result["entity_id"]
    rates = result["rates"]
    ppe = inputs["ppe"]
    bs_open_ppe = dict(result["bs_open"])["Property plant and equipment - net"]
    bs_close_ppe = dict(result["bs_close"])["Property plant and equipment - net"]
    return [
        make_check(f"PPE net book value opening equals balance sheet, {opening_date}", eid,
                   bs_open_ppe, row_value(rows, eid, "Net book value", "Opening balance")),
        make_check(f"PPE net book value closing equals balance sheet, {closing_date}", eid,
                   bs_close_ppe, row_value(rows, eid, "Net book value", "Closing balance")),
        make_check(f"PPE gross opening ties to trial balance, {opening_date}", eid,
                   amount_of(result["tb_open"], (1500,)) * rates["opening"],
                   row_value(rows, eid, "Gross cost", "Opening balance")),
        make_check(f"PPE gross closing ties to trial balance, {closing_date}", eid,
                   amount_of(result["tb_close"], (1500,)) * rates["closing"],
                   row_value(rows, eid, "Gross cost", "Closing balance")),
        make_check(f"PPE accumulated depreciation closing ties to trial balance, {closing_date}", eid,
                   amount_of(result["tb_close"], (1510,)) * rates["closing"],
                   row_value(rows, eid, "Accumulated depreciation", "Closing balance")),
        make_check("PPE disposals are zero, local currency", eid, 0.0,
                   ppe_amount(ppe, eid, "GROSS", "DISPOSALS") + ppe_amount(ppe, eid, "ACCUMULATED_DEPRECIATION", "DISPOSALS")),
    ]


def group_ppe_checks(rows: list[dict], bal_open: dict, bal_close: dict,
                     opening_date: str, closing_date: str) -> list[dict]:
    """Return the PP&E validation checks for the GROUP against the consolidated balance sheet."""
    return [
        make_check(f"Group PPE net book value opening equals consolidated balance sheet, {opening_date}", "GROUP",
                   bal_open["Property plant and equipment - net"], row_value(rows, "GROUP", "Net book value", "Opening balance")),
        make_check(f"Group PPE net book value closing equals consolidated balance sheet, {closing_date}", "GROUP",
                   bal_close["Property plant and equipment - net"], row_value(rows, "GROUP", "Net book value", "Closing balance")),
        make_check(f"Group PPE net book value equals gross cost plus accumulated depreciation, {closing_date}", "GROUP",
                   row_value(rows, "GROUP", "Gross cost", "Closing balance") + row_value(rows, "GROUP", "Accumulated depreciation", "Closing balance"),
                   row_value(rows, "GROUP", "Net book value", "Closing balance")),
    ]


def cash_checks(lines: dict[str, float], totals: dict, items: list[dict], ppe_rows: list[dict],
                bal_open: dict, bal_close: dict, inputs: dict, opening_date: str, closing_date: str) -> list[dict]:
    """Return the validation checks of the consolidated cash flow statement."""
    cash_open = bal_open["Cash and cash equivalents"]
    cash_close = bal_close["Cash and cash equivalents"]
    eliminated = sum(i["amount_usd"] for i in items if i["scope"] == "eliminated")
    entity_net_income = sum(i["amount_usd"] for i in items if i["scope"] == "net_income")
    return [
        make_check(f"Beginning cash equals consolidated balance sheet cash, {opening_date}", "GROUP",
                   cash_open, totals["begin"]),
        make_check(f"Beginning cash plus net change equals balance sheet cash, {closing_date}", "GROUP",
                   cash_close, totals["end"]),
        make_check("Net change equals closing less opening balance sheet cash", "GROUP",
                   cash_close - cash_open, totals["net"]),
        make_check("Operating + investing + financing + FX effect equals net change", "GROUP",
                   totals["net"], totals["operating"] + totals["investing"] + totals["financing"] + totals["fx"]),
        make_check("Capital expenditures equal PPE gross additions", "GROUP",
                   -row_value(ppe_rows, "GROUP", "Gross cost", "Additions"), lines["Capital expenditures"]),
        make_check("Depreciation add-back equals PPE depreciation", "GROUP",
                   -row_value(ppe_rows, "GROUP", "Accumulated depreciation", "Depreciation"),
                   lines["Depreciation expense"]),
        make_check("Dividends paid equal external dividends", "GROUP",
                   -dividends_usd(inputs, False), lines["Dividends paid to shareholders"]),
        make_check("Intercompany cash flows net to zero (eliminated items plus net income elimination)", "GROUP",
                   0.0, eliminated + (entity_net_income - lines["Net income"])),
    ]


# ---------------------------------------------------------------- output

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
    """Translate, consolidate and complete the three statements; print every table and check; save outputs."""
    inputs = read_inputs()
    opening_date, closing_date = derive_period_ends(inputs["trial_balances"])
    entities = inputs["entities"]
    accounts = inputs["accounts"]

    results = [
        translate_entity(str(entity_id), str(currency), inputs, opening_date, closing_date)
        for entity_id, currency in zip(entities["entity_id"], entities["functional_currency"])
    ]
    results_map = results_by_id(results)
    parent, subs = parent_and_subsidiaries(entities)

    # step 1 tables
    bs_table = balance_sheet_table(results, opening_date, closing_date)
    is_table = income_statement_table(results)
    entity_check_table = check_table(results, inputs, opening_date, closing_date)

    # step 2: eliminations and consolidation
    sides = elimination_sides(results_map, parent, subs, inputs, opening_date, closing_date)
    elim_table = elimination_table(sides)
    bal_open = consolidated_balance_sheet(results, sides, accounts, opening_date, "bs_open")
    bal_close = consolidated_balance_sheet(results, sides, accounts, closing_date, "bs_close")
    is_accounts = consolidated_income_accounts(results, sides, accounts, closing_date)
    is_lines = consolidated_income_lines(is_accounts)
    roll_table, blocks = equity_rollforward(results, sides, closing_date, bal_open, is_lines["Net income"])
    cons_bs_table = consolidated_bs_table(bal_open, bal_close, opening_date, closing_date)
    cons_is_table = consolidated_is_table(is_lines)
    group_table = pd.DataFrame(
        group_checks(results, results_map, sides, inputs, parent, opening_date, closing_date,
                     bal_open, bal_close, is_accounts, blocks),
        columns=CHECK_COLUMNS,
    )

    # step 3a: consolidated cash flow statement
    items = [item for result in results for item in entity_cash_items(result, inputs)]
    fx_total = sum(
        cash_translation_effect(r, [i for i in items if i["entity_id"] == r["entity_id"]])
        for r in results
    )
    cash_lines = consolidated_cash_lines(items, is_lines["Net income"])
    cf_table, cf_totals = cash_flow_table(
        cash_lines, fx_total,
        bal_open["Cash and cash equivalents"], bal_close["Cash and cash equivalents"],
    )

    # step 3b: PP&E roll-forward
    ppe_rows = [row for result in results for row in entity_ppe_rows(result, inputs["ppe"])]
    ppe_rows.extend(group_ppe_rows(ppe_rows))
    ppe_table = pd.DataFrame(ppe_rows, columns=PPE_COLUMNS)

    ppe_check_rows: list[dict] = []
    for result in results:
        ppe_check_rows.extend(ppe_checks(result, inputs, ppe_rows, opening_date, closing_date))
    ppe_check_rows.extend(group_ppe_checks(ppe_rows, bal_open, bal_close, opening_date, closing_date))
    cash_check_rows = cash_checks(cash_lines, cf_totals, items, ppe_rows, bal_open, bal_close,
                                  inputs, opening_date, closing_date)

    checks = pd.concat(
        [
            entity_check_table,
            group_table,
            pd.DataFrame(ppe_check_rows + cash_check_rows, columns=CHECK_COLUMNS),
        ],
        ignore_index=True,
    )

    print_table("Translated balance sheets (USD)", bs_table)
    print_table("Translated 2025 income statements (USD)", is_table)
    print_table("Intercompany eliminations (USD; debit positive, credit negative)", elim_table)
    print_table("Consolidated balance sheets (USD)", cons_bs_table)
    print_table("Consolidated 2025 income statement (USD)", cons_is_table)
    print_table("Consolidated equity roll-forward (USD)", roll_table)
    print_table("Consolidated cash flow statement 2025 (USD; inflows positive, outflows negative)", cf_table)
    print_table("PP&E roll-forward 2025 (USD)", ppe_table)
    print_table("Validation checks", checks)
    failed = int((checks["status"] == "FAIL").sum())
    print(f"\n{len(checks)} checks run, {failed} failed.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_table(bs_table, "entity_balance_sheet_usd.csv")
    save_table(is_table, "entity_income_statement_usd.csv")
    save_table(elim_table, "eliminations.csv")
    save_table(cons_is_table, "consolidated_income_statement.csv")
    save_table(cons_bs_table, "consolidated_balance_sheet.csv")
    save_table(roll_table, "equity_rollforward.csv")
    save_table(cf_table, "consolidated_cash_flow.csv")
    save_table(ppe_table, "ppe_rollforward_usd.csv")
    save_table(checks, "checks.csv")
    print(f"\nSaved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

