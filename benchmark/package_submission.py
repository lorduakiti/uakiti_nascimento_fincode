"""Build uakiti_nascimento_fincode.zip, the final LILT submission, with only the requested files.

ZIP layout required by the assessment ("Submission Structure"):

    uakiti_nascimento_fincode.zip
    └── uakiti_nascimento_fincode/
        ├── conversation.json   LibreChat JSON export, copied byte for byte
        ├── explanation.pdf     the human-written explanation
        └── data/               the input files the program reads (CSV, XLSX or JSON), plus
                                calculation_breakdown.xlsx, the workbook that recomputes the
                                expected figures independently of the model's code

Nothing else goes in: no .sqlite3, .md, .sql, scripts, answer key or benchmark files. Before
writing, the script refuses empty or invalid files, a conversation that does not hold exactly 3
user messages and 3 model responses from openai/gpt-5, data files without the data_ prefix
(calculation_breakdown.xlsx is the one exception), a missing or invalid calculation_breakdown.xlsx,
CSVs that differ from a fresh export of the SQLite database, and input files that the official
turn3.py expects but that are missing. After writing, it reopens the ZIP and compares every
member with its source.

Usage (Python 3.15):
    py -3.15 benchmark/package_submission.py            # validate and build the ZIP
    py -3.15 benchmark/package_submission.py --check    # validate only
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import zipfile
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchmark.export_csv import export_tables

ROOT = Path(__file__).resolve().parent.parent
SUBMISSION_ID = "uakiti_nascimento_fincode"
MODEL_ID = "openai/gpt-5"
TURNS = 3
DATA_FORMATS = (".csv", ".xlsx", ".json")
DATA_PREFIX = "data_"
VALIDATION_WORKBOOK = "calculation_breakdown.xlsx"  # official deliverable in data/, not an input of the code
DB_NAME = "multinational_balance.sqlite3"
OFFICIAL_SCRIPT = Path("scripts") / "librechat_gpt_5_medium" / "turn3.py"
INPUT_REFERENCE = re.compile(r"\bdata_[A-Za-z0-9_]+\.(?:csv|xlsx|json)\b")


def sha256(path: Path) -> str:
    """SHA-256 of a file."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def walk(node):
    """Every dict nested anywhere inside a JSON value."""
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def check_conversation(path: Path, structure: bool = True) -> tuple[list[str], list[str]]:
    """Errors and warnings for conversation.json: present, valid JSON, 3 + 3 messages, openai/gpt-5."""
    if not path.exists():
        return [f"{path.name}: missing"], []
    if path.stat().st_size == 0:
        return [f"{path.name}: empty (still the placeholder; save the LibreChat JSON export here)"], []
    try:
        content = json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return [f"{path.name}: not valid JSON ({error})"], []
    if not structure:
        return [], [f"{path.name}: turn count and model not checked (--no-conversation-check)"]
    messages = [node for node in walk(content) if isinstance(node.get("isCreatedByUser"), bool)]
    if not messages:
        return [], [f"{path.name}: no message carries isCreatedByUser; check 3 user turns, 3 answers "
                    f"and the model {MODEL_ID} by hand"]
    errors = []
    users = sum(node["isCreatedByUser"] for node in messages)
    answers = len(messages) - users
    if (users, answers) != (TURNS, TURNS):
        errors.append(f"{path.name}: {users} user messages and {answers} model responses; "
                      f"exactly {TURNS} of each are required (no regenerated or edited branches)")
    models = {node["model"] for node in walk(content) if isinstance(node.get("model"), str) and node["model"]}
    if MODEL_ID not in models:
        errors.append(f"{path.name}: model {MODEL_ID} not found (found: {', '.join(sorted(models)) or 'none'})")
    warnings = [f"{path.name}: other model values present: {', '.join(sorted(models - {MODEL_ID}))}"
                ] if models - {MODEL_ID} else []
    return errors, warnings


def check_pdf(path: Path) -> list[str]:
    """Errors for explanation.pdf: present, not empty, starts with the PDF signature."""
    if not path.exists():
        return [f"{path.name}: missing"]
    if path.stat().st_size == 0:
        return [f"{path.name}: empty (still the placeholder; export your explanation to PDF here)"]
    if not path.read_bytes()[:5] == b"%PDF-":
        return [f"{path.name}: not a PDF file (it does not start with %PDF-)"]
    return []


def data_files(data_dir: Path) -> list[Path]:
    """Files of data/ in an accepted format (CSV, XLSX, JSON), sorted by name."""
    return sorted(p for p in Path(data_dir).glob("*") if p.is_file() and p.suffix.lower() in DATA_FORMATS)


def check_workbook(path: Path) -> list[str]:
    """Errors for the validation workbook: present, not empty, an XLSX package (ZIP with xl/workbook.xml)."""
    name = f"data/{path.name}"
    if not path.exists():
        return [f"{name}: missing (the workbook that validates the figures is part of the delivery)"]
    if path.stat().st_size == 0:
        return [f"{name}: empty"]
    if not zipfile.is_zipfile(path):
        return [f"{name}: not an XLSX file (it is not a ZIP package)"]
    with zipfile.ZipFile(path) as archive:
        return [] if "xl/workbook.xml" in archive.namelist() else [f"{name}: not an XLSX file (no xl/workbook.xml)"]


def check_data(data_dir: Path, files: list[Path]) -> tuple[list[str], list[str]]:
    """Errors and warnings for data/: prefix, the validation workbook, and the CSVs equal a fresh export."""
    errors = [f"data/{p.name}: name must start with {DATA_PREFIX}" for p in files
              if not p.name.startswith(DATA_PREFIX) and p.name != VALIDATION_WORKBOOK]
    errors += check_workbook(Path(data_dir) / VALIDATION_WORKBOOK)
    if not files:
        errors.append("data/: no CSV, XLSX or JSON input file")
    db_path = Path(data_dir) / DB_NAME
    if not db_path.exists():
        return errors, [f"data/{DB_NAME} not found: CSVs not compared with the database"]
    with tempfile.TemporaryDirectory(prefix="fincode_export_") as tmp:
        exported = {p.name: sha256(p) for p in export_tables(db_path, Path(tmp))}
    present = {p.name: sha256(p) for p in files}
    errors += [f"data/{name}: missing (export_csv.py writes it)" for name in sorted(set(exported) - set(present))]
    errors += [f"data/{name}: differs from a fresh export of the SQLite database (run export_csv.py)"
               for name in sorted(set(exported) & set(present)) if exported[name] != present[name]]
    warnings = [f"data/{name}: not produced by export_csv.py; included as is" for name in
                sorted(set(present) - set(exported)) if name.startswith(DATA_PREFIX)]
    return errors, warnings


def check_expected_inputs(script: Path, files: list[Path]) -> tuple[list[str], list[str]]:
    """Errors for input files named in the official turn3.py that the package does not hold."""
    if not script.exists():
        return [], [f"scripts/{script.parent.name}/{script.name} not found: "
                    "input names the code expects were not checked"]
    expected = set(INPUT_REFERENCE.findall(script.read_text(encoding="utf-8", errors="replace")))
    names = {p.name for p in files}
    return [f"data/{name}: {script.name} reads it, but it is not in data/" for name in sorted(expected - names)], []


def plan_package(root: Path = ROOT, structure: bool = True) -> dict:
    """Members of the ZIP (source -> name inside it), files left out, errors and warnings."""
    root = Path(root)
    data_dir = root / "data"
    files = data_files(data_dir)
    errors, warnings = check_conversation(root / "conversation.json", structure)
    errors += check_pdf(root / "explanation.pdf")
    for found_errors, found_warnings in (check_data(data_dir, files),
                                         check_expected_inputs(root / OFFICIAL_SCRIPT, files)):
        errors, warnings = errors + found_errors, warnings + found_warnings
    members = [(root / "conversation.json", f"{SUBMISSION_ID}/conversation.json"),
               (root / "explanation.pdf", f"{SUBMISSION_ID}/explanation.pdf"),
               *((p, f"{SUBMISSION_ID}/data/{p.name}") for p in files)]
    left_out = sorted(p.name for p in data_dir.glob("*") if p.is_file() and p not in files) if data_dir.exists() else []
    return {"members": members, "left_out": left_out, "errors": errors, "warnings": warnings}


def write_zip(members: list[tuple[Path, str]], out_path: Path) -> None:
    """Write the ZIP (deflated, explicit folder entries) to a temporary file, then move it into place."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(prefix=".fincode_zip_", suffix=".tmp", dir=out_path.parent)
    os.close(handle)
    try:
        with zipfile.ZipFile(tmp_name, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for folder in sorted({name.rsplit("/", 1)[0] for _, name in members}):
                archive.mkdir(folder)
            for source, name in members:
                archive.write(source, name)
        os.replace(tmp_name, out_path)
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)


def verify_zip(out_path: Path, members: list[tuple[Path, str]]) -> list[str]:
    """Problems found when reopening the ZIP: bad CRC, unexpected names or content that differs."""
    expected = {name: source for source, name in members}
    with zipfile.ZipFile(out_path) as archive:
        problems = [f"{name}: CRC error" for name in [archive.testzip()] if name]
        files = {name for name in archive.namelist() if not name.endswith("/")}
        problems += [f"{name}: missing from the ZIP" for name in sorted(set(expected) - files)]
        problems += [f"{name}: unexpected in the ZIP" for name in sorted(files - set(expected))]
        problems += [f"{name}: content differs from {expected[name]}" for name in sorted(files & set(expected))
                     if hashlib.sha256(archive.read(name)).hexdigest() != sha256(expected[name])]
    return problems


def print_report(plan: dict, out_path: Path, written: bool) -> None:
    """Table of the ZIP members, then left-out files, warnings, errors and the result."""
    rows = [(name, str(source.stat().st_size) if source.exists() else "-",
             sha256(source)[:12] if source.exists() else "-") for source, name in plan["members"]]
    widths = [max(len(r[i]) for r in rows + [("member", "bytes", "sha256")]) for i in range(3)]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print(f"\nSubmission package: {out_path.name}\n{line}")
    for index, row in enumerate([("member", "bytes", "sha256")] + rows):
        print("| " + " | ".join(cell.ljust(w) if i == 0 else cell.rjust(w)
                                for i, (cell, w) in enumerate(zip(row, widths))) + " |")
        if index == 0:
            print(line)
    print(line)
    if plan["left_out"]:
        print(f"Left out of data/: {', '.join(plan['left_out'])}")
    for warning in plan["warnings"]:
        print(f"WARNING: {warning}")
    for error in plan["errors"]:
        print(f"ERROR: {error}")
    if plan["errors"]:
        print(f"\nRESULT: not built, {len(plan['errors'])} error(s).")
    elif written:
        print(f"\nRESULT: built and verified -> {out_path}")
    else:
        print("\nRESULT: ready (--check, nothing written).")


def main_exit_code(argv: list[str] | None = None) -> int:
    """Run the command line and return the exit code (0 built or ready, 1 errors)."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=ROOT, help="project root (default: this repository)")
    parser.add_argument("--out", type=Path, help=f"ZIP path (default: <root>/{SUBMISSION_ID}.zip)")
    parser.add_argument("--check", action="store_true", help="validate only; write nothing")
    parser.add_argument("--no-conversation-check", action="store_true",
                        help="skip the 3+3 message and model checks (JSON validity is still checked)")
    args = parser.parse_args(argv)
    out_path = args.out or Path(args.root) / f"{SUBMISSION_ID}.zip"
    plan = plan_package(args.root, structure=not args.no_conversation_check)
    written = False
    if not plan["errors"] and not args.check:
        write_zip(plan["members"], out_path)
        problems = verify_zip(out_path, plan["members"])
        if problems:
            out_path.unlink()
        plan["errors"] += problems
        written = not problems
    print_report(plan, out_path, written)
    return 1 if plan["errors"] else 0


if __name__ == "__main__":
    sys.exit(main_exit_code())
