"""Tests for benchmark/export_csv.py and benchmark/build_data_dictionary.py."""

import csv
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from benchmark.build_data_dictionary import TABLES, build_dictionary
from benchmark.build_db import TABLE_ORDER, build_database
from benchmark.export_csv import export_tables, format_float
from benchmark.migrate import DEFAULT_SQL


class ExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls.tmp.name) / "export.sqlite3"
        build_database(cls.db, DEFAULT_SQL, rebuild=True)
        cls.paths = export_tables(cls.db, Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_format_float_plain_notation(self):
        self.assertEqual(format_float(0.0064), "0.0064")
        self.assertEqual(format_float(1e-07), "0.0000001")
        self.assertEqual(format_float(12500000000.0), "12500000000.0")
        self.assertEqual(format_float(-1234567.89), "-1234567.89")
        self.assertEqual(format_float(-0.0), "0.0")
        self.assertEqual(format_float(0.15625), "0.15625")

    def test_export_roundtrip_exact(self):
        with closing(sqlite3.connect(self.db)) as conn:
            for table, path in zip(TABLE_ORDER, self.paths):
                db_rows = conn.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall()
                with path.open(encoding="utf-8", newline="") as handle:
                    csv_rows = list(csv.reader(handle))[1:]
                self.assertEqual(len(db_rows), len(csv_rows), table)
                for db_row, csv_row in zip(db_rows, csv_rows):
                    for db_value, text in zip(db_row, csv_row):
                        if isinstance(db_value, float):
                            self.assertEqual(float(text), db_value, f"{table}: {text}")
                            self.assertNotIn("e", text.lower(), f"{table}: scientific notation {text}")
                            self.assertNotIn(" ", text)

    def test_every_table_and_csv_has_the_data_prefix(self):
        self.assertTrue(all(table.startswith("data_") for table in TABLE_ORDER), TABLE_ORDER)
        self.assertEqual([p.name for p in self.paths], [f"{table}.csv" for table in TABLE_ORDER])
        self.assertEqual(len(self.paths), 9)

    def test_export_no_bom_lf(self):
        for path in self.paths:
            raw = path.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), path.name)
            self.assertNotIn(b"\r", raw, path.name)

    def test_dictionary_documents_every_column(self):
        text = build_dictionary(self.db)
        with closing(sqlite3.connect(self.db)) as conn:
            for table in TABLE_ORDER:
                self.assertIn(f"### `{table}`", text)
                for column in conn.execute(f"PRAGMA table_info({table})"):
                    self.assertIn(f"| `{column[1]}` | {column[2]} |", text)
        self.assertEqual(set(TABLES), set(TABLE_ORDER))


if __name__ == "__main__":
    unittest.main()
