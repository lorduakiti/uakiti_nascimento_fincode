"""Tests for benchmark/migrate.py."""

import sqlite3
import tempfile
from contextlib import closing
import unittest
from pathlib import Path

from benchmark.migrate import DEFAULT_SQL, apply_migrations, migration_status, rollback_last

DATA_TABLES = {
    "data_entities", "data_chart_of_accounts", "data_trial_balances", "data_fx_rates", "data_opening_translated_equity",
    "data_equity_events", "data_intercompany_balances", "data_intercompany_transactions", "data_ppe_rollforward_lc",
}


def objects(db: Path, kind: str) -> set[str]:
    """Names of tables or views in the database."""
    with closing(sqlite3.connect(db)) as conn:
        return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = ?", (kind,))}


class MigrateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.sqlite3"

    def tearDown(self):
        self.tmp.cleanup()

    def test_apply_creates_all_tables(self):
        self.assertEqual(apply_migrations(self.db, DEFAULT_SQL), ["0001", "0002", "0003", "0004"])
        self.assertEqual(objects(self.db, "table"), DATA_TABLES | {"schema_migrations"})
        self.assertEqual(objects(self.db, "view"), {"v_trial_balance_totals"})

    def test_apply_is_idempotent(self):
        apply_migrations(self.db, DEFAULT_SQL)
        self.assertEqual(apply_migrations(self.db, DEFAULT_SQL), [])

    def test_rollback_drops_last_migration(self):
        apply_migrations(self.db, DEFAULT_SQL)
        self.assertEqual(rollback_last(self.db, DEFAULT_SQL), "0004")
        self.assertEqual(objects(self.db, "view"), set())
        states = {r["version"]: r["state"] for r in migration_status(self.db, DEFAULT_SQL)}
        self.assertEqual(states["0004"], "pending")
        self.assertEqual(apply_migrations(self.db, DEFAULT_SQL), ["0004"])

    def test_edited_applied_migration_is_rejected(self):
        apply_migrations(self.db, DEFAULT_SQL)
        edited = Path(self.tmp.name) / "edited.sql"
        edited.write_text(DEFAULT_SQL.read_text(encoding="utf-8").replace(
            "entity_name         TEXT NOT NULL,", "entity_name         TEXT,"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "0001 was edited"):
            apply_migrations(self.db, edited)

    def test_failed_migration_leaves_no_partial_state(self):
        broken = Path(self.tmp.name) / "broken.sql"
        broken.write_text(
            "-- migrate:up 0001 ok\nCREATE TABLE a (x REAL) STRICT;\n-- migrate:down 0001 ok\nDROP TABLE a;\n"
            "-- migrate:up 0002 bad\nCREATE TABLE b (x REAL) STRICT;\nCREATE TABLE b (y REAL) STRICT;\n"
            "-- migrate:down 0002 bad\nDROP TABLE b;\n", encoding="utf-8")
        with self.assertRaises(sqlite3.Error):
            apply_migrations(self.db, broken)
        self.assertEqual(objects(self.db, "table"), {"a", "schema_migrations"})


if __name__ == "__main__":
    unittest.main()
