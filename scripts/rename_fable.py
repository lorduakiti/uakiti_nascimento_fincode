"""Rename Claude Fable 5.5 to Claude Fable 5.2: folders, meta.json files and every doc reference."""

import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
SCRIPTS = ROOT / "scripts"
FOLDERS = {"claude_fable_5.5_xhigh": "claude_fable_5.2_xhigh", "claude_code_fable_5.5_xhigh": "claude_code_fable_5.2_xhigh"}
NAME, MODEL_ID = "Claude Fable 5.2", "claude-fable-5-2"


def write_json(path: Path, data: dict) -> None:
    """Write meta.json as the project does: indent 2, UTF-8, LF, trailing newline."""
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def replace_once(rel: str, pairs: list[tuple[str, str]]) -> None:
    """Apply each replacement exactly once in a text file; fail if the text drifted."""
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old, text.count(old))
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"updated {rel}")


for old, new in FOLDERS.items():
    assert (SCRIPTS / old).is_dir() and not (SCRIPTS / new).exists(), (old, new)
    (SCRIPTS / old).rename(SCRIPTS / new)
    print(f"moved   scripts/{old} -> scripts/{new}")

chat_path = SCRIPTS / "claude_fable_5.2_xhigh" / "meta.json"
chat = json.loads(chat_path.read_text(encoding="utf-8"))
chat |= {"model_folder": "claude_fable_5.2_xhigh", "model_name": NAME, "model_id": MODEL_ID,
         "notes": "Fill in interface when the conversation runs."}
write_json(chat_path, chat)

agent_path = SCRIPTS / "claude_code_fable_5.2_xhigh" / "meta.json"
agent = json.loads(agent_path.read_text(encoding="utf-8"))
agent |= {"model_folder": "claude_code_fable_5.2_xhigh", "model_name": NAME, "model_id": MODEL_ID,
          "notes": ("Agentic harness (Claude Code) copy of claude_fable_5.2_xhigh: same model, prompts and data. "
                    "The agent writes and runs the code on the local machine: start it in a clean folder outside "
                    "this repository that holds only data/data_*.csv, and record the Python it used in "
                    "harness_python_version.")}
write_json(agent_path, agent)
print("updated scripts/claude_fable_5.2_xhigh/meta.json, scripts/claude_code_fable_5.2_xhigh/meta.json")

replace_once("benchmark/tests/test_prompts_and_meta.py", [('"claude_fable_5.5_xhigh"', '"claude_fable_5.2_xhigh"')])
replace_once("AGENTS.md", [
    ("| `claude_fable_5.5_xhigh` | Anthropic | Claude Fable 5.5 | chat |",
     "| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | chat |"),
    ("| `claude_code_fable_5.5_xhigh` | Anthropic | Claude Fable 5.5 | Claude Code |",
     "| `claude_code_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code |"),
])
replace_once("README.md", [
    ("| `claude_fable_5.5_xhigh` | Anthropic | Claude Fable 5.5 | chat |",
     "| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 | chat |"),
    ("| `claude_code_fable_5.5_xhigh` | Anthropic | Claude Fable 5.5 | Claude Code |",
     "| `claude_code_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 | Claude Code |"),
])
SPEC = "docs/specs/2026-11-27-multi-currency-consolidation-design.md"
text = (ROOT / SPEC).read_text(encoding="utf-8")
anchor = "Ao todo, `scripts/` tem 21 pastas de modelo.\n"
assert text.count(anchor) == 1
rule = ("13. (2026-11-28) Correção de nome: o modelo Fable é o Claude Fable 5.2 (`claude-fable-5-2`), não 5.5. "
        "As pastas `claude_fable_5.5_xhigh` e `claude_code_fable_5.5_xhigh` passaram a `claude_fable_5.2_xhigh` e "
        "`claude_code_fable_5.2_xhigh`, e o `meta.json` das duas recebeu `model_name` e `model_id` corretos. "
        "Nenhum modelo tinha rodado nessas pastas.\n")
(ROOT / SPEC).write_text(text.replace(anchor, anchor + rule), encoding="utf-8", newline="\n")
print(f"updated {SPEC}")
