# Etapa 2: consolidação em USD (`turn2.py`)

Escrevi `turn2.py` na raiz do projeto. Ele contém todo o programa, incluindo a etapa 1, e é executado com `python turn2.py`. Todas as 86 verificações passaram, e os 7 arquivos de saída estão em `output/turn2/`. Os arquivos da etapa 1 que ele grava são idênticos byte a byte ao que `turn1.py` produziu.

**Resultados consolidados (USD)**

| | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| AOCI | −144,880,000.00 | −87,899,432.70 |

- **Lucro líquido 2025:** 244,822,020.00. Esse é o total do lucro líquido das entidades (283,102,020.00) menos os dividendos intercompany (38,280,000.00). As eliminações de juros e vendas removem receita e despesa igualmente, portanto não alteram o lucro líquido.
- **Roll-forward do patrimônio líquido:**
  - os lucros acumulados vão de 813,000,000.00 para 977,822,020.00 (lucro líquido 244,822,020.00, dividendos −80,000,000.00, que corresponde apenas ao dividendo da US01 a acionistas externos);
  - o AOCI vai de −144,880,000.00 para −87,899,432.70 (OCI 56,980,567.30).

Recalculei esses números manualmente e eles conferem.

**Decisões importantes a saber**
- **Sinal em `eliminations.csv`:** débito positivo, crédito negativo. Você pediu a mesma apresentação de sinais da etapa 1, mas um sinal no estilo das demonstrações não funciona aqui. Reduzir um ativo e reduzir um passivo apareceriam ambos como negativos, de modo que um lançamento nunca somaria zero líquido.
- **Duas linhas por lançamento:** cada lançamento tem uma linha de débito e uma linha de crédito. `line_item` é o nome no plano de contas, por exemplo "Intercompany loan receivable" ou "Dividends declared".
- **De onde vem o valor de cada lado:**
  - Sempre que possível, cada lado vem dos livros da entidade envolvida, de modo que "soma zero líquido" é um teste real de que os dois lados concordam.
  - O lado do custo das mercadorias vendidas na eliminação de vendas vem do arquivo de transações intercompany à taxa média, porque o custo das mercadorias vendidas dos compradores mistura compras de terceiros e intercompany.
  - O lado dos dividendos declarados vem dos eventos de patrimônio líquido à taxa spot.
- **OCI no roll-forward:** ele é recalculado a partir dos saldos em moeda local e das taxas, e não obtido como a diferença entre os dois balanços patrimoniais. Portanto, a verificação "fechamento do roll-forward = balanço patrimonial" é uma conciliação genuína.
- **Perda FX sobre o empréstimo intercompany:** os −1,228,800.00 da BR01 permanecem no resultado consolidado, conforme especificado.
- **Nenhuma linha de aporte de capital no roll-forward:** o aporte de 10,200,000.00 na BR01 é intragrupo e é eliminado com o investimento, portanto o capital social do grupo não se altera. Caso algum aporte de acionistas externos venha a ocorrer, a verificação do roll-forward de capital social falhará; será necessário adicionar uma linha.

**Verificações adicionadas nesta etapa**
- **As três que você solicitou:** cada eliminação soma zero líquido, o balanço patrimonial consolidado fecha em ambas as datas e os saldos de fechamento do roll-forward são iguais ao balanço patrimonial.
- **As que adicionei:**
  - todas as contas intercompany do plano de contas ficam zeradas após as eliminações, para que nada intercompany desapareça das demonstrações sem ser detectado;
  - as eliminações de empréstimo e juros concordam com os arquivos intercompany.
- **Novas interrupções:** o programa agora também interrompe a execução com uma mensagem caso uma subsidiária tenha menos de 100% de participação, ou caso um instrumento intercompany ou tipo de transação seja desconhecido.
