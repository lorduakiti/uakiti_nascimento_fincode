"""Tests for benchmark/reference_solver.py (run against the exported CSVs in data/)."""

import ast
import unittest
from decimal import Decimal
from pathlib import Path

from benchmark.reference_solver import DATA_DIR, MATERIAL_SHARE, MATERIAL_USD, solve

D = Decimal


def value(rows, **match):
    """amount_usd of the single row whose fields equal match."""
    hits = [r for r in rows if all(r[k] == v for k, v in match.items())]
    if len(hits) != 1:
        raise AssertionError(f"expected one row for {match}, found {len(hits)}")
    return hits[0]["amount_usd"]


class ReferenceSolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = solve(DATA_DIR)

    def test_every_internal_check_passes(self):
        self.assertTrue(self.r["checks"])
        self.assertEqual({c["status"] for c in self.r["checks"]}, {"PASS"})

    def test_entity_balance_sheets_balance(self):
        sheets = self.r["entity_balance_sheet_usd"]
        for entity, period in {(r["entity_id"], r["period_end"]) for r in sheets}:
            self.assertEqual(value(sheets, entity_id=entity, period_end=period, line_item="Total assets"),
                             value(sheets, entity_id=entity, period_end=period,
                                   line_item="Total liabilities and equity"), f"{entity} {period}")

    def test_cta_bridge_closes(self):
        for row in (r for r in self.r["proofs/cta_bridge"] if r["line_item"] == "Difference"):
            self.assertEqual(row["amount_usd"], D("0"), row["entity_id"])
        # UK01 by hand: -25m + 188m x 0.09 + 26.25m x 0.04 - 20m x (1.34 - 1.37) = -6.43m (debit CTA is negative)
        self.assertEqual(value(self.r["entity_balance_sheet_usd"], entity_id="UK01", period_end="2025-12-31",
                               line_item="Cumulative translation adjustment"), D("-6430000"))

    def test_fx_effect_formula(self):
        proof = self.r["proofs/fx_effect_on_cash"]
        total = D("0")
        for entity in {r["entity_id"] for r in proof}:
            analytic = value(proof, entity_id=entity, line_item="FX effect (analytical)")
            residual = value(proof, entity_id=entity,
                             line_item="FX effect (closing cash - opening cash - translated flows)")
            self.assertEqual(analytic, residual, entity)
            total += analytic
        cash_flow = self.r["consolidated_cash_flow"]
        fx = value(cash_flow, line_item="Effect of exchange rate changes on cash and cash equivalents")
        self.assertEqual(fx, total)
        self.assertEqual(fx, D("10775377.3046875"))

    def test_cash_flow_ties_to_balance_sheet(self):
        cf, bs = self.r["consolidated_cash_flow"], self.r["consolidated_balance_sheet"]
        beginning = value(cf, line_item="Cash and cash equivalents at beginning of year")
        change = value(cf, line_item="Net change in cash and cash equivalents")
        end = value(cf, line_item="Cash and cash equivalents at end of year")
        self.assertEqual(beginning + change, end)
        self.assertEqual(end, value(bs, period_end="2025-12-31", line_item="Cash and cash equivalents"))
        self.assertEqual(beginning, value(bs, period_end="2024-12-31", line_item="Cash and cash equivalents"))
        sections = sum((value(cf, line_item=name) for name in (
            "Net cash from operating activities", "Net cash used in investing activities",
            "Net cash from financing activities", "Effect of exchange rate changes on cash and cash equivalents")),
            D("0"))
        self.assertEqual(sections, change)

    def test_consolidated_figures(self):
        income = self.r["consolidated_income_statement"]
        self.assertEqual(value(income, line_item="Net income"), D("244822020"))
        self.assertEqual(value(income, line_item="Revenue"), D("2894144000"))
        equity = self.r["equity_rollforward"]
        self.assertEqual(value(equity, component="Total equity", line_item="Closing balance"),
                         value(self.r["consolidated_balance_sheet"], period_end="2025-12-31",
                               line_item="Total equity"))

    def test_ppe_rollforward_ties(self):
        ppe = self.r["ppe_rollforward_usd"]
        for entity in {r["entity_id"] for r in ppe}:
            for component in ("Gross cost", "Accumulated depreciation", "Net book value"):
                moves = sum((value(ppe, entity_id=entity, component=component, line_item=line) for line in (
                    "Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference")),
                    D("0"))
                self.assertEqual(moves, value(ppe, entity_id=entity, component=component,
                                              line_item="Closing balance"), f"{entity} {component}")

    def test_traps_are_material(self):
        traps = self.r["proofs/trap_diagnostics"]
        self.assertEqual(len(traps), 4)
        for trap in traps:
            self.assertGreater(abs(trap["difference_usd"]), MATERIAL_USD, trap["trap"])
            self.assertGreater(trap["difference_share_of_correct"], MATERIAL_SHARE, trap["trap"])
            self.assertEqual(trap["material"], "Y")

    def test_solver_reads_only_csv(self):
        source = Path(__file__).resolve().parents[1] / "reference_solver.py"
        imported = {alias.name for node in ast.walk(ast.parse(source.read_text(encoding="utf-8")))
                    if isinstance(node, (ast.Import, ast.ImportFrom))
                    for alias in node.names} | {node.module for node in ast.walk(ast.parse(
                        source.read_text(encoding="utf-8"))) if isinstance(node, ast.ImportFrom) and node.module}
        self.assertFalse({name for name in imported if "dataset" in name or "build_db" in name or name == "sqlite3"})


if __name__ == "__main__":
    unittest.main()
