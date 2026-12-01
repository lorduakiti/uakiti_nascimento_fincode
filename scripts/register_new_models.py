"""Register gemini_neon_4_high, openai_gpt_6_luna_thinking and their agentic copies in the docs."""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
P = "| não | pendente | pendente | pendente |"
ROW = {
    "openai_gpt_6_luna_thinking": f"| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | chat | thinking | a confirmar {P}",
    "gemini_neon_4_high": f"| `gemini_neon_4_high` | Google | Gemini Neon 4 | chat | high | sem Python {P}",
    "codex_gpt_6_luna_thinking": f"| `codex_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex | thinking | local, a registrar {P}",
    "agy_neon_4_high": f"| `agy_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | high | local, a registrar {P}",
}


def after(anchor: str, new: str) -> tuple[str, str]:
    """Replacement that inserts a table row right after the row starting with `anchor`."""
    return anchor, new


def table_edits(text: str) -> str:
    """Insert each new row after its sibling row (same vendor, same interface)."""
    for sibling, new in (("openai_gpt_6_luna_medium", "openai_gpt_6_luna_thinking"),
                         ("gemini_hydrogen_4_high", "gemini_neon_4_high"),
                         ("codex_gpt_6_luna_medium", "codex_gpt_6_luna_thinking"),
                         ("agy_hydrogen_4_high", "agy_neon_4_high")):
        lines = text.split("\n")
        idx = [i for i, line in enumerate(lines) if line.startswith(f"| `{sibling}` |")]
        assert len(idx) == 1, (sibling, idx)
        lines.insert(idx[0] + 1, ROW[new])
        text = "\n".join(lines)
    return text


def replace_once(text: str, pairs: list[tuple[str, str]], name: str) -> str:
    """Apply each replacement exactly once; fail loudly if the text drifted."""
    for old, new in pairs:
        assert text.count(old) == 1, (name, old, text.count(old))
        text = text.replace(old, new)
    return text


AGENTS = [
    ("executados nas 17 pastas de modelo de `scripts/`: 9 em chat (entre elas a oficial) e 8 cópias em harness agêntico",
     "executados nas 21 pastas de modelo de `scripts/`: 11 em chat (entre elas a oficial) e 10 cópias em harness agêntico"),
    ("| Teste dos scripts das 17 pastas de modelo |", "| Teste dos scripts das 21 pastas de modelo |"),
    ("`scripts/` tem 17 pastas de modelo. As 9 de chat recebem os prompts numa conversa. As 8 agênticas,",
     "`scripts/` tem 21 pastas de modelo. As 11 de chat recebem os prompts numa conversa. As 10 agênticas,"),
    ("- [x] 17 pastas de modelo com `meta.json` completo: 9 em chat e 8 cópias agênticas (`claude_code_`, `codex_`, `agy_`, 2026-11-28),",
     "- [x] 21 pastas de modelo com `meta.json` completo: 11 em chat e 10 cópias agênticas (`claude_code_`, `codex_`, `agy_`, 2026-11-28; `gemini_neon_4_high`, `openai_gpt_6_luna_thinking` e as cópias `agy_neon_4_high` e `codex_gpt_6_luna_thinking` entraram no mesmo dia),"),
    ("- [ ] Rodar os 3 prompts nas 17 pastas de modelo (9 em chat, 8 agênticas)",
     "- [ ] Rodar os 3 prompts nas 21 pastas de modelo (11 em chat, 10 agênticas)"),
    ("│   ├── <9 pastas de chat>/meta.json       #", "│   ├── <11 pastas de chat>/meta.json      #"),
    ("│   └── <8 pastas agênticas>/meta.json     #", "│   └── <10 pastas agênticas>/meta.json    #"),
]
README = [
    ("rodados em 17 pastas de modelo: 9 em chat e 8 em harness agêntico", "rodados em 21 pastas de modelo: 11 em chat e 10 em harness agêntico"),
    ("│   ├── <9 pastas de chat>/                #", "│   ├── <11 pastas de chat>/               #"),
    ("│   └── <8 pastas agênticas>/              #", "│   └── <10 pastas agênticas>/             #"),
]
SPEC = [
    ("Ao todo, `scripts/` tem 17 pastas de modelo.",
     "No mesmo dia entraram as pastas de chat `gemini_neon_4_high` e `openai_gpt_6_luna_thinking`, com as cópias `agy_neon_4_high` e `codex_gpt_6_luna_thinking`. Ao todo, `scripts/` tem 21 pastas de modelo."),
    ("# 17 pastas: 9 em chat (seção 10) e 8 agênticas (regra 12)", "# 21 pastas: 11 em chat (seção 10) e 10 agênticas (regra 12)"),
]

for rel, pairs, tables in (("AGENTS.md", AGENTS, True), ("README.md", README, True),
                           ("docs/specs/2026-11-27-multi-currency-consolidation-design.md", SPEC, False)):
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    text = replace_once(text, pairs, rel)
    if tables:
        text = table_edits(text)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"updated {rel}")
