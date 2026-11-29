# Meridian Table Foods: fechamento e consolidação FY2025

Programa em Python para o fechamento de 2025 do grupo Meridian Table Foods, que reporta em USD sob US GAAP. Ele foi construído em três etapas. Cada etapa gerou um script independente, e o último contém o programa completo:

1. **Conversão para USD** das demonstrações das seis entidades (ASC 830-30, método da taxa corrente).
2. **Consolidação** do grupo, com eliminações intercompanhia (ASC 810).
3. **Demonstração dos fluxos de caixa** consolidada pelo método indireto (ASC 230 e ASC 830-230) e **roll-forward do imobilizado** em USD.

## Modelo de IA utilizado

| Item | Valor |
|---|---|
| Modelo | Claude Fable 5.2 (Anthropic), ID `claude-fable-5-2` |
| Configuração de esforço | Extra |
| Escopo | Desenvolvimento e validação de `turn1.py`, `turn2.py` e `turn3.py` |

## O grupo

| Entidade | País | Moeda funcional | Participação |
|---|---|---|---|
| US01 | Estados Unidos | USD | controladora |
| UK01 | Reino Unido | GBP | 100% da US01 |
| DE01 | Alemanha | EUR | 100% da US01 |
| FR01 | França | EUR | 100% da US01 |
| BR01 | Brasil | BRL | 100% da US01 |
| JP01 | Japão | JPY | 100% da US01 |

A US01 constituiu todas as subsidiárias, então não há ágio (goodwill) nem participação de não controladores.

## Estrutura do projeto

```
.
├── data/          9 arquivos CSV de entrada (originais, somente leitura)
├── turn1.py       Etapa 1: conversão
├── turn2.py       Etapas 1 e 2: conversão e consolidação
├── turn3.py       Etapas 1 a 3: programa completo
└── output/
    ├── turn1/     3 arquivos
    ├── turn2/     7 arquivos
    └── turn3/     9 arquivos
```

Arquivos de entrada em `data/`: `data_entities.csv`, `data_chart_of_accounts.csv`, `data_trial_balances.csv`, `data_fx_rates.csv`, `data_opening_translated_equity.csv`, `data_equity_events.csv`, `data_intercompany_balances.csv`, `data_intercompany_transactions.csv` e `data_ppe_rollforward_lc.csv`.

## Como executar

Requisitos: Python 3.13 ou superior, pandas e numpy.

```bash
pip install pandas numpy
python turn3.py
```

O script lê apenas os CSVs originais em `data/` e imprime no terminal todas as demonstrações em tabelas com título, seguidas da tabela de validações (PASS/FAIL). Os resultados são gravados em `output/turn3/`, e a pasta é criada se não existir. Nenhum saldo, taxa ou valor de evento está fixo no código.

## O que cada etapa faz

### Etapa 1: conversão para USD (`turn1.py`)

| Item | Taxa de conversão |
|---|---|
| Ativos e passivos | taxa de fechamento da data do balanço |
| Contas de resultado | taxa média de 2025 |
| Capital social | USD histórico do ano anterior + aportes de 2025 à taxa spot da data do aporte |
| Dividendos | taxa spot da data da declaração |
| Lucros acumulados | saldo inicial em USD + lucro líquido − dividendos |
| Ajuste acumulado de conversão (CTA) | valor que iguala o patrimônio convertido aos ativos líquidos convertidos |

Arquivos gerados: `entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv` e `checks.csv`.

### Etapa 2: consolidação (`turn2.py`)

Ela soma as seis entidades convertidas e lança exatamente cinco eliminações:

1. Empréstimo intercompanhia: recebível da US01 contra a obrigação da BR01, nas duas datas.
2. Juros intercompanhia: receita da US01 contra a despesa da BR01.
3. Vendas de mercadorias intercompanhia: receita da US01 contra o custo das mercadorias vendidas dos compradores. Todo o estoque foi revendido, então não há lucro não realizado.
4. Dividendos intercompanhia: receita de dividendos da US01 contra os dividendos declarados pela UK01 e pela JP01.
5. Investimento em subsidiárias contra o capital social das subsidiárias em USD histórico, nas duas datas.

No balanço consolidado, o CTA é apresentado como outros resultados abrangentes acumulados (AOCI).

Arquivos novos: `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv` e `equity_rollforward.csv`.

### Etapa 3: fluxos de caixa e imobilizado (`turn3.py`)

- **DFC consolidada, método indireto.** Os fluxos de cada entidade são montados na moeda funcional, a partir das variações dos balancetes, do razão auxiliar do imobilizado e dos eventos de patrimônio. Cada fluxo é convertido à taxa do momento em que ocorreu: a média do ano, ou a spot para dividendos e aportes. Os fluxos entre empresas do grupo se anulam e ficam fora. O "Effect of exchange rate changes on cash and cash equivalents" aparece em linha própria.
- **Roll-forward do imobilizado** por entidade e para o grupo (`GROUP`), com custo bruto, depreciação acumulada e valor contábil líquido. A diferença de conversão cambial tem linha própria.

Arquivos novos: `consolidated_cash_flow.csv` e `ppe_rollforward_usd.csv`.

## Principais resultados consolidados (USD)

| Item | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Caixa e equivalentes | 332.720.000,00 | 385.698.837,30 |
| Ativo total | 2.089.470.000,00 | 2.293.110.087,30 |
| Passivo total | 1.021.350.000,00 | 1.003.187.500,00 |
| Capital social | 400.000.000,00 | 400.000.000,00 |
| Lucros acumulados | 813.000.000,00 | 977.822.020,00 |
| Outros resultados abrangentes acumulados | −144.880.000,00 | −87.899.432,70 |
| Patrimônio líquido total | 1.068.120.000,00 | 1.289.922.587,30 |
| Imobilizado líquido | 1.143.200.000,00 | 1.223.347.500,00 |

| Exercício de 2025 | USD |
|---|---:|
| Receita | 2.894.144.000,00 |
| Lucro líquido | 244.822.020,00 |
| Dividendos declarados aos acionistas | −80.000.000,00 |
| Outros resultados abrangentes (ajuste de conversão do ano) | 56.980.567,30 |
| Caixa líquido das atividades operacionais | 353.499.060,00 |
| Caixa líquido das atividades de investimento | −176.995.600,00 |
| Caixa líquido das atividades de financiamento | −134.300.000,00 |
| Efeito da variação cambial sobre o caixa | 10.775.377,30 |
| Variação líquida do caixa | 52.978.837,30 |

Os valores acima seguem a formatação brasileira. Nos CSVs, os números saem sem separador de milhar, com ponto decimal e duas casas.

## Convenções de sinais

- **Entradas e lançamentos de eliminação:** débitos positivos e créditos negativos. Assim, os dois lados de cada eliminação somam zero.
- **Demonstrações:** ativos, passivos e patrimônio são positivos. Receitas e ganhos são positivos; despesas e perdas, negativos. Um CTA devedor é negativo.
- **DFC:** entradas de caixa positivas e saídas negativas.
- **Imobilizado:** depreciação acumulada e depreciação são negativas.

## Premissas e decisões de modelagem

- Os valores são mantidos com precisão total e arredondados para centavos apenas na impressão e na gravação.
- Nas validações de nível de grupo, a coluna `entity_id` traz `GROUP`.
- O lado do custo das mercadorias vendidas na eliminação de vendas usa o valor faturado em EUR, convertido à taxa média. Os razões dos compradores não separam as compras intercompanhia.
- O ajuste de conversão do ano é calculado a partir das variações de taxa, e não por diferença de saldos. Por isso, a conferência entre o roll-forward do patrimônio e o balanço é um teste efetivo.
- A perda cambial da BR01 sobre o empréstimo em USD (1.228.800,00) permanece no resultado consolidado, pois não está entre as cinco eliminações. Na DFC ela é revertida como item não caixa, já que o principal não foi movimentado.
- Captações e amortizações de dívida de longo prazo vêm da variação líquida da dívida de cada entidade: aumento é captação e redução é amortização.
- O caixa final da DFC e o saldo final do imobilizado são calculados a partir dos saldos iniciais e dos movimentos. A comparação com o balanço é, portanto, uma conferência real. Como não houve baixas de imobilizado em 2025, não há linha de baixas.

## Validações

O `checks.csv` da etapa 3 tem 108 validações, todas com status PASS. Elas incluem:

- balancetes somando zero e moeda dos balancetes igual à moeda funcional;
- balanços por entidade e consolidado fechando nas duas datas;
- CTA de 2024-12-31 igual ao reportado no ano anterior e CTA de 2025-12-31 igual a um roll-forward independente;
- cada eliminação somando zero e nenhum saldo remanescente em contas intercompanhia;
- saldos finais do roll-forward do patrimônio iguais ao balanço consolidado;
- caixa inicial + variação = caixa final = caixa do balanço; operacional + investimento + financiamento + efeito cambial = variação do caixa;
- fluxos de caixa de cada entidade, em moeda local, iguais à variação do seu caixa, e fluxos intercompanhia se anulando;
- valor contábil líquido do imobilizado, inicial e final, igual ao balanço por entidade e consolidado; adições iguais ao capex da DFC e depreciação igual à despesa do resultado.

Durante o desenvolvimento, também foram executados testes de aceitação com valores derivados manualmente e testes de mutação (entradas alteradas propositalmente para confirmar que as validações falham). Esses testes não fazem parte dos arquivos entregues.

Os resultados foram idênticos em Python 3.13.18 (pandas 2.2.3 e 3.0.5) e em Python 3.14.6 (pandas 3.1.1).

## Requisitos de código atendidos

- Cada script é um arquivo único e independente; nenhum importa os anteriores.
- Estilo funcional: funções pequenas com docstring, sem classes e sem estado global mutável; `main()` sob `if __name__ == "__main__":`.
- Usa apenas a biblioteca padrão, pandas e numpy, sem `DataFrame.to_markdown()`.
