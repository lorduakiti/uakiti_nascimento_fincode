# Etapa 3: Fluxo de caixa consolidado e roll-forward de PP&E (FY2025)

## Escopo

A etapa 3 adiciona duas demonstrações para 2025 sobre as etapas 1 e 2:

- Uma demonstração consolidada dos fluxos de caixa pelo método indireto (ASC 230), com o efeito da variação cambial sobre o caixa apresentado em linha separada (ASC 830-230).
- Um roll-forward de PP&E em USD para cada entidade e para o grupo, com custo bruto e depreciação acumulada apresentados separadamente e uma linha de conversão FX.

## Método e premissas

- O lucro líquido é o ponto de partida da seção operacional.
- A depreciação e a perda FX são adicionadas de volta como itens sem efeito caixa.
- As variações do capital de giro vêm das movimentações em moeda local, convertidas à taxa média de 2025.
- As despesas de capital (capital expenditure) são iguais às adições de PP&E, à taxa média.
- Os dividendos pagos aos acionistas correspondem apenas ao dividendo externo de 80m. Os dividendos intercompany são eliminados e não constituem fluxos de caixa para terceiros.
- O empréstimo intercompany e o investimento da controladora nas subsidiárias não são fluxos de caixa externos.
- As captações e amortizações de empréstimos são as movimentações na dívida de longo prazo, à taxa média.
- O efeito FX sobre o caixa é o residual entre o caixa de fechamento em USD e o caixa de abertura mais os fluxos convertidos.

## Demonstração consolidada dos fluxos de caixa, 2025 (USD)

| Seção | Linha | Valor |
|---|---|---|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Foreign exchange loss (non-cash) | 1,228,800.00 |
| Operating | Change in trade receivables | −27,786,800.00 |
| Operating | Change in inventories | −18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | −176,995,600.00 |
| Investing | **Net cash used in investing activities** | **−176,995,600.00** |
| Financing | Dividends paid to shareholders | −80,000,000.00 |
| Financing | Proceeds from borrowings | 6,700,000.00 |
| Financing | Repayments of borrowings | −61,000,000.00 |
| Financing | **Net cash from financing activities** | **−134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash at beginning of year | 332,720,000.00 |
| Reconciliation | Cash at end of year | 385,698,837.30 |

O caixa no fim do ano concorda com o balanço patrimonial consolidado de 2025.

## Roll-forward de PP&E, grupo (USD)

| Componente | Abertura | Adições | Depreciação | Conversão FX | Fechamento |
|---|---|---|---|---|---|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

O roll-forward também é produzido para cada entidade em `ppe_rollforward_usd.csv`.

## Validação

**Resultado (executado na raiz do projeto): 187 de 187 verificações aprovadas, 0 reprovadas.**

- Caixa: operacional + investimento + financiamento + efeito FX é igual à variação do caixa consolidado; o caixa de abertura mais a variação líquida é igual ao caixa do balanço patrimonial.
- O fluxo de caixa operacional é igual aos fluxos operacionais das entidades menos os dividendos intragrupo.
- A adição de volta da depreciação é igual à despesa de depreciação consolidada.
- Os dividendos pagos são iguais aos dividendos consolidados declarados a acionistas externos.
- As despesas de capital são iguais às adições de PP&E.
- Para cada entidade: os fluxos em moeda local conciliam com a variação no caixa, e o caixa convertido é igual ao caixa de abertura mais os fluxos convertidos mais o efeito FX.
- A perda FX é igual à variação no empréstimo intercompany a pagar da BR01.
- PP&E: custo bruto de fechamento e depreciação acumulada são iguais ao balancete; o valor contábil líquido em ambas as datas é igual ao balanço patrimonial; os valores do grupo são iguais ao balanço patrimonial consolidado.

Duas verificações falharam em execuções anteriores e foram corrigidas: um erro de sinal na verificação de depreciação do grupo e um rótulo enganoso na linha de FX. Nenhuma delas era uma falha nas demonstrações.

## Ponto em aberto

Os nomes exatos das linhas de fluxo de caixa exigidos pela especificação da etapa 3 não puderam ser conferidos novamente contra o texto da especificação. Os nomes acima foram escolhidos para se ajustar às seções exigidas. Compare-os com a especificação antes de enviar.

## Saídas

Gravados em `output/turn3/`:

- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv` (atualizado com as verificações de caixa e PP&E)
- Todos os arquivos das etapas 1 e 2.

`turn3.py` contém tudo o que está em `turn2.py`.
