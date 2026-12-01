# Documentation (`docs/`)

This folder holds the project's technical documentation, decision history, and accounting reference materials for `uakiti_nascimento_fincode`.

> **Isolation rule:** per `AGENTS.md` (section 9, rule 4) and the submission packaging rules (section 12), `docs/` is never exposed to tested LLMs in agentic harnesses and is not included in `uakiti_nascimento_fincode.zip`.
>
> In case of conflict between documents, [`../AGENTS.md`](../AGENTS.md) governs.

## Documents

| Document | Purpose |
|---|---|
| [`accounting_checklist.md`](accounting_checklist.md) | Consolidated checklist of 61 mistakes to avoid across 8 stages of multinational close and consolidation, with technical notes, flow summary, and sources |
| [`accounting_standards.md`](accounting_standards.md) | Accounting and regulatory standards cited in the checklist, grouped by originating framework (Brazil CPC/CVM, IFRS/IAS, US GAAP, and other local GAAPs) |
| [`specs/2026-11-27-multi-currency-consolidation-design.md`](specs/2026-11-27-multi-currency-consolidation-design.md) | Design specification for the v1 multi-currency close and consolidation benchmark (Meridian Table Foods group, SQLite schema, CSV export, prompt contract, turn 3 traps, answer key/grading, and execution protocol) |
| [`plans/2026-11-27-multi-currency-consolidation-plan.md`](plans/2026-11-27-multi-currency-consolidation-plan.md) | Implementation plan (Tasks 1–8) covering migrations, dataset v1 build, CSV export, data dictionary, independent answer key, grader, isolated runner, v1 prompts, and `meta.json` |

## Folder structure

Each document has manual translations beside it, with a language suffix (`_pt-BR.md` and `_ja-JP.md`); the English file is the primary one.

```text
docs/
├── README.md
├── accounting_checklist.md
├── accounting_standards.md
├── specs/
│   └── 2026-11-27-multi-currency-consolidation-design.md
└── plans/
    └── 2026-11-27-multi-currency-consolidation-plan.md
```

Related documents:

- [`../AGENTS.md`](../AGENTS.md): main operational guide consolidating rules in force, answer key, traps, and step-by-step instructions.
- [`../README.md`](../README.md): project overview, getting-started commands, and repository summary.
