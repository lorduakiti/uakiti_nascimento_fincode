"""Objective metrics of every model answer, for the qualitative overview in benchmark/README.md.

Usage (from the project root): py -3.15 scripts/analyze_model_answers.py . [out.csv]

One row per model folder and turn: grader verdict and categories, runner facts (exit code, duration,
stderr), outputs produced against the files the prompt asks for, the model's own checks.csv, the
coding requirements of the prompts checked on the syntax tree (classes, docstrings, main guard,
imports, to_markdown, global statements, hard-coded input values) and the size of the answer text.
Read-only: it never runs or edits a model script.
"""
import ast
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "benchmark" / "log" / "model_answers_metrics_2026-11-29.csv"
SCRIPTS = ROOT / "scripts"
ALLOWED = set(sys.stdlib_module_names) | {"pandas", "numpy"}
FILES = {1: {"entity_balance_sheet_usd", "entity_income_statement_usd", "checks"}}
FILES[2] = FILES[1] | {"eliminations", "consolidated_income_statement", "consolidated_balance_sheet", "equity_rollforward"}
FILES[3] = FILES[2] | {"consolidated_cash_flow", "ppe_rollforward_usd"}
CHECK_COLUMNS = ["check", "entity_id", "expected", "actual", "difference", "status"]
AMOUNT_COLUMNS = {"amount_lc", "usd_per_unit", "amount", "amount_usd"}
TRIVIAL = {0, 1, -1, 2, 3, 4, 5, 10, 100, 0.5}
ENTITY = re.compile(r"^(US01|UK01|DE01|FR01|BR01|JP01)$")
DATE = re.compile(r"^20\d\d-\d\d-\d\d$")


def data_values() -> set[float]:
    """Every amount and rate in the input CSVs: a code literal equal to one of them is a hard-code candidate."""
    values = set()
    for path in (ROOT / "data").glob("data_*.csv"):
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                for column in AMOUNT_COLUMNS & set(row):
                    if row[column]:
                        values.add(float(row[column]))
    return {v for v in values if v not in TRIVIAL}


def code_metrics(path: Path, inputs: set[float]) -> dict:
    """Coding-requirement facts read from the syntax tree of one script."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    lengths = [n.end_lineno - n.lineno + 1 for n in functions]
    imports = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imports |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    numbers = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
               and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)]
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    module_mutables = [n for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
                       and isinstance(n.value, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp))]
    guard = any(isinstance(n, ast.If) and "__name__" in ast.unparse(n.test) for n in tree.body)
    return {
        "code_lines": len(source.splitlines()),
        "functions": len(functions),
        "max_function_lines": max(lengths, default=0),
        "mean_function_lines": round(sum(lengths) / len(lengths), 1) if lengths else 0,
        "functions_without_docstring": sum(ast.get_docstring(n) is None for n in functions),
        "classes": sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree)),
        "main_guard": guard and any(n.name == "main" for n in functions),
        "global_statements": sum(isinstance(n, ast.Global) for n in ast.walk(tree)),
        "module_level_mutables": len(module_mutables),
        "imports_not_allowed": " ".join(sorted(imports - ALLOWED)),
        "imports_earlier_turn": " ".join(sorted(i for i in imports if re.fullmatch(r"turn\d", i))),
        "uses_to_markdown": any(isinstance(n, ast.Attribute) and n.attr == "to_markdown" for n in ast.walk(tree)),
        "hardcoded_input_values": " ".join(sorted({repr(v) for v in numbers if float(v) in inputs})),
        "entity_id_literals": len([s for s in strings if ENTITY.match(s)]),
        "date_literals": len([s for s in strings if DATE.match(s)]),
    }


def read_rows(path: Path) -> list[dict]:
    """Rows of a CSV, or [] when it is missing or unreadable."""
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    except (OSError, UnicodeDecodeError, csv.Error):
        return []


def run_metrics(model_dir: Path, turn: int) -> dict:
    """Runner, grader and output facts of one graded turn."""
    run = model_dir / "runs" / f"turn{turn}"
    grade = json.loads((run / "grade.json").read_text(encoding="utf-8"))
    info = json.loads((run / "run_info.json").read_text(encoding="utf-8"))
    out = run / "output" / f"turn{turn}"
    produced = {p.stem for p in out.glob("*.csv")}
    checks = read_rows(out / "checks.csv")
    stderr = (run / "stderr.txt").read_text(encoding="utf-8", errors="replace")
    cash = read_rows(out / "consolidated_cash_flow.csv")
    return {
        "verdict": grade["verdict"],
        "categories": " ".join(f"{k}:{v}" for k, v in sorted(grade["categories"].items())),
        "findings": sum(len(f["findings"]) for f in grade["files"]),
        "files_failed": " ".join(f["file"] for f in grade["files"] if f["status"] != "PASS"),
        "extra_rows": sum(f.get("extra_rows", 0) for f in grade["files"]),
        "identity_breaks": len(grade["identities"]),
        "exit_code": info["exit_code"],
        "duration_s": info["duration_seconds"],
        "inputs_modified": len(info["inputs_modified"]),
        "files_outside_output": len(info["files_outside_output"]),
        "stderr_lines": len(stderr.splitlines()),
        "stderr_warnings": len(re.findall(r"Warning", stderr)),
        "outputs_missing": " ".join(sorted(FILES[turn] - produced)),
        "outputs_extra": " ".join(sorted(produced - FILES[turn])),
        "checks_rows": len(checks),
        "checks_not_pass": sum(r.get("status", "").strip().upper() != "PASS" for r in checks),
        "checks_columns_ok": bool(checks) and list(checks[0]) == CHECK_COLUMNS,
        "cash_flow_lines": len(cash),
        "stdout_lines": len((run / "stdout.txt").read_text(encoding="utf-8", errors="replace").splitlines()),
    }


def text_metrics(model_dir: Path, turn: int) -> dict:
    """Size of the answer text of one turn: prose outside code blocks and number of code blocks."""
    path = model_dir / f"turn{turn}.md"
    if not path.exists():
        return {"answer_bytes": None, "answer_prose_words": None, "answer_code_blocks": None}
    text = path.read_text(encoding="utf-8", errors="replace")
    prose = re.sub(r"```.*?```", " ", text, flags=re.S)
    return {"answer_bytes": len(text.encode("utf-8")), "answer_prose_words": len(prose.split()),
            "answer_code_blocks": text.count("```") // 2}


def main() -> None:
    """Write one CSV row per graded model turn and print a short per-folder summary."""
    inputs = data_values()
    rows = []
    for meta_path in sorted(SCRIPTS.glob("*/meta.json")):
        model_dir = meta_path.parent
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        for turn in (1, 2, 3):
            if not (model_dir / "runs" / f"turn{turn}" / "grade.json").exists():
                continue
            rows.append({"folder": model_dir.name, "interface": meta["interface"], "turn": turn,
                         **run_metrics(model_dir, turn), **code_metrics(model_dir / f"turn{turn}.py", inputs),
                         **text_metrics(model_dir, turn),
                         "readme_by_agent": (model_dir / "README.md").exists()})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} graded turns from {len({r['folder'] for r in rows})} folders -> {OUT}")


if __name__ == "__main__":
    main()
