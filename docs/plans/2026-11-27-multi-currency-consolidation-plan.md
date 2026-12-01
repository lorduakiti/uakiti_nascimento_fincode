# Multi-Currency Consolidation Benchmark (v1): Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Generate the Meridian Table Foods group database (SQLite → CSV), the independent answer key, the grader, the isolated runner, the v1 prompts, and the `meta.json` files for the 9 models.

**Architecture:**
- The tooling runs on Python 3.15.0 and uses only the standard library: `sqlite3`, `decimal`, `csv`, `subprocess`, `unittest`.
- The database originates from the migrations in `data/multinational_balance.sql` and is populated from economic drivers in `Decimal`. The build verifies invariants before completing.
- The answer key reads only the exported CSVs, never the drivers. It is an independent proof of the generator.
- The LLM scripts run on Python 3.13.15, in a temporary folder that contains only `data/*.csv`.

**Tech Stack:**
- Tooling: Python 3.15.0, SQLite 3.53 (STRICT tables), unittest.
- LLM scripts: Python 3.13.15 with pandas and numpy, in a venv outside Dropbox.

**Spec:** `docs/specs/2026-11-27-multi-currency-consolidation-design.md`

## Global Constraints

- Every numeric SQLite column is `REAL`; there are no `INTEGER` columns. Identifiers, dates, currencies, and flags are `TEXT`.
- CSV: UTF-8 without BOM, delimiter `,`, decimal `.`, no thousands separator, LF. Floats written with `format(Decimal(repr(x)), "f")`.
- Debit +, credit − sign convention in `data_trial_balances`, `data_opening_translated_equity`, and `data_ppe_rollforward_lc`.
- Tooling in Python 3.15.0. LLM scripts tested in Python 3.13.15. `meta.json` records `harness_python_version`: GPT-5 = 3.13.5, Claude = 3.13.18, Gemini = null.
- Tooling code follows the same style required of the LLMs: functions with a short docstring, no classes.
- Account and line-item names have no commas, to avoid CSV quoting issues.
- The answer key (`benchmark/answer_key/`) never goes into `data/` or into the ZIP.

## Review Focus

1. **LLM script printing unicode (✓, →) into a Windows pipe.** Expected: the runner must not suffer a false crash. For that reason it uses `PYTHONIOENCODING=utf-8`. Test: `test_run_model.test_unicode_output_does_not_crash`.
2. **LLM output with dates `2025-12-31 00:00:00`, names with different casing or spacing, or omitted zero rows.** Expected: the grader normalizes them and does not report a false error. Test: `test_grade.test_normalizes_keys_and_zero_rows`.
3. **Migration already applied and later edited.** Expected: `migrate.py` refuses and warns, without silently reapplying. Test: `test_migrate.test_edited_applied_migration_is_rejected`.
4. **Input value that does not survive the float → CSV → float round-trip, or has more than 2 decimal places.** Expected: the build fails. Test: `test_build_db.test_rejects_non_cent_amount`.
5. **LLM script attempting to read files outside `data/`, such as the answer key or the SQLite database.** Expected: the files do not exist in the sandbox. Test: `test_run_model.test_sandbox_contains_only_csv_inputs`.

---

### Task 1: Migrations and Migration Runner

**Files:** Create `data/multinational_balance.sql`, `benchmark/migrate.py`, `benchmark/tests/test_migrate.py`

**Interfaces:**
- Produces:
  - `parse_migrations(sql_text: str) -> list[dict]`, with keys `version`, `name`, `up`, `down`, `checksum`;
  - `apply_migrations(db_path: Path, sql_path: Path) -> list[str]` (applied versions);
  - `rollback_last(db_path, sql_path) -> str | None`;
  - `migration_status(db_path, sql_path) -> list[dict]`.
- Migration format:
  - header `-- migrate:up <version> <name>` and `-- migrate:down <version> <name>`;
  - versions `0001`…`0004`: reference tables, general ledger, subledgers, control view `v_trial_balance_totals`.
- Version tracking is stored in the table `schema_migrations(version TEXT PK, name TEXT, checksum TEXT, applied_at TEXT) STRICT`.

- [x] Tests:
  - `test_apply_creates_all_tables` (9 tables + view + `schema_migrations`);
  - `test_apply_is_idempotent` (second run returns `[]`);
  - `test_rollback_drops_last_migration`;
  - `test_edited_applied_migration_is_rejected` (different checksum raises `ValueError`).
- [x] Implement and run: `py -3.15 -m unittest benchmark.tests.test_migrate -v` must PASS.

### Task 2: Dataset v1 and Database Build

**Files:** Create `benchmark/dataset_v1.py`, `benchmark/build_db.py`, `benchmark/tests/test_build_db.py`

**Interfaces:**
- Consumes: `apply_migrations` (Task 1).
- Produces:
  - `build_database(db_path: Path, sql_path: Path) -> dict` (row count per table);
  - `derive_rows() -> dict[str, list[tuple]]`;
  - `check_invariants(rows) -> list[str]` (list of violations, empty if ok).
- Values fixed in `dataset_v1.py`. Rates in `usd_per_unit`:

  | Currency | C₀ | Average | C₁ | Spot |
  |---|---|---|---|---|
  | GBP | 1.25 | 1.30 | 1.34 | 1.37 on 2025-06-30 |
  | EUR | 1.04 | 1.10 | 1.16 | — |
  | BRL | 0.16 | 0.16384 | 0.15625 | 0.17 on 2025-06-30 |
  | JPY | 0.0064 | 0.0067 | 0.0065 | 0.0068 on 2025-09-30 |
  | USD | 1.0 | 1.0 | 1.0 | — |

- Events:
  - UK01 dividend of GBP 20 million;
  - capital contribution of BRL 60 million into BR01;
  - JP01 dividend of JPY 1,6 billion;
  - US01 dividend of USD 80 million to external shareholders.
- Intercompany:
  - loan of USD 50 million (maturity 2028-12-31);
  - sales of EUR 60 million (DE01) and EUR 40 million (FR01);
  - interest of USD 4 million.

- [x] Tests:
  - `test_build_passes_invariants`;
  - `test_all_numeric_columns_are_real` (`typeof` = `real` on every numeric column);
  - `test_trial_balances_sum_to_zero`;
  - `test_rejects_non_cent_amount`.
- [x] Implement and run: `py -3.15 -m unittest benchmark.tests.test_build_db -v` must PASS.

### Task 3: CSV Export and Data Dictionary

**Files:** Create `benchmark/export_csv.py`, `benchmark/build_data_dictionary.py`, `benchmark/tests/test_export.py`; generates `data/*.csv` and `data/multinational_balance.md`

**Interfaces:**
- Produces:
  - `format_float(x: float) -> str`;
  - `export_tables(db_path, out_dir) -> list[Path]`;
  - `build_dictionary(db_path) -> str` (markdown); fails if any column has no description.

- [x] Tests:
  - `test_format_float_plain_notation`: `0.0064` → `"0.0064"`, `1e-07` → `"0.0000001"`, `12500000000.0` → `"12500000000.0"`;
  - `test_export_roundtrip_exact`;
  - `test_export_no_bom_lf`;
  - `test_dictionary_documents_every_column`.
- [x] Implement and run the pipeline: `py -3.15 benchmark/build_db.py --rebuild` followed by `py -3.15 benchmark/export_csv.py` and `py -3.15 benchmark/build_data_dictionary.py`.

### Task 4: Independent Answer Key

**Files:** Create `benchmark/reference_solver.py`, `benchmark/tests/test_reference_solver.py`; generates `benchmark/answer_key/turn1..3/*.csv` and `benchmark/answer_key/proofs/*.csv`

**Interfaces:**
- Produces:
  - `solve(data_dir: Path) -> dict[str, list[dict]]`, with one key per output file in the contract;
  - `write_answer_key(results, out_dir)`.
- The output contract (files, columns, line-item names, signs) is the same as section 8 of the spec and the prompts.

- [x] Tests:
  - `test_entity_balance_sheets_balance`;
  - `test_cta_bridge_matches_balancing_cta`;
  - `test_fx_effect_matches_analytic_formula`;
  - `test_cash_flow_ties_to_balance_sheet`;
  - `test_traps_are_material` (difference greater than USD 1 million and greater than 5% of the line item).

### Task 5: Grader

**Files:** Create `benchmark/grade.py`, `benchmark/tests/test_grade.py`

**Interfaces:**
- Produces:
  - `grade_output(output_dir: Path, answer_dir: Path, turn: int) -> list[dict]`, with one row per check: `file, key, expected, actual, difference, status, category`;
  - `summarize(rows) -> dict`.
- Tolerance of USD 0.01. Missing line item with expected value 0 counts as PASS. Categories from the spec, section 9.

- [x] Tests:
  - `test_answer_key_grades_clean`;
  - `test_detects_fx_effect_error`;
  - `test_missing_file_is_flagged`;
  - `test_normalizes_keys_and_zero_rows`.

### Task 6: Isolated Runner and 3.13.15 Environment

**Files:** Create `benchmark/run_model.py`, `benchmark/environments.json`, `benchmark/tests/test_run_model.py`

**Interfaces:**
- Consumes: `grade_output` (Task 5).
- Produces: `run_turn(model_dir: Path, turn: int, data_dir: Path, envs: dict) -> dict`, which writes `runs/turnN/{stdout.txt, stderr.txt, exit_code.txt, run_info.json, output/}`.
- The test environment is the venv `%USERPROFILE%\.venvs\fincode-py3.13.15` (outside Dropbox), created with uv and containing pandas and numpy.

- [x] Tests:
  - `test_sandbox_contains_only_csv_inputs`;
  - `test_unicode_output_does_not_crash`;
  - `test_outputs_are_collected`.

### Task 7: v1 Prompts and meta.json

**Files:** Create `benchmark/prompts/turn1.md`, `turn2.md`, `turn3.md`, and `scripts/<modelo>/meta.json` (9 files)

- [x] The prompts use the exact file names, columns, line items, and signs that the answer key writes (Task 4). Each ends with the coding requirements block (spec, section 8.1) named `turnN.py`.
- [x] The `meta.json` files have `test_python_version` = `"3.13.15"` and `harness_python_version` per the Global Constraints.

### Task 8: Wrap-up

- [x] Update the spec with the Python version changes, the `.md`/`.sql` files, and the final output contract.
- [x] Run the full suite: `py -3.15 -m unittest discover -s benchmark/tests -t . -v` must PASS.
- [x] Deliver the execution checklist and the folder hierarchy.
