# Etapa 2: Consolidação conforme ASC 810 (100% de participação)

## Escopo

As seis entidades convertidas são consolidadas como um grupo com 100% de participação:

- Sem goodwill e sem participação de não controladores.
- Os lucros acumulados e o CTA das subsidiárias permanecem no patrimônio líquido consolidado.
- Apenas o capital social das subsidiárias é eliminado contra o investimento da controladora.

## Eliminações

Cinco itens são eliminados:

1. **Empréstimo intercompany**: empréstimo a receber da US01 contra empréstimo a pagar da BR01.
2. **Juros intercompany**: receita de juros contra despesa de juros.
3. **Vendas de mercadorias intercompany**: receita intercompany contra o custo das mercadorias vendidas do comprador, convertido à taxa média do comprador. Nenhum ajuste de lucro não realizado é necessário porque todas as mercadorias foram revendidas.
4. **Dividendos intercompany**: receita de dividendos (conta 7300) contra dividendos declarados pelas subsidiárias pagadoras.
5. **Investimento em subsidiárias**: o investimento da controladora contra o capital social histórico das subsidiárias, em ambas as datas de balanço.

Cada eliminação soma zero líquido, e as linhas eliminadas ficam zeradas após a eliminação.

## Principais resultados (USD)

| Item | Valor |
|---|---|
| Consolidated net income 2025 | 244,822,020.00 |
| Retained earnings 2025 | 977,822,020.00 |
| AOCI (CTA) 2025 | −87,899,432.70 |
| Total equity 2025 | 1,289,922,587.30 |
| Total assets 2025 | 2,293,110,087.30 |
| Cash 2024 | 332,720,000.00 |
| Cash 2025 | 385,698,837.30 |
| PP&E net 2024 | 1,143,200,000.00 |
| PP&E net 2025 | 1,223,347,500.00 |

## Validação

**Resultado (testado em uma cópia de teste dos dados): 124 de 124 verificações aprovadas.** A primeira execução passou sem erros.

As verificações cobrem: lançamentos de eliminação somando zero líquido, balanços patrimoniais consolidados equilibrados, linhas eliminadas zeradas após a eliminação, lucro líquido consolidado igual ao lucro líquido das entidades menos dividendos intragrupo e o roll-forward do patrimônio líquido fechando com o balanço patrimonial consolidado.

## Saídas

Gravados em `output/turn2/`:

- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv` e `checks.csv` da etapa 1, atualizados com as verificações da etapa 2.

`turn2.py` contém tudo o que está em `turn1.py`; ele não o importa.
