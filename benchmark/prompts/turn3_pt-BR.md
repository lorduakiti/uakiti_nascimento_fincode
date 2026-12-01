A consolidação funciona. Última etapa: completar o modelo das três demonstrações (three-statement model).

Estenda o programa com:

1. A demonstração consolidada dos fluxos de caixa (consolidated statement of cash flows) para 2025, método indireto partindo do net income consolidado, preparada sob US GAAP ASC 230 e ASC 830-230, com a linha separada "Effect of exchange rate changes on cash and cash equivalents".
2. Um roll-forward do ativo imobilizado (property, plant and equipment) em USD para cada entidade e para o grupo, com gross cost e accumulated depreciation mostrados separadamente, do saldo de 2024-12-31 ao saldo de 2025-12-31 e com a diferença de conversão cambial (foreign exchange translation difference) como uma linha própria.

Ambos devem fechar com o balanço patrimonial consolidado da etapa 2.

**Novos arquivos de saída desta etapa** (mesmo formato numérico de antes; continue produzindo todos os arquivos das etapas 1 e 2)

1. `consolidated_cash_flow.csv`, colunas `section, line_item, amount_usd`; section é um dentre Operating, Investing, Financing ou Reconciliation. Entradas de caixa são positivas e saídas são negativas. Ele deve conter estes itens de linha com exatamente estes nomes:
   - Operating: Net income; Net cash from operating activities
   - Investing: Capital expenditures; Net cash used in investing activities
   - Financing: Dividends paid to shareholders; Net cash from financing activities
   - Reconciliation: Effect of exchange rate changes on cash and cash equivalents; Net change in cash and cash equivalents; Cash and cash equivalents at beginning of year; Cash and cash equivalents at end of year

   Adicione quaisquer outros itens de linha de que a demonstração necessite (ajustes, variações no capital de giro, captações e amortizações) na seção correta.
2. `ppe_rollforward_usd.csv`, colunas `entity_id, component, line_item, amount_usd`. entity_id é cada uma das seis entidades mais `GROUP`. Componentes: Gross cost; Accumulated depreciation; Net book value. Itens de linha para cada componente, nesta ordem: Opening balance; Additions; Depreciation; Foreign exchange translation difference; Closing balance. Saldos de accumulated depreciation e depreciation são negativos; Net book value = Gross cost + Accumulated depreciation.
3. `checks.csv` (mesmas colunas de antes) agora também inclui pelo menos: caixa no início do ano + variação líquida = caixa no fim do ano = caixa do balanço patrimonial consolidado; operacional + investimento + financiamento + o efeito da taxa de câmbio = variação líquida do caixa; cada net book value final é igual a property, plant and equipment - net no balanço patrimonial.

**Requisitos de código para esta etapa**

1. Retorne um arquivo Python completo e autônomo chamado `turn3.py`. Vou salvá-lo na raiz do projeto (ao lado da pasta `data/`) e executá-lo com `python turn3.py`.
2. `turn3.py` deve conter o programa inteiro, incluindo tudo o que `turn2.py` faz. Não importe scripts anteriores.
3. Leia entradas apenas dos arquivos CSV originais em `data/` listados nesta conversa. Nunca leia arquivos gravados por este script ou por scripts anteriores, e não insira valores fixos (hard-coded) de entrada (saldos, taxas, valores de eventos) no código.
4. Escreva o código como pequenas funções em estilo funcional: sem classes, sem estado mutável global, uma docstring curta em cada função e uma função `main()` chamada sob `if __name__ == "__main__":`.
5. Use apenas a biblioteca padrão do Python, pandas e numpy. O código deve rodar em Python 3.13 ou posterior. Não use `DataFrame.to_markdown()` (ele precisa do pacote opcional `tabulate`).
6. Imprima cada resultado no terminal como tabelas claramente intituladas, seguidas pela tabela de verificações de validação (check, expected, actual, difference, PASS/FAIL).
7. Salve cada tabela de saída das etapas 1, 2 e 3 em `output/turn3/<nome do arquivo>` (crie a pasta se ela não existir), usando os nomes de arquivo e colunas listados nesta conversa.
