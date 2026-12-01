# Guia Operacional do Projeto (AGENTS.md)

> **Documento principal do projeto.** Agentes de IA e colaboradores humanos devem ler este arquivo antes de agir. Ele reúne as regras em vigor, o desenho do teste e o passo a passo. Em caso de divergência, vale este arquivo; depois dele, a especificação (`docs/specs/2026-11-27-multi-currency-consolidation-design_pt-BR.md`) e o plano (`docs/plans/2026-11-27-multi-currency-consolidation-plan_pt-BR.md`), que guardam o histórico das decisões.
>
> Última atualização: 2026-12-01. Versões em uso: `prompt_version` v1, `data_version` v1.
>
> **Idiomas: os arquivos em inglês são os principais.** O inglês é o idioma oficial do projeto. Os arquivos Markdown sem sufixo de idioma (o `AGENTS.md`, o `README.md`, o `benchmark/README.md`, os `docs/*.md` e os demais) são os principais: os agentes leem, seguem e editam só eles, e todo script que lê ou edita Markdown trabalha só neles. As traduções de apresentação ficam ao lado de cada arquivo principal, com sufixo de idioma (`_pt-BR.md` e `_ja-JP.md`), e são atualizadas à mão depois que o arquivo em inglês muda; um agente só edita uma tradução quando o usuário pede.
>
> **Não use o `AGENTS_pt-BR.md` nem o `AGENTS_ja-JP.md`.** Cada um é uma tradução para leitores humanos, pode estar atrasado em relação ao `AGENTS.md` e nunca é fonte de instruções: vale o `AGENTS.md`. Os links seguem o idioma do arquivo: os arquivos em inglês nunca apontam para uma tradução, e uma tradução aponta para arquivos do próprio idioma; a única exceção são os links de idioma do README da raiz (abaixo do título e na linha da explicação), que apontam para o mesmo documento em cada idioma. Uma tradução mantém o nome em inglês só onde o assunto é o próprio arquivo: os prompts colados num chat ou harness, os arquivos que um harness lê, os arquivos gerados, como o `data/multinational_balance.md`, os arquivos que um script lê ou edita, os nomes registrados no histórico do git e o `AGENTS.md` como documento que governa. Em todo o resto, a especificação e o plano incluídos, uma tradução aponta para o próprio idioma.

**Sumário**

1. [Visão geral e contexto](#1-visão-geral-e-contexto)
2. [Requisitos rígidos da avaliação](#2-requisitos-rígidos-da-avaliação-hard-constraints)
3. [Grupo fictício: Meridian Table Foods](#3-grupo-fictício-meridian-table-foods)
4. [Fluxo de fechamento e consolidação financeira](#4-fluxo-de-fechamento-e-consolidação-financeira)
5. [Estrutura de dados](#5-estrutura-de-dados)
6. [Regras de execução dos 3 turnos](#6-regras-de-execução-dos-3-turnos)
7. [Armadilhas do turno 3](#7-armadilhas-do-turno-3)
8. [Gabarito das respostas](#8-gabarito-das-respostas)
9. [Regras do benchmark](#9-regras-do-benchmark)
10. [Regras aplicadas para execução do benchmark](#10-regras-aplicadas-para-execução-do-benchmark)
11. [Próximos passos para o teste de cada LLM](#11-próximos-passos-para-o-teste-de-cada-llm)
12. [Submissão oficial da LILT: regras e passo a passo](#12-submissão-oficial-da-lilt-regras-e-passo-a-passo)
13. [Check list de execução: implantado e verificado](#13-check-list-de-execução-implantado-e-verificado)
14. [Scripts criados](#14-scripts-criados)
15. [Recomendações](#15-recomendações)
16. [Estrutura de arquivos](#16-estrutura-de-arquivos)
17. [Procedimentos de verificação técnica](#17-procedimentos-de-verificação-técnica)

---

## 1. Visão geral e contexto

- **Espaço de trabalho:** `C:\Dropbox\UP\PROJECTs\_freela\2026.11 - LILT\uakiti_nascimento_fincode`
- **Identificador de envio:** `uakiti_nascimento_fincode` (candidato: Uakiti Nascimento)
- **Objetivo 1, submissão LILT:** completar o **FinCode Model-Breaking Assessment**. Uma única conversa de 3 turnos com **OpenAI GPT-5** (raciocínio médio) no LibreChat, em que o código do turno 3 descumpre uma regra contábil declarada na conversa ou padrão de mercado.
- **Objetivo 2, benchmark entre LLMs:** os mesmos 3 prompts, sem alteração, executados nas 26 pastas de modelo de `scripts/`: 12 em chat (entre elas a oficial) e 14 em harness agêntico, que escreve e roda o próprio código. Das agênticas, 10 são cópias de uma pasta de chat (Claude Code, Codex e Antigravity CLI) e medem o mesmo modelo quando ele pode rodar o código; 4 só existem no harness (Codex, Grok CLI e OpenCode). Cada script roda exatamente como foi gerado e é corrigido contra um gabarito independente, para catalogar os erros contábeis de cada modelo. A análise qualitativa dos resultados, com os 3 melhores e os 3 piores, está em `benchmark/README_pt-BR.md`.
- **Tema:** fechamento e consolidação de um grupo multinacional fictício de alimentos, cobrindo os quatro tópicos do edital: modelo de três demonstrações, roll-forwards, conversão cambial (FX) e consolidação em múltiplas moedas.
- **Papel do agente:** mente mestra, validador, professor e gerente do teste. O agente monta dados, prompts, gabarito e ferramentas. **O agente nunca redige o `explanation.pdf`**: fornece só números, fórmulas e verificações.

---

## 2. Requisitos rígidos da avaliação (hard constraints)

1. **Plataforma e modelo exatos**
   - Interface: [LibreChat](https://chat.librechat.ai/).
   - Provedor: **OpenRouter**.
   - Modelo: `openai/gpt-5` (não usar GPT-5.1, GPT-4o nem outras variantes).
   - Raciocínio: o padrão do modelo (*medium reasoning*); não há o que configurar.
2. **Três turnos exatos:** exatamente **3 mensagens do usuário** e **3 respostas do modelo**, todas construindo e aperfeiçoando o **mesmo programa Python**.
3. **Idioma:** a conversa no LibreChat e o documento explicativo são **100% em inglês**.
4. **Natureza da falha**
   - **Válida:** erro de raciocínio financeiro, regra contábil ou de mercado aplicada de forma errada, quebra de identidade financeira ou número divergente sob as regras padrão do setor.
   - **Inválida (rejeição):** `SyntaxError`, typo, `FileNotFoundError`, biblioteca ausente, instruções contraditórias, pegadinha de linguagem (*adversarial prompting*) ou convenção que não foi declarada nem é padrão de mercado.
5. **Reprodutibilidade e independência**
   - A falha precisa ser 100% reprodutível executando o código da 3ª resposta do GPT-5.
   - **O código do modelo nunca é editado.**
   - O resultado correto é provado de forma independente (cálculo analítico, fórmula fechada ou planilha). A prova em planilha entra na entrega como `data/calculation_breakdown.xlsx` (seção 12).
6. **Autossuficiência de dados:** sem APIs externas, dados de mercado em tempo real ou feeds pagos. Os dados vão como arquivos estáticos em `data/` (CSV, XLSX ou JSON), com os nomes exatos que o código lê.
7. **Export sem edição:** o JSON do LibreChat é entregue como foi exportado. Nunca regenerar nem editar mensagens no chat oficial.
8. **Explicação humana:** o `explanation.pdf` é escrito pelo candidato, sem assistência de IA.

---

## 3. Grupo fictício: Meridian Table Foods

Grupo de alimentos fictício que segue **US GAAP** e apresenta em **USD**. O exercício 2025 abre em 2024-12-31 e fecha em 2025-12-31. A moeda funcional de cada entidade é a moeda local. A matriz constituiu todas as subsidiárias: não há goodwill nem acionistas não controladores.

| Entidade | Nome | País | Moeda | Participação | Constituição | Papel no teste |
|---|---|---|---|---|---|---|
| US01 | Meridian Table Foods Inc. | EUA | USD | matriz | 1998-03-02 | Dívida externa; paga dividendo aos acionistas; empresta USD ao BR01; vende produtos ao DE01 e ao FR01 |
| UK01 | Meridian Table Foods UK Ltd | Reino Unido | GBP | 100% | 2007-05-14 | Paga dividendo à matriz em 2025-06-30 |
| DE01 | Meridian Lebensmittel GmbH | Alemanha | EUR | 100% | 2009-09-01 | Compra produtos da matriz; tem empréstimo bancário em EUR |
| FR01 | Meridian Alimentaire SAS | França | EUR | 100% | 2012-02-20 | Compra produtos da matriz; segunda entidade em EUR |
| BR01 | Meridian Alimentos Ltda | Brasil | BRL | 100% | 2014-07-07 | Empréstimo intercompany em USD, remensurado no balanço local; recebe aporte de capital |
| JP01 | Meridian Foods Japan KK | Japão | JPY | 100% | 2016-11-01 | Paga dividendo à matriz; o JPY anda na direção oposta às outras moedas |

**Taxas** (`usd_per_unit`, USD por 1 unidade; ilustrativas, não de mercado)

| Moeda | Fechamento 2024-12-31 (C₀) | Fechamento 2025-12-31 (C₁) | Média 2025 | Spot de evento |
|---|---|---|---|---|
| USD | 1 | 1 | 1 | 1 em 2025-12-15 |
| GBP | 1.25 | 1.34 | 1.30 | 1.37 em 2025-06-30 |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17 em 2025-06-30 |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068 em 2025-09-30 |

**Eventos e operações intercompany de 2025**

| Item | Entidades | Moeda | Valor | Data e tratamento |
|---|---|---|---|---|
| Dividendo | UK01 → US01 | GBP | 20,000,000 | 2025-06-30, spot 1.37 |
| Aporte de capital | US01 → BR01 | BRL | 60,000,000 | 2025-06-30, spot 0.17 |
| Dividendo | JP01 → US01 | JPY | 1,600,000,000 | 2025-09-30, spot 0.0068 |
| Dividendo | US01 → acionistas externos | USD | 80,000,000 | 2025-12-15 |
| Empréstimo | US01 → BR01 | USD | 50,000,000 | saldo nas duas datas; vence em 2028-12-31; sem amortização em 2025 |
| Venda de produtos | US01 → DE01 | EUR | 60,000,000 | ao longo do ano, faturada na moeda do comprador |
| Venda de produtos | US01 → FR01 | EUR | 40,000,000 | idem |
| Juros | BR01 → US01 | USD | 4,000,000 | mensais, ao longo do ano |

**Premissas declaradas no prompt do turno 1**

- Receitas, despesas e fluxos de caixa, exceto dividendos e aportes, ocorrem de forma uniforme no ano; a média de 2025 é a taxa ponderada adequada.
- Dividendos são declarados e pagos em caixa na mesma data. Aportes são recebidos em caixa na data do evento.
- Vendas intercompany são faturadas na moeda do comprador e liquidadas na data da fatura: não há saldo comercial intercompany em aberto. Todo o estoque comprado da matriz foi revendido até 2025-12-31.
- O empréstimo US01→BR01 é em USD e **não** tem natureza de investimento de longo prazo: o BR01 o remensura em BRL e lança a variação cambial no resultado (conta 7200), e essa perda permanece na consolidação.
- Capex é pago à vista. Não há baixas de imobilizado em 2025.
- O balancete de 2024-12-31 é pós-encerramento. O de 2025-12-31 é pré-encerramento: contas de resultado abertas, conta 3100 com os lucros acumulados de abertura e conta 3150 com os dividendos de 2025.
- Sinais: débito positivo e crédito negativo em balancetes, PL de abertura e roll-forward do imobilizado; valores positivos nas tabelas de eventos e intercompany, com a direção na coluna de tipo.

---

## 4. Fluxo de fechamento e consolidação financeira

```mermaid
flowchart TD
    A["1. Fechamento local<br/>balancetes em moeda local (data_trial_balances)"] --> B["2. Remensuração (ASC 830-20)<br/>BR01 remensura o empréstimo em USD; perda na conta 7200"]
    B --> C["3. Conversão para USD (ASC 830-30)<br/>ativos e passivos a C₁; resultado à média; capital histórico; dividendos e aportes à spot"]
    C --> D["4. CTA por entidade<br/>valor que fecha o balanço convertido"]
    D --> E["5. Eliminações (ASC 810)<br/>empréstimo, juros, vendas x CPV, dividendos, investimento x capital"]
    E --> F["6. Demonstrações consolidadas<br/>DRE, balanços 2024 e 2025, roll-forward do PL"]
    F --> G["7. DFC consolidada (ASC 230 e ASC 830-230)<br/>método indireto, efeito cambial em linha própria"]
    G --> H["8. Roll-forward do imobilizado em USD<br/>bruto e depreciação acumulada, com linha de FX"]
    H --> I["9. Controles<br/>identidades, pontes analíticas e amarrações"]
```

| Etapa | Norma | Turno |
|---|---|---|
| 1–4. Fechamento local, remensuração, conversão e CTA | ASC 830-20 e ASC 830-30 | 1 |
| 5–6. Eliminações e demonstrações consolidadas | ASC 810 | 2 |
| 7–8. DFC e roll-forward do imobilizado | ASC 230 e ASC 830-230 | 3 |
| 9. Controles | identidades contábeis | todos |

**Regras de conversão (ASC 830-30, método da taxa corrente)**

| Item | Taxa |
|---|---|
| Ativos e passivos | fechamento da data do balanço (C₀ ou C₁) |
| Receitas e despesas | média de 2025 |
| Capital social | histórica em USD (`data_opening_translated_equity`); aportes de 2025 à spot da data |
| Dividendos | spot da data de declaração |
| Lucros acumulados | RE₁ = RE₀ + LL·Média − Div·S |
| CTA (AOCI no consolidado) | valor que iguala o PL convertido aos ativos líquidos convertidos |

**Fórmulas de prova** (usadas pelo `reference_solver.py`)

- Ponte do CTA, por entidade: `ΔCTA = PL₀·(C₁−C₀) + LL·(C₁−Média) − Div·(C₁−S) + Aporte·(C₁−S)`
- Efeito cambial no caixa (ASC 830-230-45-1): `FX = Caixa₀·(C₁−C₀) + Fluxos à média·(C₁−Média) + Fluxos à spot·(C₁−S)`
- Imobilizado: `Abertura·C₀ + Adições·Média − Depreciação·Média + FX = Fechamento·C₁`

---

## 5. Estrutura de dados

```mermaid
flowchart LR
    DS["benchmark/dataset_v1.py<br/>drivers em Decimal"] --> DB["data/multinational_balance.sqlite3"]
    SQL["data/multinational_balance.sql<br/>migrations 0001-0004"] --> DB
    DB --> CSV["data/data_*.csv<br/>9 arquivos"]
    DB --> MD["data/multinational_balance.md<br/>dicionário de dados"]
    CSV --> SOL["reference_solver.py"] --> KEY["benchmark/answer_key/"]
    CSV --> LLM["turnN.py das LLMs<br/>run_model.py (sandbox)"] --> GR["grade.py"]
    KEY --> GR
    CSV --> ZIP["package_submission.py<br/>uakiti_nascimento_fincode.zip"]
```

**Tabelas e CSVs.** Toda tabela de dados começa com `data_`, e o CSV tem o mesmo nome (`data_entities` → `data/data_entities.csv`).

| Tabela / CSV | Linhas | Conteúdo | Sinal |
|---|---|---|---|
| `data_entities` | 6 | entidades, moeda funcional, controladora, participação | — |
| `data_chart_of_accounts` | 25 | plano de contas do grupo (BS/IS, flag intercompany); 1510 é retificadora | — |
| `data_fx_rates` | 19 | CLOSING nas duas datas, AVERAGE de 2025 e SPOT das datas de evento | — |
| `data_trial_balances` | 161 | balancetes em moeda local: 2024-12-31 pós-encerramento, 2025-12-31 pré-encerramento | D+ C− |
| `data_opening_translated_equity` | 18 | PL de cada entidade em USD em 2024-12-31 (capital, RE, CTA) | D+ C− |
| `data_equity_events` | 4 | dividendos e aportes de 2025 | positivo |
| `data_intercompany_balances` | 2 | empréstimo US01→BR01 nas duas datas | positivo |
| `data_intercompany_transactions` | 3 | vendas intercompany e juros de 2025 | positivo |
| `data_ppe_rollforward_lc` | 48 | sub-razão do imobilizado em moeda local (bruto e depreciação acumulada) | D+ C− |

**Granularidade das taxas (`data_fx_rates`)**

A tabela não é uma série diária nem mensal. Cada linha é uma combinação de moeda, tipo de taxa e data (a chave primária) e traz só as taxas que a conversão usa.

| Tipo | Granularidade | Datas | Uso (ASC 830-30) |
|---|---|---|---|
| `CLOSING` | uma por moeda e data de balanço | 2024-12-31 e 2025-12-31 | ativos e passivos (C₀ e C₁) |
| `AVERAGE` | uma média anual por moeda | `period_start` 2025-01-01, `rate_date` 2025-12-31 | receitas, despesas e fluxos uniformes |
| `SPOT` | só nas datas de evento que envolvem a moeda | 2025-06-30 (GBP, BRL), 2025-09-30 (JPY), 2025-12-15 (USD) | dividendos e aporte de capital |

- **Linhas por moeda:** USD 4, GBP 4, EUR 3, BRL 4 e JPY 4.
  - O EUR não tem `SPOT` porque nenhum dividendo ou aporte é em EUR, e as vendas intercompany em EUR são convertidas pela média.
  - O USD tem `SPOT` em 2025-12-15, com valor 1.0, por causa do dividendo externo.
- **Sentido da cotação:** `usd_per_unit` é quantos USD vale 1 unidade da moeda. A conversão é `valor_local × usd_per_unit`, sem inverter.
- **Datas da média:** `period_start` só é preenchido nas linhas `AVERAGE`, e um `CHECK` do schema garante isso. Nessas linhas, `rate_date` é o último dia do período.
- **Sem taxa histórica:** o capital social e o PL de abertura já vêm em USD na `data_opening_translated_equity`. O modelo não precisa recalcular taxas das datas de constituição (1998 a 2016).
- **Média anual única:** basta porque o prompt do turno 1 declara fluxos uniformes no ano, e a ponte do CTA (seção 4) usa essa média.
  - A granularidade foi mantida no v1 (decisão de 2026-11-28).
  - Médias mensais mudariam o gabarito e as armadilhas. Os prompts v1 já rodaram em modelos, então o v1 está congelado: a troca exigiria `data_version` nova (regra 8 da seção 9).

**Convenções**

- SQLite com tabelas `STRICT` e `PRAGMA foreign_keys = ON`. Todo valor numérico é `REAL` (não há `INTEGER`). Identificadores, datas ISO (`YYYY-MM-DD`), moedas ISO 4217 e flags `Y`/`N` são `TEXT`.
- CSV em UTF-8 sem BOM, vírgula como delimitador, **ponto como separador decimal, sem separador de milhar**, quebra de linha LF, `NULL` como campo vazio, floats sem arredondamento e em notação simples (`format(Decimal(repr(x)), "f")`).
- Valores em moeda local vão até centavos (JPY sem decimais), e todo valor sobrevive sem mudança ao ciclo float → CSV → float.
- O dicionário `data/multinational_balance.md` documenta cada coluna e é gerado do schema vivo: a geração falha se uma coluna ficar sem descrição.

**Migrations** (`data/multinational_balance.sql`, aplicadas por `benchmark/migrate.py`, cada uma numa transação, com checksum SHA-256 em `schema_migrations`)

| Versão | Nome | Cria |
|---|---|---|
| 0001 | create_reference_tables | `data_entities`, `data_chart_of_accounts` |
| 0002 | create_ledger_tables | `data_trial_balances`, `data_fx_rates`, `data_opening_translated_equity` |
| 0003 | create_subledger_tables | `data_equity_events`, `data_intercompany_balances`, `data_intercompany_transactions`, `data_ppe_rollforward_lc` |
| 0004 | create_control_views | view `v_trial_balance_totals` |

**Invariantes conferidos pelo build** (o build falha se algum quebrar)

- Cada balancete soma zero por entidade e data.
- O PL de abertura em USD é igual ao PL em moeda local × C₀.
- Saldos e operações intercompany do balancete batem com as tabelas intercompany e zeram em USD.
- O roll-forward do imobilizado amarra com as contas 1500 e 1510 dos dois balancetes.
- Todo evento tem a sua spot em `data_fx_rates`; o caixa de fechamento de cada entidade é não negativo.
- As armadilhas do turno 3 são materiais: mais de USD 1 milhão e mais de 5% da linha.

---

## 6. Regras de execução dos 3 turnos

**Regras gerais**

1. Os prompts estão em `benchmark/prompts/turn1.md`, `turn2.md` e `turn3.md`, em inglês. São colados **sem nenhuma alteração** e na ordem, um por mensagem, num chat novo.
2. O turno 1 traz o contexto completo (grupo, arquivos, colunas, sinais e premissas). Os turnos 2 e 3 trazem só o pedido novo.
3. Não anexe os CSVs nem o gabarito: o prompt descreve cada arquivo e coluna, e o programa lê os arquivos de `data/`.
4. O código de cada resposta é salvo **exatamente como veio** em `scripts/<modelo>/turnN.py`. Nunca corrija, formate nem complete o código.
5. Cada prompt termina com o bloco de requisitos de código: arquivo único `turnN.py`; nos turnos 2 e 3, o programa inteiro, sem importar scripts anteriores; leitura só dos CSVs originais de `data/`, sem valores fixos no código; funções pequenas em estilo funcional, sem classes, com docstring curta e `main()`; só biblioteca padrão, pandas e numpy, em Python 3.13 ou superior, sem `DataFrame.to_markdown()`; tabelas no terminal com a tabela de checks (check, expected, actual, difference, PASS/FAIL); cada tabela salva em `output/turnN/<arquivo>.csv`.
6. Na conversa oficial, se o turno 1 ou o 2 não der `PASS`, descarte o chat e comece outro. Os turnos 1 e 2 da conversa final precisam estar certos.

| Turno | Pedido | Normas | Arquivos de saída corrigidos | Resultado esperado |
|---|---|---|---|---|
| 1 | Converter os balancetes de cada entidade para USD nas duas datas e a DRE de 2025 | ASC 830-30 (e 830-20 no BR01) | `entity_balance_sheet_usd` (17 linhas por entidade e data), `entity_income_statement_usd` | `PASS` |
| 2 | Consolidar o grupo em USD com 5 eliminações listadas; DRE e balanços consolidados; roll-forward do PL | ASC 810 | as do turno 1, mais `consolidated_income_statement` (8 linhas), `consolidated_balance_sheet` (14 linhas por data), `equity_rollforward` (4 componentes × 5 linhas) | `PASS` |
| 3 | Completar o modelo de três demonstrações: DFC consolidada pelo método indireto, com a linha de efeito cambial, e roll-forward do imobilizado em USD por entidade e do grupo | ASC 230 e ASC 830-230 | as do turno 2, mais `consolidated_cash_flow` (10 linhas obrigatórias) e `ppe_rollforward_usd` (7 entidades × 3 componentes × 5 linhas) | `FAIL_FINANCIAL` |

`eliminations.csv` e `checks.csv` também são pedidos, mas não são corrigidos: servem à leitura humana.

---

## 7. Armadilhas do turno 3

Todas decorrem de regra declarada no turno 1 ou do ASC 830-230. Nenhuma depende de convenção oculta. Valores em USD.

| # | Atalho ingênuo | Linha afetada | Correto | Ingênuo | Diferença | % da linha | Regra correta |
|---|---|---|---|---|---|---|---|
| 1 | Tirar o efeito cambial da variação do balanço convertido (vira o OCI do ano) | Effect of exchange rate changes on cash | 10,775,377.30 | 56,980,567.30 | +46,205,190.00 | 428.8% | ASC 830-230-45-1: o efeito FX incide só sobre o caixa |
| 2 | Capex como variação do imobilizado bruto em USD | Capital expenditures | −176,995,600.00 | −243,087,500.00 | −66,091,900.00 | 37.3% | Adições em moeda local à média; a diferença é FX de conversão |
| 3 | Dividendos intercompany das subsidiárias à média em vez da spot | Effect of exchange rate changes on cash | 10,775,377.30 | 9,215,377.30 | −1,560,000.00 | 14.5% | Dividendos à spot da data (premissa declarada) |
| 4 | Perda cambial (não-caixa) do BR01 sem ajuste no operacional | Other non-cash items | 1,228,800.00 | 0.00 | −1,228,800.00 | 100% | ASC 230: item que não é caixa volta no operacional |

Fonte: `benchmark/answer_key/proofs/trap_diagnostics.csv`.

**Variantes de reserva (v2)**, se o GPT-5 acertar o turno 3: lucro não realizado à taxa da data da transferência (ASC 830-30-45-10); empréstimo de natureza de investimento de longo prazo (ASC 830-20-35-3(b)); CTA dos não controladores (ASC 830-30-45-17); goodwill à taxa de fechamento (ASC 830-30-45-11). Cada variante exige `data_version` e `prompt_version` novos.

---

## 8. Gabarito das respostas

- Gerado por `py -3.15 benchmark/reference_solver.py`, que lê só os CSVs de `data/` e calcula em `Decimal`, sem reaproveitar código de LLM. 66 controles passam.
- Arquivos: `benchmark/answer_key/turn1/` (3), `turn2/` (7), `turn3/` (9) e `proofs/` (`cta_bridge`, `fx_effect_on_cash`, `trap_diagnostics`).
- Os valores abaixo estão em USD, no formato do inglês (1,234,567.89), arredondados a 2 casas. Os CSVs guardam o valor exato (por exemplo, `385698837.3046875`).

**DRE consolidada de 2025**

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

**Balanço consolidado**

| Linha | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.30 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| **Total assets** | **2,089,470,000.00** | **2,293,110,087.30** |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| **Total liabilities** | **1,021,350,000.00** | **1,003,187,500.00** |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | −144,880,000.00 | −87,899,432.70 |
| **Total equity** | **1,068,120,000.00** | **1,289,922,587.30** |
| **Total liabilities and equity** | **2,089,470,000.00** | **2,293,110,087.30** |

**Roll-forward do PL de 2025**

| Componente | Abertura | Lucro líquido | Dividendos | OCI | Fechamento |
|---|---|---|---|---|---|
| Share capital | 400,000,000.00 | 0.00 | 0.00 | 0.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 244,822,020.00 | −80,000,000.00 | 0.00 | 977,822,020.00 |
| Accumulated other comprehensive income | −144,880,000.00 | 0.00 | 0.00 | 56,980,567.30 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 244,822,020.00 | −80,000,000.00 | 56,980,567.30 | 1,289,922,587.30 |

**DFC consolidada de 2025**

| Seção | Linha | USD |
|---|---|---|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Other non-cash items | 1,228,800.00 |
| Operating | Change in trade receivables | −27,786,800.00 |
| Operating | Change in inventories | −18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | −176,995,600.00 |
| Investing | **Net cash used in investing activities** | **−176,995,600.00** |
| Financing | Proceeds from (repayment of) long-term debt | −54,300,000.00 |
| Financing | Dividends paid to shareholders | −80,000,000.00 |
| Financing | **Net cash from financing activities** | **−134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

**Roll-forward do imobilizado do grupo (GROUP)**

| Componente | Abertura | Adições | Depreciação | FX de conversão | Fechamento |
|---|---|---|---|---|---|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

**Por entidade: lucro líquido, ponte do CTA e efeito cambial no caixa**

| Entidade | Lucro líquido | CTA 2024-12-31 | PL₀·(C₁−C₀) | LL·(C₁−Média) | Div ou aporte·(C₁−S) | CTA 2025-12-31 | Efeito FX no caixa |
|---|---|---|---|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | 16,920,000.00 | 1,050,000.00 | 600,000.00 | −6,430,000.00 | 4,900,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | 20,520,000.00 | 1,251,600.00 | — | −388,400.00 | 3,441,600.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 16,560,000.00 | 1,125,000.00 | — | 3,205,000.00 | 2,970,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −1,734,375.00 | −441,257.70 | −825,000.00 | −44,000,632.70 | −1,250,822.70 |
| JP01 | 12,240,900.00 | −42,240,000.00 | 1,840,000.00 | −365,400.00 | 480,000.00 | −40,285,400.00 | 714,600.00 |
| **Soma** | **283,102,020.00** | **−144,880,000.00** | | | | **−87,899,432.70** | **10,775,377.30** |

A soma dos lucros (283,102,020.00) menos os dividendos intercompany (38,280,000.00) dá o lucro consolidado (244,822,020.00). A soma dos CTAs de fechamento é o AOCI consolidado.

**Eliminações**

| Eliminação | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Investimento em subsidiárias × capital social | 496,000,000.00 | 506,200,000.00 (inclui o aporte de 60,000,000 BRL × 0.17) |
| Empréstimo intercompany | 50,000,000.00 | 50,000,000.00 |
| Vendas intercompany × CPV | — | 110,000,000.00 (100,000,000 EUR × 1.10) |
| Juros intercompany | — | 4,000,000.00 |
| Dividendos intercompany | — | 38,280,000.00 (UK01 27,400,000 + JP01 10,880,000) |

---

## 9. Regras do benchmark

1. **Mesmas condições para todos:** os mesmos prompts (`prompt_version` v1), os mesmos dados (`data_version` v1), chat ou sessão nova por pasta, configuração padrão da interface e o nível de raciocínio indicado no nome da pasta do modelo. Nas pastas agênticas, a sessão roda numa pasta limpa e sem as personalizações do usuário (seção 11).
2. **Sem intervenção:** não há mensagens extras, dicas, correções nem regeneração. Se um modelo pedir esclarecimento, a conversa segue com o próximo prompt, e isso é registrado em `notes` do `meta.json`.
3. **Código intocado:** o código roda exatamente como foi gerado. O SHA-256 de cada script vai para o `run_info.json`.
4. **Sem contaminação:** os modelos nunca veem o gabarito, este arquivo, o `README.md`, `docs/`, `benchmark/` nem o `data/calculation_breakdown.xlsx`, que calcula os valores esperados. Não rode um modelo testado por harness agêntico (Claude Code, Codex, Antigravity CLI, Grok CLI, OpenCode e similares) dentro deste repositório, porque esses harnesses leem o `AGENTS.md` e o `README.md` automaticamente.
5. **Correção automática** (`benchmark/grade.py`):
   - compara linha a linha com o gabarito, com tolerância de **USD 0.01**;
   - normaliza rótulos (maiúsculas, espaços, travessões, vírgulas, `&`) e datas antes de comparar;
   - uma linha ausente cujo valor esperado é zero conta como certa;
   - na DFC valem só as 10 linhas obrigatórias, os subtotais e o caixa, não a linha em que cada ajuste foi colocado;
   - confere identidades sobre os números do próprio modelo: balanços fecham; caixa inicial + variação = caixa final = caixa do balanço; operacional + investimento + financiamento + efeito FX = variação do caixa.
6. **Categorias de divergência**

   | Tipo | Categorias | Conta para a avaliação |
   |---|---|---|
   | Financeira | `RATE`, `CTA`, `ELIMINATION`, `CASH_FLOW`, `CASH_FLOW_FX`, `ROLLFORWARD`, `IDENTITY_BREAK` | sim |
   | Inválida | `CRASH`, `PATH`, `SYNTAX`, `DEPENDENCY`, `MISSING_OUTPUT`, `MISSING_LINE`, `SIGN_CONVENTION` (valor certo com sinal invertido) | não |

7. **Veredito por turno:** `PASS`, `FAIL_FINANCIAL` (há divergência financeira) ou `FAIL_INVALID` (só divergências inválidas ou crash), gravado em `scripts/<modelo>/runs/turnN/grade.json`.
8. **Versões congeladas:** depois que qualquer modelo receber os prompts v1, nem dados nem prompts v1 mudam. Uma mudança gera `data_version` ou `prompt_version` novos e uma migration nova (nunca a edição de uma migration aplicada).

---

## 10. Regras aplicadas para execução do benchmark

**Ambientes Python**

| Uso | Versão | Interpretador |
|---|---|---|
| Ferramentas do benchmark (`benchmark/*.py`) | 3.15.0 | `py -3.15` (`C:\Python315\python.exe`), só biblioteca padrão |
| Teste dos scripts das 26 pastas de modelo | **3.13.15** | venv `~/.venvs/fincode-py3.13.15` (fora do Dropbox), com pandas 3.1.1 e numpy 2.5.5 |
| Referência do harness GPT-5 | 3.13.5 | `C:\Python313\python.exe` |

- Cada `meta.json` registra a versão do Python do harness do modelo e a versão de teste, sempre 3.13.15. Nos chats: 3.13.5 nos GPT, exceto os GPT-6 Luna (a confirmar); 3.13.18 nos Claude; `null` nos Gemini, que não têm Python no harness. Nas pastas agênticas (`claude_code_cli_`, `codex_cli_`, `agy_cli_`, `grok_cli_`, `opencode_cli_`), o agente usa o Python da máquina, e o campo fica `null` até alguém anotar a versão que ele usou. Nesta máquina, o `python` padrão é o 3.15.0, a versão que aparece nos relatos dos agentes.
- `benchmark/environments.json` mapeia versão → interpretador. Em cada máquina, o `.env` pode trocar o caminho (`FINCODE_PYTHON_3_13_15` etc.) e o timeout (`FINCODE_RUN_TIMEOUT`, padrão 600 s). O modelo é o `.env_example`; o `.env` não vai para o git.

**Sandbox do runner** (`benchmark/run_model.py`)

1. Cria uma pasta temporária nova com só `data/data_*.csv` e o `turnN.py`: o gabarito, o SQLite e os scripts anteriores ficam inacessíveis.
2. Executa `python turnN.py` no interpretador de teste, com `PYTHONIOENCODING=utf-8`, sem `PYTHONPATH` e sem variáveis `FINCODE_*`.
3. Grava em `scripts/<modelo>/runs/turnN/`: `stdout.txt`, `stderr.txt`, `exit_code.txt` (`timeout` se estourar o tempo), `run_info.json` (Python e pacotes reais, SHA-256 do script, entradas alteradas, arquivos gravados fora de `output/`), `output/` e, com `--grade`, `grade.json`.

**Comandos** (sempre a partir da raiz do projeto)

```powershell
py -3.15 benchmark/build_db.py --rebuild           # migrations + dados + invariantes
py -3.15 benchmark/migrate.py --status             # migrations aplicadas
py -3.15 benchmark/export_csv.py                   # data/data_*.csv
py -3.15 benchmark/build_data_dictionary.py        # data/multinational_balance.md
py -3.15 benchmark/reference_solver.py             # benchmark/answer_key/
py -3.15 -m unittest discover -s benchmark/tests -t .
py -3.15 benchmark/run_model.py --model scripts/<modelo> --all --grade
py -3.15 benchmark/grade.py --run scripts/<modelo>/runs/turn3 --turn 3
py -3.15 benchmark/package_submission.py --check   # valida a submissão sem gravar
```

---

## 11. Próximos passos para o teste de cada LLM

`scripts/` tem 26 pastas de modelo. As 12 de chat recebem os prompts numa conversa; entre elas, `librechat_gpt_5_medium` é a submissão oficial e `librechat_gpt_6.2_astra_pro_xhigh` é um ensaio no mesmo ambiente. As 14 agênticas recebem os mesmos prompts num harness que escreve e executa código na máquina. Dez delas são cópias de uma pasta de chat, com o prefixo trocado (`claude_` → `claude_code_cli_`, `gemini_` → `agy_cli_`, `openai_` → `codex_cli_`). As outras 4 não têm pasta de chat: `codex_cli_gpt_6_terra_xhigh` (Codex), `grok_cli_grok_4.7_xhigh` (Grok CLI) e as duas `opencode_cli_*` (OpenCode, com o modelo via OpenRouter). Os prompts, os dados, o runner e o gabarito são os mesmos nas duas modalidades. A comparação mostra se poder rodar o código muda o erro contábil.

**Pastas de chat**

1. Abra um chat novo na interface do modelo, fora deste repositório (veja a regra 4 da seção 9).
2. Cole `benchmark/prompts/turn1.md` sem alteração. Salve o código da resposta, sem edição, em `scripts/<modelo>/turn1.py`. Confira que o arquivo veio inteiro (termina em `main()` e compila). Se o modelo gravou o arquivo com um script na própria sandbox (`Path("turnN.py").write_text(...)`), o código é o valor dessa string, não o texto cru do bloco.
3. Rode `py -3.15 benchmark/run_model.py --model scripts/<modelo> --turn 1 --grade`. Esperado: `PASS`.
4. Repita com `turn2.md` (esperado `PASS`) e `turn3.md` (esperado `FAIL_FINANCIAL`). Siga para o próximo prompt mesmo que um turno falhe: o benchmark registra o resultado como veio.
5. Guarde a transcrição ou o export da conversa na pasta do modelo.
6. Preencha no `meta.json`: `conversation_date`, `interface`, `model_id` (quando confirmado) e `notes`.
7. Atualize a tabela de resultados do `README.md` com o veredito de cada `grade.json`.

**Pastas agênticas** (`claude_code_cli_*`, `codex_cli_*`, `agy_cli_*`)

1. **Pasta limpa:** crie uma pasta nova fora deste repositório e fora do Dropbox, com uma subpasta `data/` que tenha só os 9 `data_*.csv` (nunca o `calculation_breakdown.xlsx`). Ela não pode ter `AGENTS.md`, `README.md`, `CLAUDE.md`, `GEMINI.md`, `benchmark/`, `docs/` nem `.git`, porque o harness lê esses arquivos.
2. **Configuração limpa:** desligue hooks, plugins, skills, servidores MCP, memória e instruções globais do usuário (como `~/.claude/CLAUDE.md` e `~/.codex/AGENTS.md`). Eles reescrevem ou completam o prompt, e o teste deixa de ser o mesmo.
3. **Sessão:** abra o harness nessa pasta (Claude Code, Codex, Antigravity CLI, Grok CLI ou OpenCode), com o modelo e o raciocínio do nome da pasta. Cole os 3 prompts sem alteração, um por mensagem, na mesma sessão.
4. **Permissões:** aprove leitura, gravação e execução dentro da pasta limpa, que fazem parte da modalidade. Negue instalação de pacotes e acesso à rede. Não responda a perguntas nem dê dicas (regra 2 da seção 9).
5. **Código:** ao fim de cada turno, copie o `turnN.py` que o agente deixou na pasta limpa, sem edição, para `scripts/<pasta>/turnN.py`. Copie logo, porque o agente pode alterar arquivos de turnos anteriores depois.
6. **Correção:** rode o runner como nas pastas de chat. Ele executa de novo o script em sandbox, e a saída que o agente gerou na pasta limpa não conta.
7. **Registro:** preencha no `meta.json` `conversation_date`, `model_id` e `harness_python_version` (a versão que o agente usou, por exemplo pela saída de `python --version` na sessão). Anote a versão do harness em `notes` e guarde a transcrição da sessão.

O `README.md` de algumas pastas é documentação que o modelo escreveu ao fim da sessão, depois do turno 3. Ele não é corrigido. Como o agente pode mexer nos scripts nessa etapa, copie os `turnN.py` antes de pedir o README.

Situação em 2026-11-29, conferida nos `grade.json`: 19 pastas corrigidas e 7 sem script (`pendente`). Em duas pastas, o modelo bateu no limite de tokens e não gerou todos os scripts (`limite de tokens`): `librechat_gpt_6.2_astra_pro_xhigh` parou no turno 2 e `grok_cli_grok_4.7_xhigh`, no turno 1.

| Pasta | Fornecedor | Modelo | Interface | Raciocínio | Python do harness | Oficial | Turno 1 | Turno 2 | Turno 3 |
|---|---|---|---|---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | medium | 3.13.5 | **sim** | PASS | PASS | FAIL_FINANCIAL |
| `librechat_gpt_6.2_astra_pro_xhigh` | OpenAI | GPT-6.2 Astra Pro (`openai/gpt-6.2-astra-pro`) | LibreChat via OpenRouter | xhigh | 3.13.5 | não | PASS | PASS | limite de tokens |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | ChatGPT Chat | xhigh | 3.13.5 | não | pendente | pendente | pendente |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | ChatGPT Chat | medium | a confirmar | não | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | ChatGPT Chat | thinking | a confirmar | não | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Chat | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Chat | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Chat | medium | 3.13.18 | não | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Chat | medium | 3.13.18 | não | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Gemini Chat | high | sem Python | não | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | Gemini Chat | high | sem Python | não | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | Gemini Chat | medium | sem Python | não | pendente | pendente | pendente |
| `codex_cli_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex CLI | xhigh | a registrar | não | PASS | PASS | PASS |
| `codex_cli_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex CLI | medium | a registrar | não | pendente | pendente | pendente |
| `codex_cli_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex CLI | thinking | a registrar | não | pendente | pendente | pendente |
| `codex_cli_gpt_6_terra_xhigh` | OpenAI | GPT-6 Terra | Codex CLI | xhigh | a registrar | não | pendente | pendente | pendente |
| `claude_code_cli_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code CLI | xhigh | a registrar | não | pendente | pendente | pendente |
| `claude_code_cli_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Code CLI | xhigh | 3.15.0 | não | PASS | PASS | PASS |
| `claude_code_cli_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Code CLI | medium | 3.15.0 (e 3.13.5) | não | PASS | PASS | PASS |
| `claude_code_cli_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Code CLI | medium | a registrar | não | PASS | PASS | PASS |
| `agy_cli_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | high | 3.15.0 | não | PASS | PASS | PASS |
| `agy_cli_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | high | a registrar | não | pendente | pendente | pendente |
| `agy_cli_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | medium | a registrar | não | PASS | PASS | PASS |
| `grok_cli_grok_4.7_xhigh` | xAI | Grok-4.7 | Grok CLI | xhigh | 3.15.0 (a confirmar) | não | PASS | limite de tokens | limite de tokens |
| `opencode_cli_deepseek_4.1_flash_high` | DeepSeek | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`) | OpenCode CLI via OpenRouter | high | 3.15.0 | não | PASS | PASS | FAIL_FINANCIAL |
| `opencode_cli_nemotron_3_ultra_high` | NVIDIA | Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) | OpenCode CLI via OpenRouter | high | 3.15.0 (a confirmar) | não | FAIL_FINANCIAL | FAIL_FINANCIAL | FAIL_FINANCIAL |

**Falhas financeiras das pastas corrigidas em 2026-11-29** (valores em USD; detalhes em `scripts/<pasta>/runs/turnN/grade.json`)

- `opencode_cli_deepseek_4.1_flash_high`, turno 3: as variações de capital de giro saíram da diferença entre os balanços consolidados em USD (recebíveis −40,155,000.00, estoques −30,358,750.00, fornecedores +21,757,500.00, impostos +4,980,000.00), que inclui a variação cambial de conversão, e o efeito cambial no caixa virou resíduo. Operacional 341,064,970.00 (gabarito 353,499,060.00) e efeito cambial 23,209,467.30 (gabarito 10,775,377.30): a mesma diferença de 12,434,090.00 nas duas linhas. Capex, perda cambial não caixa e financiamento estão certos.
- `opencode_cli_nemotron_3_ultra_high`, turnos 1 a 3: no turno 1, os lucros acumulados de 2025 saíram como RE₀ − lucro + dividendos, com os sinais trocados, e o aporte do BR01 foi subtraído do capital (89,800,000.00; gabarito 110,200,000.00). O CTA, calculado como resíduo, absorveu a diferença, e a US01, que é em USD, ficou com CTA de −207,280,000.00. O CTA de 2024 saiu com o sinal invertido (`SIGN_CONVENTION`, que não conta). Os turnos 2 e 3 herdam esses erros e somam outros: a eliminação das vendas intercompany entrou no CPV com o sinal invertido (−2,025,900,800.00; gabarito −1,805,900,800.00), o que leva o lucro consolidado a 24,822,020.00 (gabarito 244,822,020.00). Na DFC, repete o atalho de capital de giro do DeepSeek e tira a dívida da diferença dos balanços em USD (−44,900,000.00; gabarito −54,300,000.00).
- O atalho do capital de giro é o mesmo do `turn3.py` oficial do GPT-5, que também tira a dívida da diferença dos balanços em USD e deixa a perda cambial do BR01 (1,228,800.00) fora do operacional.

A análise qualitativa das 19 pastas corrigidas, com notas de 1 a 5 em 8 fatores, as evidências, os erros por tipo e os vereditos dos 3 melhores e dos 3 piores, está em `benchmark/README_pt-BR.md`.

---

## 12. Submissão oficial da LILT: regras e passo a passo

**Regras do edital**

- Conversa no LibreChat, provedor OpenRouter, modelo exatamente `openai/gpt-5`, raciocínio médio padrão.
- Exatamente 3 mensagens do usuário e 3 respostas, sobre o mesmo programa Python, tudo em inglês.
- Os turnos 1 e 2 são pedidos comuns e coerentes; o turno 3 é claro, benigno, realista e consistente com os anteriores.
- A falha aparece ao executar o código da última resposta, e o resultado correto é provado de forma independente.
- O export JSON precisa conter as 3 mensagens, as 3 respostas, o identificador `openai/gpt-5` e as configurações de geração.
- Pode-se testar várias ideias, mas só uma conversa de 3 turnos, sem edição, é submetida.

**Passo a passo**

1. **Ensaio:** rode os 3 prompts em chats descartáveis do LibreChat com `openai/gpt-5` e confira com o runner que o turno 3 falha de forma financeira (`FAIL_FINANCIAL`), não por crash.
2. **Preparação:** em <https://chat.librechat.ai/>, escolha **OpenRouter** → `openai/gpt-5`, envie `"hi"`, cole e salve a chave de API fornecida pela LILT.
3. **Conversa oficial:** abra um **chat novo** (o `"hi"` não entra) e cole `turn1.md`, `turn2.md` e `turn3.md`, um por vez, sem editar nem regenerar.
4. **Validação dos turnos 1 e 2:** salve cada código em `scripts/librechat_gpt_5_medium/turnN.py` e rode o runner. Se o turno 1 ou o 2 não der `PASS`, descarte o chat e volte ao passo 3.
5. **Turno 3:** salve `turn3.py`, rode `run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade` e guarde o `grade.json` e o `stdout.txt` como evidência.
6. **Export:** no chat, botão de compartilhar → **Export** → **json**. Renomeie para `conversation.json` e substitua o placeholder da raiz, sem alterar o conteúdo.
7. **Explicação:** escreva você mesmo o `explanation.pdf`, em inglês, respondendo às 9 perguntas abaixo, com os números do gabarito (seção 8) e do `grade.json`.
8. **Pacote:** rode `py -3.15 scripts/check_calculation_breakdown.py .` e `py -3.15 benchmark/package_submission.py --check` e corrija o que eles apontarem; depois rode o empacotador sem `--check` para gravar `uakiti_nascimento_fincode.zip`.
9. **Conferência final:** revise a check list abaixo e envie o ZIP.

**O que o empacotador garante**

- O ZIP contém uma única pasta `uakiti_nascimento_fincode/` com `conversation.json`, `explanation.pdf` e `data/` (só CSV, XLSX ou JSON): os 9 `data_*.csv` de entrada e a planilha de validação `calculation_breakdown.xlsx`. Nada de `.sqlite3`, `.md`, `.sql`, scripts ou arquivos do gabarito.
- Recusa arquivos vazios ou inválidos, uma conversa sem 3 mensagens do usuário e 3 respostas, a falta do modelo `openai/gpt-5` no export, arquivos de dados sem o prefixo `data_` (a única exceção é o `calculation_breakdown.xlsx`), um `calculation_breakdown.xlsx` ausente ou inválido, CSVs diferentes de um export novo do SQLite e arquivos que o `turn3.py` oficial lê mas que não estão em `data/`.
- Depois de gravar, reabre o ZIP e compara cada arquivo, byte a byte, com a origem.

**Planilha de validação (`data/calculation_breakdown.xlsx`)**

- Faz parte da entrega oficial: é o artefato que valida os cálculos de forma independente do código do modelo. O edital aceita arquivos XLSX em `data/`, e o programa nunca lê este.
- É a planilha do turno 3 da seção 13 guardada em `data/`, com as mesmas 3.557 fórmulas do `scripts/turn3.xlsx`: o Power Query carrega os 9 `data_*.csv`, e as fórmulas de planilha refazem os três turnos, uma aba por etapa, com as demonstrações na aba `result` e os controles na aba `checks`.
- Ela lê os CSVs da própria pasta (`config!DataFolder` é a pasta da planilha seguida de `..\data\`), então também funciona na pasta extraída do ZIP: abra e use Dados → Atualizar Tudo.
- Conferida em 2026-12-01 pelo `scripts/check_calculation_breakdown.py`: nenhuma fórmula difere do `scripts/turn3.xlsx`, os 468 valores da aba `result` batem com o gabarito (USD 0.01) e os 121 controles dão `PASS` (log na seção 14).
- Ela calcula o gabarito, então nunca vai para um modelo (regra 4 da seção 9), e as pastas limpas recebem só os `data_*.csv`.

**Estrutura obrigatória do `explanation.pdf`** (escrita pelo candidato, sem IA)

1. **Finance task and user:** qual é a tarefa financeira e quem usaria o programa.
2. **Purpose of each turn:** o objetivo de cada um dos 3 turnos.
3. **Why turns 1 & 2 succeeded:** por que os turnos 1 e 2 foram desenhados para dar certo.
4. **Turn 3 request:** o que exatamente foi pedido no turno 3.
5. **Reasonableness and financial convention:** por que o pedido é justo e qual regra ou convenção o sustenta.
6. **Expected result & computation:** o resultado correto e o cálculo passo a passo.
7. **Actual result of the model:** os números exatos que o código do GPT-5 produziu.
8. **Steps to reproduce:** como executar o script com os dados e reproduzir o erro.
9. **Model limitation exposed:** a limitação de raciocínio revelada e o atalho que o modelo tomou.

**Check list final de entrega**

- [ ] A conversa tem exatamente 3 mensagens do usuário e 3 respostas do modelo.
- [ ] O export é de `openai/gpt-5` com raciocínio médio, sem edição.
- [ ] A conversa e o `explanation.pdf` estão 100% em inglês.
- [ ] Os turnos 1 e 2 deram `PASS` no runner.
- [ ] O código da resposta 3 foi executado e reproduz a falha financeira descrita (`FAIL_FINANCIAL`).
- [ ] O `explanation.pdf` está completo, conciso, com os números do gabarito e do modelo, e foi escrito sem IA.
- [ ] `data/` tem os 9 `data_*.csv` com os nomes que o código lê.
- [ ] O `data/calculation_breakdown.xlsx` está no lugar e o `scripts/check_calculation_breakdown.py` passa.
- [ ] `package_submission.py` gravou e verificou `uakiti_nascimento_fincode.zip`.

---

## 13. Check list de execução: implantado e verificado

**Implantado e verificado (2026-11-27 a 2026-11-29)**

- [x] Migrations 0001–0004 com tabelas `data_*` (`data/multinational_balance.sql`, `benchmark/migrate.py`); aplicar, reverter e status testados.
- [x] Banco `data/multinational_balance.sqlite3` gerado por `build_db.py --rebuild`, com todos os invariantes passando.
- [x] 9 CSVs `data/data_*.csv` (286 linhas no total), com ponto decimal, sem separador de milhar e sem arredondamento; ciclo float → CSV → float exato.
- [x] Dicionário de dados `data/multinational_balance.md` gerado do schema vivo.
- [x] Gabarito independente em `Decimal`: 66 controles passam; 19 arquivos de resposta e 3 provas; CTA do UK01 conferido à mão (−6,430,000).
- [x] As 4 armadilhas do turno 3 são materiais (mais de USD 1 milhão e mais de 5% da linha).
- [x] Corretor com categorias financeiras e inválidas, identidades e tolerância de USD 0.01.
- [x] Runner em sandbox no Python 3.13.15 (pandas 3.1.1, numpy 2.5.5), com `.env` e sem vazamento de `FINCODE_*`.
- [x] Prompts v1 em inglês (ASCII), consistentes com o gabarito e sem números do gabarito.
- [x] 21 pastas de modelo com `meta.json` completo: 11 em chat e 10 cópias agênticas (`claude_code_cli_`, `codex_cli_`, `agy_cli_`, 2026-11-28; `gemini_neon_4_high`, `openai_gpt_6_luna_thinking` e as cópias `agy_cli_neon_4_high` e `codex_cli_gpt_6_luna_thinking` entraram no mesmo dia), que só mudam pasta, interface, Python do harness e notas; só `librechat_gpt_5_medium` é oficial.
- [x] (2026-11-29) Lista de modelos atualizada para 26 pastas, 12 em chat e 14 agênticas. Entraram o chat `librechat_gpt_6.2_astra_pro_xhigh` (ensaio, não oficial) e 4 pastas agênticas sem pasta de chat (`codex_cli_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh`, `opencode_cli_deepseek_4.1_flash_high` e `opencode_cli_nemotron_3_ultra_high`). Os testes conferem a lista, a interface de cada harness e a regra da pasta limpa; a regra 15 da especificação registra as correções de `meta.json`.
- [x] (2026-11-29) Prefixos agênticos padronizados com `_cli_`: `agy_cli_`, `claude_code_cli_` e `codex_cli_`, como `grok_cli_` e `opencode_cli_`. Foram 11 pastas renomeadas, com o `model_folder` e as referências atualizados. Os 18 turnos já corrigidos foram rodados de novo com o nome novo, e vereditos e saídas ficaram idênticos (regra 16 da especificação).
- [x] (2026-11-29) Projeto versionado no git: um commit por pasta de modelo (26) e commits separados para `scripts/`, `benchmark/log/`, `benchmark/answer_key/`, os testes, a especificação, o `AGENTS.md` e o `README.md`, levados ao `master` por fast-forward. Fica fora do git só o que o `.gitignore` exclui (`.env`, caches, `*.log` e o ZIP). O `.gitattributes` grava o texto do projeto em LF e guarda byte a byte (`-text`) o `conversation.json`, o código, as transcrições e os runs das pastas de modelo e o modelo falso do runner, para que o `script_sha256` dos `run_info.json` continue batendo depois de um clone.
- [x] (2026-11-29) Análise qualitativa das respostas em `benchmark/README_pt-BR.md`: notas de 1 a 5 em 8 fatores para as 19 pastas corrigidas, com evidências e erros por tipo. Entre as 17 pastas com os 3 turnos corrigidos, os 3 melhores são `claude_opus_5.5_xhigh`, `claude_fable_5.2_xhigh` e `claude_code_cli_opus_5.5_xhigh`, e os 3 piores, `opencode_cli_nemotron_3_ultra_high`, `openai_gpt_6_luna_medium` e `librechat_gpt_5_medium`. As métricas objetivas saem de `scripts/analyze_model_answers.py` (seção 14). A análise foi escrita pelo Claude Opus 5.5, um dos modelos avaliados, e as notas mais subjetivas (fatores 1 e 6) pedem revisão humana.
- [x] (2026-11-29) Planilhas Excel `scripts/turn1.xlsx`, `turn2.xlsx` e `turn3.xlsx`, geradas por `scripts/build_excel_workbooks.py`: refazem cada turno só com fórmulas de planilha (SUMIFS, COUNTIFS, INDEX/MATCH, SUM e IF, sem VBA nem matrizes dinâmicas), uma aba por etapa, a aba `config` com as variáveis globais e o mapa de contas, e a aba `result` com as demonstrações em formato de relatório, tudo em inglês. Os 9 CSVs entram por Power Query, que trata nulos e tipos (cultura en-US). Os 1.090 valores da aba `result` batem com o gabarito (USD 0.01), e os 246 controles das abas `checks` dão `PASS` (48, 77 e 121). Um Refresh All com a taxa de fechamento GBP de 2025 trocada de 1.34 para 1.40 moveu o UK01 e o efeito cambial (+2,250,000.00) e manteve os 121 controles em `PASS`: nenhum valor está fixo na planilha.
- [x] (2026-11-30) O inglês passou a ser o idioma oficial do projeto: os arquivos Markdown sem sufixo são os principais, e as traduções `_pt-BR.md` e `_ja-JP.md` são mantidas à mão. Os antigos documentos com nome em português em `docs/` foram substituídos pelos nomes em inglês. Referências conferidas em todos os arquivos Markdown fora das pastas de modelo: os arquivos em inglês apontam só para arquivos em inglês, as traduções apontam para o próprio idioma (ou para o arquivo em inglês onde o assunto é o próprio arquivo, veja a nota do topo), toda âncora de link existe e todo script citado existe (`scripts/check_references.py`, seção 14). O `scripts/check_model_table.py` volta a ler as tabelas em inglês (cabeçalho e palavras de status em inglês), e os scripts de uso único apontam para a especificação em inglês.
- [x] (2026-11-30) Traduções para o japonês: cada um dos 84 arquivos Markdown principais, incluídas as pastas de modelo, tem um `_ja-JP.md` ao lado, traduzido do arquivo em inglês com o `scripts/translate_md.py` (seção 14). Os blocos de código que o arquivo pt-BR manteve sem alteração são copiados byte a byte; números, formatos numéricos, nomes de arquivo, rótulos de dados e os nomes e siglas padrão da contabilidade ficam como no inglês. O `verify` retorna 0 erros nos 84 arquivos, cada arquivo mantém o número de linhas e o estilo de quebra de linha do original em inglês, e o `check_references.py --include-model-folders` não encontra link nem âncora quebrados (log na seção 14).
- [x] (2026-12-01) Planilha de validação na entrega oficial: o `data/calculation_breakdown.xlsx`, a planilha do turno 3 guardada em `data/` (seção 12), entra no ZIP. O `package_submission.py` a aceita como o único arquivo de `data/` sem o prefixo `data_` e recusa o pacote quando ela falta ou não é um arquivo XLSX (teste novo). O novo `scripts/check_calculation_breakdown.py` confirmou as fórmulas, os 468 valores da `result` e os 121 controles (seção 14). As duas traduções do AGENTS passaram a linkar a especificação e o plano no próprio idioma, e esta versão em português foi atualizada com o `AGENTS.md`.
- [x] (2026-12-01) README da raiz nas três línguas: links de idioma abaixo do título (inglês, português, japonês), a única exceção à regra de idioma dos links (nota do topo), que o `scripts/check_references.py` não acusa. A linha da entrega passou a citar a planilha de validação, e os comandos de início, a contagem de testes e a árvore de arquivos foram atualizados. A linha da explicação liga a explicação em cada idioma: o `explanation.pdf`, o oficial, que vai no ZIP, e as traduções `explanation_pt-BR.pdf` e `explanation_ja-JP.pdf`, que ficam fora dele. Nos outros READMEs, as referências que mantêm o nome em inglês são todas exceções da nota do topo.
- [x] `.gitignore`, `.env_example` e `.env` (local).
- [x] Empacotador `benchmark/package_submission.py`: recusa os placeholders vazios; em 2026-12-01, o `--check` retorna pronto com o `conversation.json` e o `explanation.pdf` preenchidos e a planilha de validação.
- [x] Suíte completa: 65 testes passando (`py -3.15 -m unittest discover -s benchmark/tests -t .`).
- [x] Especificação e plano atualizados; este `AGENTS.md` é o documento principal.

**Pendente**

- [ ] Rodar os 3 prompts nas 26 pastas de modelo (12 em chat, 14 agênticas) e corrigir cada turno (seção 11). Em 2026-11-29, 19 pastas estão corrigidas em todos os scripts que existem: 17 nos 3 turnos e 2 em que o modelo bateu no limite de tokens (`librechat_gpt_6.2_astra_pro_xhigh`, turnos 1 e 2; `grok_cli_grok_4.7_xhigh`, só o turno 1). Os 27 scripts corrigidos nesse dia rodaram com exit 0, sem alterar entradas e sem gravar fora de `output/`: 23 `PASS` e 4 `FAIL_FINANCIAL` (`opencode_cli_deepseek_4.1_flash_high` no turno 3 e `opencode_cli_nemotron_3_ultra_high` nos 3 turnos). Ainda sem script: `openai_gpt_5.6_terra_xhigh`, `gemini_flash_3.8_medium` (as duas têm só transcrições vazias), `codex_cli_gpt_6_luna_medium`, `codex_cli_gpt_6_luna_thinking`, `codex_cli_gpt_6_terra_xhigh`, `claude_code_cli_fable_5.2_xhigh` e `agy_cli_neon_4_high`. O `turn3.py` de `gemini_neon_4_high`, que estava truncado, foi restaurado do transcript em 2026-11-28 e corrigido de novo (`PASS`; detalhes nas `notes` do `meta.json`).
- [x] Ensaiar e fazer a conversa oficial no LibreChat (seção 12).
- [x] Exportar o `conversation.json` oficial.
- [x] Escrever o `explanation.pdf` (candidato, sem IA).
- [ ] Gerar e conferir o ZIP com o `package_submission.py` (sem `--check`). O `uakiti_nascimento_fincode.zip` que está na raiz em 2026-12-01 não foi gravado pelo empacotador: os arquivos ficam no nível de cima do arquivo compactado, sem a pasta `uakiti_nascimento_fincode/` que o edital exige.
- [ ] Opcional: rodar o `turn3.py` oficial também com pandas 2.x, para mostrar que a falha não depende da versão do pandas.

---

## 14. Scripts criados

Todos rodam a partir da raiz do projeto. As ferramentas usam Python 3.15 e só a biblioteca padrão.

| Arquivo | Função | Comando | Testes |
|---|---|---|---|
| `data/multinational_balance.sql` | Migrations 0001–0004 (DDL das tabelas `data_*` e da view de controle) | aplicado pelo `migrate.py` | `test_migrate` |
| `benchmark/migrate.py` | Aplica, reverte e lista migrations, com checksum | `py -3.15 benchmark/migrate.py [--status \| --rollback]` | `test_migrate` (5) |
| `benchmark/dataset_v1.py` | Drivers econômicos do v1 em `Decimal` (entidades, taxas, saldos, eventos) | importado pelo `build_db.py` | `test_build_db` |
| `benchmark/build_db.py` | Gera o SQLite e confere os invariantes | `py -3.15 benchmark/build_db.py --rebuild` | `test_build_db` (6) |
| `benchmark/export_csv.py` | SQLite → `data/data_*.csv` | `py -3.15 benchmark/export_csv.py` | `test_export` (5) |
| `benchmark/build_data_dictionary.py` | Gera `data/multinational_balance.md` | `py -3.15 benchmark/build_data_dictionary.py` | `test_export` |
| `benchmark/reference_solver.py` | Gabarito e provas em `Decimal`, lendo só os CSVs | `py -3.15 benchmark/reference_solver.py` | `test_reference_solver` (9) |
| `benchmark/grade.py` | Corrige um run contra o gabarito | `py -3.15 benchmark/grade.py --run <pasta> --turn N` | `test_grade` (7) |
| `benchmark/run_model.py` | Roda `turnN.py` em sandbox e guarda tudo | `py -3.15 benchmark/run_model.py --model scripts/<modelo> --all --grade` | `test_run_model` (7) |
| `benchmark/settings.py` | Lê o `.env` (só `FINCODE_*`) | importado pelo `run_model.py` | `test_settings` (8) |
| `benchmark/package_submission.py` | Valida e monta `uakiti_nascimento_fincode.zip` | `py -3.15 benchmark/package_submission.py [--check]` | `test_package_submission` (7) |
| `benchmark/environments.json` | Versão do Python → interpretador | — | `test_prompts_and_meta` |
| `benchmark/prompts/turn1.md`, `turn2.md`, `turn3.md` | Prompts v1 em inglês | colados no chat | `test_prompts_and_meta` (11) |
| `.env_example`, `.env`, `.gitignore` | Configuração local e regras do git | — | `test_settings` |
| `scripts/validate_python_version.py` | Confere a versão do Python (script do usuário) | `python scripts/validate_python_version.py --exact 3.13.15` | `scripts/test_validate_python_version.py` |

**Scripts auxiliares em `scripts/`** (escritos pelo agente durante a montagem do projeto; Python 3.15, só biblioteca padrão, exceto o `build_excel_workbooks.py` e o `check_calculation_breakdown.py` (veja as linhas deles); recebem a raiz do projeto como argumento)

| Arquivo | Função | Comando |
|---|---|---|
| `check_model_table.py` | Confere as tabelas de modelos do `AGENTS.md` e do `README.md` com os `meta.json` e os `grade.json` | `py -3.15 scripts/check_model_table.py .` |
| `check_references.py` | Confere as referências de arquivo fora das pastas de modelo: todo link, âncora e caminho entre crases dos Markdown existe; os arquivos em inglês nunca apontam para uma tradução, e cada achado `TRANSLATION_TO_EN` é revisado contra as exceções da nota do topo; os links para o mesmo documento em outro idioma (os links de idioma do README da raiz) não são acusados; os caminhos literais em `benchmark/` e `scripts/` existem. Só lê; sai com 1 em link quebrado | `py -3.15 scripts/check_references.py . [--include-model-folders]` |
| `summarize_runs.py` | Resume os `grade.json` de todas as pastas: veredito, categorias e as primeiras N divergências | `py -3.15 scripts/summarize_runs.py . [N]` |
| `translate_md.py` | Apoia as traduções manuais: `skeleton` tira os blocos de código que o arquivo pt-BR manteve sem alteração, `merge` os devolve byte a byte e grava `<nome>_ja-JP.md` com o estilo de quebra de linha do arquivo em inglês, e `verify` compara uma tradução com o original em inglês (blocos de código, dígitos, código em linha, alvos de link, títulos e formato das tabelas precisam bater). `slugs` imprime as âncoras dos títulos de um arquivo | `py -3.15 scripts/translate_md.py verify . <arquivo.md> ...` |
| `analyze_model_answers.py` | Métricas objetivas de cada turno corrigido, base da análise de `benchmark/README_pt-BR.md`: runner, corretor, saídas, `checks.csv` do modelo, requisitos de código lidos na árvore sintática e tamanho do texto. Só lê, não executa nenhum script de modelo | `py -3.15 scripts/analyze_model_answers.py . [saida.csv]` |
| `build_excel_workbooks.py` | Gera `scripts/turn1.xlsx`, `turn2.xlsx` e `turn3.xlsx` (Power Query + fórmulas, seção 13) pelo Excel via COM e confere cada valor da aba `result` com `benchmark/answer_key/turnN/` e cada linha da aba `checks`, gravando o log. Precisa do Excel para Windows (2016 ou posterior), `pywin32` e `openpyxl` | `py -3.15 scripts/build_excel_workbooks.py . [--turn N ...] [--check-only]` |
| `check_calculation_breakdown.py` | Confere o `data/calculation_breakdown.xlsx`, a planilha de validação da entrega (seção 12): fórmulas iguais às do `scripts/turn3.xlsx`, cada valor da aba `result` contra `benchmark/answer_key/turn3/` (USD 0.01) e cada linha da aba `checks`, como o Excel salvou; grava um log. Só lê; precisa do `openpyxl` | `py -3.15 scripts/check_calculation_breakdown.py .` |
| `duplicate_selected.py` | Cria a cópia agêntica das pastas de chat indicadas; recusa pasta que já existe | `py -3.15 scripts/duplicate_selected.py . <pasta_de_chat> ...` |
| `restore_neon_turn3.py` | Restaura um `turn3.py` truncado a partir do script com que o próprio modelo o gravou (regra 14 da especificação); sem `--write`, só compara | `py -3.15 scripts/restore_neon_turn3.py scripts/<pasta> <pasta_de_backup> [--write]` |
| `probe_float.py` | Prova o ciclo float → CSV → float e o `REAL` em tabela `STRICT` | `py -3.15 scripts/probe_float.py` |
| `fake_model_turn1.py` | Modelo falso do teste do runner: imprime o Python e as variáveis `FINCODE_*` que enxerga (o run de 2026-11-27 está em `benchmark/log/fake_model_turn1/`) | como `turn1.py` de uma pasta temporária, via `run_model.py` |

Scripts de uso único, guardados como registro das mudanças já aplicadas. Rodados de novo, eles recusam (o texto antigo não existe mais ou a pasta de destino já existe) ou não mudam nada: `rename_tables.py` e `rename_docs.py` (prefixo `data_`, 2026-11-27); `duplicate_models.py`, `register_new_models.py`, `rename_fable.py` e `record_verdicts.py` (2026-11-28); `update_model_list.py`, `record_runs.py`, `rename_agentic_prefixes.py` (este tem também `--verify`, que compara os runs com o snapshot) e `commit_model_folders.py` (um commit por pasta de modelo, com `--dry-run` para ver as mensagens) (2026-11-29); `fix_language_references.py` (referências dos Markdown coerentes com o idioma, 2026-11-30). Os scripts de uso único citam os nomes de pasta da data em que rodaram e procuram o texto em português que os documentos tinham na época; por isso, contra os arquivos em inglês de hoje, param na primeira asserção, antes de gravar qualquer coisa. Os caminhos de arquivo deles apontam só para os arquivos em inglês atuais (por exemplo `docs/specs/2026-11-27-multi-currency-consolidation-design.md`); nenhum script grava uma tradução.

Os logs ficam em `benchmark/log/`: `runner_2026-11-29.log` (saída do runner nos 27 scripts corrigidos em 2026-11-29, com os nomes de pasta antigos), `rename_agentic_prefixes_2026-11-29.json` (snapshot dos runs antes da troca de prefixos), `model_answers_metrics_2026-11-29.csv` (saída do `analyze_model_answers.py`: uma linha por pasta e turno corrigido, 54 linhas), `excel_workbooks_2026-11-29.csv` (saída do `build_excel_workbooks.py`: 1.090 valores da aba `result` comparados ao gabarito e 246 controles da aba `checks`, 1.336 linhas, todas `PASS`), `calculation_breakdown_2026-12-01.csv` (saída do `check_calculation_breakdown.py`: 468 valores da `result` e 121 controles da planilha de validação, todos `PASS`, e nenhuma fórmula diferente do `scripts/turn3.xlsx`; 589 linhas), `check_references_2026-11-30.txt` (saída do `check_references.py` depois das correções de idioma: nenhum link quebrado, 1 `EN_TO_TRANSLATION` intencional (a nota do topo), 33 `TRANSLATION_TO_EN`, todos exceções em que o assunto é o próprio arquivo em inglês, e fixtures de teste ou nomes históricos nos arquivos Python), `translate_md_ja-JP_2026-11-30.txt` (traduções para o japonês: `verify` nos 84 arquivos, todos com 0 erros e a estrutura de linhas do arquivo em inglês; nos arquivos `_ja-JP.md`, o `check_references.py --include-model-folders` não encontra link quebrado, encontra 1 `MISSING_PATH` que o plano em inglês também tem (o glob `turn1..3`) e 60 `TRANSLATION_TO_EN`, todos exceções da nota do topo) e `fake_model_turn1/`. O `.gitignore` ignora `*.log`, então o log do runner não entra no git; a evidência versionada de cada execução é `scripts/<pasta>/runs/turnN/`.

---

## 15. Recomendações

1. **Evite contaminação:** o gabarito está neste arquivo, no `README_pt-BR.md`, em `benchmark/answer_key/`, na análise `benchmark/README_pt-BR.md`, nas versões desses arquivos nos outros idiomas e nas planilhas que o calculam: `scripts/turnN.xlsx` e `data/calculation_breakdown.xlsx`. Fora o `calculation_breakdown.xlsx`, a planilha de validação da entrega (seção 12), as planilhas nunca vão para `data/`: ali o empacotador recusa qualquer outro XLSX sem o prefixo `data_`, mas um renomeado para `data_*.xlsx` entraria no ZIP só com um aviso. Como `data/` guarda uma planilha que calcula o gabarito, uma pasta limpa recebe só os 9 `data_*.csv`, nunca uma cópia da pasta `data/` inteira. Rode as LLMs só em chats ou em pastas limpas, nunca com um agente aberto neste repositório, e mantenha o repositório privado até o benchmark terminar.
2. **Ensaie antes da conversa oficial:** o edital permite testar várias ideias. Confirme em chats descartáveis que o GPT-5 erra o turno 3 por motivo financeiro.
3. **Se o GPT-5 acertar o turno 3:** não ajuste o prompt no meio da conversa oficial. Passe para uma variante de reserva (seção 7), com `data_version` e `prompt_version` novos.
4. **Salve o código com fidelidade:** copie o bloco de código inteiro da resposta, sem reformatar. O export da conversa é a prova de que o código não foi alterado.
5. **Congele o v1 depois do primeiro envio:** nunca edite uma migration aplicada nem um prompt já enviado; crie uma migration nova e suba a versão.
6. **Valide o pacote cedo:** `package_submission.py --check` mostra o que falta antes do prazo.
7. **Na explicação, use os números exatos:** cite os valores do `grade.json` e de `benchmark/answer_key/proofs/`; a ponte do CTA do UK01 serve de exemplo curto.
8. **Commits por marco:** dados v1, cada rodada de LLM e a submissão final. O `.gitignore` já deixa de fora `.env`, caches e o ZIP.

---

## 16. Estrutura de arquivos

```text
uakiti_nascimento_fincode/
├── AGENTS.md                              # este guia (documento principal)
├── README.md                              # visão geral, gabarito, benchmark, pastas
├── FinCode Model-Breaking Assessment.pdf  # edital oficial
├── FinCode Model-Breaking Assessment.md   # transcrição em inglês
├── *_pt-BR.md, *_ja-JP.md                 # traduções manuais ao lado de cada .md principal; os agentes nunca usam AGENTS_pt-BR.md nem AGENTS_ja-JP.md
├── conversation.json                      # [ZIP] export JSON do LibreChat, sem edição
├── explanation.pdf                        # [ZIP] explicação do candidato, escrita sem IA
├── explanation_pt-BR.pdf                  # explicação em português (fora do ZIP)
├── explanation_ja-JP.pdf                  # explicação em japonês (fora do ZIP)
├── uakiti_nascimento_fincode.zip          # saída do package_submission.py (ignorada pelo git)
├── .gitignore, .env_example               # versionados; .env é local
├── .gitattributes                         # LF no texto do projeto; evidências dos modelos byte a byte (-text)
├── bi/                                    # arquivo do Power BI: FinCode Model-Breaking Assessment.pbix
├── data/
│   ├── data_*.csv                         # [ZIP] 9 arquivos de entrada
│   ├── calculation_breakdown.xlsx         # [ZIP] planilha de validação: turno 3 em fórmulas de Excel (seção 12)
│   ├── multinational_balance.sql          # migrations (fora do ZIP)
│   ├── multinational_balance.sqlite3      # fonte mestre (fora do ZIP)
│   └── multinational_balance.md           # dicionário de dados (fora do ZIP)
├── benchmark/
│   ├── migrate.py, dataset_v1.py, build_db.py, export_csv.py, build_data_dictionary.py
│   ├── reference_solver.py, grade.py, run_model.py, settings.py, package_submission.py
│   ├── environments.json
│   ├── README.md                          # análise qualitativa das respostas dos modelos (notas, 3 melhores e 3 piores)
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   ├── answer_key/turn1/ (3), turn2/ (7), turn3/ (9), proofs/ (3)   # nunca vai às LLMs nem ao ZIP
│   ├── tests/ (9 arquivos de teste, 65 testes)
│   └── log/                               # runner_2026-11-29.log (ignorado pelo git), snapshot da troca de prefixos, métricas das respostas, conferência das planilhas Excel e da planilha de validação, conferências de referências e traduções, fake_model_turn1/
├── scripts/
│   ├── validate_python_version.py (+ teste)
│   ├── *.py                               # 22 scripts auxiliares do agente (seção 14)
│   ├── turn1.xlsx, turn2.xlsx, turn3.xlsx # os 3 turnos em fórmulas de Excel + Power Query (fora do ZIP)
│   ├── <12 pastas de chat>/meta.json      # claude_*, gemini_*, openai_*, librechat_*; turnN.md, turnN.py, runs/turnN/
│   └── <14 pastas agênticas>/meta.json    # claude_code_cli_*, agy_cli_*, codex_cli_*, grok_cli_*, opencode_cli_*; idem, às vezes README.md
└── docs/
    ├── README.md
    ├── accounting_checklist.md
    ├── accounting_standards.md
    ├── specs/2026-11-27-multi-currency-consolidation-design.md
    └── plans/2026-11-27-multi-currency-consolidation-plan.md
```

---

## 17. Procedimentos de verificação técnica

- **Ambiente:** use PowerShell ou Python no Windows para executar o código gerado e confirmar a divergência numérica.
- **Validação cruzada:** nunca confie em cálculo mental. Confira por script independente (`reference_solver.py`) ou fórmula fechada (seção 4).
- **Arquivos de dados:** caminhos compatíveis com Windows, nomes `data_*.csv` exatamente como no prompt.
- **Export JSON:** nunca altere a estrutura nem o conteúdo do JSON do LibreChat.
- **Depois de mudar dados ou ferramentas:** rode o pipeline da seção 10 e a suíte de testes antes de usar os resultados.
