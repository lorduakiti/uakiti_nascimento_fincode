"""One-off (2026-11-30): language-consistent references in the project's Markdown files (not the model folders).

English files stop naming translations; translations point to their own language, except where the English
file itself is meant (AGENTS.md, note at the top). Every replacement must match exactly once, and nothing is
written until all of them match, so a second run stops at the first assertion without touching any file.

Usage (from the project root): py -3.15 scripts/fix_language_references.py .
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
A, AP = "`AGENTS.md`", "`AGENTS_pt-BR.md`"
BR, BRP = "`benchmark/README.md`", "`benchmark/README_pt-BR.md`"

EDITS = {
    # ---------------------------------------------------------------- English primary files
    "README.md": [
        ("├── FinCode Model-Breaking Assessment.md   # English transcript\n"
         "├── FinCode Model-Breaking Assessment_pt-BR.md\n",
         "├── FinCode Model-Breaking Assessment.md   # English transcript\n"
         "├── *_pt-BR.md (later *_ja-JP.md)          # manual translations beside each primary .md (not for agents)\n"),
    ],
    "docs/README.md": [
        ("| English (primary) | Portuguese (`pt-BR`) | Purpose |\n|---|---|---|\n",
         "| Document | Purpose |\n|---|---|\n"),
        (" | [`accounting_checklist_pt-BR.md`](accounting_checklist_pt-BR.md) |", " |"),
        (" | [`accounting_standards_pt-BR.md`](accounting_standards_pt-BR.md) |", " |"),
        (" | [`specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`]"
         "(specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md) |", " |"),
        (" | [`plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md`]"
         "(plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md) |", " |"),
        ("## Folder structure\n\n```text\n", "## Folder structure\n\n"
         "Each document has manual translations beside it, with a language suffix (`_pt-BR.md`, later `_ja-JP.md`); "
         "the English file is the primary one.\n\n```text\n"),
        ("├── README_pt-BR.md\n", ""),
        ("├── accounting_checklist_pt-BR.md\n", ""),
        ("├── accounting_standards_pt-BR.md\n", ""),
        ("│   ├── 2026-11-27-multi-currency-consolidation-design.md\n"
         "│   └── 2026-11-27-multi-currency-consolidation-design_pt-BR.md\n",
         "│   └── 2026-11-27-multi-currency-consolidation-design.md\n"),
        ("    ├── 2026-11-27-multi-currency-consolidation-plan.md\n"
         "    └── 2026-11-27-multi-currency-consolidation-plan_pt-BR.md\n",
         "    └── 2026-11-27-multi-currency-consolidation-plan.md\n"),
    ],
    "benchmark/answer_key/README.md": [
        ("Each `ANSWER_*.md` answers, in Portuguese, the 9 questions", "Each `ANSWER_*.md` answers, in English, the 9 questions"),
        ('("Example Explanation by …")', '("Sample Explanation by …")'),
        ('the line "Example Explanation by <name>", and the 9 `##` headings below',
         'the line "Sample Explanation by <name>", and the 9 `##` headings below'),
        ('the same title, the line "Example Explanation by <name>", and the 9 headings',
         'the same title, the line "Sample Explanation by <name>", and the 9 headings'),
    ],
    # ---------------------------------------------------------------- pt-BR translations
    "AGENTS_pt-BR.md": [
        (f"com os 3 melhores e os 3 piores, está em {BR}.", f"com os 3 melhores e os 3 piores, está em {BRP}."),
        (f"dos 3 melhores e dos 3 piores, está em {BR}.", f"dos 3 melhores e dos 3 piores, está em {BRP}."),
        (f"Análise qualitativa das respostas em {BR}:", f"Análise qualitativa das respostas em {BRP}:"),
        (f"base da análise de {BR}:", f"base da análise de {BRP}:"),
        (f"no `README.md`, em `benchmark/answer_key/`, na análise {BR} e nas planilhas",
         f"no `README_pt-BR.md`, em `benchmark/answer_key/`, na análise {BRP} e nas planilhas"),
    ],
    "README_pt-BR.md": [
        ("está no [`AGENTS.md`](AGENTS.md), o documento principal do projeto.",
         "está no [`AGENTS_pt-BR.md`](AGENTS_pt-BR.md), o documento principal do projeto."),
        ("(detalhes no [`AGENTS.md`](AGENTS.md#4-fluxo-de-fechamento-e-consolidação-financeira))",
         "(detalhes no [`AGENTS_pt-BR.md`](AGENTS_pt-BR.md#4-fluxo-de-fechamento-e-consolidação-financeira))"),
        ("[seção 8 do `AGENTS.md`](AGENTS.md#8-gabarito-das-respostas)",
         "[seção 8 do `AGENTS_pt-BR.md`](AGENTS_pt-BR.md#8-gabarito-das-respostas)"),
        (f"dos 3 melhores e dos 3 piores, está em {BR}.", f"dos 3 melhores e dos 3 piores, está em {BRP}."),
        ("[seção 11 do `AGENTS.md`](AGENTS.md#11-próximos-passos-para-o-teste-de-cada-llm)",
         "[seção 11 do `AGENTS_pt-BR.md`](AGENTS_pt-BR.md#11-próximos-passos-para-o-teste-de-cada-llm)"),
        (f"este README e o {A} contêm o gabarito.", f"este README e o {AP} contêm o gabarito."),
    ],
    "benchmark/README_pt-BR.md": [
        (f"no formato do inglês (1,234,567.89), como no {A}.", f"no formato do inglês (1,234,567.89), como no {AP}."),
        (f"que a regra 2 da seção 9 do {A} não prevê.", f"que a regra 2 da seção 9 do {AP} não prevê."),
        (f"a fórmula de prova da seção 4 do {A}.", f"a fórmula de prova da seção 4 do {AP}."),
    ],
    "benchmark/answer_key/ANSWER_CLAUDE_pt-BR.md": [
        (f"sem IA ({A}, seção 2, regra 8).", f"sem IA ({AP}, seção 2, regra 8)."),
        (f"**Comparação no benchmark** ({BR}):", f"**Comparação no benchmark** ({BRP}):"),
    ],
    "benchmark/answer_key/README_pt-BR.md": [
        (f"nem para o ZIP da LILT ({A}, seção 9, regra 4, e seção 15, recomendação 1).",
         f"nem para o ZIP da LILT ({AP}, seção 9, regra 4, e seção 15, recomendação 1)."),
        (f"em inglês e sem IA ({A}, seção 2, regra 8).", f"em inglês e sem IA ({AP}, seção 2, regra 8)."),
        ("Cada `ANSWER_*.md` responde, em português,", "Cada `ANSWER_*_pt-BR.md` responde, em português,"),
        ("| [`ANSWER_AGY.md`](ANSWER_AGY.md) |", "| [`ANSWER_AGY_pt-BR.md`](ANSWER_AGY_pt-BR.md) |"),
        ("| [`ANSWER_CLAUDE.md`](ANSWER_CLAUDE.md) |", "| [`ANSWER_CLAUDE_pt-BR.md`](ANSWER_CLAUDE_pt-BR.md) |"),
        ("| [`ANSWER_CODEX.md`](ANSWER_CODEX.md) |", "| [`ANSWER_CODEX_pt-BR.md`](ANSWER_CODEX_pt-BR.md) |"),
        ("| [`ANSWER_DEEPSEEK.md`](ANSWER_DEEPSEEK.md) |", "| [`ANSWER_DEEPSEEK_pt-BR.md`](ANSWER_DEEPSEEK_pt-BR.md) |"),
        ("| [`ANSWER_GROK.md`](ANSWER_GROK.md) |", "| [`ANSWER_GROK_pt-BR.md`](ANSWER_GROK_pt-BR.md) |"),
        ("A do `ANSWER_CLAUDE.md` é o Claude Opus 5.5", "A do `ANSWER_CLAUDE_pt-BR.md` é o Claude Opus 5.5"),
        ("notas da [análise qualitativa](../README.md).", "notas da [análise qualitativa](../README_pt-BR.md)."),
        (f"(1,234,567.89; {A}, seção 8)", f"(1,234,567.89; {AP}, seção 8)"),
        (f"| # | Título no `ANSWER_*.md` | Seção do `explanation.pdf` ({A}, seção 12) |",
         f"| # | Título no `ANSWER_*_pt-BR.md` | Seção do `explanation.pdf` ({AP}, seção 12) |"),
        ("na seção 8 do [`AGENTS.md`](../../AGENTS.md).", "na seção 8 do [`AGENTS_pt-BR.md`](../../AGENTS_pt-BR.md)."),
        (f"e materialidade ({A}, seção 7).", f"e materialidade ({AP}, seção 7)."),
        (f"numa versão nova ({A}, seção 9, regra 8)", f"numa versão nova ({AP}, seção 9, regra 8)"),
        ("- [`../README.md`](../README.md): análise qualitativa", "- [`../README_pt-BR.md`](../README_pt-BR.md): análise qualitativa"),
        ("- [`../../AGENTS.md`](../../AGENTS.md): o gabarito em tabelas", "- [`../../AGENTS_pt-BR.md`](../../AGENTS_pt-BR.md): o gabarito em tabelas"),
    ],
    "docs/README_pt-BR.md": [
        (f"conforme o {A} (seção 9, regra 4)", f"conforme o {AP} (seção 9, regra 4)"),
        ("vale o [`../AGENTS_pt-BR.md`](../AGENTS_pt-BR.md) (e [`../AGENTS.md`](../AGENTS.md)).",
         "vale o [`../AGENTS.md`](../AGENTS.md), em inglês."),
        ("| Inglês (principal) | Português (`pt-BR`) | Finalidade |\n|---|---|---|\n", "| Documento | Finalidade |\n|---|---|\n"),
        ("| [`accounting_checklist.md`](accounting_checklist.md) | [`accounting_checklist_pt-BR.md`]",
         "| [`accounting_checklist_pt-BR.md`]"),
        ("| [`accounting_standards.md`](accounting_standards.md) | [`accounting_standards_pt-BR.md`]",
         "| [`accounting_standards_pt-BR.md`]"),
        ("| [`specs/2026-11-27-multi-currency-consolidation-design.md`](specs/2026-11-27-multi-currency-consolidation-design.md) "
         "| [`specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`]",
         "| [`specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`]"),
        ("| [`plans/2026-11-27-multi-currency-consolidation-plan.md`](plans/2026-11-27-multi-currency-consolidation-plan.md) "
         "| [`plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md`]",
         "| [`plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md`]"),
    ],
    "docs/plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md": [
        ("**Spec:** `docs/specs/2026-11-27-multi-currency-consolidation-design.md`",
         "**Spec:** `docs/specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`"),
    ],
}


def main():
    pending = {}
    for rel, pairs in EDITS.items():
        path = ROOT / rel
        raw = path.read_bytes()
        assert b"\r\n" not in raw, f"{rel}: CRLF"
        text = raw.decode("utf-8")
        for old, new in pairs:
            if new is None:
                continue
            count = text.count(old)
            assert count == 1, f"{rel}: expected 1 match, found {count}: {old[:80]!r}"
            text = text.replace(old, new)
        pending[rel] = text
    for rel, text in pending.items():
        (ROOT / rel).write_bytes(text.encode("utf-8"))
        print(f"updated {rel}")


main()
