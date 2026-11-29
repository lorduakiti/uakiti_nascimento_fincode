# turn1.py
"""Translate Meridian's entity financial statements to USD, before eliminations."""

import csv
from decimal import Decimal
from pathlib import Path


PRIOR_END = "2024-12-31"
FY_START = "2025-01-01"
FY_END = "2025-12-31"
ZERO = Decimal("0")

# Reporting layout and account mappings, in presentation order.
ASSET_LINES = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
    ("Investment in subsidiaries", ("1600",)),
    ("Intercompany loan receivable", ("1700",)),
)
LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
    ("Intercompany loan payable", ("2700",)),
)


def read_rows(folder, filename):
    """Read a source CSV without converting identifiers or amounts to floats."""
    with (folder / filename).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def amount_index(rows, key_columns, amount_column):
    """Index decimal amounts by a unique composite key."""
    result = {}
    for row in rows:
        key = tuple(row[column] for column in key_columns)
        if key in result:
            raise ValueError(f"Duplicate key for {amount_column}: {key}")
        result[key] = Decimal(row[amount_column])
    return result


def validate_layout(chart):
    """Ensure the CTA residual cannot conceal an unmapped asset or liability."""
    for kind, layout in (("ASSET", ASSET_LINES), ("LIABILITY", LIABILITY_LINES)):
        mapped = [account for _, accounts in layout for account in accounts]
        required = {a for a, row in chart.items() if row["account_type"] == kind}
        if set(mapped) != required or len(mapped) != len(required):
            raise ValueError(f"{kind} reporting layout does not match the chart")


def index_trial_balances(rows, currencies, chart):
    """Group signed local balances by entity and date, checking stage and currency."""
    stages = {PRIOR_END: "POST_CLOSING", FY_END: "PRE_CLOSING"}
    result = {}
    for row in rows:
        entity, end, account = row["entity_id"], row["period_end"], row["account_id"]
        if end not in stages:
            continue
        if row["tb_stage"] != stages[end] or row["currency"] != currencies[entity]:
            raise ValueError(f"Unexpected TB stage or currency: {entity}, {end}")
        if account not in chart:
            raise ValueError(f"Unknown TB account: {account}")
        if end == PRIOR_END and chart[account]["statement"] != "BS":
            raise ValueError(f"Open income account in post-closing TB: {entity}, {account}")

        tb = result.setdefault((entity, end), {})
        if account in tb:
            raise ValueError(f"Duplicate TB account: {entity}, {end}, {account}")
        tb[account] = Decimal(row["amount_lc"])
    return result


def equity_event_totals(rows, rates):
    """Translate each FY2025 equity event at spot before summing by issuer and type."""
    totals = {}
    for row in rows:
        day = row["event_date"]
        if not FY_START <= day <= FY_END:
            continue
        kind = row["event_type"]
        if kind not in ("DIVIDEND", "CAPITAL_CONTRIBUTION"):
            raise ValueError(f"Unknown equity event type: {kind}")
        spot = rates[row["currency"], "SPOT", day, ""]
        key = (row["entity_id"], kind)
        totals[key] = totals.get(key, ZERO) + Decimal(row["amount"]) * spot
    return totals


def load_inputs(folder):
    """Load only the original source files needed for entity translation."""
    currencies = {
        r["entity_id"]: r["functional_currency"]
        for r in read_rows(folder, "data_entities.csv")
    }
    chart = {
        r["account_id"]: r for r in read_rows(folder, "data_chart_of_accounts.csv")
    }
    validate_layout(chart)
    tbs = index_trial_balances(
        read_rows(folder, "data_trial_balances.csv"), currencies, chart
    )
    rates = amount_index(
        read_rows(folder, "data_fx_rates.csv"),
        ("currency", "rate_type", "rate_date", "period_start"),
        "usd_per_unit",
    )
    opening = amount_index(
        (r for r in read_rows(folder, "data_opening_translated_equity.csv")
         if r["as_of"] == PRIOR_END),
        ("entity_id", "component"),
        "amount_usd",
    )
    events = equity_event_totals(read_rows(folder, "data_equity_events.csv"), rates)
    return currencies, chart, tbs, rates, opening, events


def income_statement(tb, chart, average_rate):
    """Present every IS account as a signed contribution to USD net income."""
    lines = {
        row["account_name"]: -tb.get(account, ZERO) * average_rate
        for account, row in chart.items()
        if row["statement"] == "IS"
    }
    return {**lines, "Net income": sum(lines.values(), ZERO)}


def equity_rollforward(entity, opening, events, net_income):
    """Return share capital and post-closing retained earnings in equity-positive USD."""
    capital = -opening[entity, "SHARE_CAPITAL"]
    earnings = -opening[entity, "RETAINED_EARNINGS"]
    contributions = events.get((entity, "CAPITAL_CONTRIBUTION"), ZERO)
    dividends = events.get((entity, "DIVIDEND"), ZERO)
    return (
        (PRIOR_END, capital, earnings),
        (FY_END, capital + contributions, earnings + net_income - dividends),
    )


def translated_lines(tb, layout, signed_rate):
    """Combine debit-positive TB accounts and translate to the presentation sign."""
    return {
        label: sum((tb.get(account, ZERO) for account in accounts), ZERO) * signed_rate
        for label, accounts in layout
    }


def balance_sheet(tb, closing_rate, capital, earnings):
    """Translate net assets and derive cumulative CTA independently of the source CTA."""
    assets = translated_lines(tb, ASSET_LINES, closing_rate)
    liabilities = translated_lines(tb, LIABILITY_LINES, -closing_rate)
    total_assets = sum(assets.values(), ZERO)
    total_liabilities = sum(liabilities.values(), ZERO)
    cta = total_assets - total_liabilities - capital - earnings
    total_equity = capital + earnings + cta
    return {
        **assets,
        "Total assets": total_assets,
        **liabilities,
        "Total liabilities": total_liabilities,
        "Share capital": capital,
        "Retained earnings": earnings,
        "Cumulative translation adjustment": cta,
        "Total equity": total_equity,
        "Total liabilities and equity": total_liabilities + total_equity,
    }


def check_row(name, entity, expected, actual):
    """Construct an exact check; difference is actual minus expected."""
    difference = actual - expected
    status = "PASS" if difference == ZERO else "FAIL"
    return name, entity, expected, actual, difference, status


def validation_rows(entity, currency, end, tb, bs, opening):
    """Check the local TB, translated BS, and prior-year CTA where applicable."""
    rows = [
        check_row(f"Trial balance sum {end} ({currency})", entity,
                  ZERO, sum(tb.values(), ZERO)),
        check_row(f"Balance sheet balances {end} (USD)", entity,
                  bs["Total assets"], bs["Total liabilities and equity"]),
    ]
    if end == PRIOR_END:
        # Compare in the source file's debit-positive sign convention.
        rows.append(check_row(
            f"Reported CTA {end} (USD, debit positive)", entity,
            opening[entity, "CTA"], -bs["Cumulative translation adjustment"],
        ))
    return rows


def build_reports(currencies, chart, tbs, rates, opening, events):
    """Build the three result tables without any intercompany eliminations."""
    balance_rows, income_rows, checks = [], [], []
    for entity, currency in currencies.items():
        average = rates[currency, "AVERAGE", FY_END, FY_START]
        income = income_statement(tbs[entity, FY_END], chart, average)
        income_rows.extend((entity, label, value) for label, value in income.items())

        equity = equity_rollforward(entity, opening, events, income["Net income"])
        for end, capital, earnings in equity:
            tb = tbs[entity, end]
            closing = rates[currency, "CLOSING", end, ""]
            bs = balance_sheet(tb, closing, capital, earnings)
            balance_rows.extend((entity, end, label, value) for label, value in bs.items())
            checks.extend(validation_rows(entity, currency, end, tb, bs, opening))
    return balance_rows, income_rows, checks


def plain_text(value):
    """Render decimals without grouping or rounding, keeping at least two places."""
    if not isinstance(value, Decimal):
        return str(value)
    if value == ZERO:
        return "0.00"
    whole, _, fraction = format(value, "f").partition(".")
    return whole + "." + fraction.rstrip("0").ljust(2, "0")


def emit_table(folder, filename, title, columns, rows):
    """Write a CSV and print the same values as an aligned, titled terminal table."""
    text_rows = [tuple(plain_text(v) for v in row) for row in rows]
    with (folder / filename).open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(text_rows)

    widths = [max(map(len, values)) for values in zip(columns, *text_rows)]
    numeric = ("amount_usd", "expected", "actual", "difference")
    separator = tuple("-" * width for width in widths)
    print(f"\n{title}")
    for row in (columns, separator, *text_rows):
        print("  ".join(
            v.rjust(w) if col in numeric else v.ljust(w)
            for v, w, col in zip(row, widths, columns)
        ).rstrip())


def main():
    """Translate the entity statements, save all results, and signal failed checks."""
    root = Path(__file__).resolve().parent
    balances, incomes, checks = build_reports(*load_inputs(root / "data"))
    out = root / "output" / "turn1"
    out.mkdir(parents=True, exist_ok=True)

    emit_table(out, "entity_balance_sheet_usd.csv", "Post-closing entity balance sheets (USD)",
               ("entity_id", "period_end", "line_item", "amount_usd"), balances)
    emit_table(out, "entity_income_statement_usd.csv", "FY2025 entity income statements (USD)",
               ("entity_id", "line_item", "amount_usd"), incomes)
    emit_table(out, "checks.csv", "Translation validation checks",
               ("check", "entity_id", "expected", "actual", "difference", "status"), checks)

    if any(row[-1] == "FAIL" for row in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
