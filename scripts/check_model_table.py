"""Cross-check the benchmark tables in AGENTS.md and README.md against scripts/*/meta.json and runs/*/grade.json.

Columns are read by name, so a table may carry extra columns (README.md has Parameters, Context window, Prompt
caching, MoE, and Tool use after Interface); every row of the same model must give the same value in each of them.
Only the English primary files are read; the translations (*_pt-BR.md, *_ja-JP.md) are kept by hand.

Usage: py -3.15 check_model_table.py <project_root>
"""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
HEADER_START = "| Folder | Provider | Model | Interface |"
NO_VERSION = {"to be confirmed", "to be recorded", "no Python"}
SPEC_COLUMNS = ("Parameters", "Context window", "Prompt caching", "MoE", "Tool use")


def split_cells(line):
    """Stripped cells of one markdown table line."""
    return [c.strip() for c in line.strip("|").split("|")]


def table_rows(doc):
    """Rows of the benchmark table in a markdown file, each a dict of column name to cell."""
    lines = (ROOT / doc).read_text(encoding="utf-8").split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith(HEADER_START))
    names = split_cells(lines[start])
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("| `"):
            break
        cells = split_cells(line)
        assert len(cells) == len(names), f"{doc}: {len(cells)} cells, header has {len(names)}: {line[:60]}"
        rows.append(dict(zip(names, cells)))
    return rows


def spec_errors(rows):
    """Models whose rows disagree on a model-spec column (none when the table has no such column)."""
    seen = {}
    for row in rows:
        model = row["Model"].split(" (`")[0]
        for column in SPEC_COLUMNS:
            if column in row:
                seen.setdefault((model, column), set()).add(row[column])
    return [f"{model}: {column} differs {sorted(values)}" for (model, column), values in seen.items()
            if len(values) > 1 or "" in values]


def expected_status(folder, turn):
    """grade.json verdict, 'to be graded' when only the script exists, 'token limit' or 'pending' otherwise."""
    grade = ROOT / "scripts" / folder / "runs" / f"turn{turn}" / "grade.json"
    if grade.exists():
        return json.loads(grade.read_text(encoding="utf-8"))["verdict"]
    if (ROOT / "scripts" / folder / f"turn{turn}.py").exists():
        return "to be graded"
    notes = json.loads((ROOT / "scripts" / folder / "meta.json").read_text(encoding="utf-8"))["notes"]
    return "token limit" if "token limit" in notes else "pending"


def row_errors(row):
    """Mismatches between one table row and the folder's files."""
    folder = row["Folder"].strip("`")
    meta = json.loads((ROOT / "scripts" / folder / "meta.json").read_text(encoding="utf-8"))
    vendor, model, interface, reasoning, python, official = (
        row[k] for k in ("Provider", "Model", "Interface", "Reasoning", "Harness Python", "Official"))
    turns = [row[f"Turn {n}"] for n in (1, 2, 3)]
    errors = []
    checks = [(vendor == meta["vendor"], "vendor"), (meta["model_name"] in model, "model_name"),
              (meta["interface"] in interface, "interface"), (reasoning == meta["reasoning"], "reasoning"),
              ((official == "**yes**") == meta["official_submission"], "official"),
              (meta["model_id"] is None or f"`{meta['model_id']}`" in model, "model_id")]
    harness = meta["harness_python_version"]
    checks.append((python.startswith(harness) if harness else python in NO_VERSION, f"python {harness}"))
    for turn, cell in enumerate(turns, 1):
        checks.append((cell == expected_status(folder, turn), f"turn{turn} {cell} != {expected_status(folder, turn)}"))
    errors += [f"{folder}: {what}" for ok, what in checks if not ok]
    return errors


folders = {p.parent.name for p in (ROOT / "scripts").glob("*/meta.json")}
for doc in ("AGENTS.md", "README.md"):
    rows = table_rows(doc)
    listed = [r["Folder"].strip("`") for r in rows]
    problems = [e for r in rows for e in row_errors(r)] + spec_errors(rows)
    missing, extra = folders - set(listed), set(listed) - folders
    print(f"{doc}: {len(rows)} rows, duplicates {len(listed) - len(set(listed))}, missing {sorted(missing)}, extra {sorted(extra)}")
    print("  " + ("\n  ".join(problems) if problems else "every row matches meta.json and the runs"))
ids = {json.loads(p.read_text(encoding="utf-8"))["model_id"]: p.parent.name for p in (ROOT / "scripts").glob("*/meta.json")}
agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
print("model_id cited in AGENTS table:", sorted(i for i in ids if i and f"`{i}`" in agents))
