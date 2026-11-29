# Meridian Table Foods — Consolidação FY2025

## Objetivo

Este projeto reúne um programa Python para tradução cambial e consolidação das demonstrações financeiras do grupo Meridian Table Foods no exercício encerrado em 31 de dezembro de 2025, em USD, sob US GAAP.

## O que foi implementado

O programa `turn3.py` reúne as etapas desenvolvidas anteriormente:

1. **Tradução das entidades (ASC 830-30):** converte os balancetes locais para USD pelo método da taxa corrente, utilizando taxas de fechamento para ativos e passivos, taxa média para contas de resultado e taxas históricas/spot para os componentes de patrimônio aplicáveis.
2. **Consolidação (ASC 810):** agrega as seis entidades integralmente controladas e contempla eliminações de saldos e transações intercompany especificadas, incluindo empréstimo, juros, vendas de mercadorias, dividendos e investimento em subsidiárias.
3. **Fluxo de caixa consolidado (ASC 230 e ASC 830-230):** prepara a demonstração pelo método indireto, partindo do lucro líquido consolidado e apresentando separadamente o efeito das variações cambiais sobre caixa e equivalentes.
4. **Movimentação do imobilizado:** apresenta por entidade e para o grupo o custo bruto, a depreciação acumulada e o valor contábil líquido, incluindo a diferença de conversão cambial.
5. **Controles:** gera verificações de balancetes, balanços, eliminações, fluxo de caixa, patrimônio líquido e imobilizado.

## Entradas

O script lê exclusivamente os CSVs originais localizados em `data/`:

- `data_entities.csv`
- `data_chart_of_accounts.csv`
- `data_trial_balances.csv`
- `data_fx_rates.csv`
- `data_opening_translated_equity.csv`
- `data_equity_events.csv`
- `data_intercompany_balances.csv`
- `data_intercompany_transactions.csv`
- `data_ppe_rollforward_lc.csv`

O script não deve utilizar os arquivos de saída como fonte de entrada.

## Execução

Requisitos: Python 3.13 ou posterior, pandas e numpy.

Na raiz do projeto, ao lado da pasta `data/`, execute:

```bash
python turn3.py
```

Os arquivos CSV são gravados em `output/turn3/`. O programa também imprime as tabelas e os controles no terminal.

## Saídas

O programa mantém as saídas das etapas anteriores e acrescenta:

- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`

As demais saídas incluem balanços e demonstrações de resultado por entidade, eliminações, demonstrações consolidadas, roll-forward do patrimônio líquido e `checks.csv`.

Valores monetários são apresentados em USD, como números simples, com pelo menos duas casas decimais e sem arredondamento para milhares.

## Modelo LLM e esforço de raciocínio

- **Modelo LLM:** GPT-6.
- **Configuração de esforço de raciocínio:** não foi disponibilizada no contexto desta conversa; portanto, não é possível afirmar com segurança se foi utilizada uma configuração Instant, Medium, High ou Extra High.

## Observação sobre validação

Este README descreve o escopo solicitado e a estrutura do programa. A geração do arquivo, por si só, não comprova que os cálculos estejam corretos ou que todos os controles resultem em `PASS`. Antes do uso no fechamento, execute o script com os dados originais, revise os resultados e investigue qualquer controle reprovado.
