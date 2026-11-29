"""Write the grade.json verdicts of scripts/*/runs/turnN into the results tables of AGENTS.md and README.md."""

import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
NOTES = {("gemini_neon_4_high", 3): "FAIL_INVALID (cópia truncada)"}


def verdicts(model: Path) -> list[str]:
    """Verdict of each turn, from its grade.json."""
    cells = []
    for turn in (1, 2, 3):
        grade = json.loads((model / "runs" / f"turn{turn}" / "grade.json").read_text(encoding="utf-8"))["verdict"]
        cells.append(NOTES.get((model.name, turn), grade))
    return cells


graded = {p.name: verdicts(p) for p in sorted((ROOT / "scripts").iterdir()) if (p / "runs").is_dir()}
for rel in ("AGENTS.md", "README.md"):
    path = ROOT / rel
    lines = path.read_text(encoding="utf-8").split("\n")
    done = set()
    for i, line in enumerate(lines):
        for name, cells in graded.items():
            if line.startswith(f"| `{name}` |"):
                parts = line.split(" | ")
                assert parts[-3:] == ["pendente", "pendente", "pendente |"], (rel, line)
                lines[i] = " | ".join(parts[:-3] + cells[:2] + [cells[2] + " |"])
                done.add(name)
    assert done == set(graded), (rel, set(graded) - done)
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"updated {rel}: {len(done)} rows")
