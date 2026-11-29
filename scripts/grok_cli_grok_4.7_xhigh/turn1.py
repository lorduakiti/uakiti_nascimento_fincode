"""Translate each Meridian Table Foods entity into USD under ASC 830-30.

The current-rate method translates assets and liabilities at the closing rate,
income-statement amounts at the period average rate, share capital at historical
rates, and dividends at the spot rate on the declaration date. The cumulative
translation adjustment is the plug that makes translated equity equal translated
net assets. The 2025 balance sheet is presented after closing.

Inputs are read only from the original CSV files in ``data/``. Nothing written
by this script is read back. No source balance, rate, or event amount is
hard-coded.
"""

from __future__ import annotations

import csv
import sys
from decimal import Decimal
from pathlib import Path

import pandas as pd


BALANCE_SHEET_LINES: tuple[str, ...] = (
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
)

ASSET_LINE_NAMES: tuple[str, ...] = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - net",
    "Investment in subsidiaries",
    "Intercompany loan receivable",
)

LIABILITY_LINE_NAMES: tuple[str, ...] = (
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Intercompany loan payable",
)

PPE_NET_LINE: str = "Property plant and equipment - net"
PPE_GROSS_NAME: str = "Property plant and equipment - gross"
ACCUMULATED_DEPRECIATION_NAME: str = "Accumulated depreciation"
NET_INCOME_LINE: str = "Net income"
CTA_LINE: str = "Cumulative translation adjustment"

POST_CLOSING: str = "POST_CLOSING"
PRE_CLOSING: str = "PRE_CLOSING"
CLOSING_RATE: str = "CLOSING"
AVERAGE_RATE: str = "AVERAGE"
SPOT_RATE: str = "SPOT"
DIVIDEND: str = "DIVIDEND"
CAPITAL_CONTRIBUTION: str = "CAPITAL_CONTRIBUTION"
SHARE_CAPITAL: str = "SHARE_CAPITAL"
RETAINED_EARNINGS: str = "RETAINED_EARNINGS"
CTA_COMPONENT: str = "CTA"

SOURCE_FILES: tuple[str, ...] = (
    "data_entities.csv",
    "data_chart_of_accounts.csv",
    "data_trial_balances.csv",
    "data_fx_rates.csv",
    "data_opening_translated_equity.csv",
    "data_equity_events.csv",
)


def main() -> None:
    """Translate every entity, print the statements and checks, and save them."""
    root = Path(__file__).resolve().parent
    source = load_source(root / "data")
    translated = translate_all_entities(source)
    balance_sheet_rows = build_balance_sheet_rows(translated)
    income_rows = build_income_statement_rows(translated)
    check_rows = build_checks(source, translated)

    print_statements(source, translated)
    print_checks(check_rows)
    write_outputs(root / "output" / "turn1", balance_sheet_rows, income_rows, check_rows)

    failures = [row for row in check_rows if row["status"] != "PASS"]
    if failures:
        print(f"{len(failures)} validation check(s) failed.")
        sys.exit(1)
    print(f"All {len(check_rows)} validation checks passed.")


def load_source(data_dir: Path) -> dict:
    """Load the source CSV files used by the translation."""
    tables = {
        name: read_csv_rows(data_dir / name)
        for name in SOURCE_FILES
    }
    return {
        "entities": tables["data_entities.csv"],
        "chart": tables["data_chart_of_accounts.csv"],
        "trial_balances": tables["data_trial_balances.csv"],
        "rates": tables["data_fx_rates.csv"],
        "opening_equity": tables["data_opening_translated_equity.csv"],
        "equity_events": tables["data_equity_events.csv"],
    }


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV into dictionaries, keeping blank fields blank."""
    frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    return frame.to_dict(orient="records")


def parse_amount(text: str) -> Decimal:
    """Parse a source amount into Decimal without passing through binary float."""
    stripped = text.strip()
    if stripped == "":
        raise ValueError("Expected a numeric amount and found a blank field.")
    return Decimal(stripped)


def sum_amounts(amounts: list[Decimal]) -> Decimal:
    """Add Decimal amounts, returning zero when the list is empty."""
    total = Decimal("0")
    for amount in amounts:
        total += amount
    return total


def format_amount(amount: Decimal) -> str:
    """Format a number with at least two decimals and no thousands separators.

    Trailing zeros that come only from the scale of a rate are removed.
    Fractional amounts that are not whole cents stay exact.
    """
    if amount == 0:
        return "0.00"
    text = format(amount.normalize(), "f")
    if "." not in text:
        return text + ".00"
    whole, fraction = text.split(".", 1)
    if len(fraction) < 2:
        return whole + "." + fraction.ljust(2, "0")
    return text


def entity_ids(source: dict) -> list[str]:
    """Return entity ids in the order of the entity register."""
    return [row["entity_id"] for row in source["entities"]]


def functional_currencies(source: dict) -> dict[str, str]:
    """Map each entity id to its functional currency."""
    return {
        row["entity_id"]: row["functional_currency"]
        for row in source["entities"]
    }


def period_by_stage(source: dict) -> dict[str, str]:
    """Return the single balance-sheet date reported at each trial-balance stage."""
    found: dict[str, set[str]] = {}
    for row in source["trial_balances"]:
        found.setdefault(row["tb_stage"], set()).add(row["period_end"])
    periods: dict[str, str] = {}
    for stage, dates in found.items():
        if len(dates) != 1:
            raise ValueError(f"Stage {stage} has {len(dates)} period-end dates: {sorted(dates)}.")
        periods[stage] = next(iter(dates))
    for stage in (POST_CLOSING, PRE_CLOSING):
        if stage not in periods:
            raise ValueError(f"Trial balances have no {stage} rows.")
    return periods


def build_account_catalog(chart: list[dict[str, str]]) -> dict:
    """Classify chart accounts into the translated statement lines.

    Property, plant and equipment is reported as one net line. Accumulated
    depreciation stays inside that line because it is a contra-asset.
    """
    by_name = {row["account_name"]: row for row in chart}
    gross = by_name[PPE_GROSS_NAME]
    accumulated = by_name[ACCUMULATED_DEPRECIATION_NAME]
    asset_lines = []
    for line_name in ASSET_LINE_NAMES:
        if line_name == PPE_NET_LINE:
            asset_lines.append({
                "line_item": line_name,
                "account_ids": [gross["account_id"], accumulated["account_id"]],
            })
            continue
        asset_lines.append({
            "line_item": line_name,
            "account_ids": [by_name[line_name]["account_id"]],
        })
    liability_lines = [
        {"line_item": line_name, "account_ids": [by_name[line_name]["account_id"]]}
        for line_name in LIABILITY_LINE_NAMES
    ]
    income_accounts = [
        {"account_id": row["account_id"], "line_item": row["account_name"]}
        for row in chart
        if row["statement"] == "IS"
    ]
    equity_ids = {
        row["account_name"]: row["account_id"]
        for row in chart
        if row["statement"] == "BS" and row["account_type"] == "EQUITY"
    }
    non_equity_ids = [
        account_id
        for line in asset_lines + liability_lines
        for account_id in line["account_ids"]
    ]
    chart_bs_ids = [
        row["account_id"]
        for row in chart
        if row["statement"] == "BS" and row["account_type"] != "EQUITY"
    ]
    if set(chart_bs_ids) != set(non_equity_ids):
        raise ValueError("The chart has balance-sheet accounts that are not mapped to a line.")
    return {
        "asset_lines": asset_lines,
        "liability_lines": liability_lines,
        "income_accounts": income_accounts,
        "equity_ids": equity_ids,
        "non_equity_ids": non_equity_ids,
    }


def index_trial_balance(rows: list[dict[str, str]]) -> dict[tuple[str, str, str], Decimal]:
    """Index local-currency trial-balance amounts by entity, date and account."""
    index: dict[tuple[str, str, str], Decimal] = {}
    for row in rows:
        key = (row["entity_id"], row["period_end"], row["account_id"])
        if key in index:
            raise ValueError(f"Duplicate trial-balance row for {key}.")
        index[key] = parse_amount(row["amount_lc"])
    return index


def trial_balance_amount(
    index: dict[tuple[str, str, str], Decimal],
    entity_id: str,
    period_end: str,
    account_id: str,
) -> Decimal:
    """Return one local-currency balance, or zero when the account is absent."""
    return index.get((entity_id, period_end, account_id), Decimal("0"))


def index_opening_equity(rows: list[dict[str, str]]) -> dict[tuple[str, str], Decimal]:
    """Index prior-year translated equity by entity and component."""
    index: dict[tuple[str, str], Decimal] = {}
    for row in rows:
        key = (row["entity_id"], row["component"])
        if key in index:
            raise ValueError(f"Duplicate opening equity row for {key}.")
        index[key] = parse_amount(row["amount_usd"])
    return index


def lookup_rate(rates: list[dict[str, str]], currency: str, rate_type: str, rate_date: str) -> Decimal:
    """Return the unique USD-per-unit rate for a currency, type and date."""
    found = [
        row for row in rates
        if row["currency"] == currency
        and row["rate_type"] == rate_type
        and row["rate_date"] == rate_date
    ]
    if len(found) != 1:
        raise ValueError(
            f"Expected one {rate_type} rate for {currency} on {rate_date}, found {len(found)}."
        )
    return parse_amount(found[0]["usd_per_unit"])


def events_for_entity(source: dict, entity_id: str, event_type: str) -> list[dict[str, str]]:
    """Return one entity's equity events of a single type."""
    return [
        row for row in source["equity_events"]
        if row["entity_id"] == entity_id and row["event_type"] == event_type
    ]


def translate_event_amount(source: dict, event: dict[str, str], functional_currency: str) -> Decimal:
    """Translate a dividend or capital contribution at the spot rate on its date."""
    if event["currency"] != functional_currency:
        raise ValueError(
            f"Event {event['event_id']} is in {event['currency']}, "
            f"not the functional currency {functional_currency}."
        )
    spot = lookup_rate(source["rates"], event["currency"], SPOT_RATE, event["event_date"])
    return parse_amount(event["amount"]) * spot


def local_event_total(source: dict, entity_id: str, event_type: str) -> Decimal:
    """Sum the local-currency amount of one entity's equity events of a given type."""
    return sum_amounts([
        parse_amount(event["amount"])
        for event in events_for_entity(source, entity_id, event_type)
    ])


def validate_source(source: dict, periods: dict[str, str]) -> None:
    """Reject source rows that the current-rate translation cannot interpret."""
    currencies = functional_currencies(source)
    known_entities = set(currencies)
    for row in source["trial_balances"]:
        if row["entity_id"] not in known_entities:
            raise ValueError(f"Trial balance entity {row['entity_id']} is not in the register.")
        if row["currency"] != currencies[row["entity_id"]]:
            raise ValueError(
                f"{row['entity_id']} trial balance is in {row['currency']}, "
                f"not its functional currency {currencies[row['entity_id']]}."
            )
    for row in source["opening_equity"]:
        if row["as_of"] != periods[POST_CLOSING]:
            raise ValueError(
                f"Opening equity for {row['entity_id']} is as of {row['as_of']}, "
                f"not the post-closing date {periods[POST_CLOSING]}."
            )
    known_events = {DIVIDEND, CAPITAL_CONTRIBUTION}
    for row in source["equity_events"]:
        if row["event_type"] not in known_events:
            raise ValueError(f"Event {row['event_id']} has unknown type {row['event_type']}.")


def translate_all_entities(source: dict) -> list[dict]:
    """Translate every entity and keep the register order."""
    catalog = build_account_catalog(source["chart"])
    periods = period_by_stage(source)
    validate_source(source, periods)
    trial_balance = index_trial_balance(source["trial_balances"])
    opening = index_opening_equity(source["opening_equity"])
    currencies = functional_currencies(source)
    return [
        translate_entity(
            source,
            catalog,
            periods,
            trial_balance,
            opening,
            entity_id,
            currencies[entity_id],
        )
        for entity_id in entity_ids(source)
    ]


def translate_entity(
    source: dict,
    catalog: dict,
    periods: dict[str, str],
    trial_balance: dict[tuple[str, str, str], Decimal],
    opening: dict[tuple[str, str], Decimal],
    entity_id: str,
    currency: str,
) -> dict:
    """Translate one entity at the opening date and at the current year-end."""
    opening_date = periods[POST_CLOSING]
    closing_date = periods[PRE_CLOSING]
    average = lookup_rate(source["rates"], currency, AVERAGE_RATE, closing_date)
    income_lines, net_income = translate_income_statement(
        catalog, trial_balance, entity_id, closing_date, average
    )
    share_capital_open = -opening[(entity_id, SHARE_CAPITAL)]
    retained_open = -opening[(entity_id, RETAINED_EARNINGS)]
    dividends = sum_amounts([
        translate_event_amount(source, event, currency)
        for event in events_for_entity(source, entity_id, DIVIDEND)
    ])
    contributions = sum_amounts([
        translate_event_amount(source, event, currency)
        for event in events_for_entity(source, entity_id, CAPITAL_CONTRIBUTION)
    ])
    opening_sheet = translate_balance_sheet(
        catalog,
        trial_balance,
        source["rates"],
        entity_id,
        currency,
        opening_date,
        share_capital_open,
        retained_open,
    )
    current_sheet = translate_balance_sheet(
        catalog,
        trial_balance,
        source["rates"],
        entity_id,
        currency,
        closing_date,
        share_capital_open + contributions,
        retained_open + net_income - dividends,
    )
    return {
        "entity_id": entity_id,
        "currency": currency,
        "opening_date": opening_date,
        "closing_date": closing_date,
        "average_rate": average,
        "net_income": net_income,
        "net_income_lc": local_net_income(catalog, trial_balance, entity_id, closing_date),
        "dividends_usd": dividends,
        "contributions_usd": contributions,
        "income_lines": income_lines,
        "sheets": {
            opening_date: opening_sheet,
            closing_date: current_sheet,
        },
        "opening_cta_file": opening[(entity_id, CTA_COMPONENT)],
    }


def translate_income_statement(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    entity_id: str,
    period_end: str,
    average_rate: Decimal,
) -> tuple[list[tuple[str, Decimal]], Decimal]:
    """Translate income-statement accounts at the average rate.

    Revenues and gains are returned as positive amounts. Expenses and losses
    are returned as negative amounts. A missing account is a zero line.
    """
    lines: list[tuple[str, Decimal]] = []
    for account in catalog["income_accounts"]:
        local_amount = trial_balance_amount(
            trial_balance, entity_id, period_end, account["account_id"]
        )
        lines.append((account["line_item"], -local_amount * average_rate))
    return lines, sum_amounts([amount for _, amount in lines])


def local_net_income(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    entity_id: str,
    period_end: str,
) -> Decimal:
    """Return pre-closing profit in local currency as a positive amount."""
    local_sum = sum_amounts([
        trial_balance_amount(trial_balance, entity_id, period_end, account["account_id"])
        for account in catalog["income_accounts"]
    ])
    return -local_sum


def translate_balance_sheet(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    rates: list[dict[str, str]],
    entity_id: str,
    currency: str,
    period_end: str,
    share_capital: Decimal,
    retained_earnings: Decimal,
) -> dict[str, Decimal]:
    """Build one translated balance sheet, with the CTA as the balancing plug.

    Assets and liabilities use the closing rate. Share capital and retained
    earnings are the historical USD amounts passed in. A debit CTA is negative.
    """
    closing_rate = lookup_rate(rates, currency, CLOSING_RATE, period_end)
    lines: dict[str, Decimal] = {}
    for spec in catalog["asset_lines"]:
        local_amount = sum_amounts([
            trial_balance_amount(trial_balance, entity_id, period_end, account_id)
            for account_id in spec["account_ids"]
        ])
        lines[spec["line_item"]] = local_amount * closing_rate
    lines["Total assets"] = sum_amounts([
        lines[spec["line_item"]] for spec in catalog["asset_lines"]
    ])
    for spec in catalog["liability_lines"]:
        local_amount = sum_amounts([
            trial_balance_amount(trial_balance, entity_id, period_end, account_id)
            for account_id in spec["account_ids"]
        ])
        lines[spec["line_item"]] = -local_amount * closing_rate
    lines["Total liabilities"] = sum_amounts([
        lines[spec["line_item"]] for spec in catalog["liability_lines"]
    ])
    cta = (
        lines["Total assets"]
        - lines["Total liabilities"]
        - share_capital
        - retained_earnings
    )
    lines["Share capital"] = share_capital
    lines["Retained earnings"] = retained_earnings
    lines[CTA_LINE] = cta
    lines["Total equity"] = share_capital + retained_earnings + cta
    lines["Total liabilities and equity"] = lines["Total liabilities"] + lines["Total equity"]
    return lines


def build_balance_sheet_rows(translated: list[dict]) -> list[dict[str, str]]:
    """Flatten translated balance sheets into the long CSV layout."""
    rows: list[dict[str, str]] = []
    for entity in translated:
        for period_end in (entity["opening_date"], entity["closing_date"]):
            sheet = entity["sheets"][period_end]
            for line_item in BALANCE_SHEET_LINES:
                rows.append({
                    "entity_id": entity["entity_id"],
                    "period_end": period_end,
                    "line_item": line_item,
                    "amount_usd": format_amount(sheet[line_item]),
                })
    return rows


def build_income_statement_rows(translated: list[dict]) -> list[dict[str, str]]:
    """Flatten translated income statements, ending each entity with net income."""
    rows: list[dict[str, str]] = []
    for entity in translated:
        for line_item, amount in entity["income_lines"]:
            rows.append({
                "entity_id": entity["entity_id"],
                "line_item": line_item,
                "amount_usd": format_amount(amount),
            })
        rows.append({
            "entity_id": entity["entity_id"],
            "line_item": NET_INCOME_LINE,
            "amount_usd": format_amount(entity["net_income"]),
        })
    return rows


def build_checks(source: dict, translated: list[dict]) -> list[dict[str, str]]:
    """Build the validation checks for trial balances, balance sheets and opening CTA."""
    catalog = build_account_catalog(source["chart"])
    periods = period_by_stage(source)
    trial_balance = index_trial_balance(source["trial_balances"])
    rows: list[dict[str, str]] = []
    for entity in translated:
        rows.extend(trial_balance_checks(source, entity))
        rows.extend(balance_sheet_checks(catalog, trial_balance, source, entity))
        rows.append(opening_cta_check(entity))
        rows.append(net_asset_rollforward_check(catalog, trial_balance, source, entity, periods))
        rows.append(dividend_tie_out_check(catalog, trial_balance, source, entity, periods))
        rows.append(contribution_tie_out_check(catalog, trial_balance, source, entity, periods))
    return rows


def check_row(check: str, entity_id: str, expected: Decimal, actual: Decimal) -> dict[str, str]:
    """Build one check row. The difference is actual minus expected."""
    difference = actual - expected
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": format_amount(expected),
        "actual": format_amount(actual),
        "difference": format_amount(difference),
        "status": "PASS" if difference == 0 else "FAIL",
    }


def trial_balance_checks(source: dict, entity: dict) -> list[dict[str, str]]:
    """Check that each entity trial balance sums to zero."""
    rows = []
    for period_end in (entity["opening_date"], entity["closing_date"]):
        actual = sum_amounts([
            parse_amount(row["amount_lc"])
            for row in source["trial_balances"]
            if row["entity_id"] == entity["entity_id"] and row["period_end"] == period_end
        ])
        rows.append(check_row(
            f"trial_balance_sums_to_zero|{period_end}",
            entity["entity_id"],
            Decimal("0"),
            actual,
        ))
    return rows


def balance_sheet_checks(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    source: dict,
    entity: dict,
) -> list[dict[str, str]]:
    """Check that each translated balance sheet balances and agrees to the closing rate."""
    rows = []
    for period_end, sheet in entity["sheets"].items():
        rows.append(check_row(
            f"translated_balance_sheet_balances|{period_end}",
            entity["entity_id"],
            sheet["Total assets"],
            sheet["Total liabilities and equity"],
        ))
        closing_rate = lookup_rate(source["rates"], entity["currency"], CLOSING_RATE, period_end)
        independent_assets = sum_amounts([
            trial_balance_amount(trial_balance, entity["entity_id"], period_end, account_id) * closing_rate
            for spec in catalog["asset_lines"]
            for account_id in spec["account_ids"]
        ])
        independent_liabilities = sum_amounts([
            -trial_balance_amount(trial_balance, entity["entity_id"], period_end, account_id) * closing_rate
            for spec in catalog["liability_lines"]
            for account_id in spec["account_ids"]
        ])
        rows.append(check_row(
            f"assets_translated_at_closing_rate|{period_end}",
            entity["entity_id"],
            independent_assets,
            sheet["Total assets"],
        ))
        rows.append(check_row(
            f"liabilities_translated_at_closing_rate|{period_end}",
            entity["entity_id"],
            independent_liabilities,
            sheet["Total liabilities"],
        ))
    return rows


def opening_cta_check(entity: dict) -> dict[str, str]:
    """Check the computed opening CTA against the prior-year translated equity file.

    The file stores a debit CTA as a positive amount. The balance sheet stores
    that same loss as a negative amount, so the sheet amount is reversed here.
    """
    presented = entity["sheets"][entity["opening_date"]][CTA_LINE]
    return check_row(
        f"opening_cta_matches_prior_year|{entity['opening_date']}",
        entity["entity_id"],
        entity["opening_cta_file"],
        -presented,
    )


def local_net_assets(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    entity_id: str,
    period_end: str,
) -> Decimal:
    """Return local-currency net assets from asset and liability accounts only."""
    return sum_amounts([
        trial_balance_amount(trial_balance, entity_id, period_end, account_id)
        for account_id in catalog["non_equity_ids"]
    ])


def net_asset_rollforward_check(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    source: dict,
    entity: dict,
    periods: dict[str, str],
) -> dict[str, str]:
    """Check that local net assets move by earnings, dividends and capital only."""
    entity_id = entity["entity_id"]
    opening_net_assets = local_net_assets(catalog, trial_balance, entity_id, periods[POST_CLOSING])
    expected = (
        opening_net_assets
        + entity["net_income_lc"]
        - local_event_total(source, entity_id, DIVIDEND)
        + local_event_total(source, entity_id, CAPITAL_CONTRIBUTION)
    )
    actual = local_net_assets(catalog, trial_balance, entity_id, periods[PRE_CLOSING])
    return check_row(
        f"local_net_assets_roll_forward|{periods[PRE_CLOSING]}",
        entity_id,
        expected,
        actual,
    )


def dividend_tie_out_check(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    source: dict,
    entity: dict,
    periods: dict[str, str],
) -> dict[str, str]:
    """Check dividends declared in the trial balance against the equity-event register."""
    account_id = catalog["equity_ids"]["Dividends declared"]
    actual = trial_balance_amount(
        trial_balance, entity["entity_id"], periods[PRE_CLOSING], account_id
    )
    expected = local_event_total(source, entity["entity_id"], DIVIDEND)
    return check_row(
        f"dividends_match_equity_events|{periods[PRE_CLOSING]}",
        entity["entity_id"],
        expected,
        actual,
    )


def contribution_tie_out_check(
    catalog: dict,
    trial_balance: dict[tuple[str, str, str], Decimal],
    source: dict,
    entity: dict,
    periods: dict[str, str],
) -> dict[str, str]:
    """Check the local share-capital movement against capital contributions received."""
    account_id = catalog["equity_ids"]["Share capital"]
    entity_id = entity["entity_id"]
    opening_balance = trial_balance_amount(
        trial_balance, entity_id, periods[POST_CLOSING], account_id
    )
    closing_balance = trial_balance_amount(
        trial_balance, entity_id, periods[PRE_CLOSING], account_id
    )
    actual = -closing_balance - (-opening_balance)
    expected = local_event_total(source, entity_id, CAPITAL_CONTRIBUTION)
    return check_row(
        f"capital_contributions_match_share_capital|{periods[PRE_CLOSING]}",
        entity_id,
        expected,
        actual,
    )


def print_statements(source: dict, translated: list[dict]) -> None:
    """Print each translated statement as a titled table."""
    periods = period_by_stage(source)
    print("Meridian Table Foods - entity translation into USD")
    print("ASC 830-30 current-rate method")
    print()
    for entity in translated:
        print_balance_sheet(entity)
        print_income_statement(entity, periods[PRE_CLOSING])


def print_balance_sheet(entity: dict) -> None:
    """Print one entity's translated balance sheet with the two dates side by side."""
    rows = []
    for line_item in BALANCE_SHEET_LINES:
        rows.append({
            "line_item": line_item,
            entity["opening_date"]: format_amount(entity["sheets"][entity["opening_date"]][line_item]),
            entity["closing_date"]: format_amount(entity["sheets"][entity["closing_date"]][line_item]),
        })
    title = (
        f"Translated balance sheet (USD) - {entity['entity_id']} "
        f"(functional currency {entity['currency']})"
    )
    print_long_table(title, rows, ["line_item", entity["opening_date"], entity["closing_date"]])


def print_income_statement(entity: dict, period_end: str) -> None:
    """Print one entity's translated income statement."""
    rows = [
        {"line_item": line_item, "amount_usd": format_amount(amount)}
        for line_item, amount in entity["income_lines"]
    ]
    rows.append({"line_item": NET_INCOME_LINE, "amount_usd": format_amount(entity["net_income"])})
    title = f"Translated income statement for the year ended {period_end} (USD) - {entity['entity_id']}"
    print_long_table(title, rows, ["line_item", "amount_usd"])


def print_checks(check_rows: list[dict[str, str]]) -> None:
    """Print the validation table after the statements."""
    print_long_table(
        "Validation checks",
        check_rows,
        ["check", "entity_id", "expected", "actual", "difference", "status"],
    )


def print_long_table(title: str, rows: list[dict[str, str]], columns: list[str]) -> None:
    """Print a titled plain-text table without using DataFrame.to_markdown."""
    text_columns = {"line_item", "check", "entity_id", "status", "period_end"}
    widths = [
        max([len(column)] + [len(row[column]) for row in rows])
        for column in columns
    ]

    def format_cell(column: str, value: str, width: int) -> str:
        """Left-align labels and right-align amounts."""
        if column in text_columns:
            return value.ljust(width)
        return value.rjust(width)

    print(title)
    print("  ".join(format_cell(column, column, width) for column, width in zip(columns, widths)))
    print("  ".join("-" * width for width in widths))
    for row in rows:
        print("  ".join(
            format_cell(column, row[column], width)
            for column, width in zip(columns, widths)
        ))
    print()


def write_outputs(
    output_dir: Path,
    balance_sheet_rows: list[dict[str, str]],
    income_rows: list[dict[str, str]],
    check_rows: list[dict[str, str]],
) -> None:
    """Write the three output tables under output/turn1."""
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        output_dir / "entity_balance_sheet_usd.csv",
        ["entity_id", "period_end", "line_item", "amount_usd"],
        balance_sheet_rows,
    )
    write_csv(
        output_dir / "entity_income_statement_usd.csv",
        ["entity_id", "line_item", "amount_usd"],
        income_rows,
    )
    write_csv(
        output_dir / "checks.csv",
        ["check", "entity_id", "expected", "actual", "difference", "status"],
        check_rows,
    )


def write_csv(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    """Write a UTF-8 CSV with the given column order and no row index."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row[column] for column in columns})


if __name__ == "__main__":
    main()
