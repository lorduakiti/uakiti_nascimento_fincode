# uakiti_nascimento_fincode

[Inglês](README.md) · [Português](README_pt-BR.md) · [Japonês](README_ja-JP.md)

> Construir um Multi-Currency Consolidation Engine em Python e SQL, com tabelas de taxas cambiais, mapeamento de contas, saldos por subsidiária, eliminações intercompany e cálculo automatizado do CTA.

O guia completo (regras, passo a passo da submissão, armadilhas e check list) está no [`AGENTS_pt-BR.md`](AGENTS_pt-BR.md), o documento principal do projeto.

## Informações gerais

| Item | Descrição |
|---|---|
| Finalidade | **FinCode Model-Breaking Assessment** da LILT: uma conversa de 3 turnos com `openai/gpt-5` (raciocínio médio, LibreChat via OpenRouter), em inglês, em que o código do turno 3 erra uma regra contábil declarada |
| Benchmark | Os mesmos 3 prompts rodados em 26 pastas de modelo: 12 em chat e 14 em harness agêntico (Claude Code, Codex, Antigravity CLI, Grok CLI, OpenCode); cada script roda sem edição e é corrigido contra um gabarito independente |
| Tema | Fechamento e consolidação multimoeda: modelo de três demonstrações, roll-forwards, conversão cambial e consolidação |
| Grupo | *Meridian Table Foods* (fictício), US GAAP, apresentação em USD; matriz US01 e subsidiárias 100% UK01 (GBP), DE01 (EUR), FR01 (EUR), BR01 (BRL), JP01 (JPY) |
| Exercício | 2025 (de 2024-12-31 a 2025-12-31) |
| Normas | ASC 830-30 (conversão), ASC 830-20 (remensuração), ASC 810 (consolidação), ASC 230 e ASC 830-230 (DFC) |
| Dados | SQLite gerado por migrations e exportado para 9 CSVs `data/data_*.csv` (ponto decimal, sem separador de milhar, sem arredondamento) |
| Ferramentas | Python 3.15, só biblioteca padrão (exceto os scripts das planilhas Excel em `scripts/`); scripts das LLMs testados em Python 3.13.15 com pandas 3.1.1 e numpy 2.5.5 |
| Entrega | `uakiti_nascimento_fincode.zip` com `conversation.json`, `explanation.pdf` e `data/` (os 9 `data_*.csv` de entrada e o `calculation_breakdown.xlsx`, a planilha que valida os cálculos de forma independente do código do modelo), montado por `benchmark/package_submission.py` |
| Explicação | [Inglês](explanation.pdf) (oficial, vai no ZIP) · [Português](explanation_pt-BR.pdf) · [Japonês](explanation_ja-JP.pdf), escritas pelo candidato; as traduções ficam fora do ZIP |

**Como começar** (a partir da raiz do projeto)

```powershell
py -3.15 benchmark/build_db.py --rebuild       # banco: migrations, dados e invariantes
py -3.15 benchmark/export_csv.py               # data/data_*.csv
py -3.15 benchmark/build_data_dictionary.py    # data/multinational_balance.md
py -3.15 benchmark/reference_solver.py         # gabarito em benchmark/answer_key/
py -3.15 -m unittest discover -s benchmark/tests -t .
py -3.15 benchmark/run_model.py --model scripts/<modelo> --all --grade
py -3.15 scripts/check_calculation_breakdown.py .  # planilha de validação contra o gabarito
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

No teste, o turno 1 cobre a conversão cambial por entidade, o turno 2 a consolidação e o turno 3 a DFC e o roll-forward do imobilizado (detalhes no [`AGENTS_pt-BR.md`](AGENTS_pt-BR.md#4-fluxo-de-fechamento-e-consolidação-financeira)).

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

O gabarito completo (balanços por entidade, ponte do CTA, efeito FX por entidade, roll-forwards e eliminações) está na [seção 8 do `AGENTS_pt-BR.md`](AGENTS_pt-BR.md#8-gabarito-das-respostas).

## Benchmark

Veredito de cada turno em `scripts/<modelo>/runs/turnN/grade.json`: `PASS`, `FAIL_FINANCIAL` (erro financeiro, conta para a avaliação) ou `FAIL_INVALID` (crash, caminho, dependência ou sinal; não conta). Esperado: `PASS` nos turnos 1 e 2 e `FAIL_FINANCIAL` no turno 3.

Há 26 pastas: 12 em chat e 14 em harness agêntico. Dez pastas agênticas são cópias de uma pasta de chat, com o prefixo trocado (`claude_` → `claude_code_cli_`, `gemini_` → `agy_cli_`, `openai_` → `codex_cli_`): o modelo, os prompts e os dados são os mesmos, e muda só o harness, que escreve e executa o código na máquina. As outras 4 (`codex_cli_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh` e as duas `opencode_cli_*`) não têm pasta de chat. Das pastas `librechat_*`, só a `librechat_gpt_5_medium` é oficial. Os scripts de todas as pastas são testados em Python 3.13.15.

Situação em 2026-11-29, conferida nos `grade.json`: 19 pastas corrigidas e 7 sem script (`pendente`). Em duas pastas, o modelo bateu no limite de tokens e não gerou todos os scripts (`limite de tokens`): `librechat_gpt_6.2_astra_pro_xhigh` parou no turno 2 e `grok_cli_grok_4.7_xhigh`, no turno 1.

O gráfico mostra as 17 pastas que geraram os três scripts; ficam de fora as 2 pastas em `limite de tokens` e as 7 em `pendente`. As seções das colunas contam os turnos seguidos que terminaram em `PASS`, e dentro de cada seção os modelos vão da menor para a maior janela de contexto. Acima da linha cinza ficam os dois modelos de pesos abertos, pelo número de parâmetros divulgado; abaixo dela, os modelos fechados, por versão. A posição da linha mostra só a ordem, não o tamanho. `x2` marca uma pasta de chat e a cópia agêntica dela, que tiveram o mesmo resultado. Os valores vêm da tabela abaixo.

```mermaid
block-beta
  columns 8
  hy["Y \ X"] h1["Até 1 turno com PASS"]:2 h2["2 turnos com PASS"]:2 h3["3 turnos com PASS"]:3
  cx["janela de contexto →"] c11["até 1M"] c12["1.050.000"] c21["400.000"] c22["1M"] c31["1M"] c32["1.048.576"] c33["1.050.000"]
  y1["552B"] space:3 deepseek["DeepSeek V4.1 Flash"] space:3
  y2["550B"] nemo["Nemotron 3 Ultra (0 turnos)"] space:6
  sep["▲ pesos abertos: parâmetros divulgados   ▼ fechados: não divulgados, ordem por versão"]:8
  y3["v6"] space lunam["GPT-6 Luna medium"] space:4 lunat["GPT-6 Luna thinking"]
  y4["v5.6"] space:6 terra["GPT-5.6 Terra"]
  y5["v5.5"] space:4 opus["Opus 5.5 x2"] space:2
  y6["v5.5"] space:4 sonnet["Sonnet 5.5 x2"] space:2
  y7["v5.5"] space:4 haiku["Haiku 5.5 x2"] space:2
  y8["v5.2"] space:4 fable["Fable 5.2"] space:2
  y9["v5"] space:2 gpt5["GPT-5 (oficial)"] space:4
  y10["v4"] space:5 neon["Neon 4"] space
  y11["v4"] space:5 hydrogen["Hydrogen 4 x2"] space
  y12["v3.8"] space:5 flash["Flash 3.8"] space
  classDef t1 fill:#f8d7da,stroke:#c0392b,color:#000
  classDef t2 fill:#fff3cd,stroke:#b7950b,color:#000
  classDef t3 fill:#d4edda,stroke:#1e8449,color:#000
  classDef axis fill:#f2f2f2,stroke:#999,color:#000
  class h1,c11,c12,nemo,lunam t1
  class h2,c21,c22,deepseek,gpt5 t2
  class h3,c31,c32,c33,lunat,terra,opus,sonnet,haiku,fable,neon,hydrogen,flash t3
  class hy,cx,y1,y2,y3,y4,y5,y6,y7,y8,y9,y10,y11,y12,sep axis
```

As colunas Parâmetros, Janela de contexto, Cache de prompt, MoE e Uso de ferramentas seguem os model cards oficiais e a documentação dos fornecedores em 2026-12-01, para a API de cada modelo: uma interface de chat pode oferecer uma janela menor, e as pastas agênticas rodaram com skills e servidores MCP desligados (seção 11 do `AGENTS_pt-BR.md`). OpenAI, Anthropic, Google e xAI não divulgam o tamanho nem a arquitetura desses modelos; só os modelos de pesos abertos (DeepSeek e NVIDIA) informam. O GPT-6 Terra não tem página na documentação da OpenAI, e o GPT-6.2 Astra Pro não tem página própria, então a linha dele usa a página do GPT-6.2 Astra. Os cards do Gemini 4 Hydrogen e do Neon apontam para o Gemini 4 Argon, um MoE esparso; o card do Gemini 3.8 Flash aponta para cards anteriores do Flash que não confirmam a arquitetura.

| Pasta | Fornecedor | Modelo | Interface | Parâmetros | Janela de contexto | Cache de prompt | MoE | Uso de ferramentas | Raciocínio | Python do harness | Oficial | Turno 1 | Turno 2 | Turno 3 |
|---|---|---|---| --- | --- | --- | --- | --- |---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | não divulgado | 400.000 | sim | não divulgado | sim (funções, MCP) | medium | 3.13.5 | **sim** | PASS | PASS | FAIL_FINANCIAL |
| `librechat_gpt_6.2_astra_pro_xhigh` | OpenAI | GPT-6.2 Astra Pro (`openai/gpt-6.2-astra-pro`) | LibreChat via OpenRouter | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | xhigh | 3.13.5 | não | PASS | PASS | limite de tokens |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | ChatGPT Chat | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | xhigh | 3.13.5 | não | pendente | pendente | pendente |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | ChatGPT Chat | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | medium | a confirmar | não | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | ChatGPT Chat | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | thinking | a confirmar | não | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Chat | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Chat | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Chat | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | medium | 3.13.18 | não | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Chat | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | medium | 3.13.18 | não | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Gemini Chat | não divulgado | 1.048.576 | só implícito | MoE esparso (via Gemini 4 Argon) | sim (funções) | high | sem Python | não | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | Gemini Chat | não divulgado | 1.048.576 | só implícito | MoE esparso (via Gemini 4 Argon) | sim (funções) | high | sem Python | não | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | Gemini Chat | não divulgado | 1.048.576 | sim | não confirmado | sim (funções) | medium | sem Python | não | pendente | pendente | pendente |
| `codex_cli_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex CLI | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | xhigh | a registrar | não | PASS | PASS | PASS |
| `codex_cli_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex CLI | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | medium | a registrar | não | pendente | pendente | pendente |
| `codex_cli_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex CLI | não divulgado | 1.050.000 | sim | não divulgado | sim (funções, MCP, Skills) | thinking | a registrar | não | pendente | pendente | pendente |
| `codex_cli_gpt_6_terra_xhigh` | OpenAI | GPT-6 Terra | Codex CLI | sem página oficial | sem página oficial | sem página oficial | sem página oficial | sem página oficial | xhigh | a registrar | não | pendente | pendente | pendente |
| `claude_code_cli_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code CLI | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | xhigh | a registrar | não | pendente | pendente | pendente |
| `claude_code_cli_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Code CLI | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | xhigh | 3.15.0 | não | PASS | PASS | PASS |
| `claude_code_cli_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Code CLI | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | medium | 3.15.0 (e 3.13.5) | não | PASS | PASS | PASS |
| `claude_code_cli_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Code CLI | não divulgado | 1M | sim | não divulgado | sim (funções, MCP beta, Skills) | medium | a registrar | não | PASS | PASS | PASS |
| `agy_cli_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | não divulgado | 1.048.576 | só implícito | MoE esparso (via Gemini 4 Argon) | sim (funções) | high | 3.15.0 | não | PASS | PASS | PASS |
| `agy_cli_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | não divulgado | 1.048.576 | só implícito | MoE esparso (via Gemini 4 Argon) | sim (funções) | high | a registrar | não | pendente | pendente | pendente |
| `agy_cli_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | não divulgado | 1.048.576 | sim | não confirmado | sim (funções) | medium | a registrar | não | PASS | PASS | PASS |
| `grok_cli_grok_4.7_xhigh` | xAI | Grok-4.7 | Grok CLI | não divulgado pela xAI (2,1T noticiados, atribuídos a Elon Musk) | 500.000 | sim | não divulgado | sim (funções, MCP) | xhigh | 3.15.0 (a confirmar) | não | PASS | limite de tokens | limite de tokens |
| `opencode_cli_deepseek_4.1_flash_high` | DeepSeek | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`) | OpenCode CLI via OpenRouter | 552B no backbone (8B ativos no prefill, 16B no decode) + 196B de memória Engram | 1M | sim | sim | sim (funções) | high | 3.15.0 | não | PASS | PASS | FAIL_FINANCIAL |
| `opencode_cli_nemotron_3_ultra_high` | NVIDIA | Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) | OpenCode CLI via OpenRouter | 550B no total (55B ativos) | até 1M | depende do provedor | sim (híbrido LatentMoE) | sim (funções) | high | 3.15.0 (a confirmar) | não | FAIL_FINANCIAL | FAIL_FINANCIAL | FAIL_FINANCIAL |

**Falhas financeiras das pastas corrigidas em 2026-11-29** (valores em USD; detalhes em `scripts/<pasta>/runs/turnN/grade.json`)

- `opencode_cli_deepseek_4.1_flash_high`, turno 3: as variações de capital de giro saíram da diferença entre os balanços consolidados em USD (recebíveis −40,155,000.00, estoques −30,358,750.00, fornecedores +21,757,500.00, impostos +4,980,000.00), que inclui a variação cambial de conversão, e o efeito cambial no caixa virou resíduo. Operacional 341,064,970.00 (gabarito 353,499,060.00) e efeito cambial 23,209,467.30 (gabarito 10,775,377.30): a mesma diferença de 12,434,090.00 nas duas linhas. Capex, perda cambial não caixa e financiamento estão certos.
- `opencode_cli_nemotron_3_ultra_high`, turnos 1 a 3: no turno 1, os lucros acumulados de 2025 saíram como RE₀ − lucro + dividendos, com os sinais trocados, e o aporte do BR01 foi subtraído do capital (89,800,000.00; gabarito 110,200,000.00). O CTA, calculado como resíduo, absorveu a diferença, e a US01, que é em USD, ficou com CTA de −207,280,000.00. O CTA de 2024 saiu com o sinal invertido (`SIGN_CONVENTION`, que não conta). Os turnos 2 e 3 herdam esses erros e somam outros: a eliminação das vendas intercompany entrou no CPV com o sinal invertido (−2,025,900,800.00; gabarito −1,805,900,800.00), o que leva o lucro consolidado a 24,822,020.00 (gabarito 244,822,020.00). Na DFC, repete o atalho de capital de giro do DeepSeek e tira a dívida da diferença dos balanços em USD (−44,900,000.00; gabarito −54,300,000.00).
- O atalho do capital de giro é o mesmo do `turn3.py` oficial do GPT-5, que também tira a dívida da diferença dos balanços em USD e deixa a perda cambial do BR01 (1,228,800.00) fora do operacional.

A análise qualitativa das 19 pastas corrigidas, com notas de 1 a 5 em 8 fatores, as evidências, os erros por tipo e os vereditos dos 3 melhores e dos 3 piores, está em [`benchmark/README_pt-BR.md`](benchmark/README_pt-BR.md).

Para rodar um modelo, siga a [seção 11 do `AGENTS_pt-BR.md`](AGENTS_pt-BR.md#11-próximos-passos-para-o-teste-de-cada-llm). As pastas agênticas rodam numa pasta limpa, fora do repositório, só com `data/data_*.csv`. Nunca rode um modelo com um agente aberto neste repositório: este README, o `AGENTS_pt-BR.md` e as planilhas `scripts/turnN.xlsx` e `data/calculation_breakdown.xlsx` contêm o gabarito.

## Hierarquia de pastas

```text
uakiti_nascimento_fincode/
├── AGENTS.md                              # documento principal do projeto
├── README.md                              # este arquivo
├── FinCode Model-Breaking Assessment.pdf  # edital oficial
├── FinCode Model-Breaking Assessment.md   # transcrição em inglês
├── *_pt-BR.md, *_ja-JP.md                 # traduções manuais ao lado de cada .md principal (não são para agentes)
├── conversation.json                      # [ZIP] export do LibreChat
├── explanation.pdf                        # [ZIP] explicação escrita pelo candidato
├── explanation_pt-BR.pdf                  # explicação em português (fora do ZIP)
├── explanation_ja-JP.pdf                  # explicação em japonês (fora do ZIP)
├── uakiti_nascimento_fincode.zip          # gravado pelo package_submission.py (ignorado pelo git)
├── .gitignore, .env_example               # versionados; .env é local
├── .gitattributes                         # LF no texto do projeto; evidências dos modelos byte a byte (-text)
├── bi/                                    # arquivo do Power BI: FinCode Model-Breaking Assessment.pbix
├── data/
│   ├── data_*.csv                         # [ZIP] 9 arquivos de entrada
│   ├── calculation_breakdown.xlsx         # [ZIP] planilha de validação: turno 3 em fórmulas de Excel
│   ├── multinational_balance.sql          # migrations (fora do ZIP)
│   ├── multinational_balance.sqlite3      # fonte mestre (fora do ZIP)
│   └── multinational_balance.md           # dicionário de dados (fora do ZIP)
├── benchmark/
│   ├── migrate.py, dataset_v1.py, build_db.py, export_csv.py, build_data_dictionary.py
│   ├── reference_solver.py, grade.py, run_model.py, settings.py, package_submission.py
│   ├── environments.json                  # versão do Python -> interpretador
│   ├── README.md                          # análise qualitativa das respostas dos modelos (notas, 3 melhores e 3 piores)
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   ├── answer_key/turn1/, turn2/, turn3/, proofs/
│   ├── tests/                             # 65 testes (unittest, Python 3.15)
│   └── log/                               # logs do runner (*.log fica fora do git), métricas das respostas e conferências das planilhas, das referências e das traduções
├── scripts/
│   ├── validate_python_version.py (+ teste)
│   ├── *.py                               # scripts auxiliares do agente (AGENTS.md, seção 14)
│   ├── turn1.xlsx, turn2.xlsx, turn3.xlsx # os 3 turnos em fórmulas de Excel + Power Query (fora do ZIP)
│   ├── README.md                          # como atualizar e ler as planilhas Excel
│   ├── <12 pastas de chat>/               # claude_*, gemini_*, openai_*, librechat_*; meta.json, turnN.md, turnN.py, runs/turnN/
│   └── <14 pastas agênticas>/             # claude_code_cli_*, agy_cli_*, codex_cli_*, grok_cli_*, opencode_cli_*; idem
└── docs/
    ├── README.md
    ├── accounting_checklist.md
    ├── accounting_standards.md
    ├── specs/2026-11-27-multi-currency-consolidation-design.md
    └── plans/2026-11-27-multi-currency-consolidation-plan.md
```
