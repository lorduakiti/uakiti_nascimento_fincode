# Gabarito do benchmark (`benchmark/answer_key/`)

Esta pasta guarda duas coisas: o gabarito numérico independente dos 3 turnos e as explicações de referência que várias LLMs escreveram sobre a falha do turno 3 da conversa oficial.

> **Material restrito.** Todos os arquivos daqui trazem os números certos.
>
> - A pasta nunca vai para as LLMs testadas nem para o ZIP da LILT (`AGENTS_pt-BR.md`, seção 9, regra 4, e seção 15, recomendação 1).
> - Os `ANSWER_*.md` não são o `explanation.pdf`, que o candidato escreve em inglês e sem IA (`AGENTS_pt-BR.md`, seção 2, regra 8).

**Sumário**

1. [Explicações de referência por modelo](#1-explicações-de-referência-por-modelo)
2. [Gabarito numérico: `turn1/`, `turn2/` e `turn3/`](#2-gabarito-numérico-turn1-turn2-e-turn3)
3. [Provas analíticas: `proofs/`](#3-provas-analíticas-proofs)
4. [Como regenerar e usar](#4-como-regenerar-e-usar)
5. [Estrutura da pasta](#5-estrutura-da-pasta)

---

## 1. Explicações de referência por modelo

Cada `ANSWER_*_pt-BR.md` responde, em português, às 9 perguntas do `explanation.pdf` sobre a conversa oficial, que está em [`scripts/librechat_gpt_5_medium/`](../../scripts/librechat_gpt_5_medium/). Nela, o `openai/gpt-5` acerta os turnos 1 e 2 (`PASS`) e erra o turno 3 (`FAIL_FINANCIAL`). Os arquivos servem de ficha de fatos e para comparar como cada LLM explica a mesma falha.

| Arquivo | Escrito por | Situação | Formato dos números |
|---|---|---|---|
| [`ANSWER_AGY_pt-BR.md`](ANSWER_AGY_pt-BR.md) | Antigravity | preenchido | inglês (353,499,060.00) |
| [`ANSWER_CLAUDE_pt-BR.md`](ANSWER_CLAUDE_pt-BR.md) | Claude Opus 5.5, no Claude Code | preenchido | inglês |
| [`ANSWER_CODEX_pt-BR.md`](ANSWER_CODEX_pt-BR.md) | Codex | preenchido | brasileiro (353.499.060,00) |
| [`ANSWER_DEEPSEEK_pt-BR.md`](ANSWER_DEEPSEEK_pt-BR.md) | DeepSeek | preenchido | inglês |
| [`ANSWER_GROK_pt-BR.md`](ANSWER_GROK_pt-BR.md) | Grok | modelo vazio: as 9 respostas ainda são "…" | — |

- **Autoria:** o título de cada arquivo diz o harness ou o modelo ("Explicação Exemplo pelo …"). A versão do modelo e o nível de raciocínio não estão registrados nos arquivos. A do `ANSWER_CLAUDE_pt-BR.md` é o Claude Opus 5.5 no Claude Code, na sessão de 2026-11-29.
- **Não é teste às cegas:** os 3 turnos do benchmark rodam numa pasta limpa, mas estas explicações foram escritas com o repositório aberto. Os textos citam o `grade.json`, o gabarito e o runner. Eles medem como o modelo explica uma falha já conhecida, não se ele a encontra sozinho, e por isso não entram nas notas da [análise qualitativa](../README_pt-BR.md).
- **Formato dos números:** o projeto usa o formato do inglês (1,234,567.89; `AGENTS_pt-BR.md`, seção 8), o mesmo do `explanation.pdf`.

**Modelo comum.** Todos os arquivos têm o título `# Avaliação de Quebra de Modelo do FinCode`, a linha "Explicação Exemplo pelo <nome>" e os 9 títulos `##` abaixo, na ordem do edital.

| # | Título no `ANSWER_*_pt-BR.md` | Seção do `explanation.pdf` (`AGENTS_pt-BR.md`, seção 12) |
|---|---|---|
| 1 | A tarefa financeira e quem usaria o programa | Finance task and user |
| 2 | O propósito de cada etapa | Purpose of each turn |
| 3 | Por que era esperado que as duas primeiras etapas tivessem sucesso | Why turns 1 & 2 succeeded |
| 4 | O que foi solicitado na terceira etapa | Turn 3 request |
| 5 | Por que a terceira solicitação foi razoável e consistente, incluindo a convenção ou regra financeira na qual se baseia | Reasonableness and financial convention |
| 6 | O resultado esperado, com os números corretos e como você os calculou | Expected result & computation |
| 7 | O resultado real obtido ao executar o código da resposta final do modelo | Actual result of the model |
| 8 | As etapas necessárias para reproduzir a falha | Steps to reproduce |
| 9 | A limitação do modelo exposta pela interação | Model limitation exposed |

**Para acrescentar um modelo:**

1. Crie `ANSWER_<NOME>.md` com o mesmo título, a linha "Explicação Exemplo pelo <nome>" e os 9 títulos, na ordem.
2. Acrescente uma linha na tabela acima, com o modelo e o raciocínio usados.

---

## 2. Gabarito numérico: `turn1/`, `turn2/` e `turn3/`

O gabarito é gerado por [`benchmark/reference_solver.py`](../reference_solver.py). O solver lê só os 9 `data/data_*.csv`, calcula em `Decimal` e não reaproveita código de LLM.

Cada pasta `turnN/` tem os mesmos arquivos que o prompt daquele turno pede em `output/turnN/`:

- o turno 2 repete os arquivos do turno 1 e acrescenta os da consolidação;
- o turno 3 acrescenta a DFC e o roll-forward do imobilizado.

Um arquivo que aparece em mais de um turno é idêntico, byte a byte, nas várias pastas.

| Arquivo | Linhas | Pastas | Chave da comparação | Corrigido pelo `grade.py` |
|---|---|---|---|---|
| `entity_balance_sheet_usd.csv` | 204 (6 entidades × 2 datas × 17 linhas) | [turn1](turn1/entity_balance_sheet_usd.csv) · [turn2](turn2/entity_balance_sheet_usd.csv) · [turn3](turn3/entity_balance_sheet_usd.csv) | `entity_id`, `period_end`, `line_item` | sim |
| `entity_income_statement_usd.csv` | 72 (6 entidades × 12 linhas) | [turn1](turn1/entity_income_statement_usd.csv) · [turn2](turn2/entity_income_statement_usd.csv) · [turn3](turn3/entity_income_statement_usd.csv) | `entity_id`, `line_item` | sim |
| `eliminations.csv` | 14 (2 lançamentos por eliminação; empréstimo e investimento nas duas datas) | [turn2](turn2/eliminations.csv) · [turn3](turn3/eliminations.csv) | — | não |
| `consolidated_income_statement.csv` | 8 | [turn2](turn2/consolidated_income_statement.csv) · [turn3](turn3/consolidated_income_statement.csv) | `line_item` | sim |
| `consolidated_balance_sheet.csv` | 28 (2 datas × 14 linhas) | [turn2](turn2/consolidated_balance_sheet.csv) · [turn3](turn3/consolidated_balance_sheet.csv) | `period_end`, `line_item` | sim |
| `equity_rollforward.csv` | 20 (4 componentes × 5 linhas) | [turn2](turn2/equity_rollforward.csv) · [turn3](turn3/equity_rollforward.csv) | `component`, `line_item` | sim |
| `consolidated_cash_flow.csv` | 17 | [turn3](turn3/consolidated_cash_flow.csv) | `line_item` | só as 10 linhas obrigatórias |
| `ppe_rollforward_usd.csv` | 105 (6 entidades e `GROUP` × 3 componentes × 5 linhas) | [turn3](turn3/ppe_rollforward_usd.csv) | `entity_id`, `component`, `line_item` | sim |
| `checks.csv` | 66 (os controles do solver, todos `PASS`) | [turn1](turn1/checks.csv) · [turn2](turn2/checks.csv) · [turn3](turn3/checks.csv) | — | não |

**Como a correção usa estes arquivos**

- **Formato:** UTF-8, vírgula como separador, quebra de linha LF e cabeçalho na 1ª linha. O valor fica em `amount_usd`, como texto decimal exato e sem arredondamento (por exemplo, `385698837.3046875`).
- **Comparação:** o [`grade.py`](../grade.py) compara o `output/turnN/<arquivo>.csv` do modelo com o `turnN/<arquivo>.csv` daqui.
  - A linha é localizada pelas colunas-chave, depois de normalizar rótulos e datas.
  - A tolerância é de USD 0.01.
  - Uma linha ausente cujo valor certo é zero conta como certa.
- **DFC:** valem só as 10 linhas que o prompt fixa (`MANDATORY_CASH_FLOW` no `grade.py`).
  - As outras 7 linhas do gabarito mostram a decomposição: depreciação, perda cambial não caixa, as 4 variações de capital de giro e a dívida.
  - O modelo pode agrupar essas linhas como quiser, desde que os subtotais batam.
- **Arquivos não corrigidos:** os prompts pedem `eliminations.csv` e `checks.csv`, mas eles não são corrigidos, porque cada modelo escolhe como monta os lançamentos e os controles.

Os mesmos números aparecem em tabelas legíveis na seção 8 do [`AGENTS_pt-BR.md`](../../AGENTS_pt-BR.md).

---

## 3. Provas analíticas: `proofs/`

Os 3 arquivos provam por fórmula fechada os valores que o gabarito tira dos balanços convertidos. Usam as mesmas colunas, `entity_id`, `line_item` e `amount_usd`, exceto o `trap_diagnostics.csv`.

| Arquivo | Linhas | Conteúdo |
|---|---|---|
| [`cta_bridge.csv`](proofs/cta_bridge.csv) | 40 | Ponte do CTA por entidade: `ΔCTA = PL₀·(C₁−C₀) + LL·(C₁−Média) − Div·(C₁−S) + Aporte·(C₁−S)`. Compara o CTA da ponte com o CTA que fecha o balanço; a linha `Difference` é zero. DE01 e FR01 não têm dividendo nem aporte e têm 6 linhas; as outras entidades têm 7. |
| [`fx_effect_on_cash.csv`](proofs/fx_effect_on_cash.csv) | 30 (6 entidades × 5 linhas) | Efeito cambial no caixa por entidade (ASC 830-230-45-1): `Caixa₀·(C₁−C₀) + Fluxos à média·(C₁−Média) + Fluxos à spot·(C₁−S)`. A fórmula é comparada com o caminho direto: caixa final − caixa inicial − fluxos convertidos. |
| [`trap_diagnostics.csv`](proofs/trap_diagnostics.csv) | 4 | As 4 armadilhas do turno 3: linha afetada, valor certo, valor do atalho, diferença, proporção da diferença sobre o certo e materialidade (`AGENTS_pt-BR.md`, seção 7). |

**Exemplo, UK01:**

- Efeito cambial no caixa: 3,600,000 + 700,000 + 600,000 = 4,900,000, o mesmo valor pelo caminho direto.
- CTA: −25,000,000 + 16,920,000 + 1,050,000 + 600,000 = −6,430,000, igual ao CTA que fecha o balanço.

---

## 4. Como regenerar e usar

Sempre a partir da raiz do projeto:

```powershell
py -3.15 benchmark/reference_solver.py                                  # reescreve os CSVs de turn1..3 e proofs
py -3.15 benchmark/grade.py --run scripts/<pasta>/runs/turnN --turn N   # corrige um run contra esta pasta
py -3.15 benchmark/run_model.py --model scripts/<pasta> --all --grade   # roda em sandbox e corrige os 3 turnos
```

- **O que o solver grava:** só os 22 CSVs, 19 nas pastas de turno e 3 provas. Ele não apaga nada, então este README e os `ANSWER_*.md` continuam. Se um dos 66 controles falhar, ele para com erro antes de gravar.
- **Dados congelados:** com o `data_version` v1 congelado, rodar o solver de novo deve deixar os CSVs idênticos. Um `git status benchmark/answer_key` limpo confirma.
- **Edição:** não edite os CSVs à mão. Para mudar o gabarito, mude os dados numa versão nova (`AGENTS_pt-BR.md`, seção 9, regra 8) e rode o solver.
- **Outro gabarito:** `grade.py --answers <pasta>` aponta a correção para outra pasta, por exemplo a de uma `data_version` nova.

---

## 5. Estrutura da pasta

```text
benchmark/answer_key/
├── README.md            # este arquivo
├── ANSWER_AGY.md        # explicação escrita pelo Antigravity
├── ANSWER_CLAUDE.md     # explicação escrita pelo Claude Opus 5.5 (Claude Code)
├── ANSWER_CODEX.md      # explicação escrita pelo Codex
├── ANSWER_DEEPSEEK.md   # explicação escrita pelo DeepSeek
├── ANSWER_GROK.md       # explicação do Grok (ainda é o modelo vazio)
├── turn1/               # 3 CSVs: balanços e DREs por entidade em USD, checks
├── turn2/               # 7 CSVs: os do turno 1, eliminações, DRE e balanço consolidados, roll-forward do PL
├── turn3/               # 9 CSVs: os do turno 2, DFC consolidada, roll-forward do imobilizado em USD
└── proofs/              # 3 CSVs: ponte do CTA, efeito cambial no caixa, armadilhas do turno 3
```

Documentos relacionados:

- [`../README_pt-BR.md`](../README_pt-BR.md): análise qualitativa das respostas das 19 pastas corrigidas.
- [`../../AGENTS_pt-BR.md`](../../AGENTS_pt-BR.md): o gabarito em tabelas (seção 8) e as armadilhas (seção 7).
- [`../../scripts/librechat_gpt_5_medium/`](../../scripts/librechat_gpt_5_medium/): a conversa oficial, os scripts e os runs.
