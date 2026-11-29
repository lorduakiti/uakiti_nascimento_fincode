"""Record the 2026-11-29 runner results: token-limit notes, table verdicts, legend, failures and the pending item.

Usage: py -3.15 record_runs.py <project_root>
"""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
SCRIPTS = ROOT / "scripts"
HEADER = "| Pasta | Fornecedor | Modelo | Interface | Raciocínio | Python do harness | Oficial | Turno 1 | Turno 2 | Turno 3 |"
OLD_LEGEND = ("Situação em 2026-11-29, conferida nos `grade.json`: 9 pastas corrigidas nos 3 turnos, 10 com script salvo "
              "ainda sem correção (`a corrigir`: falta rodar o runner) e 7 sem script (`pendente`).")
NEW_LEGEND = ("Situação em 2026-11-29, conferida nos `grade.json`: 19 pastas corrigidas e 7 sem script (`pendente`). "
              "Em duas pastas, o modelo bateu no limite de tokens e não gerou todos os scripts (`limite de tokens`): "
              "`librechat_gpt_6.2_astra_pro_xhigh` parou no turno 2 e `grok_cli_grok_4.7_xhigh`, no turno 1.")
FAILURES = """
**Falhas financeiras das pastas corrigidas em 2026-11-29** (valores em USD; detalhes em `scripts/<pasta>/runs/turnN/grade.json`)

- `opencode_cli_deepseek_4.1_flash_high`, turno 3: as variações de capital de giro saíram da diferença entre os balanços consolidados em USD (recebíveis −40,155,000.00, estoques −30,358,750.00, fornecedores +21,757,500.00, impostos +4,980,000.00), que inclui a variação cambial de conversão, e o efeito cambial no caixa virou resíduo. Operacional 341,064,970.00 (gabarito 353,499,060.00) e efeito cambial 23,209,467.30 (gabarito 10,775,377.30): a mesma diferença de 12,434,090.00 nas duas linhas. Capex, perda cambial não caixa e financiamento estão certos.
- `opencode_cli_nemotron_3_ultra_high`, turnos 1 a 3: no turno 1, os lucros acumulados de 2025 saíram como RE₀ − lucro + dividendos, com os sinais trocados, e o aporte do BR01 foi subtraído do capital (89,800,000.00; gabarito 110,200,000.00). O CTA, calculado como resíduo, absorveu a diferença, e a US01, que é em USD, ficou com CTA de −207,280,000.00. O CTA de 2024 saiu com o sinal invertido (`SIGN_CONVENTION`, que não conta). Os turnos 2 e 3 herdam esses erros e somam outros: a eliminação das vendas intercompany entrou no CPV com o sinal invertido (−2,025,900,800.00; gabarito −1,805,900,800.00), o que leva o lucro consolidado a 24,822,020.00 (gabarito 244,822,020.00). Na DFC, repete o atalho de capital de giro do DeepSeek e tira a dívida da diferença dos balanços em USD (−44,900,000.00; gabarito −54,300,000.00).
- O atalho do capital de giro é o mesmo do `turn3.py` oficial do GPT-5, que também tira a dívida da diferença dos balanços em USD e deixa a perda cambial do BR01 (1,228,800.00) fora do operacional.
"""
OLD_PENDING = ("Em 2026-11-29, 9 pastas estão corrigidas nos 3 turnos. Outras 10 têm script salvo e falta rodar o runner: "
               "`librechat_gpt_6.2_astra_pro_xhigh` (turnos 1 e 2), `codex_gpt_5.6_terra_xhigh`, `claude_code_opus_5.5_xhigh`, "
               "`claude_code_sonet_5.5_medium`, `claude_code_haiku_5.5_medium`, `agy_hydrogen_4_high`, `agy_flash_3.8_medium`, "
               "`grok_cli_grok_4.7_xhigh` (só o turno 1) e as duas `opencode_cli_*`.")
NEW_PENDING = ("Em 2026-11-29, 19 pastas estão corrigidas em todos os scripts que existem: 17 nos 3 turnos e 2 em que o modelo "
               "bateu no limite de tokens (`librechat_gpt_6.2_astra_pro_xhigh`, turnos 1 e 2; `grok_cli_grok_4.7_xhigh`, só o turno 1). "
               "Os 27 scripts corrigidos nesse dia rodaram com exit 0, sem alterar entradas e sem gravar fora de `output/`: "
               "24 `PASS` e 4 `FAIL_FINANCIAL` (`opencode_cli_deepseek_4.1_flash_high` no turno 3 e `opencode_cli_nemotron_3_ultra_high` nos 3 turnos).")
NOTES = {
    "librechat_gpt_6.2_astra_pro_xhigh": ("turn1.py and turn2.py are saved; turn3.py is not yet.",
                                          "turn1.py and turn2.py are saved and graded on 2026-11-29. turn3.py was not generated: the model hit its token limit (recorded by the user on 2026-11-29)."),
    "grok_cli_grok_4.7_xhigh": ("Only turn1.py is saved, without a transcript.",
                                "Only turn1.py was generated, graded on 2026-11-29; turn2.py and turn3.py were not, because the model hit its token limit (recorded by the user on 2026-11-29). There is no transcript."),
}


def status(folder, turn):
    """grade.json verdict; otherwise 'limite de tokens', 'a corrigir' or 'pendente'."""
    base = SCRIPTS / folder
    grade = base / "runs" / f"turn{turn}" / "grade.json"
    if grade.exists():
        return json.loads(grade.read_text(encoding="utf-8"))["verdict"]
    if (base / f"turn{turn}.py").exists():
        return "a corrigir"
    notes = json.loads((base / "meta.json").read_text(encoding="utf-8"))["notes"]
    return "limite de tokens" if "token limit" in notes else "pendente"


def replace_once(text, old, new, where):
    """Replace one exact occurrence; fail if it is missing or repeated."""
    count = text.count(old)
    assert count == 1, f"{where}: expected 1 match, found {count}: {old[:70]!r}"
    return text.replace(old, new)


def refresh_table(text):
    """Recompute the three verdict cells of every row from the runs and append the failures block after the table."""
    lines = text.split("\n")
    start = lines.index(HEADER) + 2
    end = start
    while lines[end].startswith("| `"):
        cells = [c.strip() for c in lines[end].strip("|").split("|")]
        folder = cells[0].strip("`")
        cells[-3:] = [status(folder, n) for n in (1, 2, 3)]
        lines[end] = "| " + " | ".join(cells) + " |"
        end += 1
    assert lines[end] == "", "table must end with a blank line"
    lines[end:end] = FAILURES.rstrip("\n").split("\n")
    return "\n".join(lines)


for folder, (old, new) in NOTES.items():
    path = SCRIPTS / folder / "meta.json"
    meta = json.loads(path.read_text(encoding="utf-8"))
    meta["notes"] = replace_once(meta["notes"], old, new, folder)
    path.write_bytes((json.dumps(meta, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    print("notes:", folder)

for name, pending in (("AGENTS.md", True), ("README.md", False)):
    path = ROOT / name
    text = path.read_bytes().decode("utf-8")
    assert "Falhas financeiras das pastas corrigidas em 2026-11-29" not in text, f"{name}: already recorded"
    text = replace_once(text, OLD_LEGEND, NEW_LEGEND, name)
    if pending:
        text = replace_once(text, OLD_PENDING, NEW_PENDING, name)
    text = refresh_table(text)
    path.write_bytes(text.encode("utf-8"))
    print("doc:", name)
