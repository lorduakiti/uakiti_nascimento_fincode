# Documentação (`docs/`)

Esta pasta reúne a documentação técnica do projeto, o histórico de decisões e os materiais de referência contábil do `uakiti_nascimento_fincode`.

> **Regra de isolamento:** conforme o `AGENTS_pt-BR.md` (seção 9, regra 4) e as regras de empacotamento da submissão (seção 12), a pasta `docs/` nunca é exposta às LLMs testadas em harnesses agênticos e não entra em `uakiti_nascimento_fincode.zip`.
>
> Em caso de conflito entre documentos, vale o [`../AGENTS.md`](../AGENTS.md), em inglês.

## Documentos

| Documento | Finalidade |
|---|---|
| [`accounting_checklist_pt-BR.md`](accounting_checklist_pt-BR.md) | Checklist consolidado de 61 erros a evitar em 8 etapas do fechamento e consolidação multinacional, com notas técnicas, resumo do fluxo e fontes |
| [`accounting_standards_pt-BR.md`](accounting_standards_pt-BR.md) | Normas contábeis e regulatórias citadas no checklist, agrupadas por norma de origem (Brasil CPC/CVM, IFRS/IAS, US GAAP e outros GAAPs locais) |
| [`specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`](specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md) | Especificação de desenho do benchmark de fechamento e consolidação multimoeda v1 (grupo Meridian Table Foods, schema SQLite, exportação CSV, contrato de prompts, armadilhas do turno 3, gabarito/correção e protocolo de execução) |
| [`plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md`](plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md) | Plano de implementação (Tasks 1–8) cobrindo migrações, geração do dataset v1, exportação CSV, dicionário de dados, gabarito independente, corretor, runner isolado, prompts v1 e `meta.json` |

## Estrutura da pasta

```text
docs/
├── README.md
├── README_pt-BR.md
├── accounting_checklist.md
├── accounting_checklist_pt-BR.md
├── accounting_standards.md
├── accounting_standards_pt-BR.md
├── specs/
│   ├── 2026-11-27-multi-currency-consolidation-design.md
│   └── 2026-11-27-multi-currency-consolidation-design_pt-BR.md
└── plans/
    ├── 2026-11-27-multi-currency-consolidation-plan.md
    └── 2026-11-27-multi-currency-consolidation-plan_pt-BR.md
```

Documentos relacionados:

- [`../AGENTS_pt-BR.md`](../AGENTS_pt-BR.md): guia operacional principal consolidando as regras em vigor, gabarito, armadilhas e passo a passo.
- [`../README_pt-BR.md`](../README_pt-BR.md): visão geral do projeto, comandos iniciais e resumo do repositório.
