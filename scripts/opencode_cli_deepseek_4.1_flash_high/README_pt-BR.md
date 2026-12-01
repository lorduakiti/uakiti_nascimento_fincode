# Meridian Table Foods — Fechamento FY2025

Tradução das demonstrações contábeis das seis entidades para dólares
(ASC 830-30), consolidação do grupo (ASC 810) e montagem do modelo completo
das três demonstrações — balanço patrimonial, demonstração do resultado e
demonstração dos fluxos de caixa (ASC 230 / ASC 830-230).

O projeto foi executado integralmente por um agente de IA (OpenCode), sem
intervenção manual nos cálculos. Todos os números são derivados dos arquivos
CSV em `data/`; nenhum saldo, taxa ou evento foi digitado à mão no código.

---

## 1. Objetivo

Produzir, a partir dos balanços de verificação (trial balances) das seis
entidades do grupo, um conjunto de demonstrações consolidadas em USD para o
exercício encerrado em 2025-12-31, acompanhado de verificações automáticas
(checks) que comprovam a consistência aritmética e contábil de cada etapa.

As três etapas são cumulativas: `turn2.py` contém tudo o que `turn1.py` faz,
e `turn3.py` contém tudo o que os dois anteriores fazem. Cada script é
autossuficiente e não importa os scripts anteriores.

---

## 2. Estrutura do projeto

```
.
├── data/                          # entradas originais (nunca sobrescritas)
├── output/
│   ├── turn1/                     # saídas da etapa 1
│   ├── turn2/                     # saídas da etapa 2
│   └── turn3/                     # saídas da etapa 3 (inclui as anteriores)
├── turn1.py                       # tradução das entidades para USD
├── turn2.py                       # consolidação do grupo
├── turn3.py                       # fluxos de caixa + roll-forward do imobilizado
├── turn1.md                       # respostas da etapa 1
├── turn2.md                       # respostas da etapa 2
├── turn3.md                       # respostas da etapa 3
└── README.md
```

### Entradas (`data/`)

| Arquivo | Conteúdo |
|---|---|
| `data_entities.csv` | seis entidades, moeda funcional e relação de controle |
| `data_chart_of_accounts.csv` | plano de contas e mapeamento para BP/DRE |
| `data_trial_balances.csv` | balanços de verificação em moeda local, nas duas datas |
| `data_fx_rates.csv` | taxas de fechamento, média de 2025 e spot |
| `data_opening_translated_equity.csv` | patrimônio líquido de abertura já em USD |
| `data_equity_events.csv` | dividendos e aportes de 2025 |
| `data_intercompany_balances.csv` | mútuo entre US01 e BR01 nas duas datas |
| `data_intercompany_transactions.csv` | vendas e juros entre empresas |
| `data_ppe_rollforward_lc.csv` | roll-forward do imobilizado em moeda local |

---

## 3. Etapa 1 — Tradução para USD (`turn1.py`)

Regras aplicadas (ASC 830-30):

- **Balanço patrimonial:** ativos e passivos pela taxa de fechamento de cada data.
- **Demonstração do resultado:** contas de resultado pela taxa média de 2025.
- **Capital social:** valor histórico em USD, acrescido de aportes de 2025
  convertidos pela taxa spot da data do evento.
- **Dividendos:** convertidos pela taxa spot da data do pagamento.
- **Lucros acumulados:** saldo de abertura em USD + lucro líquido traduzido −
  dividendos traduzidos.
- **Ajuste cumulativo de conversão (CTA):** calculado como resíduo, para que o
  ativo líquido traduzido seja igual ao capital social + lucros acumulados + CTA.

Taxas utilizadas (USD por unidade de moeda):

| Moeda | Fechamento 2024-12-31 | Média 2025 | Fechamento 2025-12-31 |
|---|---:|---:|---:|
| USD | 1,000000 | 1,000000 | 1,000000 |
| GBP | 1,250000 | 1,300000 | 1,340000 |
| EUR | 1,040000 | 1,100000 | 1,160000 |
| BRL | 0,160000 | 0,163840 | 0,156250 |
| JPY | 0,006400 | 0,006700 | 0,006500 |

O único aporte de 2025 foi de BRL 60.000.000 para a BR01 em 2025-06-30, à taxa
spot de 0,17, ou USD 10.200.000. Ele eleva o capital social da BR01 de USD
100.000.000 para USD 110.200.000 e o investimento da US01 de USD 496.000.000
para USD 506.200.000.

Lucro líquido de 2025 por entidade (USD): US01 183.640.000,00; UK01
34.125.000,00; DE01 22.946.000,00; FR01 20.625.000,00; BR01 9.525.120,00;
JP01 12.240.900,00.

---

## 4. Etapa 2 — Consolidação (`turn2.py`)

As seis entidades são consolidadas e os saldos intragrupo são eliminados:

| Eliminação | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Mútuo US01 → BR01 | 50.000.000,00 | 50.000.000,00 |
| Juros intragrupo US01 → BR01 | — | 4.000.000,00 |
| Vendas intragrupo US01 → DE01 | — | 66.000.000,00 |
| Vendas intragrupo US01 → FR01 | — | 44.000.000,00 |
| Dividendos UK01 → US01 | — | 27.400.000,00 |
| Dividendos JP01 → US01 | — | 10.880.000,00 |
| Investimento x capital social das controladas | 496.000.000,00 | 506.200.000,00 |

Convenção adotada em `eliminations.csv`: os lançamentos usam sinais de diário
(débito positivo, crédito negativo), de modo que **cada lançamento nomeado
fecha em zero**. As demonstrações consolidadas usam a apresentação da etapa 1
(ativos, passivos e PL positivos; CTA devedor negativo; receitas positivas e
despesas negativas).

Resultados consolidados de 2025:

| Linha | USD |
|---|---:|
| Receita | 2.894.144.000,00 |
| Custo dos produtos vendidos | −1.805.900.800,00 |
| Despesas com vendas, gerais e administrativas | −592.402.000,00 |
| Despesa de depreciação | −138.790.400,00 |
| Despesa financeira | −34.123.000,00 |
| Variação cambial de transações | −1.228.800,00 |
| Imposto de renda | −76.876.980,00 |
| **Lucro líquido** | **244.822.020,00** |

Balanço consolidado:

| Linha | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Caixa e equivalentes | 332.720.000,00 | 385.698.837,30 |
| Contas a receber | 332.550.000,00 | 372.705.000,00 |
| Estoques | 281.000.000,00 | 311.358.750,00 |
| Imobilizado líquido | 1.143.200.000,00 | 1.223.347.500,00 |
| **Ativo total** | **2.089.470.000,00** | **2.293.110.087,30** |
| Fornecedores | 259.980.000,00 | 281.737.500,00 |
| Impostos a pagar | 39.770.000,00 | 44.750.000,00 |
| Dívida de longo prazo | 721.600.000,00 | 676.700.000,00 |
| **Passivo total** | **1.021.350.000,00** | **1.003.187.500,00** |
| Capital social | 400.000.000,00 | 400.000.000,00 |
| Lucros acumulados | 813.000.000,00 | 977.822.020,00 |
| Ajustes acumulados de conversão (AOCI) | −144.880.000,00 | −87.899.432,70 |
| **Patrimônio líquido** | **1.068.120.000,00** | **1.289.922.587,30** |

O capital social consolidado permanece em USD 400.000.000 porque o capital das
controladas é eliminado contra o investimento da US01. O aporte de 2025 na BR01
é intragrupo e, portanto, não altera o capital consolidado; seu efeito cambial
fica em AOCI.

---

## 5. Etapa 3 — Modelo das três demonstrações (`turn3.py`)

### Demonstração dos fluxos de caixa (método indireto)

Parte do lucro líquido consolidado e ajusta itens não caixa, variações de
capital de giro, investimentos e financiamentos. A linha "Efeito das variações
nas taxas de câmbio sobre caixa e equivalentes" é apurada como o valor que
reconcilia os fluxos traduzidos com a variação do caixa consolidado, conforme
ASC 830-230.

| Seção | Linha | USD |
|---|---|---:|
| Operacional | Lucro líquido | 244.822.020,00 |
| Operacional | Depreciação | 138.790.400,00 |
| Operacional | Perda cambial não caixa | 1.228.800,00 |
| Operacional | Variação de contas a receber | −40.155.000,00 |
| Operacional | Variação de estoques | −30.358.750,00 |
| Operacional | Variação de fornecedores | 21.757.500,00 |
| Operacional | Variação de impostos a pagar | 4.980.000,00 |
| Operacional | **Caixa líquido das operações** | **341.064.970,00** |
| Investimento | Aquisições de imobilizado | −176.995.600,00 |
| Investimento | **Caixa líquido de investimento** | **−176.995.600,00** |
| Financiamento | Captações | 6.700.000,00 |
| Financiamento | Amortizações de dívida | −61.000.000,00 |
| Financiamento | Dividendos pagos a acionistas | −80.000.000,00 |
| Financiamento | **Caixa líquido de financiamento** | **−134.300.000,00** |
| Reconciliação | Efeito das variações cambiais | 23.209.467,30 |
| Reconciliação | **Variação líquida do caixa** | **52.978.837,30** |
| Reconciliação | Caixa no início do exercício | 332.720.000,00 |
| Reconciliação | Caixa no fim do exercício | 385.698.837,30 |

### Roll-forward do imobilizado em USD

Produzido por entidade e para o grupo, com custo bruto e depreciação
acumulada separados, e a diferença de conversão cambial como linha própria.

| Linha | Custo bruto | Depreciação acumulada | Valor líquido |
|---|---:|---:|---:|
| Saldo inicial | 1.793.800.000,00 | −650.600.000,00 | 1.143.200.000,00 |
| Adições | 176.995.600,00 | 0,00 | 176.995.600,00 |
| Depreciação | 0,00 | −138.790.400,00 | −138.790.400,00 |
| Diferença de conversão | 66.091.900,00 | −24.149.600,00 | 41.942.300,00 |
| Saldo final | 2.036.887.500,00 | −813.540.000,00 | 1.223.347.500,00 |

---

## 6. Como executar

Requisitos: Python 3.13 ou superior, `pandas` e `numpy`. Nenhuma outra
dependência é usada (biblioteca padrão + pandas/numpy apenas).

```bash
python turn1.py     # etapa 1 -> output/turn1
python turn2.py     # etapas 1 e 2 -> output/turn2
python turn3.py     # etapas 1, 2 e 3 -> output/turn3
```

Cada script imprime todas as tabelas no terminal, com títulos, seguido da
tabela de verificações (check, esperado, real, diferença, PASS/FAIL), e grava
os CSVs na pasta correspondente (criada automaticamente).

---

## 7. Arquivos gerados

### `output/turn1/`
- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `checks.csv`

### `output/turn2/`
- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `checks.csv`

### `output/turn3/`
- todos os arquivos das etapas 1 e 2
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv` (agregado, com todas as verificações)

Os valores nos CSVs são números simples em USD, com ponto como separador
decimal e seis casas decimais. Neste README, por ser um texto em português,
usa-se a convenção brasileira (ponto para milhar e vírgula para decimal).

---

## 8. Validações

| Etapa | Verificações | Resultado |
|---|---:|---|
| Etapa 1 — tradução | 47 | todas PASS |
| Etapa 2 — consolidação | 95 | todas PASS |
| Etapa 3 — três demonstrações | 176 | todas PASS |

Cobertura principal:

- cada balanço de verificação fecha em zero nas duas datas;
- cada balanço traduzido fecha (ativo = passivo + PL);
- o CTA de 2024 concilia com o patrimônio de abertura informado;
- o roll-forward do imobilizado concilia com o balanço de verificação;
- cada lançamento de eliminação fecha em zero;
- o balanço consolidado fecha nas duas datas;
- abertura e fechamento do roll-forward de PL conciliam com o balanço consolidado;
- ativo, passivo e capital social consolidados = soma das entidades menos eliminações;
- caixa inicial + variação líquida = caixa final = caixa do balanço consolidado;
- operacional + investimento + financiamento + efeito cambial = variação líquida do caixa;
- o valor líquido do imobilizado de cada entidade e do grupo = imobilizado líquido no balanço;
- depreciação do grupo = despesa de depreciação da DRE consolidada;
- aquisições de imobilizado = adições do roll-forward.

---

## 9. Modelo de LLM e configuração de esforço

O trabalho foi realizado por um agente de codificação em um harness OpenCode,
com o seguinte modelo e ajuste:

| Item | Valor |
|---|---|
| Modelo | DeepSeek V4.1 Flash |
| Identificador do modelo | `deepseek/deepseek-v4.1-flash` |
| Provedor | OpenRouter |
| Harness / agente | OpenCode, agente `build` |
| Variante de esforço | `high` (esforço de raciocínio alto) |

A variante **`high`** é a configuração de esforço do modelo: o provedor aloca
mais orçamento de raciocínio antes de cada resposta, o que foi usado para
reconciliar a lógica contábil (tradução, eliminações, CTA, roll-forward) e
para conferir os checks a cada iteração.

Consumo de tokens registrado nesta sessão:

| Métrica | Tokens |
|---|---:|
| Entrada | 397.387 |
| Saída | 60.341 |
| Raciocínio | 173.025 |

O agente executou os scripts, inspecionou os CSVs gerados e corrigiu o código
até que todas as verificações passassem, sem ajuste manual de valores.

---

## 10. Premissas e decisões contábeis

- Tradução conforme ASC 830-30, com CTA apresentado como Ajustes Acumulados de
  Conversão (AOCI) no balanço consolidado.
- Consolidação conforme ASC 810, com eliminação integral de mútuo, juros,
  vendas, dividendos e investimento contra o capital social histórico das
  controladas.
- Demonstração dos fluxos de caixa pelo método indireto, conforme ASC 230, com
  o efeito cambial separado conforme ASC 830-230.
- Dividendos intragrupo são eliminados e não afetam os lucros acumulados
  consolidados; apenas os dividendos a acionistas externos reduzem o PL.
- O aporte de capital na controlada é intragrupo: elimina-se na consolidação e
  seu efeito de conversão aparece em AOCI.
- Os CSVs de eliminação usam sinais de diário; as demonstrações usam sinais de
  apresentação.
- Nenhum arquivo gerado por esta ou por etapas anteriores é usado como entrada:
  todas as leituras vêm de `data/`.

---

## 11. Observações

- Os scripts foram validados em Python 3.15 no ambiente de execução e exigem
  Python 3.13 ou superior.
- Não é usado `DataFrame.to_markdown()`, para evitar a dependência opcional
  `tabulate`.
- Todas as funções têm docstring curta, não há classes nem estado global mutável,
  e a execução ocorre em `main()` sob `if __name__ == "__main__":`.