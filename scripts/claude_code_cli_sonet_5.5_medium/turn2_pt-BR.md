# Etapa 2: Consolidação em USD (ASC 810)

O script é [`turn2.py`](turn2.py) na raiz do projeto. Ele executa de forma autônoma com `python turn2.py` e **todas as 81 verificações passam**. Os dois arquivos de saída da etapa 1 são idênticos byte a byte aos do `turn1.py`.

Testado no Python 3.15.0 (pandas 3.1.0, numpy 2.5.4) e no Python 3.13.5 (pandas 2.3.1, numpy 2.2.6), com arquivos de saída idênticos.

## Resultados consolidados (USD)

| | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |

Para 2025, a receita é 2,894,144,000.00 e o lucro líquido é **244,822,020.00**. Os dividendos a acionistas externos são 80,000,000.00 e outros resultados abrangentes correspondem a um ganho de 56,980,567.30.

## Pontos a revisar

- **Perda de FX:** a perda de 1,228,800.00 da BR01 no empréstimo em USD permanece no lucro líquido consolidado. Os saldos do empréstimo e os juros são eliminados, mas a perda não está na lista de eliminações e, como o empréstimo não tem natureza de investimento de longo prazo, ela não vai para outros resultados abrangentes.
- **Sinais das eliminações:** cada valor em `eliminations.csv` é o ajuste na linha conforme apresentada. Por exemplo, um valor negativo na receita ou em um recebível os reduz, e um valor positivo no custo das mercadorias vendidas reduz a despesa.
- **Verificação de zeramento:** os dois lados de cada lançamento vêm de fontes separadas, portanto uma divergência apareceria como FAIL. Para vendas de mercadorias, a receita da US01 é comparada com o arquivo de transações intercompany convertido pela taxa média. Para lançamentos de empréstimo e investimento, as linhas de passivo e capital social entram com o sinal oposto no zeramento.
- **Roll-forward do patrimônio líquido:** os outros resultados abrangentes vêm do roll-forward independente do CTA, portanto a concordância com o balanço patrimonial é um teste real. O aporte de capital de 2025 na BR01 é intercompany, portanto o capital social consolidado não se altera.
- **Limite:** o roll-forward não tem linha para novo capital social. Caso acionistas externos algum dia aportassem capital, a verificação do saldo final falharia até que uma linha fosse adicionada.

## Arquivos em `output/turn2/`

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `checks.csv`
