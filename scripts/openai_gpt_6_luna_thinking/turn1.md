Download turn1.py

The program implements:

- ASC 830-30 current-rate translation.
- Closing rates for assets and liabilities.
- Average rates for income-statement accounts.
- Historical share capital and spot-rate contributions.
- Spot-rate dividends.
- Retained earnings closing and CTA calculation.
- 2024 and 2025 translated balance sheets.
- 2025 translated income statements.
- Trial balance, balance sheet and opening CTA validation checks.

**Output directory:** `output/turn1/`

The script was syntax-checked and exercised using a temporary test fixture.

**Execution limitation:** Three required source files were not included in the uploads:

1. `data/data_entities.csv`
2. `data/data_fx_rates.csv`
3. `data/data_equity_events.csv`

Place these files alongside the other CSVs in your project's `data/` folder before executing:

```
python turn1.py
```

The program will then generate the three requested CSV outputs using the actual source data.