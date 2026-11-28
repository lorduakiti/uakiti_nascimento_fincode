"""Tests for benchmark/grade.py, using copies of the answer key as fake model runs."""

import csv
import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from benchmark.grade import FX_LINE, grade_run, normalize, parse_amount
from benchmark.reference_solver import ANSWER_DIR


def fake_run(root: Path, turn: int, exit_code: str = "0", stderr: str = "") -> Path:
    """Run folder whose output is a copy of the answer key for the turn."""
    run = root / f"turn{turn}"
    shutil.copytree(ANSWER_DIR / f"turn{turn}", run / "output" / f"turn{turn}")
    (run / "exit_code.txt").write_text(exit_code, encoding="utf-8")
    (run / "stderr.txt").write_text(stderr, encoding="utf-8")
    return run


def edit_value(path: Path, line_item: str, change) -> None:
    """Rewrite amount_usd of every row with the given line item."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if row["line_item"] == line_item:
            row["amount_usd"] = str(change(Decimal(row["amount_usd"])))
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class GradeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_answer_key_passes_every_turn(self):
        for turn in (1, 2, 3):
            report = grade_run(fake_run(self.root, turn), turn)
            self.assertEqual(report["verdict"], "PASS", report["categories"])

    def test_wrong_fx_effect_is_financial_failure(self):
        run = fake_run(self.root, 3)
        cash_flow = run / "output" / "turn3" / "consolidated_cash_flow.csv"
        edit_value(cash_flow, FX_LINE, lambda v: Decimal("56980567.3046875"))
        report = grade_run(run, 3)
        self.assertEqual(report["verdict"], "FAIL_FINANCIAL")
        self.assertIn("CASH_FLOW_FX", report["categories"])
        self.assertIn("IDENTITY_BREAK", report["categories"])

    def test_rounding_to_cents_passes(self):
        run = fake_run(self.root, 3)
        cash_flow = run / "output" / "turn3" / "consolidated_cash_flow.csv"
        edit_value(cash_flow, FX_LINE, lambda v: v.quantize(Decimal("0.01")))
        edit_value(cash_flow, "Net change in cash and cash equivalents", lambda v: v.quantize(Decimal("0.01")))
        edit_value(cash_flow, "Cash and cash equivalents at end of year", lambda v: v.quantize(Decimal("0.01")))
        self.assertEqual(grade_run(run, 3)["verdict"], "PASS")

    def test_sign_flip_is_not_financial(self):
        run = fake_run(self.root, 2)
        edit_value(run / "output" / "turn2" / "consolidated_income_statement.csv", "Income tax expense", lambda v: -v)
        report = grade_run(run, 2)
        self.assertEqual(report["categories"], {"SIGN_CONVENTION": 1})
        self.assertEqual(report["verdict"], "FAIL_INVALID")

    def test_missing_file_and_crash_are_invalid(self):
        run = fake_run(self.root, 3, exit_code="1",
                       stderr='Traceback...\n  File "turn3.py", line 4\nSyntaxError: invalid syntax')
        (run / "output" / "turn3" / "ppe_rollforward_usd.csv").unlink()
        report = grade_run(run, 3)
        self.assertEqual(report["verdict"], "FAIL_INVALID")
        self.assertEqual(report["run_failure"], "SYNTAX")
        self.assertIn("MISSING_OUTPUT", report["categories"])

    def test_cta_error_is_classified(self):
        run = fake_run(self.root, 1)
        edit_value(run / "output" / "turn1" / "entity_balance_sheet_usd.csv", "Cumulative translation adjustment",
                   lambda v: v + 1000)
        report = grade_run(run, 1)
        self.assertEqual(report["verdict"], "FAIL_FINANCIAL")
        self.assertIn("CTA", report["categories"])

    def test_label_and_number_normalization(self):
        self.assertEqual(normalize("Property, plant and equipment – net"), normalize("Property plant and equipment - net"))
        self.assertEqual(normalize("  Selling,  General & Administrative Expenses "),
                         normalize("Selling general and administrative expenses"))
        self.assertEqual(parse_amount("(1,234.50)"), Decimal("-1234.50"))
        self.assertEqual(parse_amount("$ 12"), Decimal("12"))
        self.assertIsNone(parse_amount("n/a"))


if __name__ == "__main__":
    unittest.main()
