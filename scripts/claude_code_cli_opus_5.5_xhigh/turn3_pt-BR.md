# Etapa 3: demonstração dos fluxos de caixa e roll-forward de PP&E (`turn3.py`)

Escrevi `turn3.py` na raiz do projeto. Ele contém todo o programa, incluindo as etapas 1 e 2, e é executado com `python turn3.py`. Todas as 117 verificações passaram, e os nove arquivos de saída estão em `output/turn3/`. As saídas das etapas 1 e 2 são idênticas byte a byte às de `turn2.py`.

**Fluxo de caixa consolidado 2025 (USD)**

| | |
|---|---|
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities (capital expenditures) | −176,995,600.00 |
| Net cash from financing activities | −134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Net change in cash and cash equivalents | 52,978,837.30 |
| Caixa: 332,720,000.00 no início do ano → 385,698,837.30 no fim do ano | igual ao caixa do balanço patrimonial |

- **Seção operacional:** parte do lucro líquido de 244,822,020.00. Adiciona de volta a depreciação de 138,790,400.00 e a perda FX não realizada da BR01 de 1,228,800.00 e, em seguida, soma as quatro variações do capital de giro.
- **Seção de financiamento:**
  - captações de dívida de 6,700,000.00 (JP01);
  - amortizações de dívida de −61,000,000.00 (US01 e DE01);
  - dividendo da US01 de −80,000,000.00 a acionistas externos.

**Roll-forward de PP&E do grupo (USD)**
- O valor contábil líquido vai de 1,143,200,000.00 para 1,223,347,500.00: adições +176,995,600.00, depreciação −138,790,400.00, diferença de conversão FX +41,942,300.00.
- A diferença FX divide-se em +66,091,900.00 sobre o custo bruto e −24,149,600.00 sobre a depreciação acumulada.
- O valor contábil líquido de fechamento é igual a PP&E - net no balanço patrimonial para todas as seis entidades e para GROUP, em ambas as datas.

**Como o fluxo de caixa é construído (ASC 830-230)**
- **Primeiro no nível das entidades:** os fluxos de caixa de cada entidade são montados em sua própria moeda. Cada linha é convertida à taxa vigente quando o caixa se movimentou: a taxa média, ou a taxa spot para dividendos e o aporte de capital da BR01.
- **Fluxos intercompany removidos:** o investimento de 10,200,000.00 da US01 contra o capital recebido da BR01, os 38,280,000.00 de dividendos dentro do grupo e o empréstimo. Uma verificação confirma que eles se anulam exatamente.
- **Efeito FX sobre o caixa:** é recalculado por entidade, como caixa de abertura × variação da taxa mais cada fluxo × (taxa de fechamento − taxa pela qual foi convertido). Não é a sobra após as demais linhas, portanto "caixa final = caixa do balanço patrimonial" é uma conciliação real.

**Verificações adicionadas nesta etapa**
- **As que você solicitou:** as três verificações de caixa e as 7 verificações de valor contábil líquido de fechamento.
- **As que adicionei:**
  - os fluxos de caixa em moeda local de cada entidade explicam a variação em seu caixa;
  - os 7,500,000 BRL da BR01 na conta 7200 correspondem à remensuração do empréstimo em USD, o que sustenta adicioná-lo de volta como item sem efeito caixa;
  - os fluxos de caixa intercompany somam zero líquido;
  - os dividendos pagos são iguais aos dividendos declarados no roll-forward do patrimônio líquido;
  - o valor contábil líquido de abertura é igual ao balanço patrimonial de abertura.

**Limitações importantes a saber**
- **Captações e amortizações de dívida são líquidas, não brutas.** Elas representam a variação líquida da dívida de longo prazo de cada entidade. Os dados não contêm valores separados de captação e amortização, portanto um refinanciamento dentro de uma mesma entidade apareceria líquido. Caso você tenha os valores brutos, eles substituiriam estes.
- **Novas interrupções:** o programa interrompe a execução com uma mensagem em qualquer um destes casos:
  - baixas de PP&E;
  - alteração no principal de empréstimo intercompany;
  - aporte de capital vindo de fora do grupo;
  - controladora ou destinatário de dividendos cuja moeda não seja USD.

  Nenhum desses casos ocorre nos dados de FY2025, e dar suporte a eles exigiria dados de entrada que este programa não lê.
