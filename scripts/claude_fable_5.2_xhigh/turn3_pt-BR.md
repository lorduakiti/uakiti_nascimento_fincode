```text
Estenda o programa para um turn3.py autônomo (tudo o que turn2.py faz, mesmas regras de código)
que complete o modelo de três demonstrações para 2025:
- demonstração consolidada dos fluxos de caixa, método indireto a partir do lucro líquido consolidado (ASC 230 e
  ASC 830-230): monte os fluxos de caixa de cada entidade em moeda local, converta-os às taxas dos
  fluxos, exclua os fluxos intercompany e apresente "Effect of exchange rate changes on cash and cash
  equivalents" em linha própria; seções Operating, Investing, Financing, Reconciliation com os
  nomes de linha exigidos mais ajustes, variações de capital de giro, captações e amortizações;
- roll-forward de PP&E em USD por entidade e para GROUP: custo bruto, depreciação acumulada e valor
  contábil líquido, do saldo inicial ao saldo final com a diferença de conversão em linha própria;
- ambos fecham com o balanço patrimonial consolidado da etapa 2; adicione as amarrações de caixa e PP&E a checks.csv;
- imprima tabelas com título e salve todos os arquivos das etapas 1 a 3 em output/turn3/.
```

Premissas: fluxos de capital de giro, capex e dívida são movimentações em moeda local à taxa média de 2025, e dividendos à taxa spot; a variação líquida da dívida de longo prazo de cada entidade é ou uma captação ou uma amortização; a perda cambial da BR01 no empréstimo em USD é não caixa porque o principal não se movimentou; adições e depreciação de PP&E usam a taxa média.

Vou derivar os números esperados manualmente e escrever o teste primeiro, depois estender o script e verificá-lo.

`turn3.py` está pronto: ele executa sem problemas, grava todos os nove arquivos em `output/turn3/` e todas as 108 verificações passam. A demonstração dos fluxos de caixa e o roll-forward de PP&E batem com o que derivei manualmente, e os seis arquivos de demonstrações das etapas 1 e 2 são idênticos byte a byte à saída do `turn2.py`. Executei-o no Python 3.13 (pandas 2.2.3 e 3.0.5) e no Python 3.14 (pandas 3.1.1) com resultados idênticos.

| Fluxo de caixa consolidado 2025, USD | Valor |
|---|---:|
| Net income | 244,822,020.00 |
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities | -176,995,600.00 |
| Net cash from financing activities | -134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Net change in cash and cash equivalents | 52,978,837.30 |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

O valor contábil líquido de PP&E do grupo passa de 1,143,200,000.00 para 1,223,347,500.00: adições de 176,995,600.00, depreciação de -138,790,400.00 e diferença de conversão de 41,942,300.00.

Os fluxos de caixa não são diferenças dos balanços patrimoniais em USD. Os fluxos de caixa de cada entidade estrangeira são primeiro montados em sua própria moeda funcional, e a conversão ocorre então fluxo a fluxo à taxa vigente no momento em que o caixa se movimentou, com uma média ponderada aceita como substituta. O efeito da taxa de câmbio é o caixa inicial e cada fluxo à taxa de fechamento menos o seu valor convertido.

Decisões que você pode querer alterar:

- **Linhas que adicionei:** Depreciation expense, Unrealized foreign exchange transaction loss (gain), quatro variações de capital de giro, Proceeds from long-term debt e Repayments of long-term debt.
- **Perda cambial da BR01 no empréstimo em USD (1,228,800.00):** ela é adicionada de volta nas atividades operacionais como não caixa, porque o principal não se movimentou.
- **Captações e amortizações:** os dados trazem apenas a variação líquida da dívida de longo prazo de cada entidade, portanto o aumento na JP01 é a captação (6,700,000.00) e as reduções na US01 e na DE01 são as amortizações (-61,000,000.00).
- **Fluxos de caixa intercompany:** os dividendos da UK01 e da JP01 e o capital aportado na BR01 ficam fora da demonstração consolidada porque se anulam.
- **Caixa no final do ano:** é o caixa inicial mais a variação líquida, e não o número do balanço patrimonial, portanto a amarração com o balanço é um teste real. Os saldos finais de PP&E funcionam da mesma maneira.
- **Sem linha de baixas:** o seu layout não possui nenhuma e 2025 não tem nenhuma; uma baixa faria a amarração de PP&E falhar em vez de passar silenciosamente.

Além das três verificações que você listou, adicionei amarrações para os fluxos de caixa em moeda local de cada entidade contra a sua variação de caixa, para os fluxos de caixa intercompany se anulando, para o principal do empréstimo permanecendo inalterado, para o valor contábil líquido inicial e para as adições e a depreciação de PP&E contra as demonstrações de fluxo de caixa e de resultado.
