Abaixo está o `turn1.py`. Ele aplica o método da taxa corrente da ASC 830-30 a todas as seis entidades, imprime as tabelas com títulos e as verificações e grava os três CSVs em `output/turn1/`.


**Notas**

- **Verificações de CTA:** o CTA é o valor de equilíbrio, então as verificações "BS balances" passam por construção. Duas verificações de fato testam a conversão:
  - o CTA de 2024-12-31 comparado com o CTA reportado no ano passado;
  - a movimentação do CTA de 2025 comparada com um cálculo independente a partir dos seus direcionadores. Esse cálculo é ativos líquidos iniciais × (taxa de fechamento − taxa de abertura), mais lucro líquido × (taxa de fechamento − taxa média), mais cada aporte ou dividendo × (taxa de fechamento − taxa spot).
- **Verificações extras:** há 12 verificações por entidade (72 no total). Além das três que você exigiu, elas cobrem:
  - lucros acumulados transportados na conta 3100;
  - a conta 3150 concordando com os eventos de dividendos;
  - o aumento do capital social concordando com os aportes;
  - PPE no balancete concordando com o razão auxiliar do imobilizado.

  O nome de cada verificação informa se ela compara valores em moeda local ou em USD.
- **Erros estruturais:** problemas como uma conta desconhecida, uma moeda diferente da moeda funcional da entidade ou uma taxa de FX ausente ou duplicada interrompem a execução com uma mensagem. Eles não geram uma linha FAIL.

Não consegui executar o script aqui. Calculei os números abaixo manualmente a partir dos seus arquivos, portanto a execução deve reproduzi-los (USD):

| Entidade | Net income 2025 | CTA 2024-12-31 | CTA 2025-12-31 | Total equity 2025-12-31 |
|---|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 | 919,640,000.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | −6,430,000.00 | 260,295,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | −388,400.00 | 222,557,600.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 3,205,000.00 | 181,830,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −44,000,632.70 | 90,724,487.30 |
| JP01 | 12,240,900.00 | −42,240,000.00 | −40,285,400.00 | 121,075,500.00 |
