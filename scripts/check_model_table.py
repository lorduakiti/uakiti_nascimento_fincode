"""Cross-check the benchmark tables in AGENTS.md and README.md against scripts/*/meta.json and runs/*/grade.json.

Usage: py -3.15 check_model_table.py <project_root>
"""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
HEADER = "| Pasta | Fornecedor | Modelo | Interface | Raciocínio | Python do harness | Oficial | Turno 1 | Turno 2 | Turno 3 |"
NO_VERSION = {"a confirmar", "a registrar", "sem Python"}


def table_rows(doc):
    """Cells of each row of the benchmark table in a markdown file."""
    lines = (ROOT / doc).read_text(encoding="utf-8").split("\n")
    start = lines.index(HEADER) + 2
    rows = []
    for line in lines[start:]:
        if not line.startswith("| `"):
            break
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


def expected_status(folder, turn):
    """grade.json verdict, 'a corrigir' when only the script exists, 'pendente' otherwise."""
    grade = ROOT / "scripts" / folder / "runs" / f"turn{turn}" / "grade.json"
    if grade.exists():
        return json.loads(grade.read_text(encoding="utf-8"))["verdict"]
    if (ROOT / "scripts" / folder / f"turn{turn}.py").exists():
        return "a corrigir"
    notes = json.loads((ROOT / "scripts" / folder / "meta.json").read_text(encoding="utf-8"))["notes"]
    return "limite de tokens" if "token limit" in notes else "pendente"


def row_errors(cells):
    """Mismatches between one table row and the folder's files."""
    folder = cells[0].strip("`")
    meta = json.loads((ROOT / "scripts" / folder / "meta.json").read_text(encoding="utf-8"))
    vendor, model, interface, reasoning, python, official, *turns = cells[1:]
    errors = []
    checks = [(vendor == meta["vendor"], "vendor"), (meta["model_name"] in model, "model_name"),
              (meta["interface"] in interface, "interface"), (reasoning == meta["reasoning"], "reasoning"),
              ((official == "**sim**") == meta["official_submission"], "official"),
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
    listed = [r[0].strip("`") for r in rows]
    problems = [e for r in rows for e in row_errors(r)]
    missing, extra = folders - set(listed), set(listed) - folders
    print(f"{doc}: {len(rows)} rows, duplicates {len(listed) - len(set(listed))}, missing {sorted(missing)}, extra {sorted(extra)}")
    print("  " + ("\n  ".join(problems) if problems else "every row matches meta.json and the runs"))
ids = {json.loads(p.read_text(encoding="utf-8"))["model_id"]: p.parent.name for p in (ROOT / "scripts").glob("*/meta.json")}
agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
print("model_id cited in AGENTS table:", sorted(i for i in ids if i and f"`{i}`" in agents))
