Aqui está o `turn3.py`. Ele contém o programa completo: conversão, consolidação e, agora, a demonstração consolidada dos fluxos de caixa e o roll-forward de PPE. Todos os arquivos das três etapas vão para `output/turn3/`.


**Como a etapa 3 funciona**

- **Conversão dos fluxos de caixa de cada entidade:** os fluxos de caixa pelo método indireto de cada entidade são montados em moeda local a partir das variações do seu balancete. Eles são convertidos pela taxa do fluxo, conforme exige a ASC 830-230:
  - A taxa média se aplica a lucro líquido, capital de giro, investimentos de capital e dívida.
  - A taxa spot se aplica a dividendos e aportes de capital.
- **Remensuração do empréstimo da BR01:** a variação no saldo do empréstimo em USD da BR01 não tem efeito caixa, pois não houve amortização de principal. Ela é adicionada de volta como "Unrealized foreign exchange loss (gain) on intercompany loans", o que cancela a perda no lucro líquido.
- **Dívida:** captações e amortizações são apresentadas em valores brutos por entidade.
- **Fluxos intragrupo:** o lucro líquido consolidado substitui o lucro líquido das entidades. O aporte de capital da controladora na BR01 e os dividendos que UK01 e JP01 pagaram à US01 são removidos de ambos os lados. Uma verificação confirma que essas eliminações de fluxo de caixa somam zero.
- **Linhas opcionais:** linhas que são zero para o grupo, como emissão de ações, são deixadas de fora da demonstração consolidada.
- **Efeito da variação cambial sobre o caixa:** é calculado por entidade, e não como um valor de equilíbrio. É caixa inicial × (taxa de fechamento − taxa de abertura), mais cada fluxo × (taxa de fechamento − taxa do fluxo). Isso torna a verificação "end-of-year cash = balance-sheet cash" um teste real.
- **Diferença de conversão de PPE:** é calculada da mesma forma, de modo que o roll-forward atinja seu saldo de fechamento por conta própria antes de ser comparado com cada balanço patrimonial.
- **Novas verificações de entrada:** a execução é interrompida se uma conta do balanço patrimonial não tiver classificação de fluxo de caixa, se o principal do empréstimo intercompany mudar ou se houver baixas de PPE.
- **Verificações:** agora há 124 verificações no total.

Não consegui executar o script aqui. Calculei esses números manualmente a partir dos seus arquivos (USD):

| Fluxos de caixa consolidados 2025 | Valor |
|---|---|
| Net income | 244,822,020.00 |
| Net cash from operating activities | 353,499,060.00 |
| Capital expenditures (= net investing) | −176,995,600.00 |
| Proceeds from / repayments of long-term debt | 6,700,000.00 / −61,000,000.00 |
| Dividends paid to shareholders | −80,000,000.00 |
| Net cash from financing activities | −134,300,000.00 |
| Effect of exchange rate changes on cash | 10,775,377.30 |
| Net change in cash | 52,978,837.30 |
| Cash at beginning / end of year | 332,720,000.00 / 385,698,837.30 |

| GROUP PPE | Abertura | Adições | Depreciação | Diferença de FX | Fechamento |
|---|---|---|---|---|---|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

A ASC 230 também exige a divulgação dos juros e dos impostos sobre a renda pagos pelo método indireto. Essas divulgações suplementares não estão incluídas aqui.
