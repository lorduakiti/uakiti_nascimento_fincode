# Turn 1 — Entity Translation

Completed [`turn1.py`](turn1.py), the standalone FY2025 ASC 830 entity-translation program.

Run it from the project root with:

```powershell
python turn1.py
```

It reads only the original `data/` CSV files, prints the entity balance sheets, entity income statements, and validation checks, and writes:

- `output/turn1/entity_balance_sheet_usd.csv`
- `output/turn1/entity_income_statement_usd.csv`
- `output/turn1/checks.csv`

The completed run passed all 30 validation checks.
