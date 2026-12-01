# Meridian Table Foods — Consolidação FY2025

## Visão geral

Este projeto contém o programa `turn3.py`, um script Python standalone para traduzir os balancetes das seis entidades do grupo Meridian Table Foods para dólares dos Estados Unidos (USD), consolidar as demonstrações financeiras e completar o modelo de três demonstrações para o exercício encerrado em 31 de dezembro de 2025.

O programa reúne, em um único arquivo, as etapas desenvolvidas anteriormente:

1. **Conversão das demonstrações individuais para USD** — método da taxa corrente, conforme a orientação de conversão de moeda estrangeira do ASC 830-30.
2. **Consolidação do grupo** — consolidação das entidades sob controle integral da controladora, com eliminações intercompanhias especificadas, conforme ASC 810.
3. **Modelo de três demonstrações** — demonstração consolidada dos fluxos de caixa pelo método indireto e movimentação de imobilizado (PPE) em USD por entidade e para o grupo.

O escopo considera as seis entidades informadas: US01, UK01, DE01, FR01, BR01 e JP01. As subsidiárias são integralmente controladas pela US01, sem participação de não controladores e sem goodwill, conforme as premissas fornecidas.

## Requisitos

- Python 3.13 ou superior.
- Bibliotecas: `pandas` e `numpy`.
- Arquivos CSV originais na pasta `data/`, conforme os nomes e layouts definidos para o projeto.

Instalação das dependências:

```bash
python -m pip install pandas numpy
```

## Estrutura esperada do projeto

Salve `turn3.py` e este README no diretório raiz do projeto. Os nove arquivos de entrada devem estar na pasta `data/`:

```text
projeto/
├── turn3.py
├── README.md
├── data/
│   ├── data_entities.csv
│   ├── data_chart_of_accounts.csv
│   ├── data_trial_balances.csv
│   ├── data_fx_rates.csv
│   ├── data_opening_translated_equity.csv
│   ├── data_equity_events.csv
│   ├── data_intercompany_balances.csv
│   ├── data_intercompany_transactions.csv
│   └── data_ppe_rollforward_lc.csv
└── output/
    └── turn3/
```

O script lê exclusivamente os nove CSVs originais localizados em `data/`. Não utiliza como entrada os arquivos gerados por esta execução ou por etapas anteriores. A pasta `output/turn3/` é criada automaticamente quando necessário.

## Como executar

No diretório raiz do projeto:

```bash
python turn3.py
```

O programa valida a presença e a estrutura das entradas, executa os cálculos, imprime as tabelas no terminal e grava os arquivos CSV em `output/turn3/`. Os valores monetários são gravados em USD, como números simples, com duas casas decimais e sem arredondamento para milhares.

Se houver arquivo ausente, coluna obrigatória ausente, inconsistência de dados ou falha em uma validação, o programa apresenta uma mensagem de erro. Ao final, retorna código de saída diferente de zero quando algum check não estiver aprovado.

## Funcionalidades implementadas

### 1. Conversão dos balancetes para USD — ASC 830-30

- Ativos e passivos são convertidos pela taxa de fechamento da data do balanço.
- Contas de resultado são convertidas pela taxa média de 2025.
- Capital social de abertura utiliza os valores históricos em USD fornecidos no arquivo de patrimônio líquido de abertura.
- Aportes de capital realizados em 2025 são convertidos pela taxa spot da data do evento.
- Dividendos são convertidos pela taxa spot da data de declaração.
- O saldo de lucros acumulados no encerramento é calculado a partir dos lucros acumulados de abertura, do lucro líquido convertido e dos dividendos do exercício.
- O ajuste acumulado de conversão (CTA) é calculado como valor de equilíbrio para que o patrimônio líquido convertido corresponda aos ativos líquidos convertidos.
- Os balanços individuais de 2025 são apresentados após o encerramento das contas de resultado e dividendos no patrimônio líquido.

### 2. Consolidação e eliminações — ASC 810

O programa agrega as demonstrações das seis entidades e executa as eliminações intercompanhias definidas para o projeto:

- saldo do empréstimo intercompanhia entre US01 e BR01, nas duas datas de balanço;
- receita de juros da US01 contra a despesa de juros da BR01;
- vendas intercompanhias de mercadorias da US01 contra o custo das mercadorias vendidas pelas entidades compradoras;
- receita de dividendos da US01 contra os dividendos declarados por UK01 e JP01 em favor da controladora;
- investimento da US01 nas subsidiárias contra o capital social histórico em USD dessas subsidiárias.

O CTA consolidado é apresentado como **Accumulated other comprehensive income** (outros resultados abrangentes acumulados). O resultado de variação cambial da reavaliação do empréstimo em USD na BR01 permanece no resultado consolidado, conforme a premissa de que o empréstimo não representa investimento de longo prazo na operação estrangeira.

### 3. Demonstração consolidada dos fluxos de caixa — ASC 230 e ASC 830-230

A demonstração de 2025 é preparada pelo método indireto, partindo do lucro líquido consolidado. Ela apresenta:

- **Operacionais:** lucro líquido, depreciação, ajuste de ganho/perda cambial não caixa e variações de contas operacionais de capital de giro (contas a receber, estoques, fornecedores e impostos a pagar).
- **Investimento:** dispêndios de capital para aquisições de imobilizado (capital expenditures).
- **Financiamento:** dividendos pagos a acionistas externos, aportes de capital externos e movimento líquido da dívida de longo prazo.
- **Reconciliação:** efeito das mudanças nas taxas de câmbio sobre caixa e equivalentes, variação líquida de caixa e saldos inicial e final.

A linha **Effect of exchange rate changes on cash and cash equivalents** é apresentada separadamente. No modelo, seu valor é calculado como a diferença necessária para reconciliar a variação dos saldos de caixa consolidados com os fluxos operacionais, de investimento e de financiamento convertidos.

### 4. Movimentação do imobilizado (PPE) em USD

O arquivo de movimentação é produzido para cada entidade e para o grupo. Os componentes são apresentados separadamente:

- **Gross cost:** custo bruto do imobilizado.
- **Accumulated depreciation:** depreciação acumulada, apresentada com sinal negativo.
- **Net book value:** valor contábil líquido, calculado pela soma do custo bruto e da depreciação acumulada.

Para cada componente, a movimentação apresenta saldo inicial, adições, depreciação, diferença de conversão cambial e saldo final. Os saldos iniciais utilizam a taxa de fechamento de 31/12/2024; adições e depreciação utilizam a taxa média de 2025; saldos finais utilizam a taxa de fechamento de 31/12/2025. A diferença de conversão cambial é calculada separadamente para fechar a movimentação em USD.

## Arquivos de saída

Todos os arquivos são salvos em `output/turn3/`:

| Arquivo | Conteúdo |
|---|---|
| `entity_balance_sheet_usd.csv` | Balanços patrimoniais individuais em USD em 31/12/2024 e 31/12/2025. |
| `entity_income_statement_usd.csv` | Demonstrações de resultado individuais em USD para 2025. |
| `eliminations.csv` | Lançamentos de eliminação intercompanhia, com uma linha para cada lado de cada eliminação. |
| `consolidated_income_statement.csv` | Demonstração consolidada do resultado de 2025. |
| `consolidated_balance_sheet.csv` | Balanços patrimoniais consolidados em 31/12/2024 e 31/12/2025. |
| `equity_rollforward.csv` | Movimentação consolidada do patrimônio líquido por componente. |
| `consolidated_cash_flow.csv` | Demonstração consolidada dos fluxos de caixa de 2025 pelo método indireto. |
| `ppe_rollforward_usd.csv` | Movimentação do imobilizado em USD para as seis entidades e para o grupo. |
| `checks.csv` | Resultado das validações, com valores esperado, realizado, diferença e status. |

## Validações implementadas

O arquivo `checks.csv` reúne verificações das três etapas. Entre elas:

- soma dos balancetes por entidade e data;
- igualdade entre ativo total, passivo total e patrimônio líquido nos balanços individuais e consolidado;
- conciliação do CTA de abertura com os valores informados no arquivo de patrimônio líquido de abertura;
- neutralidade de cada lançamento de eliminação;
- conciliação do patrimônio líquido consolidado e de seus saldos finais com o balanço consolidado;
- conciliação dos saldos inicial e final de caixa com o balanço consolidado;
- conciliação dos fluxos operacionais, de investimento, de financiamento e do efeito cambial com a variação líquida de caixa;
- conciliação do valor contábil líquido do imobilizado com o balanço individual e consolidado;
- conciliação dos saldos e da depreciação do subledger de PPE com os balancetes locais;
- conciliação das adições de PPE com os dispêndios de capital apresentados no fluxo de caixa.

O resultado de cada validação é identificado como `PASS` ou `FAIL`. O processamento termina com erro se houver qualquer check reprovado.

## Premissas e limitações relevantes

- A demonstração dos fluxos de caixa utiliza as premissas de que receitas, despesas e fluxos de caixa — exceto dividendos e aportes de capital — ocorrem uniformemente ao longo de 2025, permitindo o uso da taxa média anual.
- Como os arquivos de entrada disponibilizam os saldos inicial e final da dívida, mas não uma agenda separada de captações e amortizações, o fluxo de dívida de longo prazo é inferido pela variação líquida entre esses saldos e convertido pela taxa média.
- O efeito cambial sobre caixa é apresentado separadamente como valor de reconciliação entre os fluxos convertidos e a variação dos saldos consolidados de caixa. O conjunto de entradas não contém uma movimentação diária ou transacional de caixa por moeda que permita derivar esse efeito a partir de cada fluxo individual.
- O modelo assume ausência de baixas de imobilizado, conforme as premissas fornecidas, e valida que os movimentos de baixa sejam zero.
- As verificações automatizadas avaliam as relações matemáticas e as premissas codificadas. Elas não substituem a revisão dos lançamentos, da classificação contábil, da documentação de suporte nem a aprovação dos responsáveis pelo fechamento e pela auditoria.

## Modelo LLM utilizado na elaboração

- **Modelo:** GPT-6.
- **Configuração de esforço de raciocínio:** não foi disponibilizada como metadado verificável nesta sessão. Portanto, este README não atribui ao processamento um nível específico (por exemplo, baixo, médio ou alto).

O modelo foi utilizado como apoio à elaboração e extensão do código a partir dos requisitos, esquemas de arquivos e premissas fornecidos na conversa. A execução operacional é realizada localmente pelo Python, com `pandas` e `numpy`; o script não depende de chamadas a um LLM durante a execução.
