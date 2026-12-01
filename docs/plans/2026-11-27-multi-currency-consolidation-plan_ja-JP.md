# 多通貨連結ベンチマーク（v1）：実装計画書

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Meridian Table Foods グループのデータベース（SQLite → CSV）、独立した解答キー、採点ツール、隔離されたランナー、v1 プロンプト、および9モデル分の `meta.json` ファイルを生成する。

**Architecture:**
- ツール群は Python 3.15.0 で動作し、標準ライブラリのみを使う：`sqlite3`、`decimal`、`csv`、`subprocess`、`unittest`。
- データベースは `data/multinational_balance.sql` のマイグレーションから作られ、`Decimal` の経済ドライバーからデータが投入される。ビルドは完了前に不変条件を検証する。
- 解答キーはエクスポートされた CSV のみを読み、ドライバーは決して読まない。これはジェネレーターの独立した証明である。
- LLM のスクリプトは Python 3.13.15 で、`data/*.csv` のみを含む一時フォルダ内で実行する。

**Tech Stack:**
- ツール群：Python 3.15.0、SQLite 3.53（STRICT テーブル）、unittest。
- LLM のスクリプト：pandas と numpy を含む Python 3.13.15。Dropbox 外の venv で実行する。

**Spec:** `docs/specs/2026-11-27-multi-currency-consolidation-design_ja-JP.md`

## Global Constraints

- SQLite の数値列はすべて `REAL` であり、`INTEGER` 列は存在しない。識別子、日付、通貨、フラグは `TEXT` である。
- CSV：BOM なしの UTF-8、区切り文字 `,`、小数点 `.`、桁区切りなし、LF。浮動小数点数は `format(Decimal(repr(x)), "f")` で書き出す。
- `data_trial_balances`、`data_opening_translated_equity`、`data_ppe_rollforward_lc` では、借方 +、貸方 − の符号規約とする。
- ツール群は Python 3.15.0。LLM のスクリプトは Python 3.13.15 でテストする。`meta.json` には `harness_python_version` を記録する：GPT-5 = 3.13.5、Claude = 3.13.18、Gemini = null。
- ツール群のコードは、LLM に求めるのと同じスタイルに従う：短い docstring 付きの関数、クラスなし。
- 勘定名と表示科目名にはカンマを含めない。CSV のクォート処理の問題を避けるためである。
- 解答キー（`benchmark/answer_key/`）は、`data/` にも ZIP にも決して入れない。

## Review Focus

1. **LLM のスクリプトが Windows のパイプに unicode（✓、→）を出力する。** 期待：ランナーが誤ったクラッシュを起こさないこと。そのために `PYTHONIOENCODING=utf-8` を使う。テスト：`test_run_model.test_unicode_output_does_not_crash`。
2. **LLM の出力に日付 `2025-12-31 00:00:00`、大文字小文字やスペースの異なる名前、または省略されたゼロの行が含まれる。** 期待：採点ツールがそれらを正規化し、誤ったエラーを報告しないこと。テスト：`test_grade.test_normalizes_keys_and_zero_rows`。
3. **適用済みのマイグレーションが後から編集される。** 期待：`migrate.py` が黙って再適用せず、拒否して警告すること。テスト：`test_migrate.test_edited_applied_migration_is_rejected`。
4. **float → CSV → float の往復変換で値が保たれない入力値、または小数点以下が2桁を超える入力値。** 期待：ビルドが失敗すること。テスト：`test_build_db.test_rejects_non_cent_amount`。
5. **LLM のスクリプトが、解答キーや SQLite データベースなど `data/` 外のファイルを読もうとする。** 期待：それらのファイルがサンドボックス内に存在しないこと。テスト：`test_run_model.test_sandbox_contains_only_csv_inputs`。

---

### Task 1: マイグレーションとマイグレーション・ランナー

**Files:** Create `data/multinational_balance.sql`, `benchmark/migrate.py`, `benchmark/tests/test_migrate.py`

**Interfaces:**
- Produces:
  - `parse_migrations(sql_text: str) -> list[dict]`。キーは `version`、`name`、`up`、`down`、`checksum`；
  - `apply_migrations(db_path: Path, sql_path: Path) -> list[str]`（適用したバージョン）；
  - `rollback_last(db_path, sql_path) -> str | None`；
  - `migration_status(db_path, sql_path) -> list[dict]`。
- マイグレーションの形式：
  - ヘッダー `-- migrate:up <version> <name>` と `-- migrate:down <version> <name>`；
  - バージョン `0001`…`0004`：参照テーブル、総勘定元帳、補助元帳、管理用ビュー `v_trial_balance_totals`。
- バージョン管理は、テーブル `schema_migrations(version TEXT PK, name TEXT, checksum TEXT, applied_at TEXT) STRICT` に保存する。

- [x] テスト：
  - `test_apply_creates_all_tables`（9テーブル + ビュー + `schema_migrations`）；
  - `test_apply_is_idempotent`（二回目の実行は `[]` を返す）；
  - `test_rollback_drops_last_migration`；
  - `test_edited_applied_migration_is_rejected`（チェックサムが異なると `ValueError` を送出する）。
- [x] 実装して実行する：`py -3.15 -m unittest benchmark.tests.test_migrate -v` が PASS すること。

### Task 2: データセット v1 とデータベースのビルド

**Files:** Create `benchmark/dataset_v1.py`, `benchmark/build_db.py`, `benchmark/tests/test_build_db.py`

**Interfaces:**
- Consumes: `apply_migrations`（Task 1）。
- Produces:
  - `build_database(db_path: Path, sql_path: Path) -> dict`（テーブルごとの行数）；
  - `derive_rows() -> dict[str, list[tuple]]`；
  - `check_invariants(rows) -> list[str]`（違反の一覧。問題なければ空）。
- 値は `dataset_v1.py` に固定する。レートは `usd_per_unit`：

  | 通貨 | C₀ | 期中平均 | C₁ | 直物 |
  |---|---|---|---|---|
  | GBP | 1.25 | 1.30 | 1.34 | 1.37（2025-06-30） |
  | EUR | 1.04 | 1.10 | 1.16 | — |
  | BRL | 0.16 | 0.16384 | 0.15625 | 0.17（2025-06-30） |
  | JPY | 0.0064 | 0.0067 | 0.0065 | 0.0068（2025-09-30） |
  | USD | 1.0 | 1.0 | 1.0 | — |

- イベント：
  - UK01 による GBP 20百万の配当；
  - BR01 への BRL 60百万の資本拠出；
  - JP01 による JPY 1,6十億の配当；
  - US01 による外部株主への USD 80百万の配当。
- グループ内取引：
  - USD 50百万の貸付金（満期 2028-12-31）；
  - EUR 60百万（DE01）と EUR 40百万（FR01）の売上；
  - USD 4百万の利息。

- [x] テスト：
  - `test_build_passes_invariants`；
  - `test_all_numeric_columns_are_real`（すべての数値列で `typeof` = `real`）；
  - `test_trial_balances_sum_to_zero`；
  - `test_rejects_non_cent_amount`。
- [x] 実装して実行する：`py -3.15 -m unittest benchmark.tests.test_build_db -v` が PASS すること。

### Task 3: CSV エクスポートとデータ辞書

**Files:** Create `benchmark/export_csv.py`, `benchmark/build_data_dictionary.py`, `benchmark/tests/test_export.py`；`data/*.csv` と `data/multinational_balance.md` を生成する

**Interfaces:**
- Produces:
  - `format_float(x: float) -> str`；
  - `export_tables(db_path, out_dir) -> list[Path]`；
  - `build_dictionary(db_path) -> str`（markdown）。説明のない列が一つでもあれば失敗する。

- [x] テスト：
  - `test_format_float_plain_notation`：`0.0064` → `"0.0064"`、`1e-07` → `"0.0000001"`、`12500000000.0` → `"12500000000.0"`；
  - `test_export_roundtrip_exact`；
  - `test_export_no_bom_lf`；
  - `test_dictionary_documents_every_column`。
- [x] パイプラインを実装して実行する：`py -3.15 benchmark/build_db.py --rebuild` に続けて `py -3.15 benchmark/export_csv.py` と `py -3.15 benchmark/build_data_dictionary.py`。

### Task 4: 独立した解答キー

**Files:** Create `benchmark/reference_solver.py`, `benchmark/tests/test_reference_solver.py`；`benchmark/answer_key/turn1..3/*.csv` と `benchmark/answer_key/proofs/*.csv` を生成する

**Interfaces:**
- Produces:
  - `solve(data_dir: Path) -> dict[str, list[dict]]`。取り決めにある出力ファイルごとに一つのキーを持つ；
  - `write_answer_key(results, out_dir)`。
- 出力の取り決め（ファイル、列、表示科目名、符号）は、仕様書の第8節およびプロンプトと同じである。

- [x] テスト：
  - `test_entity_balance_sheets_balance`；
  - `test_cta_bridge_matches_balancing_cta`；
  - `test_fx_effect_matches_analytic_formula`；
  - `test_cash_flow_ties_to_balance_sheet`；
  - `test_traps_are_material`（差額が USD 1百万超かつ表示科目の5%超）。

### Task 5: 採点ツール

**Files:** Create `benchmark/grade.py`, `benchmark/tests/test_grade.py`

**Interfaces:**
- Produces:
  - `grade_output(output_dir: Path, answer_dir: Path, turn: int) -> list[dict]`。チェックごとに一行：`file, key, expected, actual, difference, status, category`；
  - `summarize(rows) -> dict`。
- 許容誤差は USD 0.01。期待値が 0 の表示科目が欠けている場合は PASS とみなす。カテゴリーは仕様書の第9節による。

- [x] テスト：
  - `test_answer_key_grades_clean`；
  - `test_detects_fx_effect_error`；
  - `test_missing_file_is_flagged`；
  - `test_normalizes_keys_and_zero_rows`。

### Task 6: 隔離されたランナーと 3.13.15 環境

**Files:** Create `benchmark/run_model.py`, `benchmark/environments.json`, `benchmark/tests/test_run_model.py`

**Interfaces:**
- Consumes: `grade_output`（Task 5）。
- Produces: `run_turn(model_dir: Path, turn: int, data_dir: Path, envs: dict) -> dict`。`runs/turnN/{stdout.txt, stderr.txt, exit_code.txt, run_info.json, output/}` を書き出す。
- テスト環境は venv `%USERPROFILE%\.venvs\fincode-py3.13.15`（Dropbox 外）であり、uv で作成し、pandas と numpy を含む。

- [x] テスト：
  - `test_sandbox_contains_only_csv_inputs`；
  - `test_unicode_output_does_not_crash`；
  - `test_outputs_are_collected`。

### Task 7: v1 プロンプトと meta.json

**Files:** Create `benchmark/prompts/turn1.md`, `turn2.md`, `turn3.md`, および `scripts/<modelo>/meta.json`（9ファイル）

- [x] プロンプトは、解答キーが書き出すもの（Task 4）と完全に同じファイル名、列、表示科目、符号を使う。各プロンプトは、`turnN.py` という名前を指定したコーディング要件ブロック（仕様書、第8.1節）で終わる。
- [x] `meta.json` ファイルは `test_python_version` = `"3.13.15"` を持ち、`harness_python_version` は Global Constraints に従う。

### Task 8: 仕上げ

- [x] Python のバージョン変更、`.md`/`.sql` ファイル、最終的な出力の取り決めを仕様書に反映する。
- [x] 全スイートを実行する：`py -3.15 -m unittest discover -s benchmark/tests -t . -v` が PASS すること。
- [x] 実行チェックリストとフォルダ階層を納品する。
