Abaixo está o `turn2.py` completo. Ele contém todo o programa: a conversão da etapa 1 mais a consolidação. Não pude executá-lo nesta conversa, portanto ele ainda não foi rodado. No cálculo manual, o lucro líquido consolidado deve ficar em torno de **244,822,020.00 USD**: a soma dos lucros líquidos convertidos das seis entidades (283,102,020.00) menos a receita de dividendos intercompany de 38,280,000.00.


**Notas de design**
- **Convenção de sinais das eliminações:** `eliminations.csv` apresenta débitos como positivos e créditos como negativos, de modo que cada lançamento zera na soma líquida. Ambos os lados de cada lançamento vêm de sua própria fonte, o que torna a verificação de soma zero um teste real:
  - Empréstimo: cada lado vem do balanço convertido de sua própria entidade.
  - Juros: cada lado vem da conta convertida do balancete de sua própria entidade.
  - Vendas: o lado da receita vem da conta 4100 convertida de US01. O lado do custo das mercadorias vendidas vem do arquivo de transações intercompany à taxa média.
  - Dividendos: o lado da receita vem da conta 7300 convertida de US01. O lado do patrimônio líquido vem dos eventos de dividendos às taxas spot.
  - Investimento: o lado do capital social vem do capital social convertido das subsidiárias. O lado do investimento vem da conta 1600 convertida de US01.
- **Itens mantidos nas demonstrações:**
  - A perda cambial de BR01 sobre o empréstimo intercompany (conta 7200, 1,228,800.00 USD) permanece no resultado consolidado, pois o empréstimo não tem natureza de investimento de longo prazo.
  - Os ajustes acumulados de conversão não são eliminados e passam a compor os outros resultados abrangentes acumulados.
  - Os lucros acumulados das subsidiárias permanecem integralmente, uma vez que não há goodwill nem patrimônio líquido pré-aquisição.
- **Balanço patrimonial consolidado:** cada linha é a soma das linhas das entidades mais as eliminações em suas contas. Os lucros acumulados consolidados também incluem o efeito das eliminações da demonstração de resultado e de dividendos, que aqui resulta em zero.
- **Roll-forward independente:** o roll-forward do patrimônio líquido é construído separadamente do balanço patrimonial:
  - O lucro líquido vem da demonstração consolidada de resultado.
  - Os dividendos vêm somente dos eventos externos.
  - Os outros resultados abrangentes vêm do roll-forward independente de CTA.
  - As verificações de saldo de fechamento testam, portanto, toda a cadeia.
- **Verificações adicionais além do mínimo solicitado:**
  - Saldos intercompany e contas de resultado residuais são zero após a eliminação.
  - Os valores eliminados concordam com os arquivos de saldos e transações intercompany.
  - O capital social consolidado equivale ao capital social de US01.
  - O lucro líquido consolidado equivale à soma dos lucros líquidos das entidades menos os dividendos intragrupo.
  - Os outros resultados abrangentes acumulados consolidados em 2024-12-31 equivalem ao arquivo de CTA de abertura.
- **Local de saída:** tudo é salvo em `output/turn2/`. Os três arquivos da etapa 1 são gerados novamente lá.
