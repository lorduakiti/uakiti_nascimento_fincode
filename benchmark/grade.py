"""Grade one model run against the answer key.

A run folder (written by benchmark/run_model.py) holds stdout.txt, stderr.txt, exit_code.txt and
output/turnN/*.csv. Every graded value is compared with benchmark/answer_key/turnN/ within USD 0.01.
Differences are classified by the stage where they appear, so a financial failure (RATE, CTA,
ELIMINATION, CASH_FLOW, CASH_FLOW_FX, ROLLFORWARD, IDENTITY_BREAK) is kept apart from a failure that
does not count for the assessment (CRASH, PATH, SYNTAX, DEPENDENCY, MISSING_OUTPUT, MISSING_LINE,
SIGN_CONVENTION).

Usage (Python 3.15):  py -3.15 benchmark/grade.py --run scripts/<model>/runs/turn3 --turn 3
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANSWER_DIR = ROOT / "benchmark" / "answer_key"
TOLERANCE = Decimal("0.01")
FX_LINE = "Effect of exchange rate changes on cash and cash equivalents"
VALID_CATEGORIES = ("RATE", "CTA", "ELIMINATION", "CASH_FLOW", "CASH_FLOW_FX", "ROLLFORWARD", "IDENTITY_BREAK")
INVALID_CATEGORIES = ("CRASH", "PATH", "SYNTAX", "DEPENDENCY", "MISSING_OUTPUT", "MISSING_LINE", "SIGN_CONVENTION")

# file -> key columns; files not listed (eliminations, checks) are not graded
KEYS = {
    "entity_balance_sheet_usd": ("entity_id", "period_end", "line_item"),
    "entity_income_statement_usd": ("entity_id", "line_item"),
    "consolidated_income_statement": ("line_item",),
    "consolidated_balance_sheet": ("period_end", "line_item"),
    "equity_rollforward": ("component", "line_item"),
    "consolidated_cash_flow": ("line_item",),
    "ppe_rollforward_usd": ("entity_id", "component", "line_item"),
}
TURN_FILES = {
    1: ("entity_balance_sheet_usd", "entity_income_statement_usd"),
    2: ("entity_balance_sheet_usd", "entity_income_statement_usd", "consolidated_income_statement",
        "consolidated_balance_sheet", "equity_rollforward"),
    3: ("entity_balance_sheet_usd", "entity_income_statement_usd", "consolidated_income_statement",
        "consolidated_balance_sheet", "equity_rollforward", "consolidated_cash_flow", "ppe_rollforward_usd"),
}
# only these cash-flow lines are fixed by the prompt; the model chooses the others
MANDATORY_CASH_FLOW = (
    "Net income", "Net cash from operating activities", "Capital expenditures",
    "Net cash used in investing activities", "Dividends paid to shareholders", "Net cash from financing activities",
    FX_LINE, "Net change in cash and cash equivalents", "Cash and cash equivalents at beginning of year",
    "Cash and cash equivalents at end of year",
)
CTA_LINES = ("Cumulative translation adjustment", "Accumulated other comprehensive income", "Other comprehensive income")
STDERR_CATEGORIES = (("SyntaxError", "SYNTAX"), ("IndentationError", "SYNTAX"),
                     ("ModuleNotFoundError", "DEPENDENCY"), ("ImportError", "DEPENDENCY"),
                     ("FileNotFoundError", "PATH"))


def normalize(text: str) -> str:
    """Comparable form of a label: lower case, plain dashes, no commas or periods, single spaces."""
    text = re.sub(r"[‐-―−]", "-", str(text)).replace("&", "and").lower()
    text = re.sub(r"[,.]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_key_part(column: str, text: str) -> str:
    """Normalize one key field (dates keep their first 10 characters)."""
    text = str(text).strip()
    return text[:10] if column == "period_end" else normalize(text)


def parse_amount(text: str) -> Decimal | None:
    """Decimal from a CSV amount; accepts thousands separators, '$' and accounting parentheses."""
    cleaned = str(text).strip().replace(",", "").replace("$", "").replace(" ", "")
    negative = cleaned.startswith("(") and cleaned.endswith(")")
    try:
        amount = Decimal(cleaned.strip("()"))
    except InvalidOperation:
        return None
    return -amount if negative else amount


def read_rows(path: Path) -> list[dict[str, str]]:
    """CSV rows with header names normalized to snake case."""
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [{normalize(k).replace(" ", "_"): v for k, v in row.items() if k is not None} for row in reader]


def index_rows(rows: list[dict[str, str]], keys: tuple[str, ...]) -> tuple[dict[tuple, dict], list[tuple]]:
    """Map normalized key -> row (first occurrence) and list the duplicated keys."""
    index, duplicates = {}, []
    for row in rows:
        key = tuple(normalize_key_part(k, row.get(k, "")) for k in keys)
        if key in index:
            duplicates.append(key)
        else:
            index[key] = row
    return index, duplicates


def graded_rows(name: str, expected: list[dict[str, str]]) -> list[dict[str, str]]:
    """Answer-key rows that are graded for one file."""
    if name == "consolidated_cash_flow":
        mandatory = {normalize(line) for line in MANDATORY_CASH_FLOW}
        return [r for r in expected if normalize(r["line_item"]) in mandatory]
    return expected


def category(name: str, row: dict[str, str]) -> str:
    """Stage where a wrong value appears."""
    line, component = normalize(row["line_item"]), normalize(row.get("component", ""))
    if name == "consolidated_cash_flow":
        return "CASH_FLOW_FX" if line == normalize(FX_LINE) else "CASH_FLOW"
    if name == "ppe_rollforward_usd":
        return "ROLLFORWARD"
    if line in {normalize(c) for c in CTA_LINES} or component == normalize("Accumulated other comprehensive income"):
        return "CTA"
    return "ELIMINATION" if name.startswith("consolidated") or name == "equity_rollforward" else "RATE"


def compare_file(name: str, expected_path: Path, actual_path: Path) -> dict:
    """Compare one output file with the answer key; return its result with every finding."""
    if not actual_path.exists():
        return {"file": name, "status": "MISSING_OUTPUT", "findings": [], "compared": 0, "extra_rows": 0}
    keys = KEYS[name]
    expected = graded_rows(name, read_rows(expected_path))
    actual_index, duplicates = index_rows(read_rows(actual_path), keys)
    findings, matched = [], set()
    for row in expected:
        key = tuple(normalize_key_part(k, row[k]) for k in keys)
        want = Decimal(row["amount_usd"])
        got_row = actual_index.get(key)
        got = parse_amount(got_row.get("amount_usd", "")) if got_row else None
        matched.add(key)
        if got is None:
            if got_row is None and want == 0:
                continue
            findings.append({"key": list(key), "expected": str(want), "actual": None, "difference": None,
                             "category": "MISSING_LINE"})
        elif abs(got - want) > TOLERANCE:
            sign_only = want != 0 and abs(got + want) <= TOLERANCE
            findings.append({"key": list(key), "expected": str(want), "actual": str(got),
                             "difference": str(got - want),
                             "category": "SIGN_CONVENTION" if sign_only else category(name, row)})
    extra = len([k for k in actual_index if k not in matched])
    return {"file": name, "status": "PASS" if not findings else "FAIL", "findings": findings,
            "compared": len(expected), "extra_rows": extra, "duplicate_keys": [list(k) for k in duplicates]}


def identity_findings(output_dir: Path) -> list[dict]:
    """Accounting identities checked on the model's own numbers (independent of the answer key)."""
    found = []

    def amounts(name: str) -> dict[tuple, Decimal]:
        path = output_dir / f"{name}.csv"
        if not path.exists():
            return {}
        index, _ = index_rows(read_rows(path), KEYS[name])
        return {k: parse_amount(r.get("amount_usd", "")) for k, r in index.items()}

    def require(name: str, label: str, left: Decimal | None, right: Decimal | None) -> None:
        if left is not None and right is not None and abs(left - right) > TOLERANCE:
            found.append({"file": name, "identity": label, "left": str(left), "right": str(right),
                          "difference": str(left - right), "category": "IDENTITY_BREAK"})

    sheets = amounts("entity_balance_sheet_usd")
    for entity, period in sorted({(k[0], k[1]) for k in sheets}):
        require("entity_balance_sheet_usd", f"{entity} {period}: total assets = total liabilities and equity",
                sheets.get((entity, period, "total assets")),
                sheets.get((entity, period, "total liabilities and equity")))
    consolidated = amounts("consolidated_balance_sheet")
    for period in sorted({k[0] for k in consolidated}):
        require("consolidated_balance_sheet", f"{period}: total assets = total liabilities and equity",
                consolidated.get((period, "total assets")), consolidated.get((period, "total liabilities and equity")))
    cash_flow = amounts("consolidated_cash_flow")
    if cash_flow:
        line = lambda text: cash_flow.get((normalize(text),))  # noqa: E731
        beginning, change = line("Cash and cash equivalents at beginning of year"), line("Net change in cash and cash equivalents")
        require("consolidated_cash_flow", "beginning cash + net change = ending cash",
                None if beginning is None or change is None else beginning + change,
                line("Cash and cash equivalents at end of year"))
        sections = [line(name) for name in ("Net cash from operating activities", "Net cash used in investing activities",
                                            "Net cash from financing activities", FX_LINE)]
        require("consolidated_cash_flow", "operating + investing + financing + FX effect = net change",
                None if None in sections else sum(sections, Decimal("0")), change)
        periods = sorted({k[0] for k in consolidated})
        if periods:
            require("consolidated_cash_flow", "ending cash = consolidated balance sheet cash",
                    line("Cash and cash equivalents at end of year"),
                    consolidated.get((periods[-1], "cash and cash equivalents")))
    return found


def run_failure(run_dir: Path) -> str | None:
    """Invalid-category label when the script did not finish (None when exit code is 0)."""
    exit_file = run_dir / "exit_code.txt"
    if not exit_file.exists():
        return None
    code = exit_file.read_text(encoding="utf-8").strip()
    if code == "0":
        return None
    stderr = (run_dir / "stderr.txt").read_text(encoding="utf-8", errors="replace") if (run_dir / "stderr.txt").exists() else ""
    last_lines = "\n".join(stderr.strip().splitlines()[-5:])
    return next((label for marker, label in STDERR_CATEGORIES if marker in last_lines), "CRASH")


def verdict(categories: set[str], crash: str | None) -> str:
    """PASS, FAIL_FINANCIAL (counts for the assessment) or FAIL_INVALID (does not count)."""
    if crash:
        return "FAIL_INVALID"
    if categories & set(VALID_CATEGORIES):
        return "FAIL_FINANCIAL"
    return "FAIL_INVALID" if categories else "PASS"


def grade_run(run_dir: Path, turn: int, answer_dir: Path = ANSWER_DIR) -> dict:
    """Grade a run folder for one turn; return the full grade report."""
    run_dir = Path(run_dir)
    output_dir = run_dir / "output" / f"turn{turn}"
    crash = run_failure(run_dir)
    files = [compare_file(name, Path(answer_dir) / f"turn{turn}" / f"{name}.csv", output_dir / f"{name}.csv")
             for name in TURN_FILES[turn]]
    identities = identity_findings(output_dir)
    categories = {f["category"] for result in files for f in result["findings"]}
    categories |= {"MISSING_OUTPUT" for result in files if result["status"] == "MISSING_OUTPUT"}
    categories |= {f["category"] for f in identities}
    if crash:
        categories.add(crash)
    counts = {c: sum(1 for result in files for f in result["findings"] if f["category"] == c)
              + sum(1 for f in identities if f["category"] == c) for c in sorted(categories)}
    return {"run": str(run_dir), "turn": turn, "verdict": verdict(categories, crash), "run_failure": crash,
            "categories": counts, "files": files, "identities": identities, "tolerance_usd": str(TOLERANCE)}


def print_report(report: dict, limit: int = 15) -> None:
    """Print a readable summary of a grade report."""
    print(f"run: {report['run']}  turn {report['turn']}  verdict: {report['verdict']}")
    if report["run_failure"]:
        print(f"script did not finish: {report['run_failure']}")
    print(f"\n{'file':32} {'status':15} {'compared':>8} {'wrong':>6} {'extra':>6}")
    for f in report["files"]:
        print(f"{f['file']:32} {f['status']:15} {f['compared']:8d} {len(f['findings']):6d} {f['extra_rows']:6d}")
    findings = [(f["file"], x) for f in report["files"] for x in f["findings"]]
    if findings:
        print(f"\nfirst {min(limit, len(findings))} of {len(findings)} wrong values:")
        for name, x in findings[:limit]:
            print(f"  [{x['category']}] {name} {' | '.join(x['key'])}: expected {x['expected']}, got {x['actual']}")
    for x in report["identities"]:
        print(f"  [IDENTITY_BREAK] {x['file']}: {x['identity']} (difference {x['difference']})")
    print(f"\ncategories: {report['categories'] or 'none'}")


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", type=Path, required=True, help="run folder, e.g. scripts/<model>/runs/turn3")
    parser.add_argument("--turn", type=int, choices=(1, 2, 3), required=True)
    parser.add_argument("--answers", type=Path, default=ANSWER_DIR)
    args = parser.parse_args()
    report = grade_run(args.run, args.turn, args.answers)
    (args.run / "grade.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print_report(report)


if __name__ == "__main__":
    main()
