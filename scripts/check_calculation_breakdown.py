"""Check data/calculation_breakdown.xlsx, the validation workbook of the official delivery (read-only).

The workbook is the turn 3 workbook of build_excel_workbooks.py kept in data/, next to the nine CSVs it
reads (config!DataFolder is its own folder followed by ..\\data\\, so it also finds them inside the ZIP).
This script checks that its formulas equal those of scripts/turn3.xlsx, that every value of its result
tab matches benchmark/answer_key/turn3/ within USD 0.01, and that every row of its checks tab says PASS.
Values are the ones Excel saved (Data > Refresh All, then save); number formats are not compared.
Writes benchmark/log/calculation_breakdown_<date>.csv and exits 1 when anything differs. Needs openpyxl.

Usage: py -3.15 scripts/check_calculation_breakdown.py <project_root>
"""
import csv
import datetime as dt
import sys
import warnings
from pathlib import Path

sys.dont_write_bytecode = True
import build_excel_workbooks as excel  # noqa: E402

WORKBOOK = Path("data") / "calculation_breakdown.xlsx"
REFERENCE = Path("scripts") / "turn3.xlsx"
TURN = 3


def formulas(path):
    """Every formula of a workbook, by (sheet, cell)."""
    import openpyxl
    book = openpyxl.load_workbook(path)
    return {(sheet.title, cell.coordinate): cell.value for sheet in book.worksheets for row in sheet.iter_rows()
            for cell in row if isinstance(cell.value, str) and cell.value.startswith("=")}


def result_rows(root, book):
    """One log row per answer-key line: the value saved on the result tab against the expected amount."""
    _, mapping, _ = excel.specs_for(TURN, excel.layout(root))
    cells = {(file, key): (row, col) for file, key, row, col in mapping}
    rows = []
    for file in excel.TURN_FILES[TURN]:
        with (root / "benchmark" / "answer_key" / f"turn{TURN}" / f"{file}.csv").open(encoding="utf-8") as handle:
            for line in csv.DictReader(handle):
                key = tuple(line[k] for k in excel.ANSWER_KEYS[file])
                expected = float(line["amount_usd"])
                actual = book["result"].cell(*cells[(file, key)]).value if (file, key) in cells else None
                difference = actual - expected if isinstance(actual, (int, float)) else None
                ok = difference is not None and abs(difference) <= excel.TOLERANCE
                rows.append(("result", file, " | ".join(key), expected, actual, difference, "PASS" if ok else "FAIL"))
    return rows


def check_rows(book):
    """One log row per line of the checks tab, with the PASS or FAIL that the workbook computed."""
    sheet = book["checks"]
    return [("checks", f"#{sheet.cell(r, 1).value}", f"{sheet.cell(r, 3).value} | {sheet.cell(r, 4).value}",
             sheet.cell(r, 5).value, sheet.cell(r, 6).value, sheet.cell(r, 7).value, sheet.cell(r, 8).value)
            for r in range(6, sheet.max_row + 1) if sheet.cell(r, 3).value]


def main():
    """Compare formulas, result values and checks; print a summary, write the log, exit 1 on a difference."""
    import openpyxl
    warnings.simplefilter("ignore")
    root = Path(sys.argv[1]).resolve()
    ours, reference = formulas(root / WORKBOOK), formulas(root / REFERENCE)
    changed = sorted(k for k in ours.keys() | reference.keys() if ours.get(k) != reference.get(k))
    book = openpyxl.load_workbook(root / WORKBOOK, data_only=True)
    values, checks = result_rows(root, book), check_rows(book)
    rows = [("formula", sheet, cell, reference.get((sheet, cell)), ours.get((sheet, cell)), None, "DIFF")
            for sheet, cell in changed] + values + checks
    passed = sum(r[-1] == "PASS" for r in values), sum(r[-1] == "PASS" for r in checks)
    print(f"{WORKBOOK.as_posix()}: {len(ours)} formulas, {len(changed)} differ from {REFERENCE.as_posix()}; "
          f"{passed[0]} of {len(values)} result values match the answer key (USD {excel.TOLERANCE}); "
          f"checks {passed[1]} of {len(checks)} PASS")
    out = root / "benchmark" / "log" / f"calculation_breakdown_{dt.date.today().isoformat()}.csv"
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["kind", "item", "key", "expected", "actual", "difference", "status"])
        writer.writerows(rows)
    print(f"log: {out.relative_to(root).as_posix()}")
    sys.exit(0 if not changed and passed == (len(values), len(checks)) else 1)


if __name__ == "__main__":
    main()
