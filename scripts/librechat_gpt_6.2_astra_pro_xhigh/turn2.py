# turn2.py
"""Translate the entity statements and consolidate Meridian's FY2025 close.

Working ledgers and elimination entries use debit-positive, credit-negative USD.
The ledgers stay pre-closing until the eliminations are posted. This lets the
dividend elimination remove both dividend income and dividends declared before
either account is closed into consolidated retained earnings.
"""

import csv
from collections import defaultdict
from decimal import Decimal
from operator import itemgetter
from pathlib import Path


PRIOR_END = "2024-12-31"
FY_START = "2025-01-01"
FY_END = "2025-12-31"
DATES = (PRIOR_END, FY_END)
ZERO = Decimal("0")
AOCI = "Accumulated other comprehensive income"

INPUTS = (
    "entities", "chart_of_accounts", "trial_balances", "fx_rates",
    "opening_translated_equity", "equity_events", "intercompany_balances",
    "intercompany_transactions",
)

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
GROUP_IS_LINES = (
    ("Revenue", ("4000", "4100")),
    ("Cost of goods sold", ("5000",)),
    ("Selling general and administrative expenses", ("6000",)),
    ("Depreciation expense", ("6100",)),
    ("Interest expense", ("7100", "7110")),
    ("Foreign exchange transaction gain (loss)", ("7200",)),
    ("Income tax expense", ("8000",)),
)
ELIMINATED_BS_ACCOUNTS = ("1600", "1700", "2700")
ELIMINATED_IS_ACCOUNTS = ("4100", "7000", "7110", "7300")
ROLL_LINES = (
    "Opening balance", "Net income", "Dividends declared",
    "Other comprehensive income", "Closing balance",
)


def read_rows(folder, name):
    """Read an original input CSV, preserving identifiers and decimal strings."""
    with (folder / f"data_{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def records_by(rows, column):
    """Index source records by a unique identifier."""
    result = {row[column]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate identifier in {column}")
    return result


def amount_index(rows, keys, column):
    """Index exact decimal amounts by a unique composite key."""
    result = {}
    for row in rows:
        key = tuple(row[k] for k in keys)
        if key in result:
            raise ValueError(f"Duplicate key for {column}: {key}")
        result[key] = Decimal(row[column])
    return result


def validate_layout(chart):
    """Ensure the BS layout accounts for all balance-sheet accounts."""
    for kind, layout in (("ASSET", ASSET_LINES), ("LIABILITY", LIABILITY_LINES)):
        mapped = [a for _, accounts in layout for a in accounts]
        required = {a for a, r in chart.items() if r["account_type"] == kind}
        if set(mapped) != required or len(mapped) != len(required):
            raise ValueError(f"{kind} layout does not match the chart")
    equity = {a for a, r in chart.items() if r["account_type"] == "EQUITY"}
    if equity != {"3000", "3100", "3150"}:
        raise ValueError("Unexpected equity account layout")


def index_tbs(rows, entities, chart):
    """Group local TBs by date and entity and verify stage, account and currency."""
    result = {}
    for row in rows:
        end, entity, account = row["period_end"], row["entity_id"], row["account_id"]
        if end not in DATES:
            continue
        stage = "POST_CLOSING" if end == PRIOR_END else "PRE_CLOSING"
        if row["tb_stage"] != stage:
            raise ValueError(f"Unexpected TB stage: {entity}, {end}")
        if row["currency"] != entities[entity]["functional_currency"]:
            raise ValueError(f"Unexpected TB currency: {entity}, {end}")
        if end == PRIOR_END and chart[account]["statement"] != "BS":
            raise ValueError(f"Open income account in prior TB: {entity}, {account}")
        tb = result.setdefault((end, entity), {})
        if account not in chart or account in tb:
            raise ValueError(f"Unknown or duplicate TB account: {entity}, {end}, {account}")
        tb[account] = Decimal(row["amount_lc"])
    return result


def translated_events(rows, rates):
    """Attach event-date USD to each FY2025 dividend or capital contribution."""
    result = []
    for row in rows:
        day = row["event_date"]
        if FY_START <= day <= FY_END:
            if row["event_type"] not in ("DIVIDEND", "CAPITAL_CONTRIBUTION"):
                raise ValueError(f"Unexpected equity event: {row['event_id']}")
            spot = rates[row["currency"], "SPOT", day, ""]
            result.append((row, Decimal(row["amount"]) * spot))
    return result


def translate_book(tb, entity, end, currency, chart, rates, opening, events):
    """Translate a signed ledger, leaving current-period IS and dividends open."""
    book = dict.fromkeys(chart, ZERO)
    closing = rates[currency, "CLOSING", end, ""]
    for account, local in tb.items():
        if chart[account]["account_type"] in ("ASSET", "LIABILITY"):
            book[account] = local * closing
        elif chart[account]["statement"] == "IS":
            book[account] = local * rates[currency, "AVERAGE", FY_END, FY_START]

    book["3000"] = opening[entity, PRIOR_END, "SHARE_CAPITAL"]
    book["3100"] = opening[entity, PRIOR_END, "RETAINED_EARNINGS"]
    if end == FY_END:
        for event, usd in events:
            if event["entity_id"] == entity:
                if event["event_type"] == "DIVIDEND":
                    book["3150"] += usd
                else:
                    book["3000"] -= usd

    # Compute independently of the prior reported CTA, which is a check input.
    book["CTA"] = -sum(book.values(), ZERO)
    return book


def net_income(book, income_accounts):
    """Return income-positive net income from every signed IS account."""
    return -sum((book[a] for a in income_accounts), ZERO)


def mapped_lines(book, layout, sign, omit=()):
    """Present account groups in layout order using the requested display sign."""
    return {
        label: sign * sum((book[a] for a in accounts), ZERO)
        for label, accounts in layout if not any(a in omit for a in accounts)
    }


def balance_sheet(book, income_accounts, consolidated=False):
    """Present a post-closing BS from an entity or adjusted consolidated ledger."""
    omit = ELIMINATED_BS_ACCOUNTS if consolidated else ()
    assets = mapped_lines(book, ASSET_LINES, 1, omit)
    liabilities = mapped_lines(book, LIABILITY_LINES, -1, omit)
    total_assets = sum(assets.values(), ZERO)
    total_liabilities = sum(liabilities.values(), ZERO)
    capital = -book["3000"]
    retained = -book["3100"] + net_income(book, income_accounts) - book["3150"]
    cta = -book["CTA"]
    equity = capital + retained + cta
    return {
        **assets,
        "Total assets": total_assets,
        **liabilities,
        "Total liabilities": total_liabilities,
        "Share capital": capital,
        "Retained earnings": retained,
        (AOCI if consolidated else "Cumulative translation adjustment"): cta,
        "Total equity": equity,
        "Total liabilities and equity": total_liabilities + equity,
    }


def entity_income_statement(book, chart, income_accounts):
    """Present every IS account in chart order, including zero balances."""
    lines = {chart[a]["account_name"]: -book[a] for a in income_accounts}
    return {**lines, "Net income": net_income(book, income_accounts)}


def report_rows(prefix, lines):
    """Flatten ordered statement lines into output rows."""
    return [(*prefix, label, amount) for label, amount in lines.items()]


def check_row(label, entity, expected, actual):
    """Compare exact decimals; difference is actual minus expected."""
    difference = actual - expected
    return label, entity, expected, actual, difference, "PASS" if difference == ZERO else "FAIL"


def bs_check(entity, end, bs):
    """Compare assets with liabilities plus equity on the presented statement."""
    return check_row(f"Balance sheet balances {end} (USD)", entity,
                     bs["Total assets"], bs["Total liabilities and equity"])


def entity_step(data, entities, chart, rates, events, income_accounts):
    """Build the translated entity ledgers, presentation rows and step-one checks."""
    tbs = index_tbs(data["trial_balances"], entities, chart)
    opening = amount_index(data["opening_translated_equity"],
                           ("entity_id", "as_of", "component"), "amount_usd")
    books, bs_rows, is_rows, checks = {}, [], [], []
    for entity, metadata in entities.items():
        currency = metadata["functional_currency"]
        for end in DATES:
            tb = tbs[end, entity]
            book = translate_book(tb, entity, end, currency, chart, rates, opening, events)
            books[end, entity] = book
            bs = balance_sheet(book, income_accounts)
            bs_rows.extend(report_rows((entity, end), bs))
            checks.append(check_row(f"Trial balance sum {end} ({currency})", entity,
                                    ZERO, sum(tb.values(), ZERO)))
            checks.append(bs_check(entity, end, bs))
            if end == PRIOR_END:
                checks.append(check_row(f"Reported CTA {end} (USD, debit positive)", entity,
                                        opening[entity, end, "CTA"], book["CTA"]))
            else:
                lines = entity_income_statement(book, chart, income_accounts)
                is_rows.extend(report_rows((entity,), lines))
    return books, bs_rows, is_rows, checks


def journal_entry(end, label, debit, credit, usd):
    """Create two USD postings; each destination is an (entity, account) pair."""
    return ((end, label, *debit, usd), (end, label, *credit, -usd))


def loan_entries(rows, rates):
    """Remove scheduled loan principal at each date's denomination-currency close."""
    entries = []
    for row in rows:
        end = row["as_of"]
        if end not in DATES or row["instrument"] != "LOAN":
            continue
        lender, borrower = row["creditor_entity_id"], row["debtor_entity_id"]
        currency = row["denomination_currency"]
        usd = Decimal(row["amount"]) * rates[currency, "CLOSING", end, ""]
        label = f"Intercompany loan: {lender} to {borrower} ({currency}, due {row['maturity_date']})"
        entries.extend(journal_entry(end, label, (borrower, "2700"), (lender, "1700"), usd))
    return entries


def transaction_entries(rows, rates):
    """Remove intercompany sales against buyer COGS and interest against borrower expense."""
    entries = []
    for row in rows:
        if (row["period_start"], row["period_end"]) != (FY_START, FY_END):
            continue
        kind = row["transaction_type"]
        if kind == "SALE_OF_GOODS":
            name, dr, cr = "Intercompany sales of goods", "4100", "5000"
        elif kind == "INTEREST":
            name, dr, cr = "Intercompany interest", "7000", "7110"
        else:
            continue
        seller, buyer = row["seller_entity_id"], row["buyer_entity_id"]
        label = f"{name}: {row['transaction_id']} ({seller} to {buyer})"
        usd = Decimal(row["amount"]) * rates[row["denomination_currency"], "AVERAGE", FY_END, FY_START]
        entries.extend(journal_entry(FY_END, label, (seller, dr), (buyer, cr), usd))
    return entries


def dividend_entries(events, entities):
    """Remove only dividends whose payer and recipient are inside the group."""
    entries = []
    for event, usd in events:
        payer, recipient = event["entity_id"], event["counterparty_entity_id"]
        if event["event_type"] == "DIVIDEND" and payer in entities and recipient in entities:
            label = f"Intercompany dividend: {event['event_id']} ({payer} to {recipient})"
            entries.extend(journal_entry(FY_END, label, (recipient, "7300"), (payer, "3150"), usd))
    return entries


def investment_entries(books, entities):
    """Offset each formed subsidiary's historical USD capital against parent investment."""
    entries = []
    for sub, metadata in entities.items():
        parent = metadata["parent_entity_id"]
        if parent:
            for end in DATES:
                capital = -books[end, sub]["3000"]
                label = f"Investment in subsidiaries: {parent} in {sub}"
                entries.extend(journal_entry(end, label, (sub, "3000"), (parent, "1600"), capital))
    return entries


def elimination_journal(data, rates, events, entities, books):
    """Assemble only the five specified elimination types, grouped by reporting date."""
    entries = [
        *loan_entries(data["intercompany_balances"], rates),
        *transaction_entries(data["intercompany_transactions"], rates),
        *dividend_entries(events, entities),
        *investment_entries(books, entities),
    ]
    return sorted(entries, key=itemgetter(0))


def journal_checks(journal):
    """Verify debits equal credits for each distinct dated entry."""
    totals = defaultdict(Decimal)
    for end, label, _, _, signed in journal:
        totals[end, label] += signed
    return [check_row(f"Elimination nets to zero {end}: {label}", "GROUP", ZERO, total)
            for (end, label), total in totals.items()]


def consolidated_books(books, journal, entities, chart):
    """Post to copies of the entity ledgers, then sum accounts without replugging CTA."""
    adjusted = {key: book.copy() for key, book in books.items()}
    for end, _, entity, account, signed in journal:
        adjusted[end, entity][account] += signed
    return {
        end: {
            a: sum((adjusted[end, entity][a] for entity in entities), ZERO)
            for a in (*chart, "CTA")
        }
        for end in DATES
    }


def group_checks(group, sheets, income, income_accounts, external_dividends):
    """Check group statements and tie the eliminations back to the translated ledgers."""
    checks = []
    for end in DATES:
        checks.append(bs_check("GROUP", end, sheets[end]))
        accounts = ELIMINATED_BS_ACCOUNTS
        if end == FY_END:
            accounts += ELIMINATED_IS_ACCOUNTS
        for a in accounts:
            checks.append(check_row(f"Residual after elimination {end}: account {a}",
                                    "GROUP", ZERO, group[end][a]))
    checks.append(check_row("Consolidated IS covers all income accounts", "GROUP",
                            net_income(group[FY_END], income_accounts), income["Net income"]))
    checks.append(check_row("Dividends remaining equal external dividends", "GROUP",
                            external_dividends, group[FY_END]["3150"]))
    return checks


def equity_rollforward(sheets, income, external_dividends, oci):
    """Roll opening equity forward using group income, external dividends and translation OCI."""
    opening = sheets[PRIOR_END]
    moves = {
        "Share capital": (opening["Share capital"], ZERO, ZERO, ZERO),
        "Retained earnings": (opening["Retained earnings"], income, -external_dividends, ZERO),
        AOCI: (opening[AOCI], ZERO, ZERO, oci),
    }
    moves["Total equity"] = tuple(sum(column, ZERO) for column in zip(*moves.values()))
    rows, checks = [], []
    for component, movements in moves.items():
        closing = sum(movements, ZERO)
        rows.extend((component, label, usd)
                    for label, usd in zip(ROLL_LINES, (*movements, closing), strict=True))
        checks.append(check_row(f"Equity roll-forward closing balance: {component}", "GROUP",
                                sheets[FY_END][component], closing))
    return rows, checks


def group_step(data, entities, chart, rates, events, income_accounts, books):
    """Build consolidated statements and reconcile the group equity movements."""
    journal = elimination_journal(data, rates, events, entities, books)
    group = consolidated_books(books, journal, entities, chart)
    sheets = {end: balance_sheet(group[end], income_accounts, consolidated=True) for end in DATES}
    income = mapped_lines(group[FY_END], GROUP_IS_LINES, -1)
    income["Net income"] = sum(income.values(), ZERO)

    external_dividends = sum(
        (usd for e, usd in events if e["event_type"] == "DIVIDEND"
         and e["entity_id"] in entities and e["counterparty_entity_id"] not in entities), ZERO
    )
    # CTA is debit-positive in the ledger; OCI is equity-increase-positive.
    oci = sum((books[PRIOR_END, e]["CTA"] - books[FY_END, e]["CTA"] for e in entities), ZERO)
    roll_rows, roll_checks = equity_rollforward(sheets, income["Net income"], external_dividends, oci)
    checks = (journal_checks(journal)
              + group_checks(group, sheets, income, income_accounts, external_dividends)
              + roll_checks)

    elim_rows = [(end, label, chart[a]["account_name"], usd) for end, label, _, a, usd in journal]
    bs_rows = [row for end in DATES for row in report_rows((end,), sheets[end])]
    return elim_rows, report_rows((), income), bs_rows, roll_rows, checks


def plain_text(value):
    """Format exact USD or local amounts with at least two decimals and no grouping."""
    if not isinstance(value, Decimal):
        return str(value)
    if value == ZERO:
        return "0.00"
    whole, _, fraction = format(value, "f").partition(".")
    return whole + "." + fraction.rstrip("0").ljust(2, "0")


def emit_table(folder, filename, title, columns, rows):
    """Write the CSV and print the same values in an aligned terminal table."""
    text_rows = [tuple(plain_text(v) for v in row) for row in rows]
    with (folder / filename).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(text_rows)

    widths = [max(map(len, values)) for values in zip(columns, *text_rows)]
    numeric = ("amount_usd", "expected", "actual", "difference")
    separator = tuple("-" * w for w in widths)
    print(f"\n{title}")
    for row in (columns, separator, *text_rows):
        print("  ".join(
            v.rjust(w) if col in numeric else v.ljust(w)
            for v, w, col in zip(row, widths, columns)
        ).rstrip())


def main():
    """Run both close steps from original inputs, write reports, and signal any failures."""
    root = Path(__file__).resolve().parent
    data = {name: read_rows(root / "data", name) for name in INPUTS}
    entities = records_by(data["entities"], "entity_id")
    chart = records_by(data["chart_of_accounts"], "account_id")
    validate_layout(chart)
    rates = amount_index(data["fx_rates"], ("currency", "rate_type", "rate_date", "period_start"),
                         "usd_per_unit")
    events = translated_events(data["equity_events"], rates)
    income_accounts = tuple(a for a, row in chart.items() if row["statement"] == "IS")

    books, entity_bs, entity_is, entity_checks = entity_step(
        data, entities, chart, rates, events, income_accounts
    )
    eliminations, group_is, group_bs, roll, consolidation_checks = group_step(
        data, entities, chart, rates, events, income_accounts, books
    )
    checks = entity_checks + consolidation_checks

    out = root / "output" / "turn2"
    out.mkdir(parents=True, exist_ok=True)
    tables = (
        ("entity_balance_sheet_usd.csv", "Post-closing entity balance sheets (USD)",
         ("entity_id", "period_end", "line_item", "amount_usd"), entity_bs),
        ("entity_income_statement_usd.csv", "FY2025 entity income statements (USD)",
         ("entity_id", "line_item", "amount_usd"), entity_is),
        ("eliminations.csv", "Consolidation journal (USD; debits positive, credits negative)",
         ("period_end", "elimination", "line_item", "amount_usd"), eliminations),
        ("consolidated_income_statement.csv", "FY2025 consolidated income statement (USD)",
         ("line_item", "amount_usd"), group_is),
        ("consolidated_balance_sheet.csv", "Consolidated balance sheets (USD)",
         ("period_end", "line_item", "amount_usd"), group_bs),
        ("equity_rollforward.csv", "FY2025 consolidated equity roll-forward (USD)",
         ("component", "line_item", "amount_usd"), roll),
        ("checks.csv", "Translation and consolidation validation checks",
         ("check", "entity_id", "expected", "actual", "difference", "status"), checks),
    )
    for table in tables:
        emit_table(out, *table)
    if any(row[-1] == "FAIL" for row in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
