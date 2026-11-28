"""Tests for benchmark/build_db.py."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from benchmark.build_db import (TABLE_ORDER, build_database, check_invariants, closing_balances,
                                derive_rows, precision_violations)
from benchmark.migrate import DEFAULT_SQL


class BuildDbTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls.tmp.name) / "build.sqlite3"
        cls.counts = build_database(cls.db, DEFAULT_SQL, rebuild=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def query(self, sql):
        with closing(sqlite3.connect(self.db)) as conn:
            return conn.execute(sql).fetchall()

    def test_build_passes_invariants(self):
        self.assertEqual(check_invariants(derive_rows()), [])
        self.assertEqual(set(self.counts), set(TABLE_ORDER))
        self.assertEqual(self.counts["data_entities"], 6)
        self.assertEqual(self.counts["data_chart_of_accounts"], 25)

    def test_all_numeric_columns_are_real(self):
        for table in TABLE_ORDER:
            columns = self.query(f"PRAGMA table_info({table})")
            self.assertNotIn("INTEGER", {c[2] for c in columns}, table)
            for name in (c[1] for c in columns if c[2] == "REAL"):
                types = {r[0] for r in self.query(f"SELECT DISTINCT typeof({name}) FROM {table}")}
                self.assertEqual(types, {"real"}, f"{table}.{name}")

    def test_trial_balances_sum_to_zero(self):
        totals = self.query("SELECT entity_id, period_end, total_lc FROM v_trial_balance_totals")
        self.assertEqual(len(totals), 12)
        for entity_id, period_end, total in totals:
            self.assertAlmostEqual(total, 0.0, places=6, msg=f"{entity_id} {period_end}")

    def test_known_closing_balances(self):
        self.assertEqual(closing_balances("US01")["1000"], Decimal("201440000"))
        self.assertEqual(closing_balances("BR01")["1000"], Decimal("161636718.75"))
        self.assertEqual(closing_balances("BR01")["2700"], Decimal("-320000000"))
        self.assertEqual(closing_balances("JP01")["1000"], Decimal("6227000000"))

    def test_rejects_non_cent_amount(self):
        rows = derive_rows()
        first = rows["data_trial_balances"][0]
        rows["data_trial_balances"][0] = (*first[:5], Decimal("1.234"))
        self.assertTrue(any("precision" in v for v in precision_violations(rows)))

    def test_refuses_to_overwrite_without_rebuild(self):
        with self.assertRaises(FileExistsError):
            build_database(self.db, DEFAULT_SQL, rebuild=False)


if __name__ == "__main__":
    unittest.main()
