# Etapa 1: Conversão de cada entidade para USD (ASC 830-30)

O script é [`turn1.py`](turn1.py) na raiz do projeto, ao lado de `data/`. Execute-o com `python turn1.py`. Ele termina sem erros e **todas as 54 verificações passam**.

Testado no Python 3.15.0 (pandas 3.1.0, numpy 2.5.4) e no Python 3.13.5 (pandas 2.3.1, numpy 2.2.6), com arquivos de saída idênticos.

## Resultados de 2025 (USD)

| Entidade | Net income | Total assets 12/31/25 | Total equity 12/31/25 | CTA 12/31/24 | CTA 12/31/25 |
|---|---:|---:|---:|---:|---:|
| US01 | 183,640,000.00 | 1,607,640,000.00 | 919,640,000.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | 308,870,000.00 | 260,295,000.00 | -25,000,000.00 | -6,430,000.00 |
| DE01 | 22,946,000.00 | 358,857,600.00 | 222,557,600.00 | -22,160,000.00 | -388,400.00 |
| FR01 | 20,625,000.00 | 209,380,000.00 | 181,830,000.00 | -14,480,000.00 | 3,205,000.00 |
| BR01 | 9,525,120.00 | 163,536,987.30 | 90,724,487.30 | -41,000,000.00 | -44,000,632.70 |
| JP01 | 12,240,900.00 | 201,025,500.00 | 121,075,500.00 | -42,240,000.00 | -40,285,400.00 |

Um CTA negativo é um débito (perda).

## Arquivos gravados em `output/turn1/`

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `checks.csv`

## O que as verificações cobrem

- **Obrigatórias:** cada balancete soma zero, cada balanço convertido fecha nas duas datas e o CTA calculado de 2024 é igual ao CTA reportado no ano anterior.
- **Limite da verificação de fechamento:** o CTA é o valor de fechamento, portanto um balanço convertido fecha por construção. Isso não detectaria uma taxa errada.
- **Roll-forward de CTA adicionado:** o CTA de 2025 também é reconstruído a partir do CTA de abertura mais os efeitos das taxas sobre os ativos líquidos iniciais, o lucro líquido, os dividendos e os aportes de capital. Ele confere para todas as seis entidades.
- **Amarrações de dados adicionadas:** dividendos e movimentações do capital social conferem com os eventos de patrimônio líquido, e os lucros acumulados iniciais conferem com os saldos finais de 2024.

## Escolhas de projeto

- Cada entidade exibe todas as 11 contas de resultado e todas as linhas do balanço patrimonial, com zeros onde não há saldo.
- O script interrompe a execução com erro caso falte ou haja ambiguidade em alguma taxa, balancete ou mapeamento de conta.
- O mapeamento de contas para linhas das demonstrações e as datas de reporte são definidos no código. Saldos, taxas e valores de eventos vêm todos dos CSVs.
- Esta etapa lê seis dos arquivos de entrada. Os dois arquivos intercompany e o roll-forward do ativo imobilizado não são necessários para a conversão.
