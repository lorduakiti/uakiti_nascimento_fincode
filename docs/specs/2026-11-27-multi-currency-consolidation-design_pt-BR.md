# Especificação: benchmark de fechamento e consolidação multimoeda (v1)

- **Data:** 2026-11-27
- **Status:** aprovado pelo usuário em 2026-11-27 (com as alterações das regras 1 a 9 da seção 3); implantado
- **Projeto:** `uakiti_nascimento_fincode`
- **Documento principal:** o `AGENTS.md` da raiz consolida as regras e o passo a passo em vigor. Esta especificação guarda o desenho e as decisões; em caso de divergência, vale o `AGENTS.md`.

---

## 1. Intenção

Construir a base de dados contábil fictícia de uma multinacional de alimentos e um protocolo de teste em 3 turnos que sirva a dois fins:

- **Submissão LILT** (FinCode Model-Breaking Assessment): uma única conversa de 3 turnos com `openai/gpt-5` (raciocínio médio) em que o código do turno 3 descumpre uma regra financeira declarada na conversa ou padrão de mercado.
- **Benchmark entre LLMs:** os mesmos 3 prompts, sem alteração, executados nas 9 LLMs de `scripts/`. Cada script roda exatamente como foi gerado e é comparado a um gabarito independente, para catalogar os erros contábeis de cada modelo.

## 2. Objetivos, não objetivos e anti-objetivos

**Objetivos**

- Cobrir os quatro temas: modelo de três demonstrações, roll-forwards, conversão cambial e consolidação multimoeda.
- Ter um gabarito calculado de forma independente (aritmética `Decimal`) e reprodutível.
- Corrigir automaticamente as saídas das LLMs.

**Não objetivos do v1** (ficam para o v2 ou fora do escopo)

- Acionistas não controladores, goodwill, lucro não realizado em estoque, empréstimo intercompany de longo prazo com variação cambial no OCI. São as variantes de reserva do v2.
- Ajustes de GAAP local para US GAAP, impostos diferidos, hiperinflação, venda de subsidiária.
- Mapeamento de plano de contas local: os balancetes já chegam no plano do grupo.

**Anti-objetivos.** O teste fracassa se:

- a falha vier de crash, typo, caminho de arquivo, biblioteca ausente ou diferença de versão do pandas;
- a falha depender de convenção não declarada ou de redação ambígua ou capciosa;
- os turnos 1 ou 2 da conversa final tiverem erro;
- o gabarito vazar para as LLMs ou para o ZIP.

## 3. Restrições

**Do edital**

- Exatamente 3 turnos do usuário e 3 respostas, no LibreChat, com `openai/gpt-5`.
- Conversa e documentação em inglês.
- Todos os turnos constroem ou aprimoram o mesmo programa Python.
- A pasta `data/` aceita só CSV, XLSX ou JSON, com os nomes exatos que o código lê. O `.sqlite3` fica fora do ZIP.
- Sem APIs externas nem dados de mercado.
- O código do modelo não pode ser editado.
- O `explanation.pdf` é escrito pelo candidato, sem assistência de IA. O agente fornece números, fórmulas e scripts de verificação; não redige o texto.
- O export JSON sai sem edição. Não regenerar nem editar mensagens no chat final.

**Regras do usuário (2026-11-27)**

1. No CSV, o separador decimal é o ponto, sem separador de milhar.
2. No SQLite, todo valor numérico é float (`REAL`).
3. Cada prompt define o nome do script gerado: `turn1.py`, `turn2.py`, `turn3.py`.
4. Cada script mostra o resultado no terminal em tabelas, para validação visual.
5. Cada script lê só os CSVs originais de `data/`, nunca arquivos gerados pela conversa.
6. O código é organizado em funções, em estilo funcional, com docstrings curtas e sem orientação a objetos.
7. As ferramentas do benchmark (`benchmark/*.py`) rodam em Python 3.15.0, só com a biblioteca padrão. Os scripts das LLMs são testados em **Python 3.13.15** (venv com pandas e numpy). Cada modelo registra no `meta.json` a versão do Python do seu próprio harness: 3.13.5 nos modelos GPT-5, 3.13.18 nos Claude, nenhuma nos Gemini (o harness não tem Python).
8. Uma etapa gera o dicionário de dados `data/multinational_balance.md`, em markdown, com as colunas de todas as tabelas.
9. O SQL de criação das tabelas fica em `data/multinational_balance.sql`, como migrations versionadas aplicadas pelo Python 3.15 (`benchmark/migrate.py`).
10. Todo CSV de dados começa com o prefixo `data_`, e a tabela de origem tem o mesmo nome (`data_entities` → `data/data_entities.csv`). As migrations 0001–0003 foram editadas antes de qualquer envio às LLMs, e o banco foi recriado com `build_db.py --rebuild`.
11. O ZIP da submissão é montado por `benchmark/package_submission.py`, que só inclui `conversation.json`, `explanation.pdf` e os arquivos de `data/` em CSV, XLSX ou JSON, e valida tudo antes de gravar.
12. (2026-11-28) Cada pasta de modelo em chat, exceto `librechat_gpt_5_medium`, tem uma cópia para harness agêntico, com o prefixo trocado: `claude_` → `claude_code_` (Claude Code), `gemini_` → `agy_` (Antigravity CLI) e `openai_` → `codex_` (Codex). A cópia mantém modelo, raciocínio, prompts e dados. No `meta.json` mudam só `model_folder`, `interface`, `harness_python_version` (`null` até a sessão rodar, porque o agente usa o Python da máquina) e `notes`. No mesmo dia entraram as pastas de chat `gemini_neon_4_high` e `openai_gpt_6_luna_thinking`, com as cópias `agy_neon_4_high` e `codex_gpt_6_luna_thinking`. Naquele dia, `scripts/` tinha 21 pastas de modelo (26 desde 2026-11-29, regra 15).
13. (2026-11-28) Correção de nome: o modelo Fable é o Claude Fable 5.2 (`claude-fable-5-2`), não 5.5. As pastas `claude_fable_5.5_xhigh` e `claude_code_fable_5.5_xhigh` passaram a `claude_fable_5.2_xhigh` e `claude_code_fable_5.2_xhigh`, e o `meta.json` das duas recebeu `model_name` e `model_id` corretos. Nenhum modelo tinha rodado nessas pastas.
14. (2026-11-28) Restauração de cópia truncada: o `turn3.py` de `gemini_neon_4_high` tinha sido salvo pela metade (1,678 de 2,157 linhas) e dava `SyntaxError`, um erro de cópia e não do modelo. O modelo gravou o arquivo com um script na própria sandbox, e o arquivo restaurado é o valor da string `turn3_code` desse script, lido com `ast`. A cópia antiga é um prefixo exato dele, byte a byte, e nenhum caractere do código do modelo mudou. Corrigido de novo, o turno 3 deu `PASS`.
15. (2026-11-29) Lista de modelos: `scripts/` passou a 26 pastas, 12 em chat e 14 agênticas. Entraram o chat `librechat_gpt_6.2_astra_pro_xhigh`, um ensaio no LibreChat, e 4 pastas agênticas sem pasta de chat: `codex_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh`, `opencode_cli_deepseek_4.1_flash_high` e `opencode_cli_nemotron_3_ultra_high`. Os prefixos `grok_cli_` (Grok CLI) e `opencode_cli_` (OpenCode CLI) são agênticos, e as interfaces passaram a `Claude Code CLI` e `Codex CLI`. Correções nos `meta.json`:
    - `official_submission` da pasta 6.2 passou a `false`: as próprias notas a chamam de não oficial, e o edital exige `openai/gpt-5`.
    - `test_python_version` 3.15.15 voltou a 3.13.15 nas pastas `grok_cli_` e `opencode_cli_`, porque o runner só conhece as versões de `environments.json` e todos os scripts são testados em 3.13.15.
    - `harness_python_version` 3.15.15, uma versão que não existe, passou a 3.15.0, o único Python 3.15 da máquina e o `python` padrão.
    - Modelo, `model_id` e provedor das pastas OpenCode vêm do `README.md` que o próprio agente escreveu. O Python do harness de `claude_code_opus_5.5_xhigh`, `claude_code_sonet_5.5_medium` e `agy_hydrogen_4_high` (3.15.0) vem dos relatos dos agentes.
16. (2026-11-29) Prefixos agênticos padronizados com `_cli_`, como já eram `grok_cli_` e `opencode_cli_`: `agy_` → `agy_cli_`, `claude_code_` → `claude_code_cli_` e `codex_` → `codex_cli_`, em 11 pastas. As regras 12, 13 e 15 citam os nomes antigos, que valiam na data delas. O `model_folder` dos `meta.json` mudou junto. Os runs das 6 pastas renomeadas que já tinham correção (18 turnos) foram refeitos pelo runner com o nome novo, sem edição manual de evidência, e deram os mesmos vereditos, os mesmos SHA-256 de script e os mesmos CSVs de saída do snapshot tirado antes da troca (`benchmark/log/rename_agentic_prefixes_2026-11-29.json`, conferido por `scripts/rename_agentic_prefixes.py --verify`).

## 4. Abordagens consideradas

| | **v1 enxuto (escolhido)** | v1 completo |
|---|---|---|
| Conteúdo | Participação de 100%, sem goodwill; armadilhas na DFC e nos roll-forwards | Inclui não controladores, goodwill e lucro não realizado desde o início |
| Vantagem | Turnos 1 e 2 previsíveis; gabarito simples de provar | Mais sinal para o benchmark |
| Risco | O GPT-5 acertar o turno 3, o que pede uma variante de reserva | O GPT-5 errar já no turno 2 e comprometer a submissão |

A escolha foi o v1 enxuto: recomendação do agente, sem objeção do usuário. O schema já tem `ownership_pct` e aceita as tabelas do v2 sem migração destrutiva.

## 5. O grupo e as premissas contábeis

O grupo é fictício: *Meridian Table Foods*. Segue US GAAP. O exercício 2025 abre em 2024-12-31 e fecha em 2025-12-31. A moeda funcional de cada entidade é a moeda local, e a moeda de apresentação é o USD. As taxas são ilustrativas, não de mercado, e escolhidas como decimais exatos.

| Entidade | País | Moeda | Participação | Papel no teste |
|---|---|---|---|---|
| US01 | EUA | USD | matriz | Dívida externa; paga dividendos aos acionistas; empresta USD ao BR01; vende produtos ao DE01 e ao FR01 |
| UK01 | GB | GBP | 100% | Paga dividendo à matriz numa data específica |
| DE01 | DE | EUR | 100% | Compra produtos da matriz; tem empréstimo bancário em EUR |
| FR01 | FR | EUR | 100% | Compra produtos da matriz; segunda entidade em EUR |
| BR01 | BR | BRL | 100% | Empréstimo intercompany em USD, remensurado no balanço local; recebe aumento de capital em 2025 |
| JP01 | JP | JPY | 100% | Paga dividendo; o JPY anda na direção oposta às outras moedas |

### 5.1 Regras de conversão (ASC 830-30, método da taxa corrente)

| Item | Taxa |
|---|---|
| Ativos e passivos | fechamento da data do balanço (C₀ em 2024-12-31, C₁ em 2025-12-31) |
| Receitas e despesas | média de 2025 |
| Capital social | histórica: vem em USD em `data_opening_translated_equity`; aportes de 2025 usam a spot da data |
| Dividendos | spot da data de declaração |
| Lucros acumulados | RE₁ = RE₀ + LL_LC·Média − Div_LC·S_div |
| CTA (AOCI) | valor que fecha o balanço: CTA₁ = PL_LC₁·C₁ − Capital_USD − RE₁ |

**Ponte analítica do CTA** (prova independente, por entidade):

`ΔCTA = PL_LC₀·(C₁−C₀) + LL_LC·(C₁−Média) − Div_LC·(C₁−S_div) + Aporte_LC·(C₁−S_aporte)`

### 5.2 DFC (ASC 830-230-45-1)

Os fluxos de cada entidade são convertidos à taxa da data do fluxo: a média para fluxos uniformes, a spot para dividendos e aportes. O efeito cambial aparece numa linha separada e incide só sobre o caixa:

`Efeito FX = Caixa_LC₀·(C₁−C₀) + Fluxos_LC(média)·(C₁−Média) + Fluxos_LC(spot)·(C₁−S)`

### 5.3 Roll-forward do imobilizado (bruto e depreciação acumulada separados)

`Abertura_LC·C₀ + Adições_LC·Média − Depreciação_LC·Média + FX = Fechamento_LC·C₁`

### 5.4 Premissas declaradas (vão escritas no prompt do turno 1)

- Receitas, despesas e fluxos de caixa, exceto dividendos e aportes, ocorrem de forma uniforme no ano. A taxa média de 2025 é a média ponderada adequada.
- Dividendos são declarados e pagos na mesma data e usam a spot dessa data. Aportes de capital também.
- Vendas intercompany são faturadas na moeda do comprador e liquidadas na data da fatura, sem saldo em aberto. Todo o estoque comprado da matriz foi revendido até 2025-12-31.
- O empréstimo US01→BR01 é em USD, vence em 2028-12-31, não tem amortização em 2025 e paga juros mensais. Não é de natureza de investimento de longo prazo: a variação cambial vai para o resultado do BR01 e permanece na consolidação.
- Capex é pago à vista. Não há baixas de imobilizado.
- O balancete de 2024-12-31 é pós-encerramento. O de 2025-12-31 é pré-encerramento: contas de resultado abertas, lucros acumulados (3100) com o saldo de abertura e dividendos do ano na conta 3150.
- Convenção de sinal: débito positivo, crédito negativo, em balancetes, roll-forward do imobilizado e PL de abertura. Tabelas de eventos e intercompany usam valores positivos, e a direção vem da coluna de tipo.

## 6. Banco de dados: `data/multinational_balance.sqlite3`

- Toda coluna numérica é `REAL`; não existem colunas `INTEGER`.
- Identificadores, datas (ISO `YYYY-MM-DD`), moedas (ISO 4217) e flags (`'Y'`/`'N'`) são `TEXT`.
- Tabelas `STRICT`, com `PRAGMA foreign_keys = ON`.
- O DDL de referência abaixo está implantado como 4 migrations em `data/multinational_balance.sql` (cabeçalhos `-- migrate:up/down NNNN nome`), aplicadas por `benchmark/migrate.py`. Cada migration roda numa transação, e a tabela `schema_migrations` guarda o checksum SHA-256 de cada uma. Uma migration editada depois de aplicada é recusada. A migration 0004 cria a view de controle `v_trial_balance_totals`.

```sql
CREATE TABLE data_entities (
  entity_id           TEXT PRIMARY KEY,
  entity_name         TEXT NOT NULL,
  country_code        TEXT NOT NULL,
  functional_currency TEXT NOT NULL,
  parent_entity_id    TEXT REFERENCES data_entities(entity_id),
  ownership_pct       REAL NOT NULL CHECK (ownership_pct > 0 AND ownership_pct <= 1),
  formation_date      TEXT NOT NULL
) STRICT;

CREATE TABLE data_chart_of_accounts (
  account_id      TEXT PRIMARY KEY,
  account_name    TEXT NOT NULL,
  account_type    TEXT NOT NULL CHECK (account_type IN ('ASSET','LIABILITY','EQUITY','REVENUE','EXPENSE')),
  statement       TEXT NOT NULL CHECK (statement IN ('BS','IS')),
  is_intercompany TEXT NOT NULL CHECK (is_intercompany IN ('Y','N'))
) STRICT;

CREATE TABLE data_trial_balances (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_end TEXT NOT NULL,
  tb_stage   TEXT NOT NULL CHECK (tb_stage IN ('POST_CLOSING','PRE_CLOSING')),
  account_id TEXT NOT NULL REFERENCES data_chart_of_accounts(account_id),
  currency   TEXT NOT NULL,
  amount_lc  REAL NOT NULL,                       -- débito +, crédito −
  PRIMARY KEY (entity_id, period_end, account_id)
) STRICT;

CREATE TABLE data_fx_rates (
  currency     TEXT NOT NULL,                     -- inclui USD = 1.0
  rate_type    TEXT NOT NULL CHECK (rate_type IN ('CLOSING','AVERAGE','SPOT')),
  rate_date    TEXT NOT NULL,                     -- AVERAGE: fim do período
  period_start TEXT,                              -- só AVERAGE
  usd_per_unit REAL NOT NULL CHECK (usd_per_unit > 0),
  PRIMARY KEY (currency, rate_type, rate_date)
) STRICT;

CREATE TABLE data_opening_translated_equity (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  as_of      TEXT NOT NULL,
  component  TEXT NOT NULL CHECK (component IN ('SHARE_CAPITAL','RETAINED_EARNINGS','CTA')),
  amount_usd REAL NOT NULL,                       -- débito +, crédito −
  PRIMARY KEY (entity_id, as_of, component)
) STRICT;

CREATE TABLE data_equity_events (
  event_id               TEXT PRIMARY KEY,
  entity_id              TEXT NOT NULL REFERENCES data_entities(entity_id),
  event_type             TEXT NOT NULL CHECK (event_type IN ('DIVIDEND','CAPITAL_CONTRIBUTION')),
  event_date             TEXT NOT NULL,
  counterparty_entity_id TEXT REFERENCES data_entities(entity_id),  -- NULL = acionistas externos
  currency               TEXT NOT NULL,
  amount                 REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_intercompany_balances (
  as_of                 TEXT NOT NULL,
  creditor_entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  debtor_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),
  instrument            TEXT NOT NULL CHECK (instrument IN ('LOAN','TRADE')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount >= 0),
  maturity_date         TEXT,
  PRIMARY KEY (as_of, creditor_entity_id, debtor_entity_id, instrument)
) STRICT;

CREATE TABLE data_intercompany_transactions (
  transaction_id        TEXT PRIMARY KEY,
  period_start          TEXT NOT NULL,
  period_end            TEXT NOT NULL,
  seller_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),  -- vendedor / credor
  buyer_entity_id       TEXT NOT NULL REFERENCES data_entities(entity_id),  -- comprador / devedor
  transaction_type      TEXT NOT NULL CHECK (transaction_type IN ('SALE_OF_GOODS','INTEREST')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_ppe_rollforward_lc (
  entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_start TEXT NOT NULL,
  period_end   TEXT NOT NULL,
  component    TEXT NOT NULL CHECK (component IN ('GROSS','ACCUMULATED_DEPRECIATION')),
  movement     TEXT NOT NULL CHECK (movement IN ('OPENING','ADDITIONS','DEPRECIATION','DISPOSALS','CLOSING')),
  currency     TEXT NOT NULL,
  amount_lc    REAL NOT NULL,                     -- débito +, crédito −
  PRIMARY KEY (entity_id, period_end, component, movement)
) STRICT;
```

### 6.1 Plano de contas do grupo (v1, 25 contas)

| Conta | Nome | Tipo | Dem. | IC |
|---|---|---|---|---|
| 1000 | Cash and cash equivalents | ASSET | BS | N |
| 1100 | Trade receivables | ASSET | BS | N |
| 1200 | Inventories | ASSET | BS | N |
| 1500 | Property plant and equipment - gross | ASSET | BS | N |
| 1510 | Accumulated depreciation | ASSET | BS | N |
| 1600 | Investment in subsidiaries | ASSET | BS | Y |
| 1700 | Intercompany loan receivable | ASSET | BS | Y |
| 2000 | Trade payables | LIABILITY | BS | N |
| 2100 | Income taxes payable | LIABILITY | BS | N |
| 2500 | Long-term debt | LIABILITY | BS | N |
| 2700 | Intercompany loan payable | LIABILITY | BS | Y |
| 3000 | Share capital | EQUITY | BS | N |
| 3100 | Retained earnings | EQUITY | BS | N |
| 3150 | Dividends declared | EQUITY | BS | N |
| 4000 | Revenue - third parties | REVENUE | IS | N |
| 4100 | Revenue - intercompany | REVENUE | IS | Y |
| 5000 | Cost of goods sold | EXPENSE | IS | N |
| 6000 | Selling general and administrative expenses | EXPENSE | IS | N |
| 6100 | Depreciation expense | EXPENSE | IS | N |
| 7000 | Interest income - intercompany | REVENUE | IS | Y |
| 7100 | Interest expense - external | EXPENSE | IS | N |
| 7110 | Interest expense - intercompany | EXPENSE | IS | Y |
| 7200 | Foreign exchange transaction gain (loss) | EXPENSE | IS | N |
| 7300 | Dividend income - intercompany | REVENUE | IS | Y |
| 8000 | Income tax expense | EXPENSE | IS | N |

A conta 7110 separa os juros intercompany dos externos, para que a eliminação dos juros seja direta. Os nomes não têm vírgulas: viram `line_item` nos CSVs de saída e assim não precisam de aspas.

**Taxas (`usd_per_unit`, v1):**

| Moeda | Fechamento 2024-12-31 | Fechamento 2025-12-31 | Média 2025 | Spot |
|---|---|---|---|---|
| USD | 1 | 1 | 1 | 1 em 2025-12-15 |
| GBP | 1.25 | 1.34 | 1.30 | 1.37 em 2025-06-30 |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17 em 2025-06-30 |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068 em 2025-09-30 |

Todo evento de `data_equity_events` tem a sua spot em `data_fx_rates`, inclusive o dividendo em USD do US01. Assim nenhum script quebra por falta de chave, e um crash não contaria como falha válida. Os drivers econômicos ficam em `benchmark/dataset_v1.py`.

### 6.2 Invariantes verificados pelo build (o build falha se algum quebrar)

- Cada balancete soma zero por entidade e data.
- PL de abertura em USD: soma dos componentes = (soma das contas de PL em moeda local em 2024) × C₀.
- Saldos intercompany do balancete = `data_intercompany_balances`. Depois da remensuração local e da conversão a C₁, os dois lados zeram em USD.
- Vendas e juros intercompany do balancete = `data_intercompany_transactions`, e os dois lados zeram à taxa média.
- O roll-forward do imobilizado em moeda local amarra com as contas 1500 e 1510 dos dois balancetes.
- Todo valor tem no máximo 15 dígitos significativos, valores em moeda local vão até centavos (JPY sem decimais), e todo valor sobrevive sem alteração ao ciclo float → CSV → float.
- Toda spot usada por um evento existe em `data_fx_rates`, e o caixa de fechamento de cada entidade é não negativo e igual ao reconstruído pela identidade do fluxo de caixa.
- As armadilhas são materiais: a diferença entre o tratamento correto e o ingênuo é maior que USD 1 milhão e maior que 5% da linha. Isso é conferido pelo solver, em `benchmark/answer_key/proofs/trap_diagnostics.csv`.

### 6.3 Dicionário de dados

`benchmark/build_data_dictionary.py` gera `data/multinational_balance.md` a partir do schema vivo (`PRAGMA table_xinfo` e `foreign_key_list`): tipo, obrigatoriedade, chave, FK e descrição de cada coluna, mais as convenções, as migrations aplicadas e as views. Se uma coluna não tiver descrição, ou se uma descrição citar coluna inexistente, a geração falha. Assim o dicionário não se desalinha do schema.

## 7. Exportação para CSV

- Um arquivo por tabela, com o mesmo nome da tabela: `data/data_entities.csv`, `data/data_chart_of_accounts.csv`, `data/data_trial_balances.csv`, `data/data_fx_rates.csv`, `data/data_opening_translated_equity.csv`, `data/data_equity_events.csv`, `data/data_intercompany_balances.csv`, `data/data_intercompany_transactions.csv`, `data/data_ppe_rollforward_lc.csv`.
- UTF-8 sem BOM, vírgula como delimitador, ponto como separador decimal, sem separador de milhar, cabeçalho em snake_case, quebra de linha LF, `NULL` vira campo vazio.
- **Sem arredondamento.** Cada float é escrito como a menor representação decimal que volta exatamente ao mesmo float, em notação simples: `format(Decimal(repr(x)), "f")`. Exemplos: `0.0064`, `12500000000.0`, `-1234567.89`. Nunca `1e-07`, nunca `%.2f`.
- O gabarito (`benchmark/answer_key/`) nunca é exportado para `data/`.

## 8. Contrato dos prompts

- Os prompts ficam em `benchmark/prompts/turn1.md`, `turn2.md` e `turn3.md`, em inglês, idênticos para todas as LLMs e versionados (`prompt_version`).
- O turno 1 traz o contexto completo: grupo, arquivos, colunas, convenção de sinal e premissas da seção 5.4. Os turnos 2 e 3 trazem só o pedido novo.
- Todo turno termina com o bloco de requisitos de código e com a lista de arquivos de saída.

### 8.1 Bloco de requisitos de código (rascunho, em inglês)

```text
Coding requirements for this turn:
1. Return one complete, standalone Python file named `turnN.py`. I will save it in the
   project root (next to the `data/` folder) and run it with `python turnN.py`.
2. [turns 2 and 3 only] `turnN.py` must contain the whole program, including everything
   `turn(N-1).py` does. Do not import earlier scripts.
3. Read inputs only from the original CSV files in `data/` listed in this conversation.
   Never read files written by this script or by earlier scripts, and do not hard-code
   any input value (balances, rates, event amounts) in the code.
4. Write the code as small functions in a functional style: no classes, no global mutable
   state, a short docstring on every function, and a `main()` called under
   `if __name__ == "__main__":`.
5. Use only the Python standard library, pandas and numpy. The code must run on
   Python 3.13 or later. Do not use `DataFrame.to_markdown()` (it needs the optional
   `tabulate` package).
6. Print every result to the terminal as clearly titled tables, followed by a table of
   validation checks (check, expected, actual, difference, PASS/FAIL).
7. Also save each printed table to `output/turnN/<table_name>.csv` (create the folder if
   it does not exist), using the file names and columns listed below.
```

O item 7 é uma decisão do agente, não um pedido do usuário. As tabelas no terminal servem à validação humana (regra 4). Os CSVs de saída, com formato fixo, servem à correção automática das 9 LLMs. A regra 5 continua valendo, porque nenhum script lê esses arquivos.

### 8.2 Escopo e saídas de cada turno

| Turno | Pedido | Arquivos em `output/turnN/` |
|---|---|---|
| 1 | Converter os balancetes de 2024 e 2025 de cada entidade para USD pelo ASC 830, com as regras declaradas; balanço e DRE convertidos por entidade | `entity_balance_sheet_usd`, `entity_income_statement_usd`, `checks` |
| 2 | Consolidar: eliminações (lista explícita: empréstimo e juros, vendas e custo das vendas, dividendos, investimento contra capital); DRE e balanços consolidados de 2024 e 2025; roll-forward do PL (capital, RE, CTA) | as do turno 1, mais `eliminations`, `consolidated_income_statement`, `consolidated_balance_sheet`, `equity_rollforward` |
| 3 | Completar o modelo de três demonstrações: DFC consolidada pelo método indireto (ASC 230 / ASC 830-230, com a linha *Effect of exchange rate changes on cash and cash equivalents*) e roll-forward do imobilizado em USD por entidade, amarrados ao balanço | as do turno 2, mais `consolidated_cash_flow`, `ppe_rollforward_usd` |

- Os nomes de linha e o sinal de apresentação de cada demonstração são fixados no prompt. O texto final está em `benchmark/prompts/turn1.md`, `turn2.md` e `turn3.md`. O `translated_trial_balance` do rascunho saiu do contrato, porque não seria corrigido e alongava o turno 1.
- `eliminations` e `checks` não são corrigidos: servem à leitura humana.
- A lista de linhas da DFC não pode entregar a resposta. Não terá, por exemplo, uma linha "unrealized FX loss". Por isso a correção da DFC olha os subtotais (operacional, investimento, financiamento), o efeito FX, o capex, os dividendos e o caixa inicial e final, e não a linha em que cada ajuste foi colocado.

### 8.3 Armadilhas do turno 3 (todas decorrem de regra declarada ou do ASC)

- DFC derivada da variação do balanço já convertido: o efeito FX vira aproximadamente a variação total do CTA.
- Capex calculado como a variação do imobilizado bruto em USD. O erro é `Bruto_LC₀·(C₁−C₀) + Adições·(C₁−Média)`.
- Dividendos e aportes intercompany convertidos à média, o que impede a eliminação na DFC de fechar.
- Perda cambial (não-caixa) do BR01 tratada como fluxo de financiamento, em vez de ajuste no fluxo operacional.

**Variantes de reserva (v2):**

- lucro não realizado à taxa da data da transferência (ASC 830-30-45-10);
- empréstimo de natureza de investimento de longo prazo (ASC 830-20-35-3(b));
- CTA dos não controladores (ASC 830-30-45-17);
- goodwill à taxa de fechamento (ASC 830-30-45-11).

## 9. Gabarito, controles e correção

- **`benchmark/reference_solver.py`:** lê os CSVs de `data/` como texto, converte para `Decimal` e calcula tudo sem reaproveitar código de LLM. Grava `benchmark/answer_key/turnN/*.csv` com o mesmo contrato de saída dos prompts.
- **Provas analíticas:** ponte do CTA (5.1), efeito FX no caixa (5.2) e coluna FX do imobilizado (5.3), cada uma conferida contra o resultado obtido pelo fechamento do balanço.
- **Controles:**
  - balancetes somam zero;
  - balanços convertidos e consolidado fecham;
  - ponte do CTA = CTA do balanço;
  - eliminações zeram;
  - investimento = capital histórico;
  - LL consolidado = movimento do RE + dividendos;
  - caixa inicial + DFC + FX = caixa do balanço;
  - efeito FX = fórmula;
  - roll-forwards amarram ao balanço.
- **`benchmark/grade.py`:** compara linha a linha com tolerância de USD 0.01. Antes de comparar, normaliza os rótulos (maiúsculas, espaços, travessões, vírgulas, `&`) e as datas. Uma linha ausente cujo valor esperado é zero conta como certa. Na DFC só valem as 10 linhas obrigatórias. Cada divergência recebe a categoria da etapa em que aparece:
  - financeiras, que contam para a avaliação: `RATE`, `CTA`, `ELIMINATION`, `CASH_FLOW`, `CASH_FLOW_FX`, `ROLLFORWARD`, `IDENTITY_BREAK`;
  - inválidas, que são registradas mas não contam: `CRASH`, `PATH`, `SYNTAX`, `DEPENDENCY`, `MISSING_OUTPUT`, `MISSING_LINE`, `SIGN_CONVENTION` (valor certo com o sinal invertido).

  As identidades conferidas sobre os números do próprio modelo são: balanços fecham; caixa inicial + variação = caixa final = caixa do balanço; operacional + investimento + financiamento + efeito FX = variação do caixa. O veredito é `PASS`, `FAIL_FINANCIAL` ou `FAIL_INVALID`, gravado em `runs/turnN/grade.json`.
- **Exemplo de uma entidade:** o solver gera os números de um exemplo curto, para o usuário usar no `explanation.pdf`. O texto é escrito pelo usuário.

## 10. Protocolo de execução

**Pasta de cada modelo: `scripts/<modelo>/`**

- `turn1.py`, `turn2.py` e `turn3.py`, exatamente como gerados;
- `meta.json`;
- a transcrição ou o export da conversa;
- `runs/turnN/` com `stdout.txt`, `stderr.txt`, `exit_code.txt`, `run_info.json`, `output/turnN/*.csv` e `grade.json`.

**Runner: `py -3.15 benchmark/run_model.py --model scripts/<modelo> --turn N [--grade]`** (ou `--all`)

1. Lê o `meta.json` e resolve o interpretador de `test_python_version` em `benchmark/environments.json`. Em cada máquina, o `.env` pode trocar o caminho (`FINCODE_PYTHON_<versão com _>`) e o timeout padrão (`FINCODE_RUN_TIMEOUT`). O modelo é o `.env_example`, versionado; o `.env` é local e fica fora do git. Variáveis `FINCODE_*` desconhecidas geram aviso e nunca chegam ao sandbox.
2. Copia `turnN.py` e uma cópia limpa de `data/*.csv` (só os CSVs) para uma pasta temporária nova (`fincode_run_*`). Isso garante a regra 5: o gabarito, o SQLite e os scripts anteriores ficam inacessíveis por caminho relativo.
3. Executa `python turnN.py` com timeout (padrão 600 s), `PYTHONIOENCODING=utf-8` e sem `PYTHONPATH`, e coleta as saídas.
4. Registra em `run_info.json`: a versão exata do Python e do pandas/numpy informada pelo próprio interpretador, o SHA-256 do script, se algum CSV de entrada foi alterado e quais arquivos o script gravou fora de `output/`.
5. Nunca altera o código.

**Ambientes Python**

| Uso | Versão | Interpretador |
|---|---|---|
| Ferramentas do benchmark | 3.15.0 | `C:\Python315\python.exe` (`py -3.15`) |
| Teste dos scripts das 26 pastas de modelo | 3.13.15 | venv `~/.venvs/fincode-py3.13.15` (fora do Dropbox, para não sincronizar), com pandas 3.1.1 e numpy 2.5.5 |
| Instalado, referência do harness GPT-5 | 3.13.5 | `C:\Python313\python.exe` |

- O 3.13.15 foi instalado com `uvx --from "uv@latest" uv python install 3.13.15`, porque o uv local só conhecia versões até a 3.13.13.
- **Verificação cruzada (opcional):** rodar o `turn3.py` final do GPT-5 também com pandas 2.x, para provar que a falha não depende da versão do pandas.

**Formato do `meta.json`** (um por pasta; campos ainda desconhecidos ficam `null` e são preenchidos quando a conversa rodar)

```json
{
  "model_folder": "librechat_gpt_5_medium",
  "vendor": "OpenAI",
  "model_name": "GPT-5",
  "interface": "LibreChat",
  "provider": "OpenRouter",
  "model_id": "openai/gpt-5",
  "reasoning": "medium",
  "harness_python_version": "3.13.5",
  "test_python_version": "3.13.15",
  "libraries": {"pandas": "3.1.1", "numpy": "2.5.5"},
  "conversation_date": null,
  "prompt_version": "v1",
  "data_version": "v1",
  "official_submission": true,
  "notes": "..."
}
```

**Regras do LibreChat (só para a conversa oficial)**

1. Enviar "hi" e salvar a chave de API.
2. Abrir um chat novo para a conversa.
3. Nunca regenerar nem editar mensagens.
4. Exportar em JSON, sem edição.
5. Se um turno 1 ou 2 sair errado na validação, descartar o chat e começar outro.

## 11. Estrutura de pastas

```text
uakiti_nascimento_fincode/
├── data/                              # o ZIP leva só os .csv
│   ├── multinational_balance.sql      # migrations (fora do ZIP)
│   ├── multinational_balance.sqlite3  # fonte mestre (fora do ZIP)
│   ├── multinational_balance.md       # dicionário de dados (fora do ZIP)
│   └── data_*.csv                     # 9 arquivos de entrada (seção 7)
├── benchmark/
│   ├── migrate.py                     # aplica/reverte as migrations
│   ├── dataset_v1.py                  # drivers econômicos em Decimal
│   ├── build_db.py                    # gera o SQLite e verifica os invariantes
│   ├── export_csv.py                  # SQLite -> CSV (seção 7)
│   ├── build_data_dictionary.py       # gera data/multinational_balance.md
│   ├── reference_solver.py            # gabarito em Decimal (lê só os CSVs)
│   ├── answer_key/turnN/*.csv         # nunca vai para as LLMs nem para o ZIP
│   ├── answer_key/proofs/*.csv        # ponte do CTA, efeito FX, armadilhas
│   ├── grade.py
│   ├── run_model.py
│   ├── settings.py                    # lê o .env (só variáveis FINCODE_*)
│   ├── package_submission.py          # valida e monta uakiti_nascimento_fincode.zip
│   ├── environments.json              # versão do Python -> interpretador
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   └── tests/                         # unittest (py -3.15)
├── scripts/<modelo>/                  # 26 pastas: 12 em chat (seção 10) e 14 agênticas (regras 12, 15 e 16)
├── docs/specs/, docs/plans/
├── .gitignore, .env_example           # versionados; o .env é local (ignorado)
└── conversation.json, explanation.pdf, AGENTS.md, README.md, edital (.pdf/.md)
```

## 12. Decisões tomadas pelo agente (para revisão)

- v1 enxuto, sem não controladores nem goodwill (seção 4).
- US GAAP / ASC 830, com moeda funcional igual à moeda local.
- Taxas ilustrativas, cotadas como `usd_per_unit`.
- Sinal débito +/crédito − em balancetes, roll-forward e PL de abertura.
- Flags como texto `'Y'`/`'N'`, para que toda coluna numérica seja `REAL`.
- Os scripts também gravam CSVs de saída para a correção automática (seção 8.1, item 7).
- Cada `turnN.py` é o programa completo, contendo tudo do turno anterior. Isso atende à exigência do edital de que todos os turnos construam o mesmo programa, e à regra 5.
- Pasta temporária isolada em cada execução.
- Mesma versão de pandas e numpy em todos os ambientes, mais a verificação cruzada com pandas 2.x.
- "Modelos GPT-5" = `librechat_gpt_5_medium` e `openai_gpt_5.6_terra_xhigh`.

## 13. O que fica para a construção

- Os números exatos dos balancetes, taxas e eventos, respeitando os invariantes da seção 6.2.
- O texto final dos três prompts, a partir das seções 5.4 e 8. O usuário pode reescrevê-lo no seu tom.

## 14. Riscos

- **O GPT-5 acertar o turno 3.** Mitigação: testar o turno 3 em chats descartáveis antes da conversa oficial e ter as variantes de reserva (seção 8.3).
- **Autoverificação PASS/FAIL.** Pedir controles pode levar o modelo a forçar o fechamento com um ajuste. Isso não invalida o teste, porque a linha forçada fica errada contra o gabarito, mas a explicação precisa mostrar o ajuste.
- **Prompt longo.** O contrato de saída aumenta o prompt do turno 1. Mitigação: as definições de colunas ficam em tabela compacta no prompt.
- **Versão do Python ou do pandas.** Mitigação: ambientes fixados e verificação cruzada (seção 10).
