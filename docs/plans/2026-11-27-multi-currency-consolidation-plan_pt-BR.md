# Benchmark de consolidação multimoeda (v1): plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Gerar a base de dados do grupo Meridian Table Foods (SQLite → CSV), o gabarito independente, o corretor, o runner isolado, os prompts v1 e os `meta.json` dos 9 modelos.

**Architecture:**
- O ferramental roda em Python 3.15.0 e usa só a biblioteca padrão: `sqlite3`, `decimal`, `csv`, `subprocess`, `unittest`.
- O banco nasce das migrations em `data/multinational_balance.sql` e é populado a partir de drivers econômicos em `Decimal`. O build verifica os invariantes antes de concluir.
- O gabarito lê apenas os CSVs exportados, nunca os drivers. É uma prova independente do gerador.
- Os scripts das LLMs rodam em Python 3.13.15, numa pasta temporária que só contém `data/*.csv`.

**Tech Stack:**
- Ferramental: Python 3.15.0, SQLite 3.53 (tabelas STRICT), unittest.
- Scripts das LLMs: Python 3.13.15 com pandas e numpy, num venv fora do Dropbox.

**Spec:** `docs/specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`

## Global Constraints

- Toda coluna numérica do SQLite é `REAL`; não existem colunas `INTEGER`. Identificadores, datas, moedas e flags são `TEXT`.
- CSV: UTF-8 sem BOM, delimitador `,`, decimal `.`, sem separador de milhar, LF. Floats escritos com `format(Decimal(repr(x)), "f")`.
- Sinal débito +, crédito − em `data_trial_balances`, `data_opening_translated_equity` e `data_ppe_rollforward_lc`.
- Ferramental em Python 3.15.0. Scripts das LLMs testados em Python 3.13.15. O `meta.json` registra `harness_python_version`: GPT-5 = 3.13.5, Claude = 3.13.18, Gemini = null.
- O código das ferramentas segue o mesmo estilo exigido das LLMs: funções com docstring curta, sem classes.
- Nomes de conta e de linha não têm vírgula, para evitar problemas de quoting no CSV.
- O gabarito (`benchmark/answer_key/`) nunca vai para `data/` nem para o ZIP.

## Review Focus

1. **Script de LLM que imprime unicode (✓, →) num pipe do Windows.** Esperado: o runner não deve gerar crash falso. Por isso usa `PYTHONIOENCODING=utf-8`. Teste: `test_run_model.test_unicode_output_does_not_crash`.
2. **Saída da LLM com datas `2025-12-31 00:00:00`, nomes com caixa ou espaços diferentes, ou linhas zeradas omitidas.** Esperado: o corretor normaliza e não acusa erro falso. Teste: `test_grade.test_normalizes_keys_and_zero_rows`.
3. **Migration já aplicada e depois editada.** Esperado: `migrate.py` recusa e avisa, sem reaplicar em silêncio. Teste: `test_migrate.test_edited_applied_migration_is_rejected`.
4. **Valor de entrada que não sobrevive ao ciclo float → CSV → float, ou com mais de 2 casas.** Esperado: o build falha. Teste: `test_build_db.test_rejects_non_cent_amount`.
5. **Script de LLM que tenta ler arquivos fora de `data/`, como o gabarito ou o SQLite.** Esperado: os arquivos não existem no sandbox. Teste: `test_run_model.test_sandbox_contains_only_csv_inputs`.

---

### Task 1: Migrations e runner de migrations

**Files:** Create `data/multinational_balance.sql`, `benchmark/migrate.py`, `benchmark/tests/test_migrate.py`

**Interfaces:**
- Produces:
  - `parse_migrations(sql_text: str) -> list[dict]`, com chaves `version`, `name`, `up`, `down`, `checksum`;
  - `apply_migrations(db_path: Path, sql_path: Path) -> list[str]` (versões aplicadas);
  - `rollback_last(db_path, sql_path) -> str | None`;
  - `migration_status(db_path, sql_path) -> list[dict]`.
- Formato das migrations:
  - cabeçalho `-- migrate:up <version> <name>` e `-- migrate:down <version> <name>`;
  - versões `0001`…`0004`: tabelas de referência, razão, subledgers, view de controle `v_trial_balance_totals`.
- O controle de versão fica na tabela `schema_migrations(version TEXT PK, name TEXT, checksum TEXT, applied_at TEXT) STRICT`.

- [x] Testes:
  - `test_apply_creates_all_tables` (9 tabelas + view + `schema_migrations`);
  - `test_apply_is_idempotent` (segunda execução retorna `[]`);
  - `test_rollback_drops_last_migration`;
  - `test_edited_applied_migration_is_rejected` (checksum diferente gera `ValueError`).
- [x] Implementar e rodar: `py -3.15 -m unittest benchmark.tests.test_migrate -v` deve dar PASS.

### Task 2: Dataset v1 e build do banco

**Files:** Create `benchmark/dataset_v1.py`, `benchmark/build_db.py`, `benchmark/tests/test_build_db.py`

**Interfaces:**
- Consumes: `apply_migrations` (Task 1).
- Produces:
  - `build_database(db_path: Path, sql_path: Path) -> dict` (contagem de linhas por tabela);
  - `derive_rows() -> dict[str, list[tuple]]`;
  - `check_invariants(rows) -> list[str]` (lista de violações, vazia se ok).
- Valores fixados no `dataset_v1.py`. Taxas em `usd_per_unit`:

  | Moeda | C₀ | Média | C₁ | Spot |
  |---|---|---|---|---|
  | GBP | 1.25 | 1.30 | 1.34 | 1.37 em 2025-06-30 |
  | EUR | 1.04 | 1.10 | 1.16 | — |
  | BRL | 0.16 | 0.16384 | 0.15625 | 0.17 em 2025-06-30 |
  | JPY | 0.0064 | 0.0067 | 0.0065 | 0.0068 em 2025-09-30 |
  | USD | 1.0 | 1.0 | 1.0 | — |

- Eventos:
  - dividendo UK01 de GBP 20 mi;
  - aporte de BRL 60 mi no BR01;
  - dividendo JP01 de JPY 1,6 bi;
  - dividendo US01 de USD 80 mi a acionistas externos.
- Intercompany:
  - empréstimo de USD 50 mi (vencimento 2028-12-31);
  - vendas de EUR 60 mi (DE01) e EUR 40 mi (FR01);
  - juros de USD 4 mi.

- [x] Testes:
  - `test_build_passes_invariants`;
  - `test_all_numeric_columns_are_real` (`typeof` = `real` em toda coluna numérica);
  - `test_trial_balances_sum_to_zero`;
  - `test_rejects_non_cent_amount`.
- [x] Implementar e rodar: `py -3.15 -m unittest benchmark.tests.test_build_db -v` deve dar PASS.

### Task 3: Exportação CSV e dicionário de dados

**Files:** Create `benchmark/export_csv.py`, `benchmark/build_data_dictionary.py`, `benchmark/tests/test_export.py`; gera `data/*.csv` e `data/multinational_balance.md`

**Interfaces:**
- Produces:
  - `format_float(x: float) -> str`;
  - `export_tables(db_path, out_dir) -> list[Path]`;
  - `build_dictionary(db_path) -> str` (markdown); falha se alguma coluna não tiver descrição.

- [x] Testes:
  - `test_format_float_plain_notation`: `0.0064` → `"0.0064"`, `1e-07` → `"0.0000001"`, `12500000000.0` → `"12500000000.0"`;
  - `test_export_roundtrip_exact`;
  - `test_export_no_bom_lf`;
  - `test_dictionary_documents_every_column`.
- [x] Implementar e rodar o pipeline: `py -3.15 benchmark/build_db.py --rebuild` seguido de `py -3.15 benchmark/export_csv.py` e de `py -3.15 benchmark/build_data_dictionary.py`.

### Task 4: Gabarito independente

**Files:** Create `benchmark/reference_solver.py`, `benchmark/tests/test_reference_solver.py`; gera `benchmark/answer_key/turn1..3/*.csv` e `benchmark/answer_key/proofs/*.csv`

**Interfaces:**
- Produces:
  - `solve(data_dir: Path) -> dict[str, list[dict]]`, com uma chave por arquivo de saída do contrato;
  - `write_answer_key(results, out_dir)`.
- O contrato de saída (arquivos, colunas, nomes de linha, sinais) é o mesmo da seção 8 da spec e dos prompts.

- [x] Testes:
  - `test_entity_balance_sheets_balance`;
  - `test_cta_bridge_matches_balancing_cta`;
  - `test_fx_effect_matches_analytic_formula`;
  - `test_cash_flow_ties_to_balance_sheet`;
  - `test_traps_are_material` (diferença maior que USD 1 mi e maior que 5% da linha).

### Task 5: Corretor

**Files:** Create `benchmark/grade.py`, `benchmark/tests/test_grade.py`

**Interfaces:**
- Produces:
  - `grade_output(output_dir: Path, answer_dir: Path, turn: int) -> list[dict]`, com uma linha por verificação: `file, key, expected, actual, difference, status, category`;
  - `summarize(rows) -> dict`.
- Tolerância de USD 0.01. Linha ausente com valor esperado 0 conta como PASS. Categorias da spec, seção 9.

- [x] Testes:
  - `test_answer_key_grades_clean`;
  - `test_detects_fx_effect_error`;
  - `test_missing_file_is_flagged`;
  - `test_normalizes_keys_and_zero_rows`.

### Task 6: Runner isolado e ambiente 3.13.15

**Files:** Create `benchmark/run_model.py`, `benchmark/environments.json`, `benchmark/tests/test_run_model.py`

**Interfaces:**
- Consumes: `grade_output` (Task 5).
- Produces: `run_turn(model_dir: Path, turn: int, data_dir: Path, envs: dict) -> dict`, que grava `runs/turnN/{stdout.txt, stderr.txt, exit_code.txt, run_info.json, output/}`.
- O ambiente de teste é o venv `%USERPROFILE%\.venvs\fincode-py3.13.15` (fora do Dropbox), criado com uv e com pandas e numpy.

- [x] Testes:
  - `test_sandbox_contains_only_csv_inputs`;
  - `test_unicode_output_does_not_crash`;
  - `test_outputs_are_collected`.

### Task 7: Prompts v1 e meta.json

**Files:** Create `benchmark/prompts/turn1.md`, `turn2.md`, `turn3.md`, e `scripts/<modelo>/meta.json` (9 arquivos)

- [x] Os prompts usam exatamente os nomes de arquivo, colunas, linhas e sinais que o gabarito grava (Task 4). Cada um termina com o bloco de requisitos de código (spec, seção 8.1) com o nome `turnN.py`.
- [x] Os `meta.json` têm `test_python_version` = `"3.13.15"` e `harness_python_version` conforme as Global Constraints.

### Task 8: Fechamento

- [x] Atualizar a spec com as mudanças de versão do Python, os arquivos `.md`/`.sql` e o contrato final de saídas.
- [x] Rodar a suíte completa: `py -3.15 -m unittest discover -s benchmark/tests -t . -v` deve dar PASS.
- [x] Entregar o checklist de execução e a hierarquia de pastas.
