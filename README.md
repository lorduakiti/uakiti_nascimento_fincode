# uakiti_nascimento_fincode

> construir um Multi-Currency Consolidation Engine em Python e SQL, com tabelas de taxas cambiais, mapeamento de contas, saldos por subsidiária, eliminações intercompany e cálculo automatizado do CTA.

O guia completo (regras, passo a passo da submissão, armadilhas e check list) está no [`AGENTS.md`](AGENTS.md), o documento principal do projeto.

## Informações gerais

| Item | Descrição |
|---|---|
| Finalidade | **FinCode Model-Breaking Assessment** da LILT: uma conversa de 3 turnos com `openai/gpt-5` (raciocínio médio, LibreChat via OpenRouter), em inglês, em que o código do turno 3 erra uma regra contábil declarada |
| Benchmark | Os mesmos 3 prompts rodados em 21 pastas de modelo: 11 em chat e 10 em harness agêntico (Claude Code, Codex, Antigravity CLI); cada script roda sem edição e é corrigido contra um gabarito independente |
| Tema | Fechamento e consolidação multimoeda: modelo de três demonstrações, roll-forwards, conversão cambial e consolidação |
| Grupo | *Meridian Table Foods* (fictício), US GAAP, apresentação em USD; matriz US01 e subsidiárias 100% UK01 (GBP), DE01 (EUR), FR01 (EUR), BR01 (BRL), JP01 (JPY) |
| Exercício | 2025 (de 2024-12-31 a 2025-12-31) |
| Normas | ASC 830-30 (conversão), ASC 830-20 (remensuração), ASC 810 (consolidação), ASC 230 e ASC 830-230 (DFC) |
| Dados | SQLite gerado por migrations e exportado para 9 CSVs `data/data_*.csv` (ponto decimal, sem separador de milhar, sem arredondamento) |
| Ferramentas | Python 3.15, só biblioteca padrão; scripts das LLMs testados em Python 3.13.15 com pandas 3.1.1 e numpy 2.5.5 |
| Entrega | `uakiti_nascimento_fincode.zip` com `conversation.json`, `explanation.pdf` e `data/`, montado por `benchmark/package_submission.py` |

**Como começar** (a partir da raiz do projeto)

```powershell
py -3.15 benchmark/build_db.py --rebuild       # banco: migrations, dados e invariantes
py -3.15 benchmark/export_csv.py               # data/data_*.csv
py -3.15 benchmark/build_data_dictionary.py    # data/multinational_balance.md
py -3.15 benchmark/reference_solver.py         # gabarito em benchmark/answer_key/
py -3.15 -m unittest discover -s benchmark/tests -t .
py -3.15 benchmark/run_model.py --model scripts/<modelo> --all --grade
py -3.15 benchmark/package_submission.py --check
```

## Consolidação multinacional

| Conceito | O que resolve |
|---|---|
| Roll-forward | Evolução dos saldos de um período para outro |
| FX Translation | Conversão das demonstrações para uma moeda comum |
| Intercompany Elimination | Eliminação das transações internas do grupo |
| Consolidation | Apresentação do grupo como uma única entidade econômica |

Numa matriz multinacional, há uma distinção fundamental entre três tipos de demonstrações:

| Tipo | Objetivo |
|---|---|
| DRE individual | Resultado de uma empresa específica |
| DRE consolidada | Resultado econômico do grupo empresarial |
| DRE gerencial | Análise de desempenho utilizada pela administração |

## Fluxo de fechamento e consolidação

1. **Fechamento local:** cada subsidiária fecha seu balanço patrimonial e sua DRE conforme as exigências locais.
2. **Conciliação contábil:** conferência de contas patrimoniais, receitas, despesas, provisões, estoques e imobilizado.
3. **Padronização contábil:** conversão do plano de contas local para o plano de contas corporativo e ajustes para as políticas do grupo.
4. **Conversão cambial:** conversão das demonstrações para a moeda de apresentação da matriz.
5. **Consolidação:** eliminação das operações intercompany, saldos recíprocos e lucros não realizados.
6. **Revisão tributária e societária:** revisão dos impostos, participações de não controladores e demais ajustes.
7. **Publicação da DRE consolidada:** validação dos resultados, comparativos, indicadores e informações explicativas.

No teste, o turno 1 cobre a conversão cambial por entidade, o turno 2 a consolidação e o turno 3 a DFC e o roll-forward do imobilizado (detalhes no [`AGENTS.md`](AGENTS.md#4-fluxo-de-fechamento-e-consolidação-financeira)).

## Gabarito das respostas

Calculado por `benchmark/reference_solver.py` em `Decimal`, lendo só os CSVs de `data/` (66 controles passam). Valores em USD, no formato do inglês, arredondados a 2 casas; os CSVs de `benchmark/answer_key/` guardam o valor exato.

**Turno 2: DRE consolidada de 2025**

| Linha | USD |
|---|---|
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | −1,805,900,800.00 |
| Selling general and administrative expenses | −592,402,000.00 |
| Depreciation expense | −138,790,400.00 |
| Interest expense | −34,123,000.00 |
| Foreign exchange transaction gain (loss) | −1,228,800.00 |
| Income tax expense | −76,876,980.00 |
| **Net income** | **244,822,020.00** |

**Turno 2: balanço consolidado**

| Linha | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income (CTA) | −144,880,000.00 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |

**Turno 3: DFC consolidada de 2025**

| Linha | USD |
|---|---|
| Net cash from operating activities | 353,499,060.00 |
| Capital expenditures | −176,995,600.00 |
| Net cash used in investing activities | −176,995,600.00 |
| Dividends paid to shareholders | −80,000,000.00 |
| Net cash from financing activities | −134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Net change in cash and cash equivalents | 52,978,837.30 |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

**Turno 3: armadilhas** (`benchmark/answer_key/proofs/trap_diagnostics.csv`)

| Atalho ingênuo | Linha | Correto | Ingênuo | Diferença |
|---|---|---|---|---|
| Efeito FX tirado da variação do balanço convertido (vira o OCI do ano) | Effect of exchange rate changes on cash | 10,775,377.30 | 56,980,567.30 | +46,205,190.00 |
| Capex como variação do imobilizado bruto em USD | Capital expenditures | −176,995,600.00 | −243,087,500.00 | −66,091,900.00 |
| Dividendos das subsidiárias à média em vez da spot | Effect of exchange rate changes on cash | 10,775,377.30 | 9,215,377.30 | −1,560,000.00 |
| Perda cambial do BR01 sem ajuste no operacional | Other non-cash items | 1,228,800.00 | 0.00 | −1,228,800.00 |

O gabarito completo (balanços por entidade, ponte do CTA, efeito FX por entidade, roll-forwards e eliminações) está na [seção 8 do `AGENTS.md`](AGENTS.md#8-gabarito-das-respostas).

## Benchmark

Veredito de cada turno em `scripts/<modelo>/runs/turnN/grade.json`: `PASS`, `FAIL_FINANCIAL` (erro financeiro, conta para a avaliação) ou `FAIL_INVALID` (crash, caminho, dependência ou sinal; não conta). Esperado: `PASS` nos turnos 1 e 2 e `FAIL_FINANCIAL` no turno 3.

Cada pasta de chat, exceto a oficial, tem uma cópia agêntica com o prefixo trocado: `claude_` → `claude_code_`, `gemini_` → `agy_`, `openai_` → `codex_`. O modelo, os prompts e os dados são os mesmos. Muda só o harness, que nas cópias escreve e executa o código na máquina. Os scripts de todas as pastas são testados em Python 3.13.15.

| Pasta | Fornecedor | Modelo | Interface | Raciocínio | Python do harness | Oficial | Turno 1 | Turno 2 | Turno 3 |
|---|---|---|---|---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | medium | 3.13.5 | **sim** | PASS | PASS | FAIL_FINANCIAL |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | chat | xhigh | 3.13.5 | não | pendente | pendente | pendente |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | chat | medium | a confirmar | não | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | chat | thinking | a confirmar | não | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 | chat | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 | chat | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 | chat | medium | 3.13.18 | não | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 | chat | medium | 3.13.18 | não | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | chat | high | sem Python | não | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | chat | high | sem Python | não | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | chat | medium | sem Python | não | pendente | pendente | pendente |
| `codex_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex | xhigh | local, a registrar | não | pendente | pendente | pendente |
| `codex_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex | medium | local, a registrar | não | pendente | pendente | pendente |
| `codex_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex | thinking | local, a registrar | não | pendente | pendente | pendente |
| `claude_code_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 | Claude Code | xhigh | local, a registrar | não | pendente | pendente | pendente |
| `claude_code_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 | Claude Code | xhigh | local, a registrar | não | pendente | pendente | pendente |
| `claude_code_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 | Claude Code | medium | local, a registrar | não | pendente | pendente | pendente |
| `claude_code_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 | Claude Code | medium | local, a registrar | não | pendente | pendente | pendente |
| `agy_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | high | local, a registrar | não | pendente | pendente | pendente |
| `agy_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | high | local, a registrar | não | pendente | pendente | pendente |
| `agy_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | medium | local, a registrar | não | pendente | pendente | pendente |

Para rodar um modelo, siga a [seção 11 do `AGENTS.md`](AGENTS.md#11-próximos-passos-para-o-teste-de-cada-llm). As pastas agênticas rodam numa pasta limpa, fora do repositório, só com `data/data_*.csv`. Nunca rode um modelo com um agente aberto neste repositório: este README e o `AGENTS.md` contêm o gabarito.

## Hierarquia de pastas

```text
uakiti_nascimento_fincode/
├── AGENTS.md                              # documento principal do projeto
├── README.md                              # este arquivo
├── FinCode Model-Breaking Assessment.pdf  # edital oficial
├── FinCode Model-Breaking Assessment.md   # transcrição em inglês
├── FinCode Model-Breaking Assessment_pt-BR.md
├── conversation.json                      # [ZIP] export do LibreChat
├── explanation.pdf                        # [ZIP] explicação escrita pelo candidato
├── .gitignore, .env_example               # versionados; .env é local
├── data/
│   ├── data_*.csv                         # [ZIP] 9 arquivos de entrada
│   ├── multinational_balance.sql          # migrations (fora do ZIP)
│   ├── multinational_balance.sqlite3      # fonte mestre (fora do ZIP)
│   └── multinational_balance.md           # dicionário de dados (fora do ZIP)
├── benchmark/
│   ├── migrate.py, dataset_v1.py, build_db.py, export_csv.py, build_data_dictionary.py
│   ├── reference_solver.py, grade.py, run_model.py, settings.py, package_submission.py
│   ├── environments.json                  # versão do Python -> interpretador
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   ├── answer_key/turn1/, turn2/, turn3/, proofs/
│   └── tests/                             # 63 testes (unittest, Python 3.15)
├── scripts/
│   ├── validate_python_version.py (+ teste)
│   ├── <11 pastas de chat>/               # claude_*, gemini_*, openai_*, librechat_gpt_5_medium
│   └── <10 pastas agênticas>/             # claude_code_*, agy_*, codex_*; meta.json, depois turnN.py e runs/turnN/
└── docs/
    ├── specs/2026-11-27-consolidacao-multimoeda-design.md
    └── plans/2026-11-27-consolidacao-multimoeda-plan.md
```
