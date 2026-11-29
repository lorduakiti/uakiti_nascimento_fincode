"""Copy each chat model folder of scripts/ (except librechat) to its agentic-harness twin."""

import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
HARNESSES = {"claude_": ("claude_code_cli_", "Claude Code CLI"), "gemini_": ("agy_cli_", "Antigravity CLI"),
             "openai_": ("codex_cli_", "Codex CLI")}


def twin(meta: dict, prefix: str, new_prefix: str, interface: str) -> dict:
    """meta.json of the agentic copy: new folder and harness, same model, prompts and data."""
    folder = new_prefix + meta["model_folder"].removeprefix(prefix)
    note = (f"Agentic harness ({interface}) copy of {meta['model_folder']}: same model, prompts and data. "
            "The agent writes and runs the code on the local machine: start it in a clean folder outside this "
            "repository that holds only data/data_*.csv, and record the Python it used in harness_python_version.")
    if meta["model_id"] is None:
        note += " Fill in model_id when the session runs."
    return {**meta, "model_folder": folder, "interface": interface, "harness_python_version": None,
            "conversation_date": None, "official_submission": False, "notes": note}


for source in sorted((ROOT / "scripts").glob("*/meta.json")):
    meta = json.loads(source.read_text(encoding="utf-8"))
    match = next(((p, *h) for p, h in HARNESSES.items() if meta["model_folder"].startswith(p)), None)
    if match is None or meta["model_folder"].startswith(tuple(new for new, _ in HARNESSES.values())):
        print(f"skip  {source.parent.name}")  # no chat prefix, or already an agentic folder (claude_code_cli_ starts with claude_)
        continue
    new = twin(meta, *match)
    target = ROOT / "scripts" / new["model_folder"] / "meta.json"
    if target.exists():
        sys.exit(f"refusing to overwrite {target}")
    target.parent.mkdir()
    target.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"copy  {source.parent.name:28} -> {new['model_folder']}")
