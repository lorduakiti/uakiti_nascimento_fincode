Eu lidero o reporte consolidado do grupo na Meridian Table Foods, um grupo de alimentos dos EUA que reporta sob US GAAP em USD. Estou construindo um único programa em Python para o nosso fechamento e consolidação anual de FY2025, e vou estendê-lo passo a passo nas próximas solicitações. Esta primeira etapa converte os balancetes de cada entidade para USD.

**O grupo**

| entity_id | País | Moeda funcional | Participação |
|---|---|---|---|
| US01 | Estados Unidos | USD | controladora |
| UK01 | Reino Unido | GBP | 100% detida pela US01 |
| DE01 | Alemanha | EUR | 100% detida pela US01 |
| FR01 | França | EUR | 100% detida pela US01 |
| BR01 | Brasil | BRL | 100% detida pela US01 |
| JP01 | Japão | JPY | 100% detida pela US01 |

A US01 constituiu cada subsidiária por conta própria, portanto não há goodwill nem participação de não controladores (non-controlling interest). A moeda funcional de cada entidade é a sua moeda local.

**Arquivos de entrada** (pasta `data/`; UTF-8, delimitado por vírgula, `.` como separador decimal, linha de cabeçalho, campo vazio = sem valor)

| Arquivo | Colunas | Conteúdo |
|---|---|---|
| `data_entities.csv` | entity_id, entity_name, country_code, functional_currency, parent_entity_id, ownership_pct, formation_date | as seis entidades |
| `data_chart_of_accounts.csv` | account_id, account_name, account_type, statement, is_intercompany | as 25 contas do grupo; statement é BS ou IS; a conta 1510 (accumulated depreciation) é uma conta redutora do ativo |
| `data_trial_balances.csv` | entity_id, period_end, tb_stage, account_id, currency, amount_lc | balancetes em moeda local de todas as entidades em 2024-12-31 e 2025-12-31 |
| `data_fx_rates.csv` | currency, rate_type, rate_date, period_start, usd_per_unit | USD por uma unidade de moeda: taxas CLOSING em ambas as datas, a taxa AVERAGE de 2025 (rate_date 2025-12-31, period_start 2025-01-01) e taxas SPOT nas datas dos eventos |
| `data_opening_translated_equity.csv` | entity_id, as_of, component, amount_usd | patrimônio líquido de cada entidade em USD em 2024-12-31 conforme reportado no ano anterior: SHARE_CAPITAL (taxas históricas), RETAINED_EARNINGS e CTA |
| `data_equity_events.csv` | event_id, entity_id, event_type, event_date, counterparty_entity_id, currency, amount | dividendos de 2025 (entity_id os paga) e aportes de capital (entity_id os recebe); uma contraparte vazia significa acionistas externos |
| `data_intercompany_balances.csv` | as_of, creditor_entity_id, debtor_entity_id, instrument, denomination_currency, amount, maturity_date | saldos intercompany em ambas as datas |
| `data_intercompany_transactions.csv` | transaction_id, period_start, period_end, seller_entity_id, buyer_entity_id, transaction_type, denomination_currency, amount | vendas intercompany de mercadorias e juros intercompany de 2025 |
| `data_ppe_rollforward_lc.csv` | entity_id, period_start, period_end, component, movement, currency, amount_lc | sub-razão do ativo imobilizado em moeda local: componentes GROSS e ACCUMULATED_DEPRECIATION; movimentos OPENING, ADDITIONS, DEPRECIATION, DISPOSALS, CLOSING |

**Convenções e fatos**

- Sinais: em `data_trial_balances.csv`, `data_opening_translated_equity.csv` e `data_ppe_rollforward_lc.csv`, débitos são positivos e créditos são negativos. `data_equity_events.csv` e os dois arquivos intercompany contêm valores positivos; as colunas de tipo indicam a direção.
- Os balancetes de 2024-12-31 são pós-encerramento (apenas contas patrimoniais). Os balancetes de 2025-12-31 são pré-encerramento: as contas de resultado ainda estão abertas, a conta 3100 contém os lucros acumulados iniciais e a conta 3150 contém os dividendos declarados em 2025.
- Receitas, despesas e todos os fluxos de caixa exceto dividendos e aportes de capital ocorrem uniformemente ao longo de 2025, de modo que a taxa média de 2025 é a taxa média ponderada apropriada para eles.
- Os dividendos são declarados e pagos em caixa na mesma data. Os aportes de capital são recebidos em caixa na data do respectivo evento.
- As vendas intercompany são faturadas na moeda do comprador e liquidadas na data da fatura, portanto nenhum saldo comercial intercompany fica em aberto em nenhum dos encerramentos de exercício. Todo o estoque comprado da US01 foi vendido a terceiros até 2025-12-31.
- O empréstimo da US01 para a BR01 é denominado em USD, vence em 2028-12-31, não teve amortização de principal em 2025 e paga juros mensalmente. Ele não tem natureza de investimento de longo prazo: a BR01 o remensura para BRL e contabiliza a variação cambial em sua demonstração de resultado (conta 7200).
- Os dispêndios de capital (capital expenditures) são pagos em caixa quando incorridos. Não houve baixas de ativo imobilizado em 2025.

**Esta etapa: converter cada entidade para USD (ASC 830-30, current-rate method)**

- Ativos e passivos: a taxa de fechamento da data do balanço patrimonial.
- Contas de resultado: a taxa média de 2025.
- Share capital: USD histórico de `data_opening_translated_equity.csv`; capital aportado em 2025 à taxa spot da data do aporte.
- Dividendos: a taxa spot da data de declaração.
- Retained earnings em 2025-12-31 = retained earnings iniciais em USD + net income em USD - dividendos em USD.
- O cumulative translation adjustment (CTA) é o valor que torna o patrimônio líquido convertido igual aos ativos líquidos convertidos.

Para cada entidade, gere o balanço patrimonial convertido em 2024-12-31 e em 2025-12-31 e a demonstração de resultado convertida de 2025. Apresente o balanço patrimonial de 2025-12-31 após o encerramento, com o net income e os dividendos encerrados em retained earnings.

**Arquivos de saída desta etapa** (valores em USD como números simples: sem separadores de milhar, pelo menos 2 casas decimais, não arredondados para milhares)

1. `entity_balance_sheet_usd.csv`, colunas `entity_id, period_end, line_item, amount_usd`: uma linha por entidade, data e item de linha. Itens de linha, nesta ordem: Cash and cash equivalents; Trade receivables; Inventories; Property plant and equipment - net; Investment in subsidiaries; Intercompany loan receivable; Total assets; Trade payables; Income taxes payable; Long-term debt; Intercompany loan payable; Total liabilities; Share capital; Retained earnings; Cumulative translation adjustment; Total equity; Total liabilities and equity. Ativos, passivos e patrimônio líquido são mostrados como números positivos; um CTA devedor (perda) é negativo.
2. `entity_income_statement_usd.csv`, colunas `entity_id, line_item, amount_usd`: para cada entidade, uma linha por conta da demonstração de resultado (line_item = account_name do plano de contas) mais uma linha final `Net income`. Receitas e ganhos são positivos; despesas e perdas são negativas.
3. `checks.csv`, colunas `check, entity_id, expected, actual, difference, status`. Inclua pelo menos: todo balancete soma zero; todo balanço patrimonial convertido fecha em ambas as datas; o CTA de 2024-12-31 que você calcula é igual ao CTA em `data_opening_translated_equity.csv`.

**Requisitos de código para esta etapa**

1. Retorne um arquivo Python completo e autônomo chamado `turn1.py`. Vou salvá-lo na raiz do projeto (ao lado da pasta `data/`) e executá-lo com `python turn1.py`.
2. Leia entradas apenas dos arquivos CSV originais em `data/` listados nesta conversa. Nunca leia arquivos gravados por este script ou por scripts anteriores, e não insira valores fixos (hard-coded) de entrada (saldos, taxas, valores de eventos) no código.
3. Escreva o código como pequenas funções em estilo funcional: sem classes, sem estado mutável global, uma docstring curta em cada função e uma função `main()` chamada sob `if __name__ == "__main__":`.
4. Use apenas a biblioteca padrão do Python, pandas e numpy. O código deve rodar em Python 3.13 ou posterior. Não use `DataFrame.to_markdown()` (ele precisa do pacote opcional `tabulate`).
5. Imprima cada resultado no terminal como tabelas claramente intituladas, seguidas pela tabela de verificações de validação (check, expected, actual, difference, PASS/FAIL).
6. Salve também cada tabela de saída em `output/turn1/<nome do arquivo>` (crie a pasta se ela não existir), usando os nomes de arquivo e colunas listados acima.
