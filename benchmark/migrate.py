"""Apply the versioned SQL migrations of data/multinational_balance.sql to the SQLite database.

Usage (Python 3.15, standard library only):
    py -3.15 benchmark/migrate.py              apply pending migrations
    py -3.15 benchmark/migrate.py --status     list applied and pending migrations
    py -3.15 benchmark/migrate.py --rollback   undo the last applied migration
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "multinational_balance.sqlite3"
DEFAULT_SQL = ROOT / "data" / "multinational_balance.sql"

HEADER = re.compile(r"^--\s*migrate:(up|down)\s+(\d{4})\s+(\S+)\s*$", re.MULTILINE)
BOOKKEEPING_DDL = (
    "CREATE TABLE IF NOT EXISTS schema_migrations ("
    " version TEXT PRIMARY KEY, name TEXT NOT NULL,"
    " checksum TEXT NOT NULL, applied_at TEXT NOT NULL) STRICT"
)


def checksum(text: str) -> str:
    """SHA-256 of a migration body, used to detect edits to applied migrations."""
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def parse_migrations(sql_text: str) -> list[dict]:
    """Split the migration file into dicts (version, name, up, down, checksum) sorted by version."""
    matches = list(HEADER.finditer(sql_text))
    if not matches:
        raise ValueError("no '-- migrate:up' headers found")
    bodies = [
        (m.group(1), m.group(2), m.group(3),
         sql_text[m.end(): matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)].strip())
        for i, m in enumerate(matches)
    ]
    versions = sorted({version for _, version, _, _ in bodies})

    def block(version: str) -> dict:
        parts = [b for b in bodies if b[1] == version]
        names = {name for _, _, name, _ in parts}
        directions = [direction for direction, _, _, _ in parts]
        if len(names) != 1 or sorted(directions) != ["down", "up"]:
            raise ValueError(f"migration {version} needs exactly one up and one down block with the same name")
        text = {direction: body for direction, _, _, body in parts}
        return {"version": version, "name": names.pop(), "up": text["up"],
                "down": text["down"], "checksum": checksum(text["up"])}

    return [block(v) for v in versions]


def connect(db_path: Path, create_bookkeeping: bool = True) -> sqlite3.Connection:
    """Open the database in autocommit mode with foreign keys on (and the bookkeeping table, if asked)."""
    conn = sqlite3.connect(db_path, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON")
    if create_bookkeeping:
        conn.execute(BOOKKEEPING_DDL)
    return conn


def sql_literal(value: str) -> str:
    """Quote a trusted string as an SQL literal."""
    return "'" + value.replace("'", "''") + "'"


def run_in_transaction(conn: sqlite3.Connection, script: str) -> None:
    """Run a multi-statement script atomically; roll back and re-raise on any error."""
    try:
        conn.executescript(f"BEGIN;\n{script}\nCOMMIT;")
    except sqlite3.Error:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise


def applied_checksums(conn: sqlite3.Connection) -> dict[str, str]:
    """Map applied version -> stored checksum (empty when the bookkeeping table does not exist yet)."""
    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'schema_migrations'").fetchone()
    if not exists:
        return {}
    return dict(conn.execute("SELECT version, checksum FROM schema_migrations ORDER BY version"))


def verify_applied(migrations: list[dict], applied: dict[str, str]) -> None:
    """Refuse to continue if an applied migration is missing from the file or was edited."""
    by_version = {m["version"]: m for m in migrations}
    for version, stored in applied.items():
        if version not in by_version:
            raise ValueError(f"applied migration {version} is missing from the SQL file")
        if by_version[version]["checksum"] != stored:
            raise ValueError(f"migration {version} was edited after being applied (checksum mismatch)")


def apply_migrations(db_path: Path = DEFAULT_DB, sql_path: Path = DEFAULT_SQL) -> list[str]:
    """Apply every pending migration in version order; return the versions applied."""
    migrations = parse_migrations(Path(sql_path).read_text(encoding="utf-8"))
    conn = connect(Path(db_path))
    try:
        applied = applied_checksums(conn)
        verify_applied(migrations, applied)
        pending = [m for m in migrations if m["version"] not in applied]
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for m in pending:
            record = ("INSERT INTO schema_migrations VALUES ("
                      + ", ".join(sql_literal(v) for v in (m["version"], m["name"], m["checksum"], stamp)) + ");")
            run_in_transaction(conn, m["up"] + "\n" + record)
        return [m["version"] for m in pending]
    finally:
        conn.close()


def rollback_last(db_path: Path = DEFAULT_DB, sql_path: Path = DEFAULT_SQL) -> str | None:
    """Undo the most recent applied migration; return its version or None if nothing is applied."""
    migrations = {m["version"]: m for m in parse_migrations(Path(sql_path).read_text(encoding="utf-8"))}
    conn = connect(Path(db_path))
    try:
        applied = applied_checksums(conn)
        if not applied:
            return None
        verify_applied(list(migrations.values()), applied)
        last = max(applied)
        run_in_transaction(conn, migrations[last]["down"]
                           + f"\nDELETE FROM schema_migrations WHERE version = {sql_literal(last)};")
        return last
    finally:
        conn.close()


def migration_status(db_path: Path = DEFAULT_DB, sql_path: Path = DEFAULT_SQL) -> list[dict]:
    """List every migration in the file with its state (applied / pending); never writes to the database."""
    migrations = parse_migrations(Path(sql_path).read_text(encoding="utf-8"))
    applied: dict[str, str] = {}
    if Path(db_path).exists():
        conn = sqlite3.connect(f"{Path(db_path).resolve().as_uri()}?mode=ro", uri=True)
        try:
            applied = applied_checksums(conn)
        finally:
            conn.close()
    return [{"version": m["version"], "name": m["name"],
             "state": "applied" if m["version"] in applied else "pending"} for m in migrations]


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--sql", type=Path, default=DEFAULT_SQL)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--status", action="store_true")
    group.add_argument("--rollback", action="store_true")
    args = parser.parse_args()
    if args.status:
        for row in migration_status(args.db, args.sql):
            print(f"{row['version']}  {row['state']:8}  {row['name']}")
    elif args.rollback:
        print(f"rolled back: {rollback_last(args.db, args.sql)}")
    else:
        print(f"applied: {apply_migrations(args.db, args.sql) or 'nothing pending'}")


if __name__ == "__main__":
    main()
