"""Generate data/multinational_balance.md, the data dictionary of the SQLite database.

Column names, types, nullability and keys come from the live schema (PRAGMA table_xinfo);
the descriptions below must cover every column, otherwise generation fails, so the dictionary
cannot drift from the schema.

Usage (Python 3.15):  py -3.15 benchmark/build_data_dictionary.py
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchmark.build_db import TABLE_ORDER
from benchmark.dataset_v1 import DATA_VERSION
from benchmark.migrate import DEFAULT_DB

DEFAULT_OUT = DEFAULT_DB.parent / "multinational_balance.md"

TABLES = {
    "data_entities": ("Legal entities in the consolidation scope.", {
        "entity_id": "Entity code (US01, UK01, DE01, FR01, BR01, JP01).",
        "entity_name": "Legal name (fictitious).",
        "country_code": "ISO 3166-1 alpha-2 country code.",
        "functional_currency": "ISO 4217 functional currency (the local currency for every entity).",
        "parent_entity_id": "Direct parent; empty for the ultimate parent US01.",
        "ownership_pct": "Parent's ownership share, 0 < x <= 1 (1.0 = 100%).",
        "formation_date": "Date the parent formed the entity (YYYY-MM-DD).",
    }),
    "data_chart_of_accounts": ("Group chart of accounts used by every trial balance.", {
        "account_id": "Account code.",
        "account_name": "Account name (no commas).",
        "account_type": "ASSET, LIABILITY, EQUITY, REVENUE or EXPENSE. Account 1510 is a contra-asset.",
        "statement": "BS (balance sheet) or IS (income statement).",
        "is_intercompany": "Y when the account only carries intra-group balances or flows.",
    }),
    "data_fx_rates": ("Exchange rates quoted as USD per one unit of currency (illustrative values).", {
        "currency": "ISO 4217 currency; USD rows are 1.0.",
        "rate_type": "CLOSING (balance-sheet date), AVERAGE (FY2025 average) or SPOT (event date).",
        "rate_date": "Date of the rate; for AVERAGE, the last day of the period.",
        "period_start": "First day of the averaging period; filled only for AVERAGE.",
        "usd_per_unit": "USD per 1 unit of the currency.",
    }),
    "data_trial_balances": ("Local-currency trial balances, debit positive and credit negative (each sums to zero).", {
        "entity_id": "Entity code.",
        "period_end": "2024-12-31 or 2025-12-31.",
        "tb_stage": "POST_CLOSING (2024: income statement already closed to retained earnings) or "
                    "PRE_CLOSING (2025: income statement accounts open, 3100 holds the opening balance, "
                    "3150 holds the FY2025 dividends declared).",
        "account_id": "Account code (data_chart_of_accounts).",
        "currency": "Currency of amount_lc (the entity's functional currency).",
        "amount_lc": "Balance in local currency, debit positive, credit negative.",
    }),
    "data_opening_translated_equity": ("Each entity's equity in USD at 2024-12-31 as reported last year "
                                  "(debit positive, credit negative).", {
        "entity_id": "Entity code.",
        "as_of": "2024-12-31.",
        "component": "SHARE_CAPITAL (historical rates), RETAINED_EARNINGS or CTA "
                     "(cumulative translation adjustment; a debit, i.e. positive, value is a loss).",
        "amount_usd": "Amount in USD; the three components sum to the 2024 local-currency equity "
                      "times the 2024 closing rate.",
    }),
    "data_equity_events": ("FY2025 dividends and capital contributions.", {
        "event_id": "Event identifier.",
        "entity_id": "DIVIDEND: the entity that declares and pays it. CAPITAL_CONTRIBUTION: the "
                     "entity that receives the new share capital.",
        "event_type": "DIVIDEND or CAPITAL_CONTRIBUTION.",
        "event_date": "Declaration date, which is also the payment date.",
        "counterparty_entity_id": "Receiving shareholder (DIVIDEND) or contributor "
                                  "(CAPITAL_CONTRIBUTION); empty = external shareholders.",
        "currency": "Currency of amount (the entity's functional currency).",
        "amount": "Positive amount in currency.",
    }),
    "data_intercompany_balances": ("Intercompany balance confirmations at each balance-sheet date.", {
        "as_of": "Balance-sheet date.",
        "creditor_entity_id": "Entity holding the receivable.",
        "debtor_entity_id": "Entity holding the payable.",
        "instrument": "LOAN or TRADE.",
        "denomination_currency": "Contractual currency of the balance.",
        "amount": "Positive amount in the denomination currency.",
        "maturity_date": "Contractual maturity; empty for trade balances.",
    }),
    "data_intercompany_transactions": ("FY2025 intercompany income-statement flows (even through the year).", {
        "transaction_id": "Transaction identifier.",
        "period_start": "First day of the period.",
        "period_end": "Last day of the period.",
        "seller_entity_id": "Seller (SALE_OF_GOODS) or lender (INTEREST).",
        "buyer_entity_id": "Buyer (SALE_OF_GOODS) or borrower (INTEREST).",
        "transaction_type": "SALE_OF_GOODS (invoiced in the buyer's currency, settled on the invoice date) "
                            "or INTEREST.",
        "denomination_currency": "Currency of amount.",
        "amount": "Positive FY2025 total in the denomination currency.",
    }),
    "data_ppe_rollforward_lc": ("Fixed-asset sub-ledger roll-forward in local currency (debit positive, credit negative).", {
        "entity_id": "Entity code.",
        "period_start": "2025-01-01.",
        "period_end": "2025-12-31.",
        "component": "GROSS (cost, account 1500) or ACCUMULATED_DEPRECIATION (account 1510).",
        "movement": "OPENING, ADDITIONS (GROSS only), DEPRECIATION (ACCUMULATED_DEPRECIATION only), "
                    "DISPOSALS (zero in FY2025) or CLOSING.",
        "currency": "Currency of amount_lc.",
        "amount_lc": "Amount in local currency; OPENING + movements = CLOSING.",
    }),
}

CONVENTIONS = """\
## Conventions

- **Engine:** SQLite, `STRICT` tables, created by the migrations in `data/multinational_balance.sql`
  (applied with `py -3.15 benchmark/migrate.py`). Data loaded by `py -3.15 benchmark/build_db.py --rebuild`.
- **Types:** every numeric column is `REAL` (there are no `INTEGER` columns). Identifiers, ISO dates
  (`YYYY-MM-DD`), ISO 4217 currencies and `Y`/`N` flags are `TEXT`.
- **Signs:** `data_trial_balances`, `data_opening_translated_equity` and `data_ppe_rollforward_lc` use debit positive,
  credit negative. `data_equity_events`, `data_intercompany_balances` and `data_intercompany_transactions` hold positive
  amounts; the type columns give the direction.
- **FX rates:** USD per one unit of currency (`usd_per_unit`). Values are illustrative, not market data.
- **Precision:** local-currency amounts are cent-exact (JPY: whole yen); every value survives the
  float -> CSV -> float round trip unchanged.
- **Names:** every data table starts with `data_`, and its CSV file has the same name
  (`data_entities` -> `data/data_entities.csv`).
- **CSV export** (`py -3.15 benchmark/export_csv.py`): one `data/<table>.csv` per table, UTF-8 without BOM,
  comma delimiter, `.` decimal separator, no thousands separator, LF line endings, NULL as an empty field,
  floats written unrounded in plain notation.
- **Submission:** only the `.csv` files go into the `data/` folder of the ZIP (built by
  `py -3.15 benchmark/package_submission.py`); this file, the `.sql` file and the `.sqlite3` file stay out.
"""


def table_columns(conn: sqlite3.Connection, table: str) -> list[dict]:
    """Schema of one table: name, type, not-null flag and primary-key position."""
    return [{"name": c[1], "type": c[2], "notnull": bool(c[3]), "pk": c[5]}
            for c in conn.execute(f"PRAGMA table_xinfo({table})")]


def foreign_keys(conn: sqlite3.Connection, table: str) -> dict[str, str]:
    """Map column -> referenced table.column."""
    return {fk[3]: f"{fk[2]}.{fk[4]}" for fk in conn.execute(f"PRAGMA foreign_key_list({table})")}


def check_descriptions(conn: sqlite3.Connection) -> None:
    """Fail when a column has no description or a description names a column that does not exist."""
    problems = []
    for table in TABLE_ORDER:
        actual = {c["name"] for c in table_columns(conn, table)}
        described = set(TABLES[table][1])
        problems += [f"{table}.{c}: missing description" for c in sorted(actual - described)]
        problems += [f"{table}.{c}: described but not in schema" for c in sorted(described - actual)]
    if problems:
        raise ValueError("data dictionary out of sync with schema:\n  " + "\n  ".join(problems))


def table_section(conn: sqlite3.Connection, table: str) -> str:
    """Markdown section for one table."""
    summary, descriptions = TABLES[table]
    rows = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    fks = foreign_keys(conn, table)
    lines = [f"### `{table}`", "", summary, "",
             f"- **CSV:** `data/{table}.csv`", f"- **Rows:** {rows}", "",
             "| Column | Type | Required | Key | Description |", "|---|---|---|---|---|"]
    for column in table_columns(conn, table):
        key = ", ".join(filter(None, ["PK" if column["pk"] else "",
                                      f"FK -> {fks[column['name']]}" if column["name"] in fks else ""]))
        required = "yes" if column["notnull"] or column["pk"] else "no"
        lines.append(f"| `{column['name']}` | {column['type']} | {required} | {key} | "
                     f"{descriptions[column['name']]} |")
    return "\n".join(lines)


def build_dictionary(db_path: Path = DEFAULT_DB) -> str:
    """Full markdown data dictionary generated from the live database."""
    with closing(sqlite3.connect(f"{Path(db_path).resolve().as_uri()}?mode=ro", uri=True)) as conn:
        check_descriptions(conn)
        migrations = conn.execute("SELECT version, name FROM schema_migrations ORDER BY version").fetchall()
        views = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'view' ORDER BY name")]
        sections = [table_section(conn, t) for t in TABLE_ORDER]
    header = [
        "# Data dictionary: `multinational_balance.sqlite3`", "",
        f"Meridian Table Foods (fictitious food group, US GAAP, reporting currency USD), FY2025 close and "
        f"consolidation benchmark, dataset {DATA_VERSION}. Generated by `benchmark/build_data_dictionary.py`; "
        "do not edit by hand.", "",
        "Entities: US01 (USD, parent), UK01 (GBP), DE01 (EUR), FR01 (EUR), BR01 (BRL), JP01 (JPY). "
        "Balance-sheet dates: 2024-12-31 (opening) and 2025-12-31 (closing).", "",
        CONVENTIONS,
        "## Migrations applied", "",
        *[f"- `{version}` {name}" for version, name in migrations], "",
        "## Views", "",
        *[f"- `{view}`: one row per entity and trial balance with `line_count` and `total_lc` (must be 0)."
          for view in views], "",
        "## Tables", "",
    ]
    return "\n".join(header) + "\n" + "\n\n".join(sections) + "\n"


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    args.out.write_text(build_dictionary(args.db), encoding="utf-8", newline="\n")
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
