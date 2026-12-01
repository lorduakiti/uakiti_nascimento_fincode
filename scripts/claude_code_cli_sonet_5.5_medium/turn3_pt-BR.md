# Etapa 3: Demonstração dos fluxos de caixa e roll-forward de PP&E

O script é [`turn3.py`](turn3.py) na raiz do projeto. Ele executa de forma autônoma com `python turn3.py` e **todas as 168 verificações passam** no Python 3.13.5. `turn1.py` e `turn2.py` também passam no 3.13.5, e suas saídas são idênticas às execuções anteriores no 3.15.0. Os seis arquivos de demonstrações da etapa 2 e as primeiras 81 verificações permanecem inalterados na etapa 3.

## Fluxos de caixa consolidados, 2025 (USD)

| Linha | Valor |
|---|---:|
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities | -176,995,600.00 |
| Net cash from financing activities | -134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| **Net change in cash and cash equivalents** | **52,978,837.30** |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

## Imobilizado do grupo, 2025 (USD)

| Linha | Gross cost | Accumulated depreciation | Net book value |
|---|---:|---:|---:|
| Opening balance | 1,793,800,000.00 | -650,600,000.00 | 1,143,200,000.00 |
| Additions | 176,995,600.00 | 0.00 | 176,995,600.00 |
| Depreciation | 0.00 | -138,790,400.00 | -138,790,400.00 |
| Foreign exchange translation difference | 66,091,900.00 | -24,149,600.00 | 41,942,300.00 |
| Closing balance | 2,036,887,500.00 | -813,540,000.00 | 1,223,347,500.00 |

Tanto o caixa quanto o valor contábil líquido conferem com o balanço patrimonial consolidado.

## Como os números-chave são construídos

- **Efeitos das taxas de câmbio:** o efeito no caixa e a diferença de conversão de PP&E são calculados a partir das taxas, e não como valores de fechamento, de modo que as verificações de amarração são testes reais.
- **Fluxos intercompany:** dividendos, o aporte de capital na BR01, juros e vendas de mercadorias não aparecem na demonstração consolidada. Verificações confirmam que os dividendos e o aporte se anulam cada um para zero.
- **Perda no empréstimo:** a perda cambial de 1,228,800.00 da BR01 no empréstimo em USD é adicionada de volta nas atividades operacionais porque não houve movimentação de caixa.

## Pontos a confirmar antes de publicar

- **Captações e amortizações:** os dados trazem apenas saldos de dívida, portanto a variação líquida de cada entidade é apresentada como captações (6,700,000.00) ou amortizações (61,000,000.00). Se alguma entidade tiver tanto captado quanto amortizado em 2025, serão necessários os valores brutos.
- **Divulgação suplementar:** juros pagos (34,123,000.00) e imposto de renda pago (73,228,140.00) são impressos apenas no terminal, pois o arquivo de fluxo de caixa não tem seção para eles. Os juros pagos pressupõem ausência de juros apropriados a pagar, porque o plano de contas não tem conta para isso. Verifique seu checklist de divulgação para qualquer detalhamento adicional exigido sobre imposto de renda.
- **Casos não suportados:** o script interrompe a execução com erro em baixas de PP&E, aportes de capital de acionistas externos ou alterações no principal do empréstimo intercompany. Nenhum desses casos ocorre nestes dados.

## Arquivos em `output/turn3/`

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv`
