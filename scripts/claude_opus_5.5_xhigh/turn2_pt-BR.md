Abaixo está o `turn2.py`. Ele contém o programa completo: a conversão da etapa 1 e, em seguida, a consolidação segundo a ASC 810 com as cinco eliminações, as demonstrações consolidadas, o roll-forward do patrimônio líquido e todas as verificações. Ele grava todos os sete arquivos em `output/turn2/`.


**Como a consolidação é construída**

- **Balancetes em USD:** cada entidade agora é convertida para um balancete em USD com débitos positivos e créditos negativos. Uma linha de CTA nesse balancete faz com que ele some zero. As demonstrações da etapa 1 são derivadas desses balancetes e produzem os mesmos números que `turn1.py`. A planilha de consolidação é a soma dos seis balancetes mais as eliminações.
- **Sinais e nomes das eliminações:** em `eliminations.csv`, débitos são positivos e créditos são negativos, de modo que cada lançamento soma zero. O nome de cada lançamento traz sua origem, como `IC-2025-001` ou `EV-2025-003`.
- **De onde vêm os valores das eliminações:**
  - Os valores de empréstimo, juros, vendas e dividendos vêm dos arquivos intercompany e dos eventos de patrimônio líquido. O empréstimo usa a taxa de fechamento, os juros e as vendas usam a taxa média, e os dividendos usam a taxa spot.
  - No lançamento de investimento, os dois lados vêm de livros contábeis diferentes: a conta 1600 da US01 de um lado e o capital social das subsidiárias em USD histórico do outro. Portanto, sua verificação "nets to zero" é um teste real.
- **Contas intercompany não têm linha consolidada:** isso torna três verificações significativas:
  - Toda conta marcada com `is_intercompany = Y` deve estar zerada após as eliminações.
  - Qualquer saldo residual também desequilibraria o balanço patrimonial consolidado.
  - Também quebraria a verificação do lucro líquido.
- **Roll-forward independente:** o roll-forward do patrimônio líquido não usa o balanço patrimonial de fechamento:
  - O OCI é recalculado a partir dos direcionadores de conversão de cada entidade.
  - Os dividendos são apenas os pagos a acionistas externos, à taxa spot.

  As verificações então comparam cada saldo de fechamento com o balanço patrimonial consolidado.
- **Quantidade de verificações:** há 99 verificações no total, 72 da etapa 1 e 27 da etapa 2.

Não consegui executar o script aqui. Calculei esses números manualmente a partir dos seus arquivos (USD):

| Item | 2024-12-31 | 2025 / 2025-12-31 |
|---|---|---|
| Revenue | | 2,894,144,000.00 |
| Net income | | 244,822,020.00 |
| OCI | | 56,980,567.30 |
| Dividends declared (external) | | −80,000,000.00 |
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| AOCI | −144,880,000.00 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |
