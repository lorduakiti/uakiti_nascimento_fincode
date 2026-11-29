"""Summarize scripts/*/runs/turnN/grade.json: verdict, categories and the key financial findings."""

import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
SHOW = int(sys.argv[2]) if len(sys.argv) > 2 else 6

for model in sorted(p for p in (ROOT / "scripts").iterdir() if (p / "runs").is_dir()):
    print(f"\n=== {model.name}")
    for turn in (1, 2, 3):
        run = model / "runs" / f"turn{turn}"
        grade = run / "grade.json"
        if not grade.exists():
            print(f"  turn{turn}: no grade.json")
            continue
        g = json.loads(grade.read_text(encoding="utf-8"))
        code = (run / "exit_code.txt").read_text(encoding="utf-8").strip()
        files = ", ".join(f"{f['file']}={f['status']}" for f in g["files"] if f["status"] != "PASS") or "all files PASS"
        print(f"  turn{turn}: {g['verdict']:15} exit={code} failure={g['run_failure']} cats={g['categories']}")
        print(f"          {files}")
        if g["verdict"] != "PASS":
            shown = [(f["file"], x) for f in g["files"] for x in f["findings"]] + [("identity", x) for x in g["identities"]]
            for name, x in shown[:SHOW]:
                label = x.get("key") or x.get("check") or x.get("label")
                print(f"          - {name}: {label} expected={x.get('expected')} actual={x.get('actual')} "
                      f"[{x['category']}]")
            if len(shown) > SHOW:
                print(f"          ... {len(shown) - SHOW} more")
        if g["run_failure"]:
            err = (run / "stderr.txt").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-3:]
            print("          stderr: " + " | ".join(err))
