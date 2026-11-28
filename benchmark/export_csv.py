"""Export the data tables of data/multinational_balance.sqlite3 to CSV files in data/.

Format: UTF-8 without BOM, comma delimiter, '.' decimal separator, no thousands separator,
LF line endings, header row, NULL as an empty field. Floats are written unrounded as the
shortest decimal that round-trips to the same float, in plain notation (never 1e-07).

Usage (Python 3.15):  py -3.15 benchmark/export_csv.py
"""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from contextlib import closing
from decimal import Decimal
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchmark.build_db import TABLE_ORDER
from benchmark.migrate import DEFAULT_DB

DEFAULT_OUT = DEFAULT_DB.parent


def format_float(value: float) -> str:
    """Shortest round-trip decimal of a float in plain notation; negative zero becomes 0.0."""
    text = format(Decimal(repr(value)), "f")
    return "0.0" if text in ("-0.0", "-0") else text


def format_value(value: object) -> str:
    """CSV text for one SQLite value."""
    if value is None:
        return ""
    if isinstance(value, float):
        return format_float(value)
    return str(value)


def export_table(conn: sqlite3.Connection, table: str, out_dir: Path) -> Path:
    """Write one table to <out_dir>/<table>.csv in insertion order; return the path."""
    cursor = conn.execute(f"SELECT * FROM {table} ORDER BY rowid")
    header = [c[0] for c in cursor.description]
    path = Path(out_dir) / f"{table}.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        writer.writerow(header)
        writer.writerows([format_value(v) for v in row] for row in cursor)
    return path


def export_tables(db_path: Path = DEFAULT_DB, out_dir: Path = DEFAULT_OUT) -> list[Path]:
    """Export every data table (not schema_migrations or views); return the CSV paths."""
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn:
        return [export_table(conn, table, out_dir) for table in TABLE_ORDER]


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    for path in export_tables(args.db, args.out):
        lines = path.read_text(encoding="utf-8").count("\n") - 1
        print(f"  {path.name:36} {lines:5d} rows")


if __name__ == "__main__":
    main()
