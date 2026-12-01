```text
Estenda o programa para um turn2.py autônomo (tudo o que turn1.py faz, mesmas regras de código)
que também consolide as seis entidades convertidas em USD sob a ASC 810:
- some as entidades convertidas e lance exatamente cinco eliminações: empréstimo intercompany (ambas
  as datas), juros intercompany, vendas de mercadorias intercompany contra o COGS dos compradores,
  dividendos intercompany e investimento em subsidiárias contra o capital social das subsidiárias
  (ambas as datas); todo o resto permanece, e o CTA é apresentado como AOCI;
- imprima tabelas com título e salve em output/turn2/ os três arquivos da etapa 1 mais eliminations.csv,
  consolidated_income_statement.csv, consolidated_balance_sheet.csv e equity_rollforward.csv,
  com as colunas e a ordem de linhas fornecidas;
- estenda checks.csv: cada eliminação zera, o balanço patrimonial consolidado fecha em
  ambas as datas e cada saldo final do roll-forward é igual ao balanço patrimonial consolidado.
```

Premissas: eliminations.csv usa débitos positivos e créditos negativos, de modo que cada lançamento soma zero; eliminações da demonstração de resultados trazem period_end 2025-12-31; verificações em nível de grupo mostram `GROUP` na coluna entity_id; outros resultados abrangentes correspondem ao ajuste de conversão do ano.

Vou escrever primeiro o teste de aceitação da etapa 2 com números derivados manualmente, depois estender o script e verificá-lo.

`turn2.py` está pronto: ele executa sem problemas, grava todos os sete arquivos em `output/turn2/` e todas as 75 verificações passam. Os números consolidados batem com o que derivei manualmente a partir das entradas, e os dois arquivos de demonstrações da etapa 1 são idênticos byte a byte à saída do `turn1.py`. Executei-o no Python 3.13 (pandas 2.2.3 e 3.0.5) e no Python 3.14 (pandas 3.1.1) com resultados idênticos.

| Consolidado, USD | 2024-12-31 | 2025-12-31 |
|---|---:|---:|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |

Para 2025, a receita consolidada é 2,894,144,000.00, o lucro líquido 244,822,020.00, os dividendos declarados 80,000,000.00 e outros resultados abrangentes 56,980,567.30.

Decisões que você pode querer alterar:

- **Sinal de `eliminations.csv`:** usei débitos positivos e créditos negativos, de modo que as duas linhas de cada lançamento somam zero. Sua orientação de "mesma apresentação de sinais da etapa 1" também poderia significar ajustes nos sinais das demonstrações (ambos os lados do empréstimo negativos, por exemplo). Avise se preferir dessa forma.
- **Verificações em nível de grupo:** elas mostram `GROUP` na coluna `entity_id`.
- **Lado do custo das mercadorias vendidas na eliminação de vendas:** são os valores faturados em EUR do arquivo de transações intercompany à taxa média (110,000,000.00), porque os razões dos compradores não separam as compras intercompany.
- **Outros resultados abrangentes:** são calculados a partir das variações das taxas, e não como a variação no balanço patrimonial, portanto a verificação do saldo final em outros resultados abrangentes acumulados é uma amarração real.

Adicionei uma verificação além das três que você listou: nenhum saldo resta em qualquer conta que o plano de contas sinalize como intercompany. Quando removi a linha de juros do arquivo de transações como teste, ela foi a única verificação que falhou.

A perda cambial da BR01 no empréstimo em USD (-1,228,800.00) permanece no resultado consolidado, pois não está entre os cinco itens a eliminar.
