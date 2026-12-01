# Etapa 1: Conversão de entidades para USD (ASC 830-30)

## Escopo

Seis entidades são convertidas para USD utilizando o método da taxa corrente conforme o ASC 830-30:

- US01, UK01, DE01, FR01, BR01, JP01

Saídas:

- Balanços patrimoniais em 2024-12-31 e 2025-12-31
- Demonstração de resultado de 2025 à taxa média de 2025

## Método

- **Ativos e passivos** são convertidos à taxa de fechamento de cada data de balanço.
- **Receitas e despesas** são convertidas à taxa média de 2025.
- **Capital social** é mantido às taxas históricas, com aportes à taxa spot da data do aporte.
- **Dividendos** são convertidos à taxa spot na data de declaração.
- **Ajuste acumulado de conversão (CTA)** é o item de equilíbrio. Ele é rolado a partir de 2024:

```
cta_close = cta_open + na_open_lc*(rate_close - rate_open) + ni_lc*rate_close - ni_usd
            - div_lc_tb*rate_close + div_usd + contrib_lc_tb*rate_close - contrib_usd
```

O roll-forward é calculado de forma independente da verificação do balanço patrimonial, portanto a verificação de equilíbrio é um teste real.

## Validação

- O balancete de cada entidade soma zero em ambas as datas.
- Cada balanço patrimonial convertido equilibra-se em ambas as datas.
- O CTA de 2024 de cada entidade corresponde ao arquivo de patrimônio líquido convertido de abertura.
- Os lucros acumulados no TB permanecem inalterados em relação ao saldo de abertura.
- As movimentações de capital social são iguais aos aportes; os dividendos no TB são iguais aos eventos de dividendos.
- O ativo líquido em moeda local é rolado (abertura + lucro líquido + aportes − dividendos = fechamento).
- Os saldos de empréstimo intercompany concordam com o arquivo de saldos intercompany. Por exemplo, 320m BRL a 0.15625 resultam em 50m USD.
- Os juros intercompany concordam com o arquivo de transações. Por exemplo, 24,414,062.5 BRL a 0.16384 resultam em 4m USD.
- Os dividendos totalizam 38.28m USD (27.4m + 10.88m).
- O roll-forward de PP&E concorda com o balancete.

**Resultado (testado em uma cópia de teste dos dados): 95 de 95 verificações aprovadas.**

## Saídas

Gravados em `output/turn1/`:

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `checks.csv` (4 casas decimais; tolerância 0.01 USD)

## Notas

- O zero negativo é removido dos valores impressos e salvos.
- O programa lê apenas a pasta `data/` e não possui entradas fixas no código.
