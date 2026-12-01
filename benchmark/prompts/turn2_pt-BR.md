A conversão funciona. Próxima etapa: consolidar o grupo em USD.

Estenda o programa para que ele consolide as seis entidades convertidas sob US GAAP (ASC 810). Todas as subsidiárias são 100% detidas. Elimine exatamente estes itens intercompany:

1. Empréstimo intercompany: intercompany loan receivable da US01 contra intercompany loan payable da BR01, em ambas as datas de balanço.
2. Juros intercompany: intercompany interest income da US01 contra intercompany interest expense da BR01.
3. Vendas intercompany de mercadorias: intercompany revenue da US01 contra o cost of goods sold das entidades compradoras. Todo esse estoque foi revendido, portanto não há lucro não realizado.
4. Dividendos intercompany: intercompany dividend income da US01 contra os dividendos declarados pela UK01 e pela JP01 à US01.
5. Investimento em subsidiárias: investment in subsidiaries da US01 contra o share capital das subsidiárias em USD histórico, em ambas as datas de balanço.

Tudo o que não for um saldo ou transação intercompany listado acima permanece nas demonstrações consolidadas. No balanço patrimonial consolidado, o CTA é apresentado como accumulated other comprehensive income.

**Novos arquivos de saída desta etapa** (mesmo formato numérico e apresentação de sinais da etapa 1; continue produzindo os três arquivos da etapa 1)

1. `eliminations.csv`, colunas `period_end, elimination, line_item, amount_usd`: uma linha por lado de cada lançamento de eliminação.
2. `consolidated_income_statement.csv`, colunas `line_item, amount_usd`. Itens de linha, nesta ordem: Revenue; Cost of goods sold; Selling general and administrative expenses; Depreciation expense; Interest expense; Foreign exchange transaction gain (loss); Income tax expense; Net income. Receitas e ganhos positivos, despesas e perdas negativos.
3. `consolidated_balance_sheet.csv`, colunas `period_end, line_item, amount_usd`, para 2024-12-31 e 2025-12-31. Itens de linha, nesta ordem: Cash and cash equivalents; Trade receivables; Inventories; Property plant and equipment - net; Total assets; Trade payables; Income taxes payable; Long-term debt; Total liabilities; Share capital; Retained earnings; Accumulated other comprehensive income; Total equity; Total liabilities and equity.
4. `equity_rollforward.csv`, colunas `component, line_item, amount_usd`. Componentes: Share capital; Retained earnings; Accumulated other comprehensive income; Total equity. Itens de linha para cada componente, nesta ordem: Opening balance; Net income; Dividends declared; Other comprehensive income; Closing balance. Saldos e aumentos são positivos; dividendos são negativos.
5. `checks.csv` (mesmas colunas da etapa 1) agora também inclui pelo menos: todo lançamento de eliminação resulta em soma zero; o balanço patrimonial consolidado fecha em ambas as datas; cada saldo final no roll-forward do patrimônio líquido é igual ao balanço patrimonial consolidado.

**Requisitos de código para esta etapa**

1. Retorne um arquivo Python completo e autônomo chamado `turn2.py`. Vou salvá-lo na raiz do projeto (ao lado da pasta `data/`) e executá-lo com `python turn2.py`.
2. `turn2.py` deve conter o programa inteiro, incluindo tudo o que `turn1.py` faz. Não importe scripts anteriores.
3. Leia entradas apenas dos arquivos CSV originais em `data/` listados nesta conversa. Nunca leia arquivos gravados por este script ou por scripts anteriores, e não insira valores fixos (hard-coded) de entrada (saldos, taxas, valores de eventos) no código.
4. Escreva o código como pequenas funções em estilo funcional: sem classes, sem estado mutável global, uma docstring curta em cada função e uma função `main()` chamada sob `if __name__ == "__main__":`.
5. Use apenas a biblioteca padrão do Python, pandas e numpy. O código deve rodar em Python 3.13 ou posterior. Não use `DataFrame.to_markdown()` (ele precisa do pacote opcional `tabulate`).
6. Imprima cada resultado no terminal como tabelas claramente intituladas, seguidas pela tabela de verificações de validação (check, expected, actual, difference, PASS/FAIL).
7. Salve cada tabela de saída das etapas 1 e 2 em `output/turn2/<nome do arquivo>` (crie a pasta se ela não existir), usando os nomes de arquivo e colunas listados nesta conversa.
