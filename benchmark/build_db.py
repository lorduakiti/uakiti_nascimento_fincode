"""Build data/multinational_balance.sqlite3 from the dataset v1 drivers.

Steps: apply the SQL migrations, derive every table from benchmark/dataset_v1.py, check the
invariants of the spec (section 6.2), then insert all rows with numeric values stored as REAL.

Usage (Python 3.15):  py -3.15 benchmark/build_db.py --rebuild
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from contextlib import closing
from decimal import Decimal
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchmark import dataset_v1 as ds
from benchmark.migrate import DEFAULT_DB, DEFAULT_SQL, apply_migrations

ZERO = Decimal("0")
MINOR_UNITS = {"JPY": 0}  # every other currency has 2 decimals
TABLE_ORDER = (
    "data_entities", "data_chart_of_accounts", "data_fx_rates", "data_trial_balances", "data_opening_translated_equity",
    "data_equity_events", "data_intercompany_balances", "data_intercompany_transactions", "data_ppe_rollforward_lc",
)
# table -> list of (numeric column index, kind, currency column index or None)
NUMERIC_COLUMNS = {
    "data_entities": [(5, "ratio", None)],
    "data_fx_rates": [(4, "rate", None)],
    "data_trial_balances": [(5, "amount", 4)],
    "data_opening_translated_equity": [(3, "amount_usd", None)],
    "data_equity_events": [(6, "amount", 5)],
    "data_intercompany_balances": [(5, "amount", 4)],
    "data_intercompany_transactions": [(7, "amount", 6)],
    "data_ppe_rollforward_lc": [(6, "amount", 5)],
}


def currency_of(entity_id: str) -> str:
    """Functional currency of an entity."""
    return next(e[3] for e in ds.ENTITIES if e[0] == entity_id)


def rate(currency: str, rate_type: str, rate_date: str) -> Decimal:
    """USD per unit for a currency, rate type and date (AVERAGE uses the period end)."""
    return next(r[4] for r in ds.FX_RATES if r[:3] == (currency, rate_type, rate_date))


def dividends_declared_lc(entity_id: str) -> Decimal:
    """Dividends declared and paid by the entity during FY2025, in its own currency."""
    return sum((e[6] for e in ds.EQUITY_EVENTS if e[1] == entity_id and e[2] == "DIVIDEND"), ZERO)


def contributions_received_lc(entity_id: str) -> Decimal:
    """New share capital received by the entity during FY2025, in its own currency."""
    return sum((e[6] for e in ds.EQUITY_EVENTS
                if e[1] == entity_id and e[2] == "CAPITAL_CONTRIBUTION"), ZERO)


def contributions_paid_usd(entity_id: str) -> Decimal:
    """Capital contributed by the entity (a USD parent) to subsidiaries, at the event spot rate."""
    return sum((e[6] * rate(e[5], "SPOT", e[3]) for e in ds.EQUITY_EVENTS
                if e[4] == entity_id and e[2] == "CAPITAL_CONTRIBUTION"), ZERO)


def income_statement_lc(act: dict) -> dict[str, Decimal]:
    """FY2025 income statement accounts in ledger sign (credit revenues negative)."""
    return {"4000": -act["revenue_third"], "4100": -act["revenue_ic"], "5000": act["cogs"],
            "6000": act["sga"], "6100": act["depreciation"], "7000": -act["interest_income_ic"],
            "7100": act["interest_expense_ext"], "7110": act["interest_expense_ic"],
            "7200": act["fx_loss"], "7300": -act["dividend_income"], "8000": act["income_tax"]}


def net_income_lc(act: dict) -> Decimal:
    """Net income (positive = profit) in local currency."""
    return -sum(income_statement_lc(act).values(), ZERO)


def closing_cash_by_flows(entity_id: str) -> Decimal:
    """Closing cash rebuilt from the indirect cash-flow identity in local currency."""
    act, opening = ds.ACTIVITY[entity_id], ds.OPENING_BALANCES[entity_id]
    return (opening["1000"] + net_income_lc(act) + act["depreciation"] + act["fx_loss"]
            - act["delta_ar"] - act["delta_inventory"] + act["delta_ap"] + act["delta_tax_payable"]
            - act["capex"] + act["debt_change"] - dividends_declared_lc(entity_id)
            + contributions_received_lc(entity_id) - contributions_paid_usd(entity_id))


def closing_balances(entity_id: str) -> dict[str, Decimal]:
    """Pre-closing trial balance at 2025-12-31 (P&L open, retained earnings at opening)."""
    act, o = ds.ACTIVITY[entity_id], ds.OPENING_BALANCES[entity_id]
    get = lambda account: o.get(account, ZERO)  # noqa: E731 - small local accessor
    balance_sheet = {
        "1100": get("1100") + act["delta_ar"], "1200": get("1200") + act["delta_inventory"],
        "1500": get("1500") + act["capex"], "1510": get("1510") - act["depreciation"],
        "1600": get("1600") + contributions_paid_usd(entity_id), "1700": get("1700"),
        "2000": get("2000") - act["delta_ap"], "2100": get("2100") - act["delta_tax_payable"],
        "2500": get("2500") - act["debt_change"], "2700": get("2700") - act["fx_loss"],
        "3000": get("3000") - contributions_received_lc(entity_id), "3100": get("3100"),
        "3150": dividends_declared_lc(entity_id),
    }
    others = {**balance_sheet, **income_statement_lc(act)}
    cash = -sum(others.values(), ZERO)
    return {"1000": cash, **others}


def keep(account: str, amount: Decimal, opening: dict) -> bool:
    """Trial balances list every account opened last year plus any non-zero account."""
    return amount != ZERO or account in opening


def trial_balance_rows() -> list[tuple]:
    """Both trial balances of every entity, ordered by entity, date and account."""
    rows = []
    for entity_id, *_ in ds.ENTITIES:
        ccy, opening = currency_of(entity_id), ds.OPENING_BALANCES[entity_id]
        rows += [(entity_id, ds.PRIOR_END, "POST_CLOSING", a, ccy, opening[a]) for a in sorted(opening)]
        closing = closing_balances(entity_id)
        rows += [(entity_id, ds.FY_END, "PRE_CLOSING", a, ccy, closing[a])
                 for a in sorted(closing) if keep(a, closing[a], opening)]
    return rows


def opening_equity_rows() -> list[tuple]:
    """Opening translated equity; CTA is the component that ties to net assets at the 2024 rate."""
    rows = []
    for entity_id, *_ in ds.ENTITIES:
        opening, equity = ds.OPENING_BALANCES[entity_id], ds.OPENING_EQUITY_USD[entity_id]
        equity_lc = opening["3000"] + opening["3100"]
        cta = equity_lc * rate(currency_of(entity_id), "CLOSING", ds.PRIOR_END) - sum(equity.values(), ZERO)
        rows += [(entity_id, ds.PRIOR_END, "SHARE_CAPITAL", equity["SHARE_CAPITAL"]),
                 (entity_id, ds.PRIOR_END, "RETAINED_EARNINGS", equity["RETAINED_EARNINGS"]),
                 (entity_id, ds.PRIOR_END, "CTA", cta)]
    return rows


def ppe_rows() -> list[tuple]:
    """Fixed-asset sub-ledger roll-forward in local currency (no disposals in FY2025)."""
    rows = []
    for entity_id, *_ in ds.ENTITIES:
        ccy, act, o = currency_of(entity_id), ds.ACTIVITY[entity_id], ds.OPENING_BALANCES[entity_id]
        closing = closing_balances(entity_id)
        base = (entity_id, ds.FY_START, ds.FY_END)
        rows += [(*base, "GROSS", "OPENING", ccy, o["1500"]),
                 (*base, "GROSS", "ADDITIONS", ccy, act["capex"]),
                 (*base, "GROSS", "DISPOSALS", ccy, ZERO),
                 (*base, "GROSS", "CLOSING", ccy, closing["1500"]),
                 (*base, "ACCUMULATED_DEPRECIATION", "OPENING", ccy, o["1510"]),
                 (*base, "ACCUMULATED_DEPRECIATION", "DEPRECIATION", ccy, -act["depreciation"]),
                 (*base, "ACCUMULATED_DEPRECIATION", "DISPOSALS", ccy, ZERO),
                 (*base, "ACCUMULATED_DEPRECIATION", "CLOSING", ccy, closing["1510"])]
    return rows


def derive_rows() -> dict[str, list[tuple]]:
    """Every table of the database as lists of tuples in DDL column order (Decimal numbers)."""
    return {
        "data_entities": list(ds.ENTITIES),
        "data_chart_of_accounts": list(ds.ACCOUNTS),
        "data_fx_rates": list(ds.FX_RATES),
        "data_trial_balances": trial_balance_rows(),
        "data_opening_translated_equity": opening_equity_rows(),
        "data_equity_events": list(ds.EQUITY_EVENTS),
        "data_intercompany_balances": list(ds.INTERCOMPANY_BALANCES),
        "data_intercompany_transactions": list(ds.INTERCOMPANY_TRANSACTIONS),
        "data_ppe_rollforward_lc": ppe_rows(),
    }


def decimals_of(value: Decimal) -> int:
    """Number of decimal places of a Decimal (0 for integers)."""
    return max(0, -value.normalize().as_tuple().exponent)


def precision_violations(rows: dict[str, list[tuple]]) -> list[str]:
    """Values that are not cent-exact (JPY: whole yen), exceed 15 digits or break a float round trip."""
    found = []
    for table, columns in NUMERIC_COLUMNS.items():
        for row in rows[table]:
            for index, kind, ccy_index in columns:
                value = row[index]
                limit = {"amount": MINOR_UNITS.get(row[ccy_index], 2) if ccy_index is not None else 2,
                         "amount_usd": 2, "rate": 6, "ratio": 6}[kind]
                digits = len(value.normalize().as_tuple().digits)
                if decimals_of(value) > limit or digits > 15 or Decimal(repr(float(value))) != value:
                    found.append(f"{table} {row[:4]}: {value} breaks precision rule ({kind}, max {limit} dp)")
    return found


def tb_lookup(rows: list[tuple], entity_id: str, period_end: str, account: str) -> Decimal:
    """Trial-balance amount for one account (zero when the account is absent)."""
    return next((r[5] for r in rows if r[0] == entity_id and r[1] == period_end and r[3] == account), ZERO)


def check_invariants(rows: dict[str, list[tuple]]) -> list[str]:
    """Return every violated invariant of spec section 6.2 (empty list when the data is consistent)."""
    tb, found = rows["data_trial_balances"], precision_violations(rows)
    spot_keys = {(r[0], r[2]) for r in rows["data_fx_rates"] if r[1] == "SPOT"}
    found += [f"{e[0]}: no SPOT rate for {e[5]} on {e[3]}" for e in rows["data_equity_events"]
              if (e[5], e[3]) not in spot_keys]
    for entity_id, *_ in ds.ENTITIES:
        ccy = currency_of(entity_id)
        for period in (ds.PRIOR_END, ds.FY_END):
            total = sum((r[5] for r in tb if r[0] == entity_id and r[1] == period), ZERO)
            if total != ZERO:
                found.append(f"{entity_id} {period}: trial balance sums to {total}")
        if tb_lookup(tb, entity_id, ds.FY_END, "1000") != closing_cash_by_flows(entity_id):
            found.append(f"{entity_id}: closing cash does not match the cash-flow identity")
        if tb_lookup(tb, entity_id, ds.FY_END, "1000") < ZERO:
            found.append(f"{entity_id}: negative closing cash")
        equity = sum((r[3] for r in rows["data_opening_translated_equity"] if r[0] == entity_id), ZERO)
        equity_lc = tb_lookup(tb, entity_id, ds.PRIOR_END, "3000") + tb_lookup(tb, entity_id, ds.PRIOR_END, "3100")
        if equity != equity_lc * rate(ccy, "CLOSING", ds.PRIOR_END):
            found.append(f"{entity_id}: opening translated equity does not tie to net assets at C0")
        for component, account in (("GROSS", "1500"), ("ACCUMULATED_DEPRECIATION", "1510")):
            moves = {r[4]: r[6] for r in rows["data_ppe_rollforward_lc"] if r[0] == entity_id and r[3] == component}
            if moves["OPENING"] != tb_lookup(tb, entity_id, ds.PRIOR_END, account) or \
               moves["CLOSING"] != tb_lookup(tb, entity_id, ds.FY_END, account) or \
               moves["OPENING"] + moves.get("ADDITIONS", ZERO) + moves.get("DEPRECIATION", ZERO) \
               + moves["DISPOSALS"] != moves["CLOSING"]:
                found.append(f"{entity_id} {component}: PP&E roll-forward does not tie to the trial balance")
    for as_of, creditor, debtor, _, denom, amount, _ in rows["data_intercompany_balances"]:
        expected_usd = amount * rate(denom, "CLOSING", as_of)
        creditor_usd = tb_lookup(tb, creditor, as_of, "1700") * rate(currency_of(creditor), "CLOSING", as_of)
        debtor_usd = -tb_lookup(tb, debtor, as_of, "2700") * rate(currency_of(debtor), "CLOSING", as_of)
        if not creditor_usd == debtor_usd == expected_usd:
            found.append(f"intercompany loan {creditor}->{debtor} {as_of} does not eliminate in USD")
    average = lambda ccy: rate(ccy, "AVERAGE", ds.FY_END)  # noqa: E731
    sales = [t for t in rows["data_intercompany_transactions"] if t[5] == "SALE_OF_GOODS"]
    for seller in {t[3] for t in sales}:
        expected = sum((t[7] * average(t[6]) for t in sales if t[3] == seller), ZERO)
        if -tb_lookup(tb, seller, ds.FY_END, "4100") * average(currency_of(seller)) != expected:
            found.append(f"{seller}: intercompany revenue does not match data_intercompany_transactions")
    for t in (t for t in rows["data_intercompany_transactions"] if t[5] == "INTEREST"):
        expected = t[7] * average(t[6])
        income = -tb_lookup(tb, t[3], ds.FY_END, "7000") * average(currency_of(t[3]))
        expense = tb_lookup(tb, t[4], ds.FY_END, "7110") * average(currency_of(t[4]))
        if not income == expense == expected:
            found.append(f"intercompany interest {t[3]}->{t[4]} does not eliminate at the average rate")
    for parent in {e[4] for e in rows["data_equity_events"] if e[2] == "DIVIDEND" and e[4]}:
        expected = sum((e[6] * rate(e[5], "SPOT", e[3]) for e in rows["data_equity_events"]
                        if e[2] == "DIVIDEND" and e[4] == parent), ZERO)
        if -tb_lookup(tb, parent, ds.FY_END, "7300") != expected:
            found.append(f"{parent}: dividend income does not match intercompany dividends at spot")
    subsidiaries_capital = sum((r[3] for r in rows["data_opening_translated_equity"]
                                if r[2] == "SHARE_CAPITAL" and r[0] != "US01"), ZERO)
    if tb_lookup(tb, "US01", ds.PRIOR_END, "1600") != -subsidiaries_capital:
        found.append("US01: opening investment does not equal subsidiaries' historical share capital")
    return found


def insert_rows(db_path: Path, rows: dict[str, list[tuple]]) -> dict[str, int]:
    """Insert every table (Decimal -> float) in foreign-key order; return row counts."""
    as_sql = lambda row: tuple(float(v) if isinstance(v, Decimal) else v for v in row)  # noqa: E731
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            for table in TABLE_ORDER:
                marks = ", ".join("?" * len(rows[table][0]))
                conn.executemany(f"INSERT INTO {table} VALUES ({marks})", [as_sql(r) for r in rows[table]])
        off_balance = conn.execute(
            "SELECT entity_id, period_end, total_lc FROM v_trial_balance_totals WHERE abs(total_lc) > 1e-6").fetchall()
        if off_balance:
            raise ValueError(f"trial balances off after insert: {off_balance}")
        return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLE_ORDER}


def clear_database(db_path: Path) -> None:
    """Drop every view and table in place (used when the file is locked, e.g. by Dropbox sync)."""
    with closing(sqlite3.connect(db_path, isolation_level=None)) as conn:
        conn.execute("PRAGMA foreign_keys = OFF")
        objects = conn.execute("SELECT type, name FROM sqlite_master "
                               "WHERE type IN ('view', 'table') AND name NOT LIKE 'sqlite_%'").fetchall()
        for kind, name in sorted(objects, key=lambda obj: obj[0] != "view"):
            conn.execute(f'DROP {kind.upper()} IF EXISTS "{name}"')
        conn.execute("VACUUM")


def build_database(db_path: Path = DEFAULT_DB, sql_path: Path = DEFAULT_SQL, rebuild: bool = False) -> dict[str, int]:
    """Migrate, derive, validate and populate the database; return row counts per table."""
    db_path = Path(db_path)
    if db_path.exists():
        if not rebuild:
            raise FileExistsError(f"{db_path} exists; pass rebuild=True (--rebuild) to recreate it")
        try:
            db_path.unlink()
        except PermissionError:
            clear_database(db_path)
    rows = derive_rows()
    violations = check_invariants(rows)
    if violations:
        raise ValueError("dataset invariants failed:\n  " + "\n  ".join(violations))
    apply_migrations(db_path, sql_path)
    return insert_rows(db_path, rows)


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--sql", type=Path, default=DEFAULT_SQL)
    parser.add_argument("--rebuild", action="store_true", help="delete and recreate an existing database")
    args = parser.parse_args()
    counts = build_database(args.db, args.sql, args.rebuild)
    print(f"database: {args.db}  (dataset {ds.DATA_VERSION}, all invariants passed)")
    for table, count in counts.items():
        print(f"  {table:32} {count:5d} rows")


if __name__ == "__main__":
    main()
