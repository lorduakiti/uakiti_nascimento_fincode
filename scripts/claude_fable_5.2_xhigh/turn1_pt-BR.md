```text
Escreva turn1.py (autônomo; biblioteca padrão + pandas + numpy; Python 3.13+; funções pequenas
e documentadas, sem classes, sem estado global mutável, proteção main()). Lendo apenas os CSVs
originais em data/, converta os balancetes de US01, UK01, DE01, FR01, BR01 e JP01 para USD pelo
método da taxa corrente da ASC 830-30:
- ativos e passivos à taxa de fechamento de cada data de balanço;
- contas de resultado à taxa média de 2025;
- capital social em USD histórico mais aportes de 2025 à taxa spot; dividendos à taxa spot;
- lucros acumulados finais = saldo inicial em USD + lucro líquido - dividendos; CTA = valor de fechamento.
Imprima tabelas com título e salve em output/turn1/: entity_balance_sheet_usd.csv (17 linhas por
entidade em 2024-12-31 e pós-encerramento em 2025-12-31), entity_income_statement_usd.csv (cada
conta de resultado mais Net income) e checks.csv (balancetes somam zero, balanços fecham,
CTA de 2024 igual ao CTA reportado). Sem valores de entrada fixos no código; números simples com 2 casas decimais.
```

Premissas: eventos de patrimônio líquido são denominados na moeda funcional de cada entidade; os valores permanecem em precisão total e são arredondados para centavos apenas na saída; o terminal exibe o balanço patrimonial de cada entidade com ambas as datas lado a lado.

Vou construir o script, executá-lo contra seus arquivos e conferir as verificações antes de enviá-lo.

`turn1.py` está pronto: ele executa sem problemas contra seus nove arquivos, todas as 60 verificações passam e os números batem com o que derivei manualmente a partir das entradas. Executei-o no Python 3.13 (pandas 2.2.3 e 3.0.5) e no Python 3.14 (pandas 3.1.1) com arquivos de saída idênticos.

| Entidade | Net income 2025 (USD) | CTA 2024-12-31 | CTA 2025-12-31 |
|---|---:|---:|---:|
| US01 | 183,640,000.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | -25,000,000.00 | -6,430,000.00 |
| DE01 | 22,946,000.00 | -22,160,000.00 | -388,400.00 |
| FR01 | 20,625,000.00 | -14,480,000.00 | 3,205,000.00 |
| BR01 | 9,525,120.00 | -41,000,000.00 | -44,000,632.70 |
| JP01 | 12,240,900.00 | -42,240,000.00 | -40,285,400.00 |

O CTA de 2024-12-31 calculado pelo script é igual ao CTA reportado para cada entidade.

Coisas que você talvez não espere:

- **Verificação do balanço patrimonial:** como o CTA é o valor de fechamento, "o balanço fecha" passa por construção. A verificação que pegaria um erro de conversão é uma verificação adicionada: o CTA de fechamento contra um roll-forward independente (CTA de abertura mais efeitos das taxas sobre ativos líquidos iniciais, lucro líquido, aportes e dividendos).
- **Outras verificações adicionadas:** a moeda do balancete é igual à moeda funcional, a conta 3100 permanece inalterada em relação ao saldo final do ano passado, e os dividendos e o aumento de capital social conferem com os eventos de patrimônio líquido.
- **Arquivos lidos:** apenas seis das nove entradas são usadas nesta etapa. Os dois arquivos intercompany e o roll-forward de PP&E ainda não são lidos.
- **Arredondamento:** os valores permanecem em precisão total e são arredondados para centavos apenas quando impressos ou salvos. O caixa da BR01 em 2025-12-31 é o único valor com dígitos abaixo de um centavo.
- **Formato no terminal:** as tabelas no terminal usam separadores de milhar para legibilidade; os CSVs contêm números simples com duas casas decimais.
- **Entradas inválidas:** uma taxa de FX ausente ou duplicada, ou uma conta ou entidade desconhecida, interrompe a execução com erro em vez de produzir um resultado parcial.
